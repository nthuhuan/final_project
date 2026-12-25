"""Keep 工科新館 recognisable and on its traced footprint."""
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

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.buildings.ess_annex_art import (BAND, FLOORS, HEIGHT, OUTLINE, PARAPET, PAVING, PORCH, RAIL, RED, SLOT_DARK,
                                                SLOT_GLASS, STOREY, STRIPE, TERRACE, TOWER, UNIT, _east_end, _Hall, _north_east,
                                                _porch_front, _tower, ess_annex_props)
from nthu_quest.plan_canvas import inset
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 40
TOP = TOWER+MARGIN
CORNERS = [pygame.Vector2(p) for p in OUTLINE]


def light(color):
    return sum(color[:3])/3


def runs(row):
    return sum(b and not a for a, b in zip([False]+row, row))


class EssAnnexArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shape = next(s for s in cls.campus.render_shapes if s.name == "工科新館")
        cls.origin = pygame.Vector2(cls.shape.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.shape.mask)
        cls.hall = _Hall(cls.shape, cls.footprint)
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

    def find(self, color, spread=2):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (spread, spread, spread, 255))

    def at(self, region, z):
        """Screen pixels of a footprint part raised to a height."""
        raised = pygame.Mask(self.scene.get_size())
        raised.draw(region, (MARGIN, TOP-z))
        return raised

    def test_every_piece_belongs_to_the_building(self):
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

    def test_the_parts_make_up_the_whole_footprint(self):
        parts = (self.hall.porch, self.hall.walkway, self.hall.round, self.hall.tower, self.hall.east, self.hall.west)
        whole = pygame.Mask(self.footprint.get_size())
        for part in parts:
            self.assertGreater(part.count(), 600)
            self.assertEqual(whole.overlap_area(part, (0, 0)), 0)
            whole.draw(part, (0, 0))
        self.assertEqual(whole.count(), self.footprint.count())

    def test_the_block_is_solid_without_gaps(self):
        gap = pygame.mask.from_surface(self.scene)
        gap.invert()
        tall = self.hall.tall()
        for region, height in ((tall, HEIGHT), (self.hall.tower, TOWER), (self.hall.porch, PORCH),
                               (self.hall.round, TERRACE)):
            inner = inset(region, 3)               # Sheared walls end within two pixels of their foot.
            self.assertGreater(inner.count(), 600)
            for z in range(0, height+1, 4):
                self.assertEqual(gap.overlap_area(self.at(inner, z), (0, 0)), 0, (height, z))

    def test_the_south_walkway_is_hidden_behind_the_block(self):
        covered = self.at(self.hall.tall(), HEIGHT)
        covered.draw(self.at(self.hall.tower, TOWER), (0, 0))
        for z in range(0, HEIGHT-1, 3):
            covered.draw(self.at(self.hall.tall(), z), (0, 0))
        walkway = self.at(self.hall.walkway, 0)
        for z in range(0, 2*STOREY+1, 2):
            walkway.draw(self.at(self.hall.walkway, z), (0, 0))
        visible = walkway.count()-walkway.overlap_area(covered, (0, 0))
        self.assertLess(visible/walkway.count(), .02)

    def test_the_tower_rises_above_the_roof(self):
        self.assertGreaterEqual(TOWER-HEIGHT, STOREY)
        foot = CORNERS[11].lerp(CORNERS[14], .25)
        x = round(foot.x)
        edge = max(y for y in range(self.footprint.get_size()[1]) if self.hall.tower.get_at((x, y)))
        rim = [light(self.scene.get_at((x+MARGIN, edge+TOP-TOWER-k))) for k in range(8)]
        self.assertGreater(min(rim[:2]), 235)      # A white coping before the dark deck.
        self.assertLess(max(rim[4:]), 150)

    def test_the_front_has_seven_storeys_and_a_grey_base(self):
        wall = _north_east(83, Random(1))
        self.assertEqual(wall.get_size(), (83, HEIGHT))
        bands = [y for y in range(HEIGHT) if wall.get_at((4, y)) == pygame.Color(BAND)]
        self.assertEqual(bands, [PARAPET-1+k*STOREY for k in range(FLOORS-2)])
        blank = [light(wall.get_at((7, y))) for y in (HEIGHT-2*STOREY-2, HEIGHT-2*STOREY+2)]
        self.assertGreater(blank[0]-blank[1], 60)
        self.assertEqual(wall.get_at((7, HEIGHT-STOREY)), pygame.Color(STRIPE))
        for floor in range(4):                     # Three wide windows and six slits.
            y = PARAPET+floor*STOREY+1
            dark = [light(wall.get_at((x, y))) < 80 for x in range(83)]
            self.assertGreaterEqual(runs(dark), 9, floor)

    def test_the_tower_has_a_dark_slot_and_a_red_lattice(self):
        wall = _tower(42, Random(1))
        self.assertEqual(wall.get_size(), (42, TOWER))
        glazed = [x for x in range(42) if wall.get_at((x, TOWER-3*STOREY)) in
                  (pygame.Color(SLOT_DARK), pygame.Color(SLOT_GLASS)) or
                  light(wall.get_at((x, TOWER-3*STOREY))) < 110]
        self.assertTrue(glazed)
        self.assertGreater(min(glazed), 14)
        self.assertLess(max(glazed), 28)
        red = [(x, y) for x in range(42) for y in range(TOWER) if wall.get_at((x, y)) == pygame.Color(RED)]
        self.assertGreater(len(red), 25)
        self.assertLess(max(y for _, y in red), TOWER-HEIGHT)

    def test_the_porch_stands_on_legs_under_two_red_lattices(self):
        wall = _porch_front(42, Random(1))
        row = [wall.get_at((x, 8)) == pygame.Color(RED) for x in range(42)]
        self.assertTrue(any(row[:18]) and any(row[24:]))
        self.assertFalse(any(row[18:24]))
        foot = [light(wall.get_at((x, PORCH-9))) for x in range(42)]
        self.assertGreater(min(foot[0], foot[-1]), 150)
        self.assertLess(sorted(foot)[20], 80)

    def test_balconies_are_the_only_feature_of_the_east_end(self):
        wall = _east_end(56, Random(1))
        for floor in range(FLOORS):
            y = PARAPET+floor*STOREY+3
            dark = [x for x in range(4, 56) if light(wall.get_at((x, y))) < 100]
            self.assertTrue(dark)
            self.assertLess(max(dark)-min(dark), 9)
        rails = self.find(RED)
        for k in range(1, FLOORS):
            middle = CORNERS[10].lerp(CORNERS[9], .55)
            box = pygame.Rect(round(middle.x)+MARGIN-12, round(middle.y)+TOP-k*STOREY-RAIL-4, 24, 16)
            probe = pygame.Mask(box.size, fill=True)
            self.assertGreater(rails.overlap_area(probe, box.topleft), 5, k)

    def test_a_planted_terrace_with_a_red_rail_tops_the_round_wing(self):
        paving = self.find(PAVING)
        self.assertGreater(paving.count(), 900)
        self.assertEqual(paving.overlap_area(self.at(self.hall.round, TERRACE), (0, 0)), paving.count())
        rail = self.at(self.hall.round, TERRACE+RAIL).overlap_mask(self.find(RED), (0, 0))
        self.assertGreater(rail.count(), 80)

    def test_air_conditioners_stand_on_the_roof(self):
        units = self.find(UNIT)
        self.assertGreater(units.count(), 500)
        raised = self.at(self.hall.tall(), HEIGHT)
        for z in range(1, 9):
            raised.draw(self.at(self.hall.tall(), HEIGHT+z), (0, 0))
        roof = pygame.Mask(self.scene.get_size())
        for prop in self.props:
            if prop.kind == "building-roof":
                roof.draw(pygame.mask.from_surface(prop.image), self.place(prop).topleft)
        on_roof = units.overlap_mask(roof, (0, 0))
        self.assertEqual(on_roof.overlap_area(raised, (0, 0)), on_roof.count())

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
        view = self.shape.bounds.inflate(70, 150)
        background = self.renderer._region(view)
        for a, b in ((CORNERS[9], CORNERS[10]), (CORNERS[10], CORNERS[11]), (CORNERS[12], CORNERS[13])):
            for t in (.1, .35, .6, .8):
                with self.subTest(wall=tuple(a), at=t):
                    out = (b-a).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
                    feet = a.lerp(b, t)+out+self.origin
                    pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                    expected = background.copy()
                    expected.blit(scaled, scaled.get_rect(midbottom=(
                        (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                    frame = self.renderer._region(view, pos, walker)
                    self.assertEqual(pygame.image.tobytes(frame, "RGB"), pygame.image.tobytes(expected, "RGB"))
        far = CORNERS[8].lerp(CORNERS[9], .5)+(-8, -12)+self.origin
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
        before = self.footprint.copy()
        ess_annex_props(self.shape, _rings(self.shape), self.footprint)
        self.assertEqual(self.footprint.count(), before.count())
        self.assertEqual(self.footprint.overlap_area(before, (0, 0)), before.count())

    def test_changed_footprint_falls_back_to_generic_walls(self):
        first, *rest = self.shape.polygons
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(first))
        for ring in (moved, first[:-1]):
            other = replace(self.shape, polygons=(ring, *rest))
            self.assertEqual(ess_annex_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
