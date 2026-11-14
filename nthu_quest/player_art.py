"""Original sixteen-pixel campus adventurer; feet stay on the movement point."""
from functools import lru_cache

import pygame


PALETTE = {
    "ink": "#292b37", "hair": "#40333d", "hair_light": "#70505a",
    "skin": "#e8b18d", "skin_light": "#ffdab1", "skin_dark": "#bb7c70",
    "purple": "#7860a0", "purple_light": "#a18abd", "purple_dark": "#50416e",
    "shirt": "#e4d5b1", "pants": "#354659", "pants_light": "#576278",
    "bag": "#6c8b75", "bag_light": "#a0ae83", "bag_dark": "#435b54",
    "shoe": "#e2d7b9", "shoe_dark": "#a68a72",
}


@lru_cache(maxsize=16)
def _sprite(facing, frame):
    image = pygame.Surface((16, 24), pygame.SRCALPHA)

    def block(color, rect):
        pygame.draw.rect(image, PALETTE[color], rect)

    # Alternating planted/raised feet and opposite arms, with an in-between
    # pose for each footfall. Each pose is authored on the same native grid.
    stride = (0, 1, 0, -1)[frame]
    bob = int(frame in (1, 3))
    if facing in ("left", "right"):
        # Build the right-facing profile, then mirror the complete pixel grid.
        block("ink", (4, 1+bob, 7, 2))
        block("ink", (3, 3+bob, 10, 6))
        block("hair", (4, 2+bob, 7, 5))
        block("hair_light", (5, 2+bob, 4, 1))
        block("hair_light", (4, 3+bob, 2, 2))
        block("skin", (8, 5+bob, 5, 4))
        block("skin_light", (10, 5+bob, 2, 3))
        block("skin_light", (12, 6+bob, 2, 2))
        block("ink", (11, 5+bob, 1, 2))
        block("skin_dark", (8, 8+bob, 4, 1))
        block("skin", (8, 9+bob, 3, 1))
        block("ink", (5, 10+bob, 7, 8))
        block("purple", (6, 10+bob, 5, 7))
        block("purple_light", (7, 10+bob, 3, 2))
        block("shirt", (10, 11+bob, 1, 5))
        # The backpack has a dark seam and a light top flap.
        block("ink", (2, 10+bob, 4, 7))
        block("bag_dark", (3, 10+bob, 3, 6))
        block("bag", (3, 11+bob, 2, 4))
        block("bag_light", (3, 10+bob, 2, 1))
        arm_x = 8+stride
        block("purple_dark", (arm_x, 12+bob, 3, 4))
        block("purple_light", (arm_x, 12+bob, 2, 2))
        block("skin", (arm_x, 16+bob, 2, 2))
        block("ink", (5-stride, 18, 4, 5))
        block("pants", (6-stride, 18, 2, 4))
        block("ink", (8+stride, 18, 4, 5))
        block("pants_light", (9+stride, 18, 2, 3))
        block("shoe_dark", (5-stride, 22, 5, 2))
        block("shoe", (6-stride, 22, 4, 1))
        block("shoe_dark", (9+stride, 22-int(stride != 0), 4, 2))
        block("shoe", (10+stride, 22-int(stride != 0), 3, 1))
        if facing == "left":
            image = pygame.transform.flip(image, True, False)
        return image

    block("ink", (5, 1+bob, 6, 1))
    block("ink", (3, 2+bob, 10, 6))
    block("ink", (4, 8+bob, 8, 2))
    block("hair", (4, 2+bob, 8, 5))
    block("hair_light", (5, 2+bob, 5, 1))
    block("hair_light", (4, 3+bob, 2, 2))
    if facing == "down":
        block("skin", (5, 5+bob, 6, 4))
        block("skin_light", (6, 5+bob, 4, 3))
        block("skin", (4, 6+bob, 1, 2))
        block("skin", (11, 6+bob, 1, 2))
        block("hair", (5, 4+bob, 2, 2))
        block("hair", (8, 4+bob, 3, 1))
        block("ink", (6, 6+bob, 1, 1))
        block("ink", (9, 6+bob, 1, 1))
        block("skin_dark", (7, 8+bob, 2, 1))
    else:
        block("hair", (4, 4+bob, 8, 4))
        block("hair_light", (5, 3+bob, 2, 1))
        block("skin_dark", (6, 8+bob, 4, 1))
    block("skin", (6, 9+bob, 4, 1))
    block("ink", (4, 10+bob, 8, 9-bob))
    block("purple", (5, 10+bob, 6, 7))
    block("purple_light", (5, 10+bob, 5, 2))
    block("purple_dark", (5, 16+bob, 6, 2-bob))
    # Arm silhouettes remain distinct from the jacket, even at overview scale.
    for x, lift in ((2, stride), (11, -stride)):
        block("ink", (x, 11+bob+lift, 3, 6))
        block("purple", (x+1, 11+bob+lift, 2, 4))
        block("purple_light", (x+1, 11+bob+lift, 1, 2))
        block("skin", (x+1, 15+bob+lift, 2, 2))
    if facing == "up":
        block("ink", (5, 11+bob, 6, 7))
        block("bag_dark", (6, 11+bob, 4, 6))
        block("bag", (6, 12+bob, 4, 4))
        block("bag_light", (6, 11+bob, 4, 1))
        block("bag_light", (7, 14+bob, 2, 1))
    else:
        block("shirt", (7, 11+bob, 2, 5))
        block("bag_dark", (5, 11+bob, 1, 5))
        block("bag_dark", (10, 11+bob, 1, 5))
        block("purple_light", (6, 12+bob, 1, 3))
    for x, lift in ((5, stride), (9, -stride)):
        block("ink", (x-1, 18, 4, 6-abs(lift)))
        block("pants", (x, 18, 2, 4-abs(lift)))
        block("pants_light", (x, 18, 1, 3-abs(lift)))
        block("shoe_dark", (x-1, 22-abs(lift), 4, 2))
        block("shoe", (x, 22-abs(lift), 3, 1))
    return image


class PlayerArt:
    """Animation state is independent of the player's collision geometry."""
    def __init__(self):
        self.facing = "down"
        self.frame = 0
        self.elapsed = 0.0

    def update(self, direction, dt, moving=True, sprint=False):
        direction = pygame.Vector2(direction)
        if direction.length_squared():
            if abs(direction.x) > abs(direction.y):
                self.facing = "right" if direction.x > 0 else "left"
            else:
                self.facing = "down" if direction.y > 0 else "up"
        if moving and direction.length_squared():
            self.elapsed += max(0.0, min(float(dt), 0.25)) * (1.65 if sprint else 1)
            self.frame = int(self.elapsed * 8) % 4
        else:
            self.elapsed = 0.0
            self.frame = 0

    def render(self):
        return _sprite(self.facing, self.frame)

    @property
    def image(self):
        return self.render()
