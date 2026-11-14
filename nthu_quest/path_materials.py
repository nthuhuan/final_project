"""Dusty-asphalt path junctions, clipped to the authored walkway geometry.

The road/path union is independent of SVG paint order. A short geodesic
blend follows path pixels away from each contact, including diagonal paths;
the halo makes a junction identical on either side of a cached chunk edge.
"""
import pygame

from .art_types import ART_SCALE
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
