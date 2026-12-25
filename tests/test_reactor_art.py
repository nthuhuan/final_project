"""Keep 原子爐 recognisable and on its traced footprint."""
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
from nthu_quest.plan_canvas import inset
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt
from nthu_quest.buildings.reactor_art import (ANNEX, BASE, BAYS, BLUE, BRIDGE_BLUE, DECK, GAP, GILT, GLASS, GRANITE,
                                              HALL, LEAN, NAVY, ORANGE, OUTLINE, PALE, SHED, STACK, TOWER, VENT,
                                              WHITE, WING, YELLOW, _base_front, _hall, _tower_front, _tower_side,
                                              reactor_props)

MARGIN = 40
TOP = STACK+MARGIN
RING = [pygame.Vector2(p) for p in OUTLINE]


def light(color):
    return sum(color[:3])/3


def polygon(size, points):
    image = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.polygon(image, "white", points)
    return pygame.mask.from_surface(image)


class ReactorArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shape = next(s for s in cls.campus.render_shapes if s.name == "原子爐")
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

    def at(self, x, y, z=0):
        return self.scene.get_at((round(x)+MARGIN, round(y-z)+TOP))

    def find(self, color, spread=2):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (spread, spread, spread, 255))

    def box(self, color):
        boxes = self.find(color).get_bounding_rects()
        self.assertTrue(boxes, color)
        return boxes[0].unionall(boxes[1:]).move(-MARGIN, -TOP)

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.shape.id)})
        self.assertEqual({p.kind for p in self.props}, {"building-wall", "building-roof"})
        self.assertGreater(len(self.props), 150)

    def test_pieces_never_cover_each_other(self):
        """A faded building must not show one piece through another."""
        drawn = pygame.Mask(self.scene.get_size())
        for prop in self.props:
            piece = pygame.mask.from_surface(prop.image)
            place = self.place(prop).topleft
            self.assertEqual(drawn.overlap_area(piece, place), 0)
            drawn.draw(piece, place)

    def test_roofs_lie_on_the_footprint_at_their_own_heights(self):
        levels = set()
        for prop in self.props:
            if prop.kind != "building-roof":
                continue
            z = round(prop.depth*ART_SCALE)-prop.rect.bottom
            levels.add(z)
            if z not in (HALL, BASE, SHED, LEAN, WING, ANNEX, DECK):
                continue
            piece = pygame.mask.from_surface(prop.image)
            place = prop.rect.x-round(self.origin.x), prop.rect.y-round(self.origin.y)+z
            self.assertEqual(self.footprint.overlap_area(piece, place), piece.count(), z)
        self.assertLessEqual({HALL, TOWER, BASE, SHED, WING, ANNEX, DECK}, levels)

    def test_the_hall_and_offices_are_solid_without_gaps(self):
        gap = pygame.mask.from_surface(self.scene)
        gap.invert()
        # The outermost pixels are left out: the mask's edge is stepped two by two.
        inner = inset(self.footprint, 3)
        size = inner.get_size()
        hall = inner.overlap_mask(polygon(size, [(95, 3), (8, 73), (126, 212), (214.5, 147)]), (0, 0))
        base = inner.overlap_mask(polygon(size, [(127, 243), RING[10], RING[11], RING[17], RING[18]]), (0, 0))
        for volume, height, least in ((hall, HALL, 15000), (base, BASE, 8000)):
            self.assertGreater(volume.count(), least)
            for z in range(0, height+1, 4):
                self.assertEqual(gap.overlap_area(volume, (MARGIN, TOP-z)), 0, (height, z))

    def test_seven_blue_bays_between_white_fins(self):
        wall = _hall(120, Random(1))
        self.assertEqual(wall.get_size(), (120, HALL))
        row = [wall.get_at((x, 30)) == pygame.Color(WHITE) for x in range(120)]
        self.assertEqual(sum(b and not a for a, b in zip([False]+row, row)), BAYS+1)
        self.assertGreater(self.find(BLUE).count(), 2500)
        # The long side faces the lower left, above the shed and the low wing.
        a, b = RING[3], RING[4]
        span = [self.at(*a.lerp(b, t/10), 45) for t in range(11)]
        self.assertTrue(all(c[2] >= c[0]-2 and light(c) > 130 for c in span))

    def test_the_hall_has_no_windows_above_its_foot(self):
        wall = _hall(120, Random(1))
        darkest = min(light(wall.get_at((x, y))) for x in range(120) for y in range(HALL-9))
        self.assertGreater(darkest, 130)

    def test_round_vents_run_down_the_hall_roof(self):
        self.assertEqual(len(self.find(VENT).connected_components(4)), 3*BAYS+1)   # and the stack's mouth

    def test_the_tower_is_glass_in_front_and_blank_beside(self):
        front, side = _tower_front(33, Random(1)), _tower_side(38, Random(1))
        self.assertEqual(front.get_size(), (33, TOWER-BASE))
        glass = {tuple(pygame.Color(c)) for c in GLASS}
        shown = sum(tuple(front.get_at((x, y))) in glass for x in range(33) for y in range(36))
        self.assertGreater(shown, 33*36*.45)
        blank = [light(side.get_at((x, y))) for x in (*range(14), *range(26, 38)) for y in range(35)]
        self.assertGreater(min(blank), 190)
        self.assertEqual(side.get_at((18, 4)), pygame.Color(ORANGE))
        for wall in front, side:                   # It floats on a dark recess.
            self.assertEqual(wall.get_at((9, TOWER-BASE-1)), pygame.Color(NAVY))
            self.assertLess(light(wall.get_at((9, TOWER-BASE-GAP))), 50)

    def test_the_tower_stands_before_the_hall_and_below_its_roof(self):
        self.assertLess(BASE, TOWER)
        self.assertLess(TOWER, HALL)
        self.assertLess(HALL, STACK)
        windows = self.box(ORANGE)
        hall_corner = 126.6
        self.assertGreater(windows.left, hall_corner)
        bridge = self.box(BRIDGE_BLUE)
        self.assertLess(bridge.right, windows.left)
        self.assertGreater(bridge.left, hall_corner)

    def test_a_granite_portal_with_gilt_letters_opens_the_base(self):
        wall = _base_front(161, Random(1))
        self.assertEqual(wall.get_size(), (161, BASE))
        self.assertGreater(min(light(wall.get_at((x, 1))) for x in range(161)), 220)
        granite, gilt = self.box(GRANITE), self.box(GILT)
        self.assertTrue(granite.contains(gilt))
        self.assertGreater(self.find(GILT).count(), 25)
        a, b = RING[10], RING[11]
        self.assertGreater(granite.left, a.lerp(b, .45).x)
        self.assertLess(granite.right, a.lerp(b, .75).x)

    def test_the_stack_rises_behind_the_halls_far_corner(self):
        top = self.scene.get_bounding_rect().top-TOP
        self.assertLess(top, RING[0].y-HALL-25)
        columns = [x for x in range(self.scene.get_width())
                   if self.scene.get_at((x, TOP+round(RING[0].y)-HALL-14)).a]
        self.assertLessEqual(len(columns), 11)
        self.assertLess(abs(sum(columns)/len(columns)-MARGIN-RING[0].x), 4)
        stack = [p for p in self.props if self.place(p).top < TOP-HALL-20]
        self.assertTrue(all(p.depth <= self.shape.bounds.top+4 for p in stack))

    def test_the_radiation_notice_hangs_by_the_shed(self):
        notice = self.box(YELLOW)
        self.assertLessEqual(max(notice.size), 11)
        self.assertGreater(notice.left, RING[5].x)
        self.assertLess(notice.right, RING[6].x)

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
        for x in range(self.scene.get_width()):
            column = [y for y in range(self.scene.get_height()) if self.scene.get_at((x, y)).a]
            if column:
                limit = [y for y in range(self.scene.get_height()) if allowed.get_at((x, y))]
                self.assertTrue(limit, x)
                self.assertLessEqual(max(column), max(limit), x)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.shape.bounds.inflate(70, 110)
        background = self.renderer._region(view)
        for i, j in ((1, 2), (5, 6), (7, 8), (10, 11), (12, 13)):
            for t in (.1, .35, .6, .9):
                with self.subTest(wall=i, at=t):
                    a, b = RING[i], RING[j]
                    out = (b-a).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
                    feet = a.lerp(b, t)+out+self.origin
                    pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                    if any(p.kind in {"樹木", "龍柏"} and p.rect.inflate(30, 50).collidepoint(feet)
                           for p in self.renderer.props):
                        continue
                    expected = background.copy()
                    expected.blit(scaled, scaled.get_rect(midbottom=(
                        (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                    frame = self.renderer._region(view, pos, walker)
                    self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                     pygame.image.tobytes(expected, "RGB"))

        far = RING[0].lerp(RING[31], .6)+(12, -12)+self.origin
        behind = far.x/ART_SCALE, far.y/ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(self.renderer._region(view, behind, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        ring, = self.shape.polygons
        other = replace(self.shape, polygons=((ring[5:]+ring[:5])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring, = self.shape.polygons
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for changed in (moved, ring[:-1]):
            other = replace(self.shape, polygons=(changed,))
            self.assertEqual(reactor_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
