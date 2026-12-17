"""Campus places that achievements watch for."""
import functools

import pygame

NEARBY = 15  # world units, about the height of the player

# place id -> (is this map shape part of the place?, how close counts as there)
PLACES = {
    "construction": (lambda shape: shape.kind == "打造未來的清華", NEARBY),
    "chenggong_lake": (lambda shape: shape.kind == "water" and shape.name == "成功湖", NEARBY),
    "mei_garden": (lambda shape: shape.kind == "草皮" and shape.name == "梅園", 0),
    "mei_tomb": (lambda shape: shape.kind == "特別渲染" and shape.name == "梅貽琦校長墓園", 0),
}


@functools.cache
def _disk(radius):
    mask = pygame.mask.Mask((radius * 2 + 1, radius * 2 + 1))
    for x in range(mask.get_size()[0]):
        for y in range(mask.get_size()[1]):
            if (x - radius) ** 2 + (y - radius) ** 2 <= radius * radius:
                mask.set_at((x, y))
    return mask


class PlaceWatcher:
    def __init__(self, campus):
        self.areas = [(place, shape, reach) for place, (matches, reach) in PLACES.items()
                      for shape in campus.render_shapes if matches(shape)]

    def at(self, position):
        """Ids of the places a player standing at this campus position is at."""
        x, y = round(position[0]), round(position[1])
        return {place for place, shape, reach in self.areas
                if shape.bounds.inflate(reach * 2, reach * 2).collidepoint(x, y)
                and shape.mask.overlap(_disk(reach), (x - reach - shape.bounds.x, y - reach - shape.bounds.y))}
