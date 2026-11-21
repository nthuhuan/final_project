"""A sharp, two-pixels-per-world-unit, three-quarter campus renderer.

Geometry stays in the SVG loader.  Art is cached in small world chunks;
raised objects and the adventurer share a ground-depth drawing queue.
"""
from collections import OrderedDict, defaultdict
import math

import pygame
 
from .art_types import ART_SCALE as S, Prop
from .vegetation_art import (make_texture, shape_trees, forest_cell_props,
                             fence_props)
from .building_art import building_props
from .special_art import special_ground, special_props
from .path_materials import PathMaterials
from .deck_art import deck_image
from .atm_art import atm_props
from .settings import load_forest_coverage

CHUNK = 256
FOREST_CELL = 128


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
    def __init__(self, campus):
        self.campus = campus
        self.shapes = campus.render_shapes
        self.chunks = OrderedDict()
        self.forest_cells = OrderedDict()
        self.forest_coverage = load_forest_coverage()
        self.prop_cells = defaultdict(list)
        self.ground_cells = defaultdict(list)
        self.props = []
        self.specials = {}
        self.decks = {}
        self.overview = None
        self.normal_overview = None
        self.terrain_only = False
        self._edges = {}
        self.path_materials = PathMaterials(campus)
        self.forest_mask = pygame.Mask(campus.size)
        self.built_mask = pygame.Mask(campus.size)
        self.white_patches = []
        self.terrain_white_patches = []
        for shape in self.shapes:
            if shape.kind == "山壁":
                self.forest_mask.draw(shape.mask, shape.bounds.topleft)
            if shape.kind in {"buildings", "water"}:
                self.built_mask.draw(shape.mask, shape.bounds.topleft)
            if shape.kind == "打造未來的清華":
                self.white_patches.append((shape.bounds, _mask_image(shape.mask)))
                local_terrain = _part(campus.terrain_mask, (0, 0), shape.bounds)
                self.terrain_white_patches.append((shape.bounds,
                    _mask_image(shape.mask.overlap_mask(local_terrain, (0, 0)))))
            if shape.kind in {"terrain", "草皮", "山壁", "road", "water", "小徑", "階梯", "停車位", "特別渲染"}:
                for cell in self._cells(shape.bounds, CHUNK):
                    self.ground_cells[cell].append(shape)
        for shape in self.shapes:
            if shape.kind == "小徑" and any(word in shape.name for word in ("棧", "橋")):
                self.decks[shape.id] = deck_image(shape)
            if shape.kind == "buildings":
                self.props.extend(building_props(shape))
            elif shape.kind == "ATM":
                self.props.extend(atm_props(shape))
            elif shape.kind in {"樹木", "櫻花樹", "梅樹"}:
                self.props.extend(shape_trees(shape))
            elif shape.kind == "圍欄障壁":
                self.props.extend(fence_props(shape))
            elif shape.kind == "特別渲染":
                self.specials[shape.id] = special_ground(shape)
                self.props.extend(special_props(shape))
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

    def _rim(self, image, shape, rect, width, color):
        key = shape.id, width
        if key not in self._edges:
            inside = shape.mask.copy()
            for offset in ((width, 0), (-width, 0), (0, width), (0, -width)):
                inside = inside.overlap_mask(shape.mask, offset)
            rim = shape.mask.copy()
            rim.erase(inside, (0, 0))
            self._edges[key] = rim
        mask = _part(self._edges[key], shape.bounds.topleft, rect)
        terrain = _part(self.campus.terrain_mask, (0, 0), rect)
        mask = mask.overlap_mask(terrain, (0, 0)).scale(image.get_size())
        image.blit(_mask_image(mask, color), (0, 0))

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
        image = pygame.Surface((CHUNK*S, CHUNK*S))
        origin = rect.x*S, rect.y*S
        _tile(image, make_texture("forest"), origin)
        for shape in self.ground_cells.get(cell, ()):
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
            if kind == "特別渲染":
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
                            "road": "road", "water": "water", "小徑": "path", "停車位": "road"}[kind]
                self._texture(image, material, mask, origin)
                if kind == "water":
                    self._rim(image, shape, rect, 2, "#789b79")
            if kind == "停車位":
                markings = pygame.Surface(image.get_size(), pygame.SRCALPHA)
                for points, closed in shape.lines:
                    if len(points) > 2:
                        local = [(round((p[0]-rect.x)*S), round((p[1]-rect.y)*S)) for p in points]
                        pygame.draw.lines(markings, "#eeeeda", True, local, 1)
                markings.blit(_mask_image(terrain), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                image.blit(markings, (0, 0))
        self.path_materials.finish(image, rect)
        self.chunks[cell] = image
        if len(self.chunks) > 48:
            self.chunks.popitem(last=False)
        return image

    def _region(self, world, position=None, player_image=None, terrain_only=False):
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
            image.blit(self._ground_chunk(cell), (cell[0]*CHUNK*S-native.x, cell[1]*CHUNK*S-native.y))
        props = self.visible_props(native, terrain_only=terrain_only)
        player_rect = None
        if player_image is not None and position is not None:
            player_rect = player_image.get_rect(midbottom=(round(position[0]*S)-native.x,
                                                          round(position[1]*S)-native.y))
        drawn = False
        for prop in props:
            foreground = position is not None and prop.depth > position[1]
            if foreground and player_rect is not None and not drawn:
                image.blit(player_image, player_rect)
                drawn = True
            local = prop.rect.move(-native.x, -native.y)
            image.blit(prop.image, local)
        if player_rect is not None and not drawn:
            image.blit(player_image, player_rect)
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

    def draw(self, screen, camera, position, viewport, player_image=None):
        zoom, origin = camera.transform(self.campus.size, position, viewport)
        self.terrain_only = bool(getattr(camera, "overview", False) or getattr(camera, "blend", 0) > 0)
        previous = screen.get_clip()
        screen.set_clip(viewport)
        screen.fill("#172b28", viewport)
        corner = (pygame.Vector2(viewport.topleft)-origin)/zoom
        world = pygame.Rect(math.floor(corner.x), math.floor(corner.y),
                            math.ceil(viewport.w/zoom)+2, math.ceil(viewport.h/zoom)+2)
        if zoom >= .8:
            image = self._region(world, position, player_image, terrain_only=self.terrain_only)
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
                factor = max(1, 12/(player_image.get_height()*zoom/S))
                actor = pygame.transform.scale(player_image, (round(player_image.get_width()*factor),
                                                               round(player_image.get_height()*factor)))
                patch = pygame.Rect(0, 0, math.ceil(actor.get_width()/S)+16, math.ceil(actor.get_height()/S)+16)
                patch.midbottom = round(position[0]), round(position[1])+8
                left, top = math.floor(patch.left/4)*4, math.floor(patch.top/4)*4
                right, bottom = math.ceil(patch.right/4)*4, math.ceil(patch.bottom/4)*4
                patch = pygame.Rect(left, top, right-left, bottom-top)
                image = self._region(patch, position, actor, terrain_only=self.terrain_only)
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
        self.apply_construction(screen, zoom, origin, viewport)
        screen.set_clip(previous)
        return zoom, origin

    def apply_construction(self, screen, zoom, origin, viewport):
        """Last world-space pass, also after world labels: absolutely white."""
        previous = screen.get_clip()
        screen.set_clip(viewport)
        patches = self.terrain_white_patches if self.terrain_only else self.white_patches
        for bounds, image in patches:
            top = pygame.Vector2(bounds.topleft)*zoom+origin
            projected = pygame.Rect(round(top.x), round(top.y), math.ceil(bounds.w*zoom), math.ceil(bounds.h*zoom))
            if not projected.colliderect(viewport):
                continue
            # Crop before scaling; do not allocate a whole enlarged construction site.
            visible = pygame.Rect(math.floor((viewport.left-origin.x)/zoom)-bounds.x-1,
                                  math.floor((viewport.top-origin.y)/zoom)-bounds.y-1,
                                  math.ceil(viewport.w/zoom)+3, math.ceil(viewport.h/zoom)+3).clip(image.get_rect())
            if visible.w and visible.h:
                scaled = pygame.transform.scale(image.subsurface(visible),
                         (max(1, round(visible.w*zoom)), max(1, round(visible.h*zoom))))
                screen.blit(scaled, (round((bounds.x+visible.x)*zoom+origin.x),
                                     round((bounds.y+visible.y)*zoom+origin.y)))
        screen.set_clip(previous)
