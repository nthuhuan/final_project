"""Dialogue and profile portraits from a three-column, two-row atlas."""
from functools import lru_cache

import pygame

from .player_art import CHARACTER_DIR


ROLES = ("protagonist", "teacher", "clerk", "dorm_staff", "office_staff", "security_staff")


@lru_cache(maxsize=1)
def _portraits():
    return pygame.image.load(str(CHARACTER_DIR / "portraits.png"))


@lru_cache(maxsize=48)
def portrait_image(role, size=(144, 144)):
    sheet = _portraits()
    index = ROLES.index(role) if role in ROLES else 0
    w, h = sheet.get_width() // 3, sheet.get_height() // 2
    face = sheet.subsurface((index % 3 * w, index // 3 * h, w, h))
    return pygame.transform.smoothscale(face, size)
