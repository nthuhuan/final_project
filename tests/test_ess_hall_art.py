"""Keep 工科館's portico, towers, rubble slope and white roof on the footprint."""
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
from nthu_quest.buildings.ess_hall_art import (BAYS, CROWN, DECK, DECK_PATCH, EAST_WING, FLOORS, HALL, HALL_GLASS,
                                               HEIGHT, LAMP, OUTLINE, PARAPET, PARAPET_INSIDE, RUBBLE, SIGN,
                                               STOREY, VENT, WEST_WING, WINDOWS, _curtain, _frame, _tower,
                                               _wing, ess_hall_props)
from nthu_quest.plan_canvas import inset
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 40
TOP = HEIGHT+CROWN+MARGIN
NEAR, WEST = pygame.Vector2(OUTLINE[5]), pygame.Vector2(OUTLINE[6])


class EssHallArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.hall = next(s for s in cls.campus.render_shapes if s.name == "工科館")
        cls.origin = pygame.Vector2(cls.hall.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.hall.mask)
        cls.props = building_props(cls.hall)
        cls.scene = cls.render(cls.props)
        cls.renderer = CampusRenderer(cls.campus, occluder_opacity=.25)

    @classmethod
    def render(cls, props):
        """Composite props in depth order with the footprint at (MARGIN, TOP)."""
        w, h = cls.footprint.get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, cls.local(prop))
        return scene

    @classmethod
    def local(cls, prop):
        return prop.rect.move(MARGIN-round(cls.origin.x), TOP-round(cls.origin.y))

    def spot(self, x, d=0, z=0):
        """A plan point in the scene: x along the north front, d into the hall."""
        along = (WEST-NEAR).normalize()
        point = NEAR+along*x+pygame.Vector2(along.y, -along.x)*d
        return round(point.x)+MARGIN, round(point.y-z)+TOP

    def box(self, color):
        """Where a colour shows, as one box over the whole scene."""
        found = pygame.mask.from_threshold(self.scene, pygame.Color(color), (2, 2, 2, 255))
        self.assertTrue(found.count(), color)
        rects = found.get_bounding_rects()
        return rects[0].unionall(rects[1:])

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.hall.id)})

    def test_roof_covers_the_exact_footprint(self):
        covered = pygame.Mask(self.footprint.get_size())
        for prop in self.props:
            if prop.kind == "building-roof":
                self.assertEqual(round(prop.depth*ART_SCALE)-prop.rect.bottom, HEIGHT)
                covered.draw(pygame.mask.from_surface(prop.image),
                             (prop.rect.x-round(self.origin.x), prop.rect.y-round(self.origin.y)+HEIGHT))
        self.assertEqual(covered.count(), self.footprint.count())
        self.assertEqual(covered.overlap_area(self.footprint, (0, 0)), self.footprint.count())

    def test_walls_never_cover_each_other_or_the_roof(self):
        """A faded building must not show a wall through the one before it."""
        drawn = pygame.Mask(self.scene.get_size())
        drawn.draw(self.footprint, (MARGIN, TOP-HEIGHT))
        columns = [p for p in self.props if p.kind == "building-wall"]
        self.assertGreater(len(columns), 100)
        for prop in columns:
            self.assertLessEqual(prop.rect.width, 4)
            piece = pygame.mask.from_surface(prop.image)
            self.assertEqual(drawn.overlap_area(piece, self.local(prop).topleft), 0)
            drawn.draw(piece, self.local(prop).topleft)

    def test_walls_rise_to_the_roof_without_a_gap(self):
        gaps = pygame.mask.from_surface(self.scene)
        gaps.invert()
        # Everything within the footprint, raised or not, lies behind solid work.
        # The outermost pixels are left out: the mask's edge is stepped two by two.
        inner = inset(self.footprint, 3)
        for z in range(0, HEIGHT+1, 4):
            self.assertEqual(gaps.overlap_area(inner, (MARGIN, TOP-z)), 0, z)

    def test_portico_sets_dark_glass_between_the_white_wings(self):
        def light(x, z):
            return sum(self.scene.get_at(self.spot(x, 0, z))[:3])/3

        def mean(x0, x1, z):
            xs = range(x0, x1)
            return sum(light(x, z) for x in xs)/len(xs)

        z = HEIGHT-HALL-6
        for a, b in BAYS:
            self.assertLess(mean(a+4, b-4, z), 90)
        for (_, a), (b, _) in zip(BAYS, BAYS[1:]):      # The piers between the bays.
            self.assertGreater(mean(a+3, b-2, z), 200)
        # The blank parapet runs unbroken over wings and portico alike.
        self.assertGreater(mean(4, 466, HEIGHT-5), 205)
        self.assertEqual(EAST_WING[1], BAYS[0][0])
        self.assertEqual(WEST_WING[0], BAYS[-1][1])

    def test_rubble_slope_hides_the_lowest_floor_of_the_west_wing_only(self):
        slope = self.box(RUBBLE)
        self.assertGreaterEqual(slope.left, self.spot(WEST_WING[0])[0])
        wing = _wing(93, Random(1), FLOORS-1)
        lowest = wing.subsurface((0, PARAPET+(FLOORS-1)*STOREY, 93, STOREY))
        self.assertGreater(min(sum(lowest.get_at((x, 4))[:3])/3 for x in range(93)), 180)
        # The name board stands at its foot, beside the portico.
        self.assertLess(self.box(SIGN).left-slope.left, 12)

    def test_wings_stack_narrow_windows_in_rows(self):
        wall = _wing(93, Random(1))
        self.assertEqual(wall.get_size(), (93, HEIGHT))
        for floor in range(FLOORS):
            dark = [sum(wall.get_at((x, PARAPET+floor*STOREY))[:3])/3 < 60 for x in range(93)]
            starts = sum(b and not a for a, b in zip([False]+dark, dark))
            self.assertEqual(starts, WINDOWS)
            self.assertEqual(sum(dark), 3*WINDOWS)

    def test_towers_are_blank_but_for_one_stack_of_windows(self):
        wall = _tower(22, Random(1), .74)
        for floor in range(FLOORS):
            row = [sum(wall.get_at((x, PARAPET+floor*STOREY))[:3])/3 < 60 for x in range(22)]
            self.assertEqual(sum(row), 3)
            self.assertGreater(row.index(True), 11)

    def test_elevations_are_solid_except_for_the_open_halls(self):
        bays = [(1, 29), (36, 87), (94, 120)]
        frame = _frame(121, bays, Random(1))
        holes = sum(b-a for a, b in bays)*(HEIGHT-HALL)
        self.assertEqual(pygame.mask.from_surface(frame).count(), 121*HEIGHT-holes)
        for lobby in (False, True):
            glass = _curtain(51, 32, Random(1), lobby=lobby)
            self.assertEqual(pygame.mask.from_surface(glass).count(), 51*32)
            black = pygame.mask.from_threshold(glass, pygame.Color(HALL_GLASS), (2, 2, 2, 255))
            self.assertGreater(black.count(), 51*32//5)

    def test_roof_details_follow_the_orthophoto(self):
        deck = pygame.mask.from_threshold(self.scene, pygame.Color(DECK), (2, 2, 2, 255))
        self.assertGreater(deck.count(), self.footprint.count()//2)
        # The resurfaced strip lies by the west end, the vents on the near towers.
        self.assertGreater(self.box(DECK_PATCH).left, self.spot(400, 60)[0])
        vents = pygame.mask.from_threshold(self.scene, pygame.Color(VENT), (2, 2, 2, 255))
        boxes = [r for r in vents.get_bounding_rects() if r.w > 6]
        self.assertEqual(len(boxes), 2)
        self.assertLess(min(r.centerx for r in boxes), self.spot(27)[0])
        self.assertGreater(max(r.centerx for r in boxes), self.spot(440, 35)[0])
        # Tan paint shows only on the parapets that face the viewer, at the back.
        for x in range(40, 440, 25):
            near = pygame.Rect(self.spot(x, 8, HEIGHT), (1, 1)).inflate(4, 4)
            tan = pygame.mask.from_threshold(self.scene.subsurface(near), pygame.Color(PARAPET_INSIDE),
                                             (2, 2, 2, 255))
            self.assertEqual(tan.count(), 0)

    def test_side_door_keeps_its_lamp_at_the_east_end(self):
        lamp = self.box(LAMP)
        self.assertLess(lamp.right, self.spot(0)[0])
        self.assertGreater(lamp.left, MARGIN+OUTLINE[1][0])

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Nothing beside the walls reaches where a walker's feet can stand."""
        reach = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
        ring = [p+(MARGIN, TOP) for p in _rings(self.hall)[0]]
        radius = Player.RADIUS*ART_SCALE
        pygame.draw.polygon(reach, "white", ring)
        for a, b in zip(ring, ring[1:]+ring[:1]):
            steps = max(1, round(a.distance_to(b)/2))
            for i in range(steps):
                pygame.draw.circle(reach, "white", a.lerp(b, i/steps), radius)
        allowed = pygame.mask.from_surface(reach)
        for x in range(MARGIN-radius, self.scene.get_width()-MARGIN+radius):
            column = [y for y in range(self.scene.get_height()) if self.scene.get_at((x, y)).a]
            limit = [y for y in range(self.scene.get_height()) if allowed.get_at((x, y))]
            if column:
                self.assertTrue(limit, x)
                self.assertLessEqual(max(column), max(limit), x)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.hall.bounds.inflate(60, 60)
        background = self.renderer._region(view)

        for a, b, t in ((0, 1, .5), (4, 5, .2), (4, 5, .7), (5, 6, .05), (5, 6, .37), (5, 6, .5),
                        (5, 6, .68), (5, 6, .95)):
            with self.subTest(wall=a, at=t):
                a, b = pygame.Vector2(OUTLINE[a]), pygame.Vector2(OUTLINE[b])
                out = (b-a).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
                feet = a.lerp(b, t)+out+self.origin
                pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                frame = self.renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

        far = pygame.Vector2(OUTLINE[0]).lerp(OUTLINE[11], .5)+(-9, -10)+self.origin
        behind = far.x/ART_SCALE, far.y/ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(self.renderer._region(view, behind, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        rings = tuple((ring[4:]+ring[:4])[::-1] for ring in self.hall.polygons)
        other = replace(self.hall, polygons=rings)
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring = self.hall.polygons[0]
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for polygons in ((moved,), (ring[:-1],)):
            other = replace(self.hall, polygons=polygons)
            self.assertEqual(ess_hall_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
