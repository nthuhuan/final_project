"""Readable, bounded overview labels for clustered portal markers."""
from pathlib import Path
import sys
import unittest
 
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.marker_labels import place_marker_label


class MarkerLabelTests(unittest.TestCase):
    def test_uncrowded_label_keeps_its_position_without_mutating_inputs(self):
        viewport = pygame.Rect(0, 112, 880, 660)
        preferred = pygame.Rect(120, 220, 112, 28)
        occupied = [pygame.Rect(20, 150, 80, 28)]
        self.assertEqual(place_marker_label(preferred, viewport, occupied), preferred)
        self.assertEqual(preferred, pygame.Rect(120, 220, 112, 28))
        self.assertEqual(occupied, [pygame.Rect(20, 150, 80, 28)])

    def test_three_top_right_labels_are_bounded_separated_and_deterministic(self):
        viewport = pygame.Rect(0, 112, 880, 660)
        preferred = [pygame.Rect(705, 208, 110, 29),
                     pygame.Rect(740, 198, 105, 29),
                     pygame.Rect(797, 196, 91, 29)]

        def layout():
            placed = []
            for box in preferred:
                placed.append(place_marker_label(box, viewport, placed))
            return placed

        placed = layout()
        self.assertEqual(placed, layout())
        for index, box in enumerate(placed):
            self.assertTrue(viewport.inflate(-8, -8).contains(box))
            self.assertEqual(box.size, preferred[index].size)
            for previous in placed[:index]:
                self.assertFalse(box.colliderect(previous.inflate(4, 4)))

    def test_distant_free_space_precedes_overlap_fallback(self):
        viewport = pygame.Rect(0, 0, 120, 120)
        occupied = [pygame.Rect(4, 4, 112, 80), pygame.Rect(4, 84, 80, 32)]
        result = place_marker_label(pygame.Rect(5, 5, 20, 20), viewport, occupied)
        self.assertTrue(viewport.inflate(-8, -8).contains(result))
        self.assertFalse(any(result.colliderect(box.inflate(4, 4)) for box in occupied))

    def test_unavoidable_overlap_uses_the_least_covered_position(self):
        viewport = pygame.Rect(0, 0, 40, 40)
        occupied = [pygame.Rect(4, 4, 32, 32), pygame.Rect(4, 4, 10, 32)]
        result = place_marker_label(pygame.Rect(4, 4, 10, 10), viewport, occupied)
        self.assertTrue(viewport.inflate(-8, -8).contains(result))
        self.assertGreaterEqual(result.left, 16)


if __name__ == "__main__":
    unittest.main()
