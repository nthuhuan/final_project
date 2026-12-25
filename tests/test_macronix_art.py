"""Check Macronix Hall's projection against the authored campus footprint."""
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.macronix_art import ATRIUM, HALL, LIBRARY
from shared_maps import campus_map


class MacronixArtTests(unittest.TestCase):
    def test_three_roof_heights_and_single_layer_of_occlusion(self):
        shape = next(s for s in campus_map().render_shapes
                     if s.kind == "buildings" and s.name == "學習資源中心")
        original = shape.mask.copy()
        footprint = _native_mask(original)
        w, h = footprint.get_size()
        coverage = pygame.Mask((w, h+LIBRARY))
        props = building_props(shape)
        self.assertEqual({p.occluder_id for p in props}, {("building", shape.id)})
        self.assertEqual({p.kind for p in props}, {"building-wall", "building-roof"})
        for p in props:
            self.assertLessEqual(shape.bounds.top, p.depth)
            self.assertLessEqual(p.depth, shape.bounds.bottom)
            pos = (p.rect.x-shape.bounds.x*ART_SCALE,
                   p.rect.y-shape.bounds.y*ART_SCALE+LIBRARY)
            ink = pygame.mask.from_surface(p.image)
            # Overdraw would apply the building fade twice near an entrance.
            self.assertIsNone(coverage.overlap(ink, pos))
            coverage.draw(ink, pos)
        for x, height in ((155, HALL), (230, ATRIUM), (340, LIBRARY)):
            ground = next(y for y in range(h) if footprint.get_at((x, y)))
            roof = next(y for y in range(h+LIBRARY) if coverage.get_at((x, y)))
            self.assertEqual(ground+LIBRARY-roof, height)
        self.assertEqual(coverage.overlap_area(footprint, (0, LIBRARY)), footprint.count())
        self.assertEqual(shape.mask.count(), original.count())
        self.assertEqual(shape.mask.overlap_area(original, (0, 0)), original.count())
