"""Load and scale the achievement badge images."""
import functools
from pathlib import Path

import pygame

BADGE_ROOT = Path(__file__).resolve().parents[1] / "assets" / "achievements" / "png"


def badge_path(achievement_id, unlocked):
    state = "color" if unlocked else "gray"
    return BADGE_ROOT / state / f"{achievement_id}_{state}.png"


@functools.lru_cache(maxsize=64)
def badge_image(achievement_id, unlocked, size):
    """The badge scaled to `size` pixels: colour once unlocked, grey until then."""
    image = pygame.image.load(badge_path(achievement_id, unlocked))
    return pygame.transform.smoothscale(image, (size, size))
