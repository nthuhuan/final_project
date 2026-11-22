"""Ground-material transitions, clipped to the authored surface geometry.

The road/path union is independent of SVG paint order. A short geodesic
blend follows path pixels away from each contact, including diagonal paths;
the halo makes a junction identical on either side of a cached chunk edge.
"""
from functools import lru_cache
import random

import pygame

from .art_types import ART_SCALE, seed_for
from .vegetation_art import make_texture


_CARDINAL = ((-1, 0), (1, 0), (0, -1), (0, 1))
_DIAGONAL = ((-1, -1), (-1, 1), (1, -1), (1, 1))
_CONTACT_OFFSETS = ((0, 0), *_CARDINAL, *_DIAGONAL,
                    (-2, 0), (2, 0), (0, -2), (0, 2))


def _part(mask, rect):
    result = pygame.Mask(rect.size)
    result.draw(mask, (-rect.x, -rect.y))
    return result


def _spread(mask, offsets):
    result = pygame.Mask(mask.get_size())
    for offset in offsets:
        result.draw(mask, offset)
    return result


def _alpha_image(mask, alpha):
    return mask.to_surface(setcolor=(255, 255, 255, alpha),
                           unsetcolor=(0, 0, 0, 0))


class PathMaterials:
    """Finish only path/road contacts after the other ground decorations.

    ``finish(image, rect)`` accepts an ART_SCALE-resolution chunk and its
    world-coordinate rectangle. It changes no collision masks. Stair treads,
    special grounds, parking markings and explicitly wooden decks are always
    protected, even when those shapes precede a path in the SVG document.
    """
    def __init__(self, campus, blend_width=6):
        self.blend_width = max(1, int(blend_width))
        self.road_mask = pygame.Mask(campus.size)
        self.path_mask = pygame.Mask(campus.size)
        self.protected_mask = pygame.Mask(campus.size)
        for shape in campus.render_shapes:
            if shape.kind == "road":
                self.road_mask.draw(shape.mask, shape.bounds.topleft)
            elif shape.kind == "小徑":
                target = (self.protected_mask if any(word in shape.name for word in ("棧", "橋"))
                          else self.path_mask)
                target.draw(shape.mask, shape.bounds.topleft)
            elif shape.kind in {"階梯", "特別渲染", "停車位"}:
                self.protected_mask.draw(shape.mask, shape.bounds.topleft)
        allowed = campus.terrain_mask.overlap_mask(campus.walkway_mask, (0, 0))
        self.road_mask = self.road_mask.overlap_mask(allowed, (0, 0))
        self.path_mask = self.path_mask.overlap_mask(allowed, (0, 0))
        self.road_mask.erase(self.protected_mask, (0, 0))
        self.path_mask.erase(self.protected_mask, (0, 0))

    def transition_alpha(self, world_rect):
        """Return a native-pixel white alpha mask, or None without a contact.

        One uncovered world-pixel between endpoints can start the transition,
        but that uncovered pixel itself is never painted. This tolerates SVG
        raster rounding without extending asphalt into grass or water.
        """
        rect = pygame.Rect(world_rect)
        if rect.w <= 0 or rect.h <= 0:
            return None
        pad = self.blend_width + 4
        halo = rect.inflate(pad*2, pad*2)
        roads = _part(self.road_mask, halo)
        paths = _part(self.path_mask, halo)
        if not roads.count() or not paths.count():
            return None
        near = paths.overlap_mask(_spread(roads, ((0, 0), *_CARDINAL)), (0, 0))
        seeds = paths.overlap_mask(_spread(roads, _CONTACT_OFFSETS), (0, 0))
        # The extra endpoint tolerance must not widen an ordinary contact's
        # full-asphalt band. Keep its second ring only for genuinely gapped
        # endpoints, where there are no nearer path pixels.
        seeds.erase(_spread(near, ((0, 0), *_CARDINAL, *_DIAGONAL)), (0, 0))
        seeds.draw(near, (0, 0))
        if not seeds.count():
            return None

        # Chamfer distance: one cardinal step costs 2, a diagonal costs 3.
        # Propagation is constrained to the path rather than through nearby
        # lawn, so disconnected path fragments cannot borrow a blend halo.
        max_cost = self.blend_width*2
        visited = seeds.copy()
        levels = [None] * max_cost
        levels[0] = seeds
        alpha = pygame.Surface(halo.size, pygame.SRCALPHA)
        alpha.blit(_alpha_image(seeds, 255), (0, 0))
        for cost in range(1, max_cost):
            frontier = pygame.Mask(halo.size)
            if cost >= 2 and levels[cost-2] is not None:
                frontier.draw(_spread(levels[cost-2], _CARDINAL), (0, 0))
            if cost >= 3 and levels[cost-3] is not None:
                frontier.draw(_spread(levels[cost-3], _DIAGONAL), (0, 0))
            frontier = frontier.overlap_mask(paths, (0, 0))
            frontier.erase(visited, (0, 0))
            levels[cost] = frontier
            visited.draw(frontier, (0, 0))
            if frontier.count():
                alpha.blit(_alpha_image(frontier, round(255*(1-cost/max_cost))), (0, 0))

        # Restore asphalt only immediately around contacts. This also removes
        # an overlapping path's dusty texture regardless of its paint order.
        contact_road = roads.overlap_mask(_spread(paths, _CONTACT_OFFSETS), (0, 0))
        alpha.blit(_alpha_image(contact_road, 255), (0, 0))
        core = alpha.subsurface((pad, pad, rect.w, rect.h))
        if not pygame.mask.from_surface(core, threshold=0).count():
            return None
        return pygame.transform.scale(core, (rect.w*ART_SCALE, rect.h*ART_SCALE))

    def finish(self, image, world_rect):
        """Blend globally aligned road material into this chunk's junctions."""
        rect = pygame.Rect(world_rect)
        if image.get_size() != (rect.w*ART_SCALE, rect.h*ART_SCALE):
            raise ValueError("Path junction chunks must use the native art-pixel resolution.")
        alpha = self.transition_alpha(rect)
        if alpha is None:
            return
        overlay = pygame.Surface(image.get_size(), pygame.SRCALPHA)
        tile = make_texture("road")
        tw, th = tile.get_size()
        ox, oy = rect.x*ART_SCALE, rect.y*ART_SCALE
        for y in range(-oy % th-th, image.get_height(), th):
            for x in range(-ox % tw-tw, image.get_width(), tw):
                overlay.blit(tile, (x, y))
        overlay.blit(alpha, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        image.blit(overlay, (0, 0))


class GroundMaterials:
    """Finish physical edges without mixing unrelated surface textures.

    Natural shores expose a turf lip, soil/rock face and a waterline shadow.
    Paved shores receive a stone cap and retaining face entirely in the water,
    preserving even very narrow paths. Paving against grass or woodland gets
    a thin earth/gravel shoulder on the natural side. Flush paved joints,
    stair landings and grass/woodland contacts retain their original pixels.
    Only the similar road/path materials use the existing asphalt blend.
    """

    KINDS = ("terrain", "草皮", "山壁", "water", "road", "小徑", "階梯")
    PAVED = ("terrain", "road", "小徑", "階梯")

    def __init__(self, campus, blend_width=6):
        self.paths = PathMaterials(campus, blend_width)
        self.masks = {kind: pygame.Mask(campus.size) for kind in self.KINDS}
        protected = pygame.Mask(campus.size)
        for shape in campus.render_shapes:
            if (shape.kind in {"特別渲染", "停車位", "打造未來的清華"} or
                shape.kind == "小徑" and any(word in shape.name for word in ("棧", "橋"))):
                protected.draw(shape.mask, shape.bounds.topleft)
            if shape.kind not in self.masks:
                continue
            # Reproduce the ground painter's order, including overlapping
            # terrain shapes. Hidden terrain must not tint a lake or a road.
            for mask in self.masks.values():
                mask.erase(shape.mask, shape.bounds.topleft)
            self.masks[shape.kind].draw(shape.mask, shape.bounds.topleft)
        for kind, mask in self.masks.items():
            mask = mask.overlap_mask(campus.terrain_mask, (0, 0))
            mask.erase(protected, (0, 0))
            self.masks[kind] = mask

    @staticmethod
    def _rings(source, target, count):
        """One-art-pixel rings, travelling only through the target surface."""
        visited = pygame.Mask(target.get_size())
        frontier = source
        rings = []
        for _ in range(count):
            frontier = target.overlap_mask(_spread(frontier, _CARDINAL), (0, 0))
            frontier.erase(visited, (0, 0))
            visited.draw(frontier, (0, 0))
            rings.append(frontier)
        return rings

    @staticmethod
    def _face(land, water):
        # A front-facing bank exposes more height in the three-quarter view.
        # Each step stays in water; projecting over a narrow path is forbidden.
        frontier = water.overlap_mask(land, (0, 1))
        face = frontier.copy()
        for _ in range(2):
            frontier = water.overlap_mask(frontier, (0, 1))
            face.draw(frontier, (0, 0))
        return face

    @staticmethod
    @lru_cache(maxsize=5)
    def _edge_tile(kind):
        """Small opaque grains or sparse chips on the global art-pixel grid."""
        rng = random.Random(seed_for("ground-edge/"+kind))
        tile = pygame.Surface((32, 32), pygame.SRCALPHA)
        palettes = {
            "soil": ("#806849", "#70583f", "#987c55", "#5c503b"),
            "rock": ("#716d5b", "#5c5b4c", "#89836d", "#a0967a"),
            "masonry": ("#777f77", "#666f69", "#8d9385", "#575f59"),
            "crumbs": (None, "#7c694b", "#8b7652", "#665c43"),
            "gravel": (None, "#96917b", "#7f7d68", "#595c4d"),
        }
        base, *grains = palettes[kind]
        if base is not None:
            tile.fill(base)
        for _ in range(55 if base is not None else 18):
            x, y = rng.randrange(32), rng.randrange(32)
            pygame.draw.rect(tile, rng.choice(grains), (x, y, rng.choice((1, 2, 3)), 1))
        return tile

    @staticmethod
    def _paint(image, mask, paint, origin):
        if not mask.count():
            return
        if isinstance(paint, str):
            image.blit(mask.to_surface(setcolor=pygame.Color(paint), unsetcolor=(0, 0, 0, 0)), (0, 0))
            return
        layer = pygame.Surface(image.get_size(), pygame.SRCALPHA)
        tw, th = paint.get_size()
        for y in range(-origin[1] % th-th, image.get_height(), th):
            for x in range(-origin[0] % tw-tw, image.get_width(), tw):
                layer.blit(paint, (x, y))
        layer.blit(_alpha_image(mask, 255), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        image.blit(layer, (0, 0))

    def _shore(self, image, land, water, origin, kind):
        rim, inner = self._rings(land, water, 2)
        bank = rim.copy()
        bank.draw(inner, (0, 0))
        bank.draw(self._face(land, water), (0, 0))
        toe = self._rings(bank, water, 1)[0]
        toe.erase(bank, (0, 0))
        self._paint(image, toe, "#365c6c", origin)
        self._paint(image, bank, self._edge_tile(kind), origin)
        if kind == "masonry":
            # A solid cap marks the pavement boundary; no pavement pixels are
            # replaced, so the authored width and stair treads remain intact.
            self._paint(image, rim, "#a8ac9c", origin)
        else:
            self._paint(image, rim, "#9a8056" if kind == "soil" else "#8b8469", origin)
            lip = self._rings(water, land, 1)[0]
            self._paint(image, lip, "#526b38" if kind == "soil" else "#535440", origin)

    def edge_image(self, world_rect):
        """Return an opaque-pixel edge overlay, or None without a physical edge."""
        rect = pygame.Rect(world_rect)
        if rect.w <= 0 or rect.h <= 0:
            return None
        # All edge work uses art pixels. The halo includes complete banks and
        # their shadows so cached chunk boundaries never become new outlines.
        pad = 4
        halo = rect.inflate(pad*2, pad*2)
        size = halo.w*ART_SCALE, halo.h*ART_SCALE
        masks = {kind: _part(mask, halo).scale(size) for kind, mask in self.masks.items()}
        paved = pygame.Mask(size)
        for kind in self.PAVED:
            paved.draw(masks[kind], (0, 0))
        image = pygame.Surface(size, pygame.SRCALPHA)
        origin = halo.x*ART_SCALE, halo.y*ART_SCALE

        for kind, detail in (("草皮", "crumbs"), ("山壁", "gravel")):
            shoulder, chips = self._rings(paved, masks[kind], 2)
            self._paint(image, shoulder, "#6b6046" if kind == "草皮" else "#555443", origin)
            self._paint(image, chips, self._edge_tile(detail), origin)
        for kind, face in (("草皮", "soil"), ("山壁", "rock")):
            self._shore(image, masks[kind], masks["water"], origin, face)
        self._shore(image, paved, masks["water"], origin, "masonry")

        core = image.subsurface((pad*ART_SCALE, pad*ART_SCALE, rect.w*ART_SCALE, rect.h*ART_SCALE))
        return core.copy() if pygame.mask.from_surface(core).count() else None

    def finish(self, image, world_rect):
        """Apply the asphalt junction, then physical banks and narrow shoulders."""
        self.paths.finish(image, world_rect)
        overlay = self.edge_image(world_rect)
        if overlay is not None:
            image.blit(overlay, (0, 0))
