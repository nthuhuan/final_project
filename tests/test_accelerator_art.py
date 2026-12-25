"""Keep 加速器館 recognisable and on its traced footprint."""
from dataclasses import replace
import os
from pathlib import Path
from random import Random
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest.buildings.accelerator_art import (AWNING, BAYS, BLUE, BLUE_LIGHT, BOARD, COPING, EAST, HALL, LETTER, LOW,
                                                  LOWER, MAIN, OLD, OUTLINE, PORCH, RIBBON, SHEET, STEEL, TAN, TOWER, UPPER,
                                                  WEST, _blank_end, _blind_hall, _board, _cornice, _front, _Laboratory,
                                                  _porch, accelerator_props)
from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.plan_canvas import inset
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 40
TOP = TOWER+MARGIN
CORNERS = [pygame.Vector2(p) for p in OUTLINE]
EAST_CORNER, WEST_CORNER = CORNERS[4], CORNERS[3]
ALONG = (WEST_CORNER-EAST_CORNER).normalize()
INWARD = ALONG.rotate(-90)


def light(color):
    return sum(color[:3])/3


class AcceleratorArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shape = next(s for s in cls.campus.render_shapes if s.name == "加速器館")
        cls.origin = pygame.Vector2(cls.shape.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.shape.mask)
        cls.props = building_props(cls.shape)
        cls.scene = cls.render(cls.props)
        cls.renderer = CampusRenderer(cls.campus, occluder_opacity=.25)

    @classmethod
    def place(cls, prop):
        return prop.rect.move(MARGIN-round(cls.origin.x), TOP-round(cls.origin.y))

    @classmethod
    def render(cls, props):
        w, h = cls.footprint.get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, cls.place(prop))
        return scene

    def at(self, x, d, z=0):
        """A plan station in scene pixels."""
        p = EAST_CORNER+ALONG*x+INWARD*d
        return round(p.x)+MARGIN, round(p.y)+TOP-z

    def find(self, *colors, spread=2):
        found = pygame.Mask(self.scene.get_size())
        for color in colors:
            found.draw(pygame.mask.from_threshold(self.scene, pygame.Color(color), (spread, spread, spread, 255)), (0, 0))
        return found

    def within(self, mask, *corners):
        """How much of ``mask`` lies inside a polygon of (x, d, z) stations."""
        image = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", [self.at(*p) for p in corners])
        return mask.overlap_area(pygame.mask.from_surface(image), (0, 0))

    def test_the_building_uses_its_own_art(self):
        own = accelerator_props(self.shape, _rings(self.shape), self.footprint)
        self.assertEqual(len(own), len(self.props))
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.shape.id)})
        self.assertGreater(len(self.props), 200)
        self.assertEqual({p.kind for p in self.props}, {"building-wall", "building-roof"})

    def test_pieces_never_cover_each_other(self):
        """A faded building must not show one piece through another."""
        drawn = pygame.Mask(self.scene.get_size())
        for prop in self.props:
            piece, place = pygame.mask.from_surface(prop.image), self.place(prop).topleft
            self.assertEqual(drawn.overlap_area(piece, place), 0)
            drawn.draw(piece, place)

    def test_the_building_is_solid_without_gaps(self):
        gap = pygame.mask.from_surface(self.scene)
        gap.invert()
        inner = inset(self.footprint, 4)
        self.assertGreater(inner.count(), 20000)
        for z in range(0, HALL+1, 2):
            self.assertEqual(gap.overlap_area(inner, (MARGIN, TOP-z)), 0, z)

    def test_roofs_share_out_the_whole_footprint(self):
        lab = _Laboratory(self.shape, self.footprint)
        parts = lab.wing, lab.end, lab.stair, lab.bay, lab.loft, lab.bed, lab.low, lab.rest
        self.assertTrue(all(part.count() > 150 for part in parts))
        self.assertEqual(sum(part.count() for part in parts), self.footprint.count())

    def test_each_roof_stands_at_its_own_height(self):
        for color, (x0, x1, d0, d1), z in ((TAN, (40, 140, 4, 36), MAIN), (SHEET, (155, 208, 6, 30), LOW),
                                           (SHEET, (56, 200, 100, 150), HALL)):
            found = self.within(self.find(color), (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))
            self.assertGreater(found, .4*(x1-x0)*(d1-d0), (color, z))

    def test_the_front_opens_into_deep_bays_and_a_tall_entrance(self):
        wall = _front(85, Random(1))
        self.assertEqual(wall.get_size(), (85, MAIN))
        at = lambda x: round((x-EAST)*85/(WEST-EAST))
        for storey in (LOWER, UPPER):
            row = [wall.get_at((x, MAIN-sum(storey)//2)).a == 0 for x in range(85)]
            runs = sum(b and not a for a, b in zip([False]+row, row))
            self.assertEqual(runs, len(BAYS)+1)
            for x0, x1 in (*BAYS, PORCH):
                self.assertTrue(all(row[at(x0):at(x1)]))
        # Only the entrance is open right through the spandrel.
        middle = [x for x in range(85) if not wall.get_at((x, MAIN-21)).a]
        self.assertEqual((middle[0], middle[-1]+1), (at(PORCH[0]), at(PORCH[1])))

    def test_the_added_storey_has_ribbon_windows_above_a_raised_cornice(self):
        self.assertEqual(_cornice((PORCH[0]+PORCH[1])/2), OLD+2)
        self.assertEqual({_cornice(x) for bay in BAYS for x in bay}, {OLD})
        wall = _front(85, Random(1))
        blue = [x for x in range(85) for y in range(MAIN-OLD)
                if wall.get_at((x, y)) in [pygame.Color(c) for c in RIBBON]]
        at = lambda x: round((x-EAST)*85/(WEST-EAST))
        self.assertGreater(sum(x < at(PORCH[0]) for x in blue), 30)
        self.assertGreater(sum(x >= at(PORCH[1]) for x in blue), 30)
        self.assertGreater(sum(at(PORCH[0]) <= x < at(PORCH[1]) for x in blue), 5)

    def test_five_slim_windows_stand_over_the_bronze_doors(self):
        wall = _porch(28, Random(1))
        row = [light(wall.get_at((x, UPPER[1]-30))) < 95 for x in range(28)]
        self.assertEqual(sum(b and not a for a, b in zip([False]+row, row)), 5)

    def test_the_old_end_has_small_high_windows_and_the_hall_has_none(self):
        wall = _blank_end(28, Random(1))
        for z in (28, 14):
            row = [light(wall.get_at((x, OLD-z-1))) < 100 for x in range(28)]
            self.assertEqual(sum(b and not a for a, b in zip([False]+row, row)), 4, z)
            self.assertLess(sum(row), 16)
        hall = _blind_hall(53, Random(1))
        self.assertEqual(hall.get_at((20, 0)), pygame.Color(COPING))
        above = [light(hall.get_at((x, y))) for x in range(53) for y in range(3, 6)]   # The ivy stops lower.
        self.assertGreater(min(above), 130)

    def test_a_blue_skylight_crowns_the_rear_hall(self):
        blue = self.find(BLUE, BLUE_LIGHT)
        self.assertGreater(blue.count(), 600)
        hall = self.within(blue, (95, 100, HALL), (142, 100, HALL), (142, 150, HALL+9), (95, 150, HALL+9))
        self.assertGreater(hall, .97*blue.count())

    def test_green_awnings_hang_on_the_east_end(self):
        green = self.find(AWNING)
        self.assertGreater(green.count(), 15)
        box = green.get_bounding_rects()[0].unionall(green.get_bounding_rects()[1:]).move(-MARGIN, -TOP)
        self.assertLess(box.right, EAST_CORNER.x)

    def test_a_steel_railed_ramp_runs_up_beside_the_steps(self):
        steel = self.find(STEEL)
        ramp = self.within(steel, (28, -12, 0), (88, -12, 2), (88, 2, 16), (28, 2, 10))
        self.assertGreater(ramp, 60)

    def test_the_board_carries_four_characters(self):
        board = _board(13)
        rows = [[board.get_at((x, y)) == pygame.Color(LETTER) for x in range(13)] for y in range(1, 4)]
        columns = [any(row[x] for row in rows) for x in range(13)]
        self.assertEqual(sum(b and not a for a, b in zip([False]+columns, columns)), 4)
        dark = self.find(BOARD)
        self.assertGreater(self.within(dark, (149, -10, 0), (170, -10, 0), (170, -8, 14), (149, -8, 14)), 35)

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Nothing beside the walls reaches where a walker's feet can stand."""
        radius = Player.RADIUS*ART_SCALE
        reach = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
        ring = [p+(MARGIN, TOP) for p in _rings(self.shape)[0]]
        pygame.draw.polygon(reach, "white", ring)
        for a, b in zip(ring, ring[1:]+ring[:1]):
            steps = max(1, round(a.distance_to(b)/2))
            for i in range(steps):
                pygame.draw.circle(reach, "white", a.lerp(b, i/steps), radius)
        allowed = pygame.mask.from_surface(reach)
        height = self.scene.get_height()
        for x in range(self.scene.get_width()):
            column = [y for y in range(height) if self.scene.get_at((x, y)).a]
            if column:
                limit = [y for y in range(height) if allowed.get_at((x, y))]
                self.assertTrue(limit, x)
                self.assertLessEqual(max(column), max(limit), x)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.shape.bounds.inflate(70, 130)
        background = self.renderer._region(view)
        for a, b in ((CORNERS[5], CORNERS[4]), (CORNERS[4], CORNERS[3])):
            for t in (.1, .35, .6, .9):
                with self.subTest(wall=tuple(a), at=t):
                    out = (b-a).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
                    feet = a.lerp(b, t)+out+self.origin
                    pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                    expected = background.copy()
                    expected.blit(scaled, scaled.get_rect(midbottom=(
                        (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                    frame = self.renderer._region(view, pos, walker)
                    self.assertEqual(pygame.image.tobytes(frame, "RGB"), pygame.image.tobytes(expected, "RGB"))
        far = CORNERS[12].lerp(CORNERS[0], .5)+(0, -10)+self.origin
        behind = far.x/ART_SCALE, far.y/ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(self.renderer._region(view, behind, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        rings = tuple((ring[3:]+ring[:3])[::-1] for ring in self.shape.polygons)
        other = replace(self.shape, polygons=rings)
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_drawing_leaves_the_footprint_mask_untouched(self):
        before = self.footprint.count()
        accelerator_props(self.shape, _rings(self.shape), self.footprint)
        self.assertEqual(self.footprint.count(), before)

    def test_changed_footprint_falls_back_to_generic_walls(self):
        first, *rest = self.shape.polygons
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(first))
        for ring in (moved, first[:-1]):
            other = replace(self.shape, polygons=(ring, *rest))
            self.assertEqual(accelerator_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
