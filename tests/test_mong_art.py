"""Keep 蒙民偉樓's tall wings, its bay, the painted steel grid and the sign in place."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.buildings.mong_art import (BAY, GOLD, GRID_TOP, HEIGHT, LETTER, MOUTH, ORANGE, PANEL, PORCH,
                                           _GLYPHS, _canonical, _split, _steel)

MARGIN = 24
TOP = HEIGHT+MARGIN


class MongArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hall = next(s for s in campus_map().render_shapes if s.name == "蒙民偉樓")
        cls.origin = pygame.Vector2(cls.hall.bounds.topleft)*ART_SCALE
        cls.found = _canonical(_rings(cls.hall))
        cls.props = building_props(cls.hall)
        cls.scene = cls.render(cls.props)

    @classmethod
    def render(cls, props):
        """Composite in depth order; (MARGIN, TOP) is the footprint's top-left
        corner at ground level."""
        w, h = _native_mask(cls.hall.mask).get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, prop.rect.move(MARGIN-cls.origin.x, TOP-cls.origin.y))
        return scene

    def corner(self, name):
        ring, named = self.found
        return ring[named[name]]

    def of_kind(self, kind):
        return [p for p in self.props if p.kind == kind]

    def test_court_opens_towards_the_lower_left(self):
        self.assertIsNotNone(self.found)
        south, north = self.corner("court_south"), self.corner("court_north")
        along = (north-south).normalize()
        out = pygame.Vector2(-along.y, along.x)
        self.assertLess(out.x, 0)
        self.assertGreater(out.y, 0)
        for tip in ("south_tip", "north_tip"):
            self.assertAlmostEqual((self.corner(tip)-south).dot(out), MOUTH, delta=3)

    def test_the_bay_and_the_porch_stay_below_the_main_roof(self):
        footprint = _native_mask(self.hall.mask)
        ring, named = self.found
        parts = _split(footprint, ring, named)
        self.assertEqual(sum(part.count() for part in parts), footprint.count())
        self.assertLess(PORCH, BAY)
        self.assertLess(BAY, HEIGHT)
        for part, height in zip(parts, (HEIGHT, BAY, PORCH)):
            self.assertGreater(part.count(), 100)
            # Every footprint pixel carries a roof strip raised to its height.
            covered = pygame.Mask(footprint.get_size())
            for prop in self.of_kind("building-roof"):
                if prop.rect.bottom+height == round(prop.depth*ART_SCALE):
                    covered.draw(pygame.mask.from_surface(prop.image),
                                 (prop.rect.x-self.origin.x, prop.rect.y+height-self.origin.y))
            self.assertEqual(covered.overlap_area(part, (0, 0)), part.count())

    def test_walls_stand_on_the_footprint_and_under_the_roof(self):
        footprint = _native_mask(self.hall.mask)
        main, _, _ = _split(footprint, *self.found)
        walls = self.of_kind("building-wall")
        self.assertGreater(len({p.depth for p in walls}), 40)
        for prop in walls:
            at = (round(self.origin.x)-prop.rect.x, round(self.origin.y)-HEIGHT-prop.rect.y)
            self.assertEqual(pygame.mask.from_surface(prop.image).overlap_area(main, at), 0)
            foot = prop.rect.bottom-1-round(self.origin.y)
            self.assertTrue(any(footprint.get_at((x-round(self.origin.x), foot))
                                for x in range(prop.rect.left, prop.rect.right)))

    def test_grid_fades_from_blue_to_sea_green_gold_and_orange(self):
        low, high = _steel(.3, 2), _steel(.3, GRID_TOP)
        self.assertGreater(low[2], low[0])
        self.assertEqual(high, tuple(pygame.Color(ORANGE))[:3])
        self.assertEqual(_steel(.5, GRID_TOP), tuple(pygame.Color(GOLD))[:3])
        self.assertGreater(_steel(.8, GRID_TOP)[1], _steel(.8, GRID_TOP)[0])
        grid = self.of_kind("building-grid")
        ring, named = self.found
        for prop in grid:
            # Free-standing in the open court, in front of the bay behind it.
            self.assertNotEqual(prop.occluder_id, ("building", self.hall.id))
        bay = ring[named["bay_south"]:named["bay_north"]+1]
        out = self.corner("court_south")-self.corner("court_north")
        out = pygame.Vector2(out.y, -out.x).normalize()
        reach = max((p-self.corner("court_south")).dot(out) for p in bay)
        self.assertLess(reach, 23)

    def test_name_is_legible_on_the_gold_panel(self):
        letters = pygame.mask.from_threshold(self.scene, pygame.Color(LETTER), (1, 1, 1, 255))
        strokes = sum(row.count("#") for glyph in _GLYPHS for row in glyph)
        self.assertEqual(letters.count(), strokes)
        sign, = self.of_kind("building-sign")
        self.assertTrue(all(len(glyph) == 10 and {len(row) for row in glyph} == {10}
                            for glyph in _GLYPHS))
        panel = pygame.mask.from_threshold(sign.image, pygame.Color(PANEL), (1, 1, 1, 255))
        self.assertGreater(panel.count(), strokes)
        # The sign stands on open ground at the mouth, clear of both wings.
        foot = sign.rect.centerx-round(self.origin.x), sign.rect.bottom-1-round(self.origin.y)
        self.assertFalse(_native_mask(self.hall.mask).get_at(foot))

    def test_court_paving_lies_flat_and_never_fades(self):
        paving, = self.of_kind("building-ground")
        self.assertLess(paving.depth, paving.rect.top/ART_SCALE)
        mask = pygame.mask.from_surface(paving.image)
        at = round(self.origin.x)-paving.rect.x, round(self.origin.y)-paving.rect.y
        self.assertEqual(mask.overlap_area(_native_mask(self.hall.mask), at), 0)
        # The renderer keys the footprint by the first prop's occluder.
        self.assertEqual(self.props[0].occluder_id, ("building", self.hall.id))

    def test_shifted_and_reversed_paths_render_identically(self):
        ring, = self.hall.polygons
        other = replace(self.hall, polygons=((ring[11:]+ring[:11])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring, = self.hall.polygons
        moved = tuple((x+4, y) if i == 10 else (x, y) for i, (x, y) in enumerate(ring))
        other = replace(self.hall, polygons=(moved,))
        self.assertIsNone(_canonical(_rings(other)))
        props = building_props(other)
        self.assertTrue(props)
        self.assertFalse([p for p in props if p.kind in ("building-grid", "building-sign")])


if __name__ == "__main__":
    unittest.main()
