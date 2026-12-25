"""A sharp, two-pixels-per-world-unit, three-quarter campus renderer.

Geometry stays in the SVG loader.  Art is cached in small world chunks;
raised objects and the adventurer share a ground-depth drawing queue.
"""
from bisect import bisect_right, insort_right
from collections import OrderedDict, defaultdict
import math

import pygame

from .art_types import ART_SCALE as S, Prop
from .vegetation_art import (make_texture, water_texture, shape_trees, forest_cell_props,
                             fence_props)
from .building_art import building_props
from .construction_art import (construction_fence_props, construction_ground_tile,
                               construction_mist_props, veil_building_prop)
from .special_art import special_ground, special_props
from .mei_tomb_art import juniper_tree
from .path_materials import GroundMaterials
from .platform_art import platform_props
from .road_marking_art import draw_marking
from .street_art import street_props
from .tree_species_art import TREE_LAYERS, species_tree
from .deck_art import deck_image, is_deck
from .ground_art import CLEARINGS
from .atm_art import atm_props
from .oloo_art import (PUSH_FOOT_Y, fallen_sprite, parked_sprite, pothole_sprite, pushing_sprite, station_signs,
                       station_vehicles)
from .settings import load_forest_coverage
from .map_manager import BRIDGE_PATH, BRIDGE_RAILS, MARKINGS

CHUNK = 256
FOREST_CELL = 128
BAYS = {"植草磚車格": "grass-paver", "紅磚車格": "brick"}    # Bays with a paving of their own.
OCCLUSION_FADE_SECONDS = 0.20


def _mask_image(mask, color="white"):
    return mask.to_surface(setcolor=pygame.Color(color), unsetcolor=(0, 0, 0, 0))


def _part(mask, origin, rect):
    local = pygame.Mask(rect.size)
    local.draw(mask, (origin[0]-rect.x, origin[1]-rect.y))
    return local


def _tile(image, tile, origin=(0, 0)):
    w, h = tile.get_size()
    for y in range(-origin[1] % h-h, image.get_height(), h):
        for x in range(-origin[0] % w-w, image.get_width(), w):
            image.blit(tile, (x, y))


