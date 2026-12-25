"""Shared pixel-art coordinates: two art pixels per existing world unit."""
from dataclasses import dataclass
import pygame

ART_SCALE = 2


@dataclass
class RenderShape:
    id: str
    kind: str
    name: str
    bounds: pygame.Rect
    mask: pygame.Mask
    lines: tuple = ()
    polygons: tuple = ()


@dataclass
class Prop:
    image: pygame.Surface
    rect: pygame.Rect  # Native art-pixel coordinates, not world coordinates.
    depth: float       # Ground / footpoint Y in world coordinates.
    kind: str = "prop"
    occluder_id: object = None
    overhang: bool = False  # Carried over open ground, outside the building's footprint.


def seed_for(value):
    """Python's randomized hash must never affect the authored scenery."""
    import hashlib
    return int.from_bytes(hashlib.blake2s(str(value).encode("utf-8"), digest_size=8).digest(), "big")
