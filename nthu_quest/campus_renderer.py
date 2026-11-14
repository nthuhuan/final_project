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
        self.prop_cells = defaultdict(list)
        self.ground_cells = defaultdict(list)
        self.props = []
        self.specials = {}
        self.overview = None
        self._background_tile = None
        self._edges = {}
        self.forest_mask = pygame.Mask(campus.size)
        self.built_mask = pygame.Mask(campus.size)
        self.white_patches = []
        for shape in self.shapes:
            if shape.kind == "山壁":
                self.forest_mask.draw(shape.mask, shape.bounds.topleft)
            if shape.kind in {"buildings", "water"}:
                self.built_mask.draw(shape.mask, shape.bounds.topleft)
            if shape.kind == "打造未來的清華":
                self.white_patches.append((shape.bounds, _mask_image(shape.mask)))
            if shape.kind in {"terrain", "草皮", "山壁", "road", "water", "小徑", "階梯", "停車位", "特別渲染"}:
                for cell in self._cells(shape.bounds, CHUNK):
                    self.ground_cells[cell].append(shape)
        for shape in self.shapes:
            if shape.kind == "buildings":
                self.props.extend(building_props(shape))
            elif shape.kind in {"樹木", "櫻花樹", "梅樹"}:
                self.props.extend(shape_trees(shape))
            elif shape.kind == "草皮":
                for prop in shape_trees(shape, decorative=True):
                    x, y = (prop.rect.x+prop.image.get_width()*24/50)/S, prop.depth
                    if campus.can_stand((x, y), radius=0) and not self._get(campus.walkway_mask, x, y):
                        self.props.append(prop)
            elif shape.kind == "圍欄障壁":
                self.props.extend(fence_props(shape))
            elif shape.kind == "特別渲染":
                self.specials[shape.id] = special_ground(shape)
                self.props.extend(special_props(shape))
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
        if not self._get(campus.terrain_mask, x, y):
            return True
        return (self._get(self.forest_mask, x, y) and
                not self._get(campus.walkway_mask, x, y) and
                not self._get(self.built_mask, x, y) and
                not self._get(campus.construction_mask, x, y))

    def _forest(self, cell):
        if cell not in self.forest_cells:
            self.forest_cells[cell] = [p for p in forest_cell_props(*cell)
                                      if self._forest_allowed((p.rect.x+p.image.get_width()*24/50)/S, p.depth)]
            if len(self.forest_cells) > 96:
                self.forest_cells.popitem(last=False)
        else:
            self.forest_cells.move_to_end(cell)
        return self.forest_cells[cell]

    def visible_props(self, rect):
        """rect uses art pixels; index the artwork extent, including roofs."""
        indices = set()
        for cell in self._cells(rect, FOREST_CELL*S):
            indices.update(self.prop_cells.get(cell, ()))
        props = [self.props[i] for i in sorted(indices) if self.props[i].rect.colliderect(rect)]
        world = pygame.Rect(rect.x//S, rect.y//S, math.ceil(rect.w/S), math.ceil(rect.h/S))
        # Roots outside the viewport can have visible canopies inside it.
        for cell in self._cells(world.inflate(100, 120), FOREST_CELL):
            props.extend(p for p in self._forest(cell) if p.rect.colliderect(rect))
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
            else:
                material = {"terrain": "terrain", "草皮": "lawn", "山壁": "forest",
                            "road": "road", "water": "water", "小徑": "path", "停車位": "road"}[kind]
                if kind == "小徑" and any(word in shape.name for word in ("棧", "橋")):
                    material = "deck"
                self._texture(image, material, mask, origin)
                if kind == "water":
                    self._rim(image, shape, rect, 2, "#789b79")
                elif kind == "小徑" and material != "deck":
                    self._rim(image, shape, rect, 1, "#8c7c57")
            if kind == "停車位":
                markings = pygame.Surface(image.get_size(), pygame.SRCALPHA)
                for points, closed in shape.lines:
                    if len(points) > 2:
                        local = [(round((p[0]-rect.x)*S), round((p[1]-rect.y)*S)) for p in points]
                        pygame.draw.lines(markings, "#eeeeda", True, local, 1)
                markings.blit(_mask_image(terrain), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                image.blit(markings, (0, 0))
        self.chunks[cell] = image
        if len(self.chunks) > 48:
            self.chunks.popitem(last=False)
        return image

    def _region(self, world, position=None, player_image=None):
        native = pygame.Rect(world.x*S, world.y*S, world.w*S, world.h*S)
        image = pygame.Surface(native.size)
        for cell in self._cells(world, CHUNK):
            image.blit(self._ground_chunk(cell), (cell[0]*CHUNK*S-native.x, cell[1]*CHUNK*S-native.y))
        props = self.visible_props(native)
        player_rect = None
        fade_rect = fade_image = None
        if player_image is not None and position is not None:
            player_rect = player_image.get_rect(midbottom=(round(position[0]*S)-native.x,
                                                          round(position[1]*S)-native.y))
            fade_rect = player_rect.inflate(18, 16)
            fade_image = pygame.Surface(fade_rect.size, pygame.SRCALPHA)
            fade_image.fill("white")
            # A few hard-edged opacity steps suit the pixel grid and avoid
            # cutting a conspicuous rectangular hole through tree crowns.
            for inset, alpha in ((0, 220), (2, 164), (4, 102)):
                box = fade_image.get_rect().inflate(-inset*2, -inset*2)
                l, t, r, b = box.left, box.top, box.right-1, box.bottom-1
                cut = min(4, box.w//3, box.h//3)
                pygame.draw.polygon(fade_image, (255, 255, 255, alpha),
                    [(l+cut,t),(r-cut,t),(r,t+cut),(r,b-cut),
                     (r-cut,b),(l+cut,b),(l,b-cut),(l,t+cut)])
        drawn = False
        for prop in props:
            foreground = position is not None and prop.depth > position[1]
            if foreground and player_rect is not None and not drawn:
                image.blit(player_image, player_rect)
                drawn = True
            local = prop.rect.move(-native.x, -native.y)
            if foreground and player_rect is not None and local.colliderect(fade_rect):
                # Only a pixel-stepped window around the actor is translucent.
                # Blending the entire roof would destroy the depth of the scene.
                art = prop.image.copy()
                window = fade_rect.clip(local)
                if window.w and window.h:
                    art.blit(fade_image, window.move(-local.x, -local.y),
                             window.move(-fade_rect.x, -fade_rect.y),
                             special_flags=pygame.BLEND_RGBA_MULT)
                image.blit(art, local)
            else:
                image.blit(prop.image, local)
        if player_rect is not None and not drawn:
            image.blit(player_image, player_rect)
        return image

    def _make_overview(self):
        scale = .25
        overview = pygame.Surface((math.ceil(self.campus.size[0]*scale), math.ceil(self.campus.size[1]*scale)))
        for cy in range(math.ceil(self.campus.size[1]/CHUNK)):
            for cx in range(math.ceil(self.campus.size[0]/CHUNK)):
                # Prefilter only when collapsing many native pixels into one
                # overview pixel; all display enlargement remains nearest.
                # Composite at native resolution first, including neighboring
                # crowns, so separate tiny translucent trees cannot change
                # forest brightness across the original canvas boundary.
                native = self._region(pygame.Rect(cx*CHUNK, cy*CHUNK, CHUNK, CHUNK))
                tile = pygame.transform.smoothscale(native, (CHUNK//4, CHUNK//4))
                overview.blit(tile, (cx*CHUNK//4, cy*CHUNK//4))
        self.overview = overview

    def _forest_background(self):
        if self._background_tile is None:
            image = pygame.Surface((FOREST_CELL*S, FOREST_CELL*S))
            _tile(image, make_texture("forest"))
            props = []
            for cy in (-1, 0, 1):
                for cx in (-1, 0, 1):
                    props.extend(forest_cell_props(cx, cy))
            for prop in sorted(props, key=lambda p: p.depth):
                image.blit(prop.image, prop.rect)
            self._background_tile = image
        return self._background_tile

    def draw(self, screen, camera, position, viewport, player_image=None):
        zoom, origin = camera.transform(self.campus.size, position, viewport)
        previous = screen.get_clip()
        screen.set_clip(viewport)
        corner = (pygame.Vector2(viewport.topleft)-origin)/zoom
        world = pygame.Rect(math.floor(corner.x), math.floor(corner.y),
                            math.ceil(viewport.w/zoom)+2, math.ceil(viewport.h/zoom)+2)
        if zoom >= .8:
            image = self._region(world, position, player_image)
            size = max(1, round(world.w*zoom)), max(1, round(world.h*zoom))
            screen.blit(pygame.transform.scale(image, size),
                        (round(world.x*zoom+origin.x), round(world.y*zoom+origin.y)))
        else:
            if self.overview is None:
                self._make_overview()
            # Fill even the overview's letterboxing with the same forest art.
            tile_size = max(1, round(FOREST_CELL*zoom))
            tile = pygame.transform.smoothscale(self._forest_background(), (tile_size, tile_size))
            _tile_background(screen, tile, viewport, origin)
            overview = self.overview
            if player_image is not None:
                # Render the actor's surroundings again so overview retains
                # proper depth and local fading instead of an always-on-top dot.
                factor = max(1, 12/(player_image.get_height()*zoom/S))
                actor = pygame.transform.scale(player_image, (round(player_image.get_width()*factor),
                                                               round(player_image.get_height()*factor)))
                patch = pygame.Rect(0, 0, math.ceil(actor.get_width()/S)+16, math.ceil(actor.get_height()/S)+16)
                patch.midbottom = round(position[0]), round(position[1])+8
                left, top = math.floor(patch.left/4)*4, math.floor(patch.top/4)*4
                right, bottom = math.ceil(patch.right/4)*4, math.ceil(patch.bottom/4)*4
                patch = pygame.Rect(left, top, right-left, bottom-top)
                image = self._region(patch, position, actor)
                # Use exactly the same global four-world-pixel grid and final
                # resampling as the cached map. This prevents a moving square
                # of differently filtered grass around the overview actor.
                overview = overview.copy()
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
        for bounds, image in self.white_patches:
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


def _tile_background(screen, tile, viewport, origin):
    w, h = tile.get_size()
    for y in range(viewport.top+(round(origin.y)-viewport.top)%h-h, viewport.bottom, h):
        for x in range(viewport.left+(round(origin.x)-viewport.left)%w-w, viewport.right, w):
            screen.blit(tile, (x, y))
