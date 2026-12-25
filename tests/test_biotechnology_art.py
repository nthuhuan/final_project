"""Keep 生物科技館 recognisable and on its traced footprint."""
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
from nthu_quest.buildings.biotechnology_art import (ANNEX, BASE, BLUE, DECK, DUCT, FASCIA, FIN_LIGHT, GOLD, GOLD_LIGHT,
                                                    HEIGHT, OUTLINE, PANEL_LIGHT, PEBBLE, PIPE, RED_LIGHT, SILL, SLATE,
                                                    STOREY, WALL, _annex_end, _front, _gable, biotechnology_props)
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.plan_canvas import inset
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 40
TOP = ANNEX+MARGIN
CORNERS = [pygame.Vector2(p) for p in OUTLINE]


def light(color):
    return sum(color[:3])/3


def region(size, points):
    image = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.polygon(image, "white", points)
    return pygame.mask.from_surface(image)


class BiotechnologyArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shape = next(s for s in cls.campus.render_shapes if s.name == "生物科技館")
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

    def find(self, color, spread=2):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (spread, spread, spread, 255))

    def box(self, color):
        rects = self.find(color).get_bounding_rects()
        return rects[0].unionall(rects[1:]).move(-MARGIN, -TOP)

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.shape.id)})
        self.assertGreater(len(self.props), 150)
        self.assertEqual({p.kind for p in self.props}, {"building-wall", "building-roof"})

    def test_pieces_never_cover_each_other(self):
        """A faded building must not show one piece through another."""
        drawn = pygame.Mask(self.scene.get_size())
        for prop in self.props:
            piece, place = pygame.mask.from_surface(prop.image), self.place(prop).topleft
            self.assertEqual(drawn.overlap_area(piece, place), 0)
            drawn.draw(piece, place)

    def test_roof_plant_stays_above_the_footprint(self):
        allowed = pygame.Mask(self.scene.get_size())
        for z in range(HEIGHT, HEIGHT+12):
            allowed.draw(self.footprint, (MARGIN, TOP-z))
        for prop in self.props:
            if prop.kind == "building-roof":
                piece = pygame.mask.from_surface(prop.image)
                self.assertEqual(allowed.overlap_area(piece, self.place(prop).topleft), piece.count())

    def test_the_hall_is_solid_without_gaps(self):
        gap = pygame.mask.from_surface(self.scene)
        gap.invert()
        # The walls sit back under the eave, so only the roof reaches the outline.
        for radius, levels in ((3, (HEIGHT,)), (9, range(0, HEIGHT+1, 4))):
            inner = inset(self.footprint, radius)
            self.assertGreater(inner.count(), 8000)
            for z in levels:
                self.assertEqual(gap.overlap_area(inner, (MARGIN, TOP-z)), 0, (radius, z))

    def test_the_front_has_three_rows_of_windows_between_fins(self):
        wall = _front(183, Random(1))
        self.assertEqual(wall.get_size(), (183, WALL))
        for floor in range(3):
            y = WALL-BASE-floor*STOREY
            row = [wall.get_at((x, y)) == pygame.Color(SILL) for x in range(183)]
            self.assertEqual(sum(b and not a for a, b in zip([False]+row, row)), 13, floor)
            panes = [light(wall.get_at((x, y-5))) for x in range(183)]
            self.assertLess(sorted(panes)[30], 110)
        middle = WALL-BASE-STOREY-9            # Between two rows: piers and spandrels.
        pipes = [x for x in range(183) if wall.get_at((x, middle)) == pygame.Color(PIPE)]
        self.assertEqual(len(pipes), 6)
        for x in pipes:
            self.assertEqual(wall.get_at((x+1, middle)), pygame.Color(FIN_LIGHT))
        self.assertLess(light(wall.get_at((1, 0))), light(wall.get_at((1, 8)))-40)    # The eave's shade.

    def test_only_the_half_sunken_end_has_a_pebbled_band(self):
        wall = _front(183, Random(1))
        y = WALL-(BASE+STOREY-1)+2
        pebbles = [x for x in range(183) if wall.get_at((x, y)) == pygame.Color(PEBBLE)]
        self.assertGreater(len(pebbles), 8)
        self.assertLess(max(pebbles), 70)

    def test_gilt_characters_run_down_one_pair_of_fins(self):
        letters = self.find(pygame.Color(*[round(c*.94) for c in pygame.Color(GOLD)[:3]]))
        letters.draw(self.find(pygame.Color(*[round(c*.94) for c in pygame.Color(GOLD_LIGHT)[:3]])), (0, 0))
        self.assertGreater(letters.count(), 25)
        rects = letters.get_bounding_rects()
        box = rects[0].unionall(rects[1:]).move(-MARGIN, -TOP)
        self.assertLessEqual(box.w, 4)
        self.assertGreaterEqual(box.h, 18)
        self.assertGreater(box.left, CORNERS[0].x+30)
        self.assertLess(box.right, CORNERS[9].x)

    def test_the_east_end_is_blank_but_for_the_red_canopy(self):
        wall = _gable(50, Random(1), 20)
        upper = [light(wall.get_at((x, y))) for x in range(4, 46) for y in range(5, WALL-13)]
        self.assertGreater(min(upper), 170)
        self.assertGreater(self.find(PANEL_LIGHT).count(), 700)
        box = self.box(RED_LIGHT)
        self.assertGreater(box.left, CORNERS[1].x)
        self.assertLess(box.right, CORNERS[0].x)

    def test_ducts_fill_the_main_roof_and_the_newer_block_stays_dark(self):
        self.assertGreater(self.find(DUCT).count(), 2000)
        self.assertGreater(self.find(DECK).count(), 1500)
        self.assertGreater(self.find(BLUE).count(), 120)
        annex = region(self.scene.get_size(), [p+(MARGIN, TOP-ANNEX) for p in CORNERS[6:]])
        slate = self.find(SLATE)
        self.assertGreater(slate.count(), 700)
        self.assertEqual(slate.overlap_area(annex, (0, 0)), slate.count())
        self.assertLess(self.find(DUCT).overlap_area(annex, (0, 0)), 30)
        # A bright rim runs round the block's free corner.
        tip = CORNERS[8]+(MARGIN, TOP-ANNEX)
        self.assertGreater(light(self.scene.get_at((round(tip.x), round(tip.y)-2))), 235)

    def test_the_porch_opens_at_the_foot_of_the_newer_block(self):
        wall = _annex_end(40, Random(1))
        self.assertEqual(wall.get_size(), (40, ANNEX))
        doors = [light(wall.get_at((x, ANNEX-6))) for x in range(11, 21)]
        self.assertLess(min(doors), 40)
        self.assertGreater(light(wall.get_at((1, ANNEX-6))), 200)

    def test_the_eave_casts_the_only_band_between_roof_and_windows(self):
        a, b = CORNERS[6].lerp(CORNERS[5], .55), CORNERS[6].lerp(CORNERS[5], .9)
        for k in range(8):
            foot = a.lerp(b, k/7)
            column = [light(self.scene.get_at((round(foot.x)+MARGIN, round(foot.y)+TOP-z)))
                      for z in range(HEIGHT-FASCIA+1, HEIGHT)]
            self.assertGreater(max(column), 200)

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
        view = self.shape.bounds.inflate(70, 110)
        background = self.renderer._region(view)
        for a, b in ((CORNERS[1], CORNERS[0]), (CORNERS[0], CORNERS[9]), (CORNERS[8], CORNERS[7])):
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
        far = CORNERS[1].lerp(CORNERS[2], .5)+(0, -14)+self.origin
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
        biotechnology_props(self.shape, _rings(self.shape), self.footprint)
        self.assertEqual(self.footprint.count(), before)

    def test_changed_footprint_falls_back_to_generic_walls(self):
        first, *rest = self.shape.polygons
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(first))
        for ring in (moved, first[:-1]):
            other = replace(self.shape, polygons=(ring, *rest))
            self.assertEqual(biotechnology_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