class CampusRenderer:
    def __init__(self, campus, *, player_scale=1.0, occluder_opacity=1.0):
        self.campus = campus
        self.player_scale = max(0.5, float(player_scale))
        self.occluder_opacity = max(0.0, min(1.0, float(occluder_opacity)))
        self._prop_masks = OrderedDict()
        self._building_footprints = {}
        self._fade_levels = {}
        self._last_fade_time = None
        self.shapes = campus.render_shapes
        self.chunks = OrderedDict()
        self.forest_cells = OrderedDict()
        self.forest_coverage = load_forest_coverage()
        self.prop_cells = defaultdict(list)
        self.ground_cells = defaultdict(list)
        self.props = list(station_signs(getattr(campus, "oloo_lines", ())))
        self.specials = {}
        self.decks = {}
        self.overview = None
        self.normal_overview = None
        self.terrain_only = False
        self.navigation_route = None
        self.npcs = []
        self.oloo = None
        self.pothole = None  # Map position of a hole in the road.
        self.traffic_light = None  # Lights the lamps on the signal posts.
        self.bridge_shape = None
        self.bridge_props = []
        self.ground_materials = GroundMaterials(campus)
        self.forest_mask = pygame.Mask(campus.size)
        self.built_mask = pygame.Mask(campus.size)
        for shape in self.shapes:
            if shape.kind == "小徑" and shape.id == BRIDGE_PATH:
                self.bridge_shape = shape
            if shape.kind == "山壁":
                self.forest_mask.draw(shape.mask, shape.bounds.topleft)
            if shape.kind in {"buildings", "water"}:
                self.built_mask.draw(shape.mask, shape.bounds.topleft)
            if shape.kind in {"terrain", "草皮", "山壁", "road", "water", "小徑", "階梯", "停車位", "特別渲染", MARKINGS}:
                for cell in self._cells(shape.bounds, CHUNK):
                    self.ground_cells[cell].append(shape)
        for shape in self.shapes:
            if shape.kind == "特別渲染" and shape.name in CLEARINGS:
                self.forest_mask.erase(shape.mask, shape.bounds.topleft)
        for shape in self.shapes:
            if is_deck(shape):
                self.decks[shape.id] = deck_image(shape)
            if shape.kind == "buildings":
                b_props = building_props(shape)
                if b_props:
                    self._building_footprints[b_props[0].occluder_id] = shape
                local_cons = _part(campus.construction_mask, (0, 0), shape.bounds)
                if shape.mask.count() and shape.mask.overlap_area(local_cons, (0, 0)) > shape.mask.count() * 0.25:
                    b_props = [veil_building_prop(prop) for prop in b_props]
                self.props.extend(b_props)
            elif shape.kind == "打造未來的清華":
                self.props.extend(construction_fence_props(shape))
                self.props.extend(construction_mist_props(shape))
            elif shape.kind == "ATM":
                self.props.extend(atm_props(shape))
            elif shape.kind == "龍柏":
                self.props.append(juniper_tree(shape))
            elif shape.kind in {"樹木", "櫻花樹", "梅樹"}:
                self.props.extend(shape_trees(shape))
            elif shape.kind in TREE_LAYERS:
                self.props.append(species_tree(shape))
            elif shape.kind == "圍欄障壁":
                rails = platform_props(shape) or street_props(shape) or fence_props(shape)
                self.props.extend(rails)
                if shape.id in BRIDGE_RAILS:
                    self.bridge_props.extend(rails)
            elif shape.kind == "特別渲染":
                self.specials[shape.id] = special_ground(shape)
                self.props.extend(special_props(shape))
        # Fading and cutting out multiply the alpha channel; without one a panel
        # would stay solid, or turn black where the actor is cut out.
        for prop in self.props:
            if not prop.image.get_flags() & pygame.SRCALPHA:
                solid, prop.image = prop.image, pygame.Surface(prop.image.get_size(), pygame.SRCALPHA)
                prop.image.blit(solid, (0, 0))
        # Wall-mounted machines share their supporting facade panel's draw
        # depth. A sloping wall panel can otherwise cover its own ATM because
        # the panel uses its midpoint rather than the machine's exact foot Y.
        walls = [prop for prop in self.props if prop.kind == "building-wall"]
        for atm in (prop for prop in self.props if prop.kind == "atm"):
            mask = pygame.mask.from_surface(atm.image)
            supports = [wall.depth for wall in walls
                        if abs(wall.depth-atm.depth) <= 6 and wall.rect.colliderect(atm.rect)
                        and mask.overlap(pygame.mask.from_surface(wall.image),
                                         (wall.rect.x-atm.rect.x, wall.rect.y-atm.rect.y))]
            if supports:
                atm.depth = max(atm.depth, max(supports)+.01)
        self.props.sort(key=lambda prop: prop.depth)
        for index, prop in enumerate(self.props):
            for cell in self._cells(prop.rect, FOREST_CELL*S):
                self.prop_cells[cell].append(index)

    @staticmethod
    def _cells(rect, size):
        for y in range(math.floor(rect.top/size), math.floor((rect.bottom-1)/size)+1):
            for x in range(math.floor(rect.left/size), math.floor((rect.right-1)/size)+1):
                yield x, y

    @staticmethod
    def _get(mask, x, y):
        x, y = round(x), round(y)
        w, h = mask.get_size()
        return 0 <= x < w and 0 <= y < h and mask.get_at((x, y))

    def _forest_allowed(self, x, y):
        campus = self.campus
        if not (0 <= x < campus.size[0] and 0 <= y < campus.size[1]):
            return False
        if not self._get(campus.terrain_mask, x, y):
            return True
        return (self._get(self.forest_mask, x, y) and
                not self._get(campus.walkway_mask, x, y) and
                not self._get(self.built_mask, x, y) and
                not self._get(campus.construction_mask, x, y))

    def _forest(self, cell):
        if cell not in self.forest_cells:
            self.forest_cells[cell] = [p for p in forest_cell_props(*cell, coverage=self.forest_coverage)
                                      if self._forest_allowed((p.rect.x+p.image.get_width()*24/50)/S, p.depth)]
            if len(self.forest_cells) > 96:
                self.forest_cells.popitem(last=False)
        else:
            self.forest_cells.move_to_end(cell)
        return self.forest_cells[cell]

    def visible_props(self, rect, terrain_only=False):
        """rect uses art pixels; index the artwork extent, including roofs."""
        rect = rect.clip(pygame.Rect(0, 0, self.campus.size[0]*S, self.campus.size[1]*S))
        if not rect.w or not rect.h:
            return []
        indices = set()
        for cell in self._cells(rect, FOREST_CELL*S):
            indices.update(self.prop_cells.get(cell, ()))
        props = [self.props[i] for i in sorted(indices) if self.props[i].rect.colliderect(rect)]
        world = pygame.Rect(rect.x//S, rect.y//S, math.ceil(rect.w/S), math.ceil(rect.h/S))
        # Roots outside the viewport can have visible canopies inside it.
        for cell in self._cells(world.inflate(100, 120), FOREST_CELL):
            props.extend(p for p in self._forest(cell) if p.rect.colliderect(rect)
                         and (not terrain_only or self._get(self.campus.terrain_mask,
                              (p.rect.x+p.image.get_width()*24/50)/S, p.depth)))
        return sorted(props, key=lambda p: p.depth)

    def _shape_mask(self, shape, rect):
        mask = _part(shape.mask, shape.bounds.topleft, rect)
        terrain = _part(self.campus.terrain_mask, (0, 0), rect)
        return mask.overlap_mask(terrain, (0, 0)).scale((rect.w*S, rect.h*S))

    def _texture(self, image, kind, mask, origin):
        layer = pygame.Surface(image.get_size(), pygame.SRCALPHA)
        _tile(layer, make_texture(kind), origin)
        layer.blit(_mask_image(mask), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        image.blit(layer, (0, 0))

    def _stairs(self, image, shape, rect, mask):
        layer = pygame.Surface(image.get_size(), pygame.SRCALPHA)
        layer.fill("#8e9184")
        # Follow the path, not the screen axes, including rotated stairs.
        for points, closed in shape.lines:
            pairs = zip(points, points[1:]+(points[:1] if closed else []))
            carry = 0.0
            for a, b in pairs:
                a, b = pygame.Vector2(a), pygame.Vector2(b)
                vector = b-a
                length = vector.length()
                if length < 0.01:
                    continue
                direction = vector/length
                normal = direction.rotate(90)*max(16, min(shape.bounds.size))
                distance = carry
                while distance < length:
                    center = a + direction*distance - rect.topleft
                    p, q = (center-normal)*S, (center+normal)*S
                    pygame.draw.line(layer, "#535e59", p, q, 2)
                    pygame.draw.line(layer, "#b9b9a3", p+direction*2, q+direction*2, 1)
                    distance += 3.5
                carry = distance-length
        layer.blit(_mask_image(mask), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        image.blit(layer, (0, 0))

    def _ground_chunk(self, cell):
        if cell in self.chunks:
            self.chunks.move_to_end(cell)
            return self.chunks[cell]
        rect = pygame.Rect(cell[0]*CHUNK, cell[1]*CHUNK, CHUNK, CHUNK)
        shapes = self.ground_cells.get(cell, ())
        # Only lake chunks need transparency. Cut water out in paint order
        # so banks, paths and decks drawn above it stay in the static cache.
        has_water = any(shape.kind == "water" for shape in shapes)
        image = pygame.Surface((CHUNK*S, CHUNK*S), pygame.SRCALPHA if has_water else 0)
        origin = rect.x*S, rect.y*S
        _tile(image, make_texture("forest"), origin)
        for shape in shapes:
            if shape.kind == MARKINGS:               # Painted last, over the finished asphalt.
                continue
            mask = self._shape_mask(shape, rect)
            if not mask.count():
                continue
            kind = shape.kind
            if kind == "停車位":
                # Parking is decoration: use the source rectangle at art
                # resolution rather than clipping thin vector markings to
                # the coarser one-world-pixel collision raster.
                footprint = pygame.Surface(image.get_size(), pygame.SRCALPHA)
                for points, closed in shape.lines:
                    if closed and len(points) > 2:
                        pygame.draw.polygon(footprint, "white",
                            [((p[0]-rect.x)*S, (p[1]-rect.y)*S) for p in points])
                terrain = _part(self.campus.terrain_mask, (0, 0), rect).scale(image.get_size())
                mask = pygame.mask.from_surface(footprint).overlap_mask(terrain, (0, 0))
            if kind == "water":
                mask.to_surface(surface=image, setcolor=(0, 0, 0, 0), unsetcolor=None)
            elif kind == "特別渲染":
                layer = pygame.Surface(image.get_size(), pygame.SRCALPHA)
                layer.blit(self.specials[shape.id], ((shape.bounds.x-rect.x)*S, (shape.bounds.y-rect.y)*S))
                layer.blit(_mask_image(mask), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                image.blit(layer, (0, 0))
            elif kind == "階梯":
                self._stairs(image, shape, rect, mask)
            elif shape.id in self.decks:
                layer = pygame.Surface(image.get_size(), pygame.SRCALPHA)
                layer.blit(self.decks[shape.id], ((shape.bounds.x-rect.x)*S, (shape.bounds.y-rect.y)*S))
                layer.blit(_mask_image(mask), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                image.blit(layer, (0, 0))
            else:
                material = {"terrain": "terrain", "草皮": "lawn", "山壁": "forest",
                            "road": "road", "小徑": "path", "停車位": "road"}[kind]
                if kind == "停車位":
                    material = BAYS.get(shape.name, material)
                self._texture(image, material, mask, origin)
            if kind == "停車位":
                markings = pygame.Surface(image.get_size(), pygame.SRCALPHA)
                for points, closed in shape.lines:
                    if len(points) > 2:
                        local = [(round((p[0]-rect.x)*S), round((p[1]-rect.y)*S)) for p in points]
                        pygame.draw.lines(markings, "#eeeeda", True, local, 1)
                markings.blit(_mask_image(terrain), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                image.blit(markings, (0, 0))
        self.ground_materials.finish(image, rect)
        self._markings(image, rect, [shape for shape in shapes if shape.kind == MARKINGS])
        cons_local = _part(self.campus.construction_mask, (0, 0), rect)
        if cons_local.count():
            terrain_local = _part(self.campus.terrain_mask, (0, 0), rect)
            cons_mask = cons_local.overlap_mask(terrain_local, (0, 0)).scale((CHUNK*S, CHUNK*S))
            if cons_mask.count():
                wash = pygame.Surface(image.get_size(), pygame.SRCALPHA)
                _tile(wash, construction_ground_tile(), origin)
                wash.blit(_mask_image(cons_mask), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                image.blit(wash, (0, 0))
        self.chunks[cell] = image
        if len(self.chunks) > 48:
            self.chunks.popitem(last=False)
        return image

    def _markings(self, image, rect, shapes):
        if not shapes:
            return
        paint = pygame.Surface(image.get_size(), pygame.SRCALPHA)
        for shape in shapes:
            draw_marking(paint, shape, (rect.x*S, rect.y*S))
        terrain = _part(self.campus.terrain_mask, (0, 0), rect).scale(image.get_size())
        paint.blit(_mask_image(terrain), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        image.blit(paint, (0, 0))

    def _scale_actor(self, sprite):
        if sprite is None or abs(self.player_scale - 1.0) <= 1e-4:
            return sprite
        w = max(1, round(sprite.get_width() * self.player_scale))
        h = max(1, round(sprite.get_height() * self.player_scale))
        return pygame.transform.scale(sprite, (w, h))

    def _pushing_actor(self, walker, position):
        """Fit the scooter beside the walker without painting over a building."""
        facing = self.oloo.facing
        pose = pushing_sprite(walker, facing)
        actor = self._scale_actor(pose)
        feet = round(position[0] * S), round(position[1] * S)
        rect = actor.get_rect(midtop=(feet[0], feet[1] - round(PUSH_FOOT_Y * self.player_scale)))
        # Extract only this sprite's patch, retaining sub-tile offsets at odd pixels.
        patch = pygame.Rect(rect.x // S, rect.y // S, rect.w // S + 2, rect.h // S + 2)
        local = _part(self.built_mask, (0, 0), patch)
        if not local.count():
            return actor
        cover = pygame.Mask(rect.size)
        cover.draw(local.scale((patch.w * S, patch.h * S)), (patch.x * S - rect.x, patch.y * S - rect.y))
        body = pygame.Surface(pose.get_size(), pygame.SRCALPHA)
        body.blit(walker, walker.get_rect(midbottom=(pose.get_width() // 2, PUSH_FOOT_Y)))
        body = self._scale_actor(body)
        extra = pygame.mask.from_surface(actor)
        extra.erase(pygame.mask.from_surface(body), (0, 0))
        if cover.overlap(extra, (0, 0)):
            actor = self._scale_actor(pushing_sprite(walker, facing, tucked=True))
            actor.blit(cover.to_surface(setcolor=(0, 0, 0, 0), unsetcolor="white"),
                       (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            body.blit(_mask_image(cover), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            actor.blit(body, (0, 0))
        return actor

    def _prop_mask(self, prop):
        key = id(prop.image)
        mask = self._prop_masks.get(key)
        if mask is None:
            mask = pygame.mask.from_surface(prop.image)
            self._prop_masks[key] = mask
            if len(self._prop_masks) > 2048:
                self._prop_masks.popitem(last=False)
        else:
            self._prop_masks.move_to_end(key)
        return mask

    @staticmethod
    def _occluder_key(prop):
        return prop.occluder_id if prop.occluder_id is not None else id(prop)

    def _panels_behind_player(self, props, position, actor_rect):
        """Find panels sorted ahead of the player that are actually behind them."""
        # A wall panel's midpoint can be nearer than the player's feet even
        # when the actual wall at the player's X is entirely behind them.
        # An overhang has no footprint to measure; its own depth decides.
        x, y = round(position[0]), position[1]
        first_row = {}
        behind = set()
        start = bisect_right(props, y, key=lambda prop: prop.depth)
        for index in range(start, len(props)):
            prop = props[index]
            key = prop.occluder_id
            if key is None or prop.overhang or not prop.rect.colliderect(actor_rect):
                continue
            shape = self._building_footprints.get(key)
            if shape is None:
                continue
            if key not in first_row:
                bounds = shape.bounds
                first_row[key] = math.inf
                if bounds.left <= x < bounds.right:
                    for row in range(max(bounds.top, math.floor(y) + 1), bounds.bottom):
                        if shape.mask.get_at((x - bounds.x, row - bounds.y)):
                            first_row[key] = row
                            break
            if first_row[key] > math.ceil(prop.depth):
                behind.add(id(prop))
        return behind

    def _occluding_keys(self, props, position, player_rect, scaled_player, native, ignored_ids):
        if (player_rect is None or scaled_player is None or position is None
                or self.occluder_opacity >= 0.999):
            return set()
        # Only a real silhouette overlap should fade an entire building.
        # Keep the extra space around the feet for small props along the route.
        pad = 6
        probe_rect = player_rect.inflate(pad * 2, pad * 2)
        probe_mask = pygame.Mask(probe_rect.size)
        actor_mask = pygame.mask.from_surface(scaled_player)
        probe_mask.draw(actor_mask, (pad, pad))
        feet_cx = player_rect.centerx - probe_rect.x
        feet_cy = player_rect.bottom - probe_rect.y
        for dy in range(-4, 5):
            for dx in range(-6, 7):
                if dx * dx / 36.0 + dy * dy / 16.0 <= 1.0:
                    px, py = feet_cx + dx, feet_cy + dy
                    if 0 <= px < probe_rect.w and 0 <= py < probe_rect.h:
                        probe_mask.set_at((px, py), 1)
        keys = set()
        # A row can be behind a tall roof while the player is beside its
        # uncovered end. Reveal the whole row when approaching the station.
        nearby_scooters = [p for p in props if p.kind in ("oloo-sign", "oloo")
                           and p.rect.colliderect(player_rect.move(native.topleft).inflate(160, 160))]
        for prop in props:
            if prop.depth <= position[1]:
                continue
            if id(prop) in ignored_ids or prop.kind == "construction-mist":
                continue
            if prop.occluder_id in self._building_footprints and nearby_scooters:
                for scooter in nearby_scooters:
                    if prop.depth <= scooter.depth or not prop.rect.colliderect(scooter.rect):
                        continue
                    offset = scooter.rect.x - prop.rect.x, scooter.rect.y - prop.rect.y
                    if self._prop_mask(prop).overlap(self._prop_mask(scooter), offset):
                        keys.add(self._occluder_key(prop))
                        break
            local = prop.rect.move(-native.x, -native.y)
            if not local.colliderect(probe_rect):
                continue
            prop_mask = self._prop_mask(prop)
            rect, mask = ((player_rect, actor_mask) if prop.occluder_id in self._building_footprints
                          else (probe_rect, probe_mask))
            if prop_mask.overlap(mask, (rect.x - local.x, rect.y - local.y)) is not None:
                keys.add(self._occluder_key(prop))
        return keys

    def _occluder_alphas(self, keys, now):
        """Fade each whole building or individual tree, reversing from its current level."""
        if now is None:  # Untimed still renders leave the live transitions alone.
            return {key: round(255 * self.occluder_opacity) for key in keys}
        dt = 0 if self._last_fade_time is None else max(0, now - self._last_fade_time)
        self._last_fade_time = now
        step = dt / OCCLUSION_FADE_SECONDS
        for key, level in list(self._fade_levels.items()):
            if key in keys:
                self._fade_levels[key] = min(1.0, level + step)
            elif level > step:
                self._fade_levels[key] = level - step
            else:
                del self._fade_levels[key]
        for key in keys:
            self._fade_levels.setdefault(key, 0.0)
        return {key: round(255 * (1 - level * (1 - self.occluder_opacity)))
                for key, level in self._fade_levels.items()}

    def _region(self, world, position=None, player_image=None, terrain_only=False, *,
                afterimages=None, scale_actor=True, animation_time=None):
        native = pygame.Rect(world.x*S, world.y*S, world.w*S, world.h*S)
        image = pygame.Surface(native.size, pygame.SRCALPHA if terrain_only else 0)
        image.fill((0, 0, 0, 0) if terrain_only else "#172b28")
        terrain = None
        if terrain_only:
            terrain = _part(self.campus.terrain_mask, (0, 0), world).scale(native.size)
            if not terrain.count():
                return image
        # The SVG viewBox is the paper boundary. Both ground and overhanging
        # crowns stop there, independently of the camera's visible rectangle.
        image.set_clip(pygame.Rect(-native.x, -native.y, self.campus.size[0]*S, self.campus.size[1]*S))
        paper = world.clip(pygame.Rect((0, 0), self.campus.size))
        for cell in self._cells(paper, CHUNK) if paper.w and paper.h else ():
            ground = self._ground_chunk(cell)
            dest = cell[0]*CHUNK*S-native.x, cell[1]*CHUNK*S-native.y
            if ground.get_flags() & pygame.SRCALPHA:
                visible = ground.get_rect(topleft=dest).clip(image.get_clip())
                lake = next(s.name for s in self.ground_cells[cell] if s.kind == "water")
                _tile(image.subsurface(visible), water_texture(animation_time or 0.0, lake),
                      (native.x + visible.x, native.y + visible.y))
            image.blit(ground, dest)
        if self.pothole is not None and not terrain_only:
            hole = self._scale_actor(pothole_sprite())
            image.blit(hole, hole.get_rect(center=(round(self.pothole.x * S) - native.x, round(self.pothole.y * S) - native.y)))
        underneath = (player_image is not None and position is not None and
                      getattr(self.campus, "elevation", "ground") == "ground")
        bridge_mask = None
        if (self.bridge_shape is not None and self.bridge_shape.bounds.colliderect(world)
                and (underneath or ((self.npcs or self.navigation_route is not None) and not terrain_only))):
            bridge_mask = self._shape_mask(self.bridge_shape, world)
        if self.navigation_route is not None and not terrain_only:
            from .navigation import draw_road_glow
            draw_road_glow(image, self.navigation_route, S, pygame.Vector2(-native.x, -native.y),
                           bridge_mask=bridge_mask)
        props = self.visible_props(native, terrain_only=terrain_only)
        if self.traffic_light is not None and not terrain_only:
            for lamps in self.traffic_light.lamps():
                if native.colliderect(lamps.rect):
                    insort_right(props, lamps, key=lambda prop: prop.depth)
        if self.oloo is not None and not terrain_only:
            for vehicle in station_vehicles(self.oloo.stations, native):
                insort_right(props, vehicle, key=lambda prop: prop.depth)
            pos = self.oloo.parked
            if pos is not None:
                ground = tuple(map(round, pos * S))
                if self.oloo.fallen:
                    lying, anchor = fallen_sprite(self.oloo.facing, self.oloo.fallen, self.oloo.fallen_lean)
                    sprite = self._scale_actor(lying)
                    scale = sprite.get_width() / lying.get_width()
                    bounds = sprite.get_rect(topleft=(ground[0] - round(anchor[0] * scale),
                                                      ground[1] - round(anchor[1] * scale)))
                else:
                    sprite = self._scale_actor(parked_sprite(self.oloo.facing))
                    bounds = sprite.get_rect(midbottom=ground)
                if native.colliderect(bounds):
                    kind = "npc" if self.oloo.parked_level == "ground" else "oloo"
                    insort_right(props, Prop(sprite, bounds, pos.y, kind, "parked-oloo"),
                                 key=lambda prop: prop.depth)
        bridge_prop_ids = {id(prop) for prop in self.bridge_props}
        pushing = self.oloo is not None and self.oloo.pushing and position is not None and player_image is not None
        if pushing:
            scaled_player = self._pushing_actor(player_image, position)
        else:
            scaled_player = self._scale_actor(player_image) if scale_actor else player_image
        player_rect = None
        behind = set()
        if scaled_player is not None and position is not None:
            player_rect = scaled_player.get_rect(midbottom=(round(position[0]*S)-native.x,
                                                            round(position[1]*S)-native.y))
            if pushing:
                # The near wheel can extend below the feet. Keep the walker
                # fixed at the collision point through every change of heading.
                player_rect.y += player_rect.h - round(PUSH_FOOT_Y * self.player_scale)
            behind = self._panels_behind_player(props, position, player_rect.move(native.topleft))

        def blit_masked(sprite, rect, on_ground=underneath):
            actor = sprite
            if on_ground and self.bridge_shape is not None:
                # Hide the actor's covered pixels instead of repainting ground:
                # cached materials, guidance and other props retain their pixels.
                cover = pygame.Mask(rect.size)
                if bridge_mask is not None:
                    cover.draw(bridge_mask, (-rect.x, -rect.y))
                for prop in props:
                    if id(prop) in bridge_prop_ids:
                        cover.draw(pygame.mask.from_surface(prop.image),
                                   (prop.rect.x-native.x-rect.x,
                                    prop.rect.y-native.y-rect.y))
                actor = sprite.copy()
                actor.blit(cover.to_surface(setcolor=(0, 0, 0, 0),
                                            unsetcolor=(255, 255, 255, 255)),
                           (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            image.blit(actor, rect)
            return actor

        def draw_actor():
            if afterimages:
                for ghost_pos, ghost_image in afterimages:
                    scaled_ghost = self._scale_actor(ghost_image)
                    ghost_rect = scaled_ghost.get_rect(
                        midbottom=(round(ghost_pos[0]*S)-native.x, round(ghost_pos[1]*S)-native.y)
                    )
                    blit_masked(scaled_ghost, ghost_rect)
            return blit_masked(scaled_player, player_rect)

        alphas = {}
        if player_rect is not None and not terrain_only:
            keys = self._occluding_keys(props, position, player_rect, scaled_player, native, bridge_prop_ids | behind)
            alphas = self._occluder_alphas(keys, animation_time)

        # Moving NPCs share the depth queue but never fade or enter the static overview.
        if player_rect is not None and not terrain_only:
            for pos, sprite in self.npcs:
                sprite = self._scale_actor(sprite)
                rect = sprite.get_rect(midbottom=(round(pos[0]*S), round(pos[1]*S)))
                if native.colliderect(rect):
                    insort_right(props, Prop(sprite, rect, pos[1], "npc"), key=lambda prop: prop.depth)

        drawn = False
        cutout = None
        for prop in props:
            foreground = position is not None and prop.depth > position[1]
            if foreground and player_rect is not None and not drawn:
                actor = draw_actor()
                drawn = True
                if behind:
                    # Leave only the visible player pixels clear. Reordering whole
                    # panels would change the seams between adjacent walls.
                    cutout = pygame.mask.from_surface(actor).to_surface(
                        setcolor=(0, 0, 0, 0), unsetcolor=(255, 255, 255, 255))
            local = prop.rect.move(-native.x, -native.y)
            if prop.kind == "npc":
                blit_masked(prop.image, local, on_ground=True)
                continue
            alpha = alphas.get(self._occluder_key(prop), 255) if alphas else 255
            if not alpha:
                continue
            clip_actor = cutout is not None and id(prop) in behind
            sprite = prop.image
            if alpha < 255 or clip_actor:
                sprite = sprite.copy()
                if alpha < 255:
                    sprite.fill((255, 255, 255, alpha), special_flags=pygame.BLEND_RGBA_MULT)
                if clip_actor:
                    sprite.blit(cutout, (player_rect.x - local.x, player_rect.y - local.y),
                                special_flags=pygame.BLEND_RGBA_MULT)
            image.blit(sprite, local)
        if player_rect is not None and not drawn:
            draw_actor()
        if terrain_only:
            image.blit(_mask_image(terrain), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        return image

    def _make_overview(self, terrain_only=True):
        scale = .25
        overview = pygame.Surface((math.ceil(self.campus.size[0]*scale), math.ceil(self.campus.size[1]*scale)),
                                  pygame.SRCALPHA if terrain_only else 0)
        for cy in range(math.ceil(self.campus.size[1]/CHUNK)):
            for cx in range(math.ceil(self.campus.size[0]/CHUNK)):
                # Prefilter only when collapsing many native pixels into one
                # overview pixel; all display enlargement remains nearest.
                # Composite at native resolution first, including neighboring
                # crowns, so separate tiny translucent trees cannot change
                # forest brightness across the original canvas boundary.
                native = self._region(pygame.Rect(cx*CHUNK, cy*CHUNK, CHUNK, CHUNK), terrain_only=terrain_only)
                tile = pygame.transform.smoothscale(native, (CHUNK//4, CHUNK//4))
                overview.blit(tile, (cx*CHUNK//4, cy*CHUNK//4))
        if terrain_only:
            self.overview = overview
        else:
            self.normal_overview = overview

    def prepare_overview(self, terrain_only=True):
        """Warm the static paper thumbnail while the loading screen is up."""
        cached = self.overview if terrain_only else self.normal_overview
        if cached is None:
            self._make_overview(terrain_only=terrain_only)

    def draw(self, screen, camera, position, viewport, player_image=None, *, afterimages=None):
        if afterimages is None:
            afterimages = getattr(self, "afterimages", None)
        zoom, origin = camera.transform(self.campus.size, position, viewport)
        self.terrain_only = bool(getattr(camera, "overview", False) or getattr(camera, "blend", 0) > 0)
        previous = screen.get_clip()
        screen.set_clip(viewport)
        screen.fill("#172b28", viewport)
        corner = (pygame.Vector2(viewport.topleft)-origin)/zoom
        world = pygame.Rect(math.floor(corner.x), math.floor(corner.y),
                            math.ceil(viewport.w/zoom)+2, math.ceil(viewport.h/zoom)+2)
        # A low follow zoom still needs live route geometry across the viewport.
        if zoom >= .8 or ((self.navigation_route is not None or self.oloo is not None) and not self.terrain_only):
            # The overview and its actor patch always use the same still frame.
            animation_time = 0.0 if self.terrain_only else pygame.time.get_ticks() / 1000
            image = self._region(world, position, player_image,
                                 terrain_only=self.terrain_only, afterimages=afterimages,
                                 animation_time=animation_time)
            size = max(1, round(world.w*zoom)), max(1, round(world.h*zoom))
            screen.blit(pygame.transform.scale(image, size),
                        (round(world.x*zoom+origin.x), round(world.y*zoom+origin.y)))
        else:
            self.prepare_overview(terrain_only=self.terrain_only)
            screen.fill("#172b28", viewport)
            overview = self.overview if self.terrain_only else self.normal_overview
            if player_image is not None:
                # Render the actor's surroundings again so overview retains
                # proper depth instead of an always-on-top dot.
                factor = max(self.player_scale, 12/(player_image.get_height()*zoom/S))
                actor = pygame.transform.scale(player_image, (round(player_image.get_width()*factor),
                                                               round(player_image.get_height()*factor)))
                patch = pygame.Rect(0, 0, math.ceil(actor.get_width()/S)+16, math.ceil(actor.get_height()/S)+16)
                patch.midbottom = round(position[0]), round(position[1])+8
                left, top = math.floor(patch.left/4)*4, math.floor(patch.top/4)*4
                right, bottom = math.ceil(patch.right/4)*4, math.ceil(patch.bottom/4)*4
                patch = pygame.Rect(left, top, right-left, bottom-top)
                image = self._region(patch, position, actor, terrain_only=self.terrain_only, scale_actor=False,
                                     animation_time=pygame.time.get_ticks() / 1000 if not self.terrain_only else 0.0)
                # Use exactly the same global four-world-pixel grid and final
                # resampling as the cached map. This prevents a moving square
                # of differently filtered grass around the overview actor.
                overview = overview.copy()
                overview.fill((0, 0, 0, 0) if self.terrain_only else "#172b28",
                              pygame.Rect(patch.x//4, patch.y//4, patch.w//4, patch.h//4))
                overview.blit(pygame.transform.smoothscale(image, (patch.w//4, patch.h//4)),
                              (patch.x//4, patch.y//4))
            screen.blit(pygame.transform.scale(overview,
                        (max(1, round(self.campus.size[0]*zoom)), max(1, round(self.campus.size[1]*zoom)))),
                        (round(origin.x), round(origin.y)))
        screen.set_clip(previous)
        return zoom, origin
