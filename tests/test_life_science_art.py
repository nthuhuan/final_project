"""Keep 生命科學一館 and 二館 recognisable and on their traced footprints."""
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
from nthu_quest.buildings.life_science_art import (CANOPY, COPE, CROWN, DOORWAY, FASCIA, HEIGHT, ONE, PINK, PODIUM,
                                                   RISE, SAND, SLOT, STOREY, TILE, TWO, WALK, WALK_ROOF, _bays,
                                                   _gable, _lattice, _podium, _portal, life_science_props)
from nthu_quest.plan_canvas import inset
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 40
TOP = HEIGHT+RISE+MARGIN


def light(color):
    return sum(color[:3])/3


class Hall:
    """One hall's props, composed with its footprint at (MARGIN, TOP)."""

    def __init__(self, campus, name, outline):
        self.shape = next(s for s in campus.render_shapes if s.name == name)
        self.outline = [[pygame.Vector2(p) for p in ring] for ring in outline]
        self.origin = pygame.Vector2(self.shape.bounds.topleft)*ART_SCALE
        self.footprint = _native_mask(self.shape.mask)
        self.props = building_props(self.shape)
        self.scene = self.render(self.props)

    def place(self, prop):
        return prop.rect.move(MARGIN-round(self.origin.x), TOP-round(self.origin.y))

    def render(self, props):
        w, h = self.footprint.get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, self.place(prop))
        return scene

    def at(self, x, y, z=0):
        return self.scene.get_at((round(x)+MARGIN, round(y-z)+TOP))

    def find(self, color, spread=2):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (spread, spread, spread, 255))


class LifeScienceArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.one = Hall(cls.campus, "生命科學一館", ONE)
        cls.two = Hall(cls.campus, "生命科學二館", TWO)
        cls.halls = cls.one, cls.two
        cls.renderer = CampusRenderer(cls.campus, occluder_opacity=.25)

    def test_every_piece_belongs_to_its_building(self):
        for hall in self.halls:
            self.assertEqual({p.occluder_id for p in hall.props}, {("building", hall.shape.id)})
            self.assertGreater(len(hall.props), 150)

    def test_pieces_never_cover_each_other(self):
        """A faded building must not show one piece through another."""
        for hall in self.halls:
            drawn = pygame.Mask(hall.scene.get_size())
            for prop in hall.props:
                piece = pygame.mask.from_surface(prop.image)
                place = hall.place(prop).topleft
                self.assertEqual(drawn.overlap_area(piece, place), 0)
                drawn.draw(piece, place)

    def test_main_roofs_stay_on_the_footprint(self):
        for hall in self.halls:
            levels = set()
            for prop in hall.props:
                if prop.kind != "building-roof":
                    continue
                z = round(prop.depth*ART_SCALE)-prop.rect.bottom
                levels.add(z)
                if z != HEIGHT:
                    continue
                piece = pygame.mask.from_surface(prop.image)
                place = prop.rect.x-round(hall.origin.x), prop.rect.y-round(hall.origin.y)+z
                self.assertEqual(hall.footprint.overlap_area(piece, place), piece.count())
            self.assertIn(HEIGHT, levels)
        self.assertLessEqual({PODIUM, WALK, CANOPY, HEIGHT, HEIGHT+RISE}, levels)

    def test_the_wings_are_solid_without_gaps(self):
        gaps = [pygame.mask.from_surface(hall.scene) for hall in self.halls]
        for hall, gap in zip(self.halls, gaps):
            gap.invert()
            # The outermost pixels are left out: the mask's edge is stepped two by two.
            inner = inset(hall.footprint, 3)
            image = pygame.Surface(inner.get_size(), pygame.SRCALPHA)
            if hall is self.one:                  # All but the low gallery.
                points = hall.outline[0][6:19]+[pygame.Vector2(150, 14)]
            else:                                 # The back and left-hand wings.
                points = [(4, 0), (268, 24), (264, 80), (80, 72), (66, 196), (62, 250), (8, 246), (4, 190)]
            pygame.draw.polygon(image, "white", points)
            tall = inner.overlap_mask(pygame.mask.from_surface(image), (0, 0))
            self.assertGreater(tall.count(), 8000)
            for z in range(0, HEIGHT+1, 4):
                self.assertEqual(gap.overlap_area(tall, (MARGIN, TOP-z)), 0, (hall.shape.name, z))

    def test_one_is_a_lattice_below_a_blank_parapet(self):
        wall = _lattice(60, [(2+12*k, 9, False) for k in range(5)], Random(1))
        self.assertEqual(wall.get_size(), (60, HEIGHT))
        pier = [light(wall.get_at((x, y))) for x in (12, 13, 24) for y in range(CROWN, HEIGHT)]
        self.assertGreater(min(pier), 170)
        for floor in range(5):                    # Slot, ledge, window, ledge on every floor.
            column = [light(wall.get_at((5, CROWN+floor*STOREY+y))) for y in (2, 8)]
            self.assertGreater(min(column), 190)
            panes = [light(wall.get_at((x, CROWN+floor*STOREY+6))) for x in range(2, 59)]
            self.assertLess(min(panes), 80)
        self.assertEqual(wall.get_at((4, CROWN-6)), pygame.Color(SLOT))
        self.assertGreater(min(light(wall.get_at((x, 5))) for x in range(60)), 190)

    def test_one_ends_in_blank_walls_around_a_dark_gap(self):
        blank, gap = _gable(18, Random(1)), _gable(9, Random(1), gap=True)
        self.assertGreater(min(light(blank.get_at((x, y))) for x in range(18) for y in range(HEIGHT)), 185)
        self.assertLess(light(pygame.transform.average_color(gap)), light(pygame.transform.average_color(blank))-70)
        ring = self.one.outline[0]
        left, right = ring[9].lerp(ring[10], .5), ring[13].lerp(ring[14], .5)
        middle = ring[10].lerp(ring[12], .45)
        for z in range(12, HEIGHT-10, 9):
            self.assertGreater(light(self.one.at(*left, z)), 185)
            self.assertGreater(light(self.one.at(*right, z)), 185)
        dark = [light(self.one.at(*middle, z)) for z in range(8, HEIGHT-8)]
        self.assertLess(sum(dark)/len(dark), 150)

    def test_one_opens_its_entrance_on_the_road_side(self):
        doors = self.one.find(pygame.Color(*[round(c*.94) for c in pygame.Color(DOORWAY)[:3]]))
        self.assertGreater(doors.count(), 60)
        low, high = self.one.outline[0][14:16]
        box = doors.get_bounding_rects()
        box = box[0].unionall(box[1:])
        self.assertGreater(box.left, low.lerp(high, .3).x+MARGIN)
        self.assertLess(box.right, low.lerp(high, .6).x+MARGIN)
        self.assertLessEqual(box.h, 2*STOREY+16)

    def test_two_frames_pink_panels_in_white_piers(self):
        wall = _bays(60, Random(1), blank=4)
        self.assertEqual(wall.get_size(), (60, HEIGHT))
        row = [wall.get_at((x, COPE+STOREY+1)) for x in range(60)]
        pink = [c == pygame.Color(PINK) for c in row]
        runs = sum(b and not a for a, b in zip([False]+pink, pink))
        self.assertGreaterEqual(runs, 4)
        self.assertEqual(_podium(60, Random(1)).get_height(), PODIUM+2)
        shown = self.two.find(PINK)
        self.assertGreater(shown.count(), 700)
        self.assertEqual(self.one.find(PINK).count(), 0)

    def test_two_shelters_its_doors_below_a_pink_beam(self):
        wall = _portal(31, Random(1))
        self.assertEqual(wall.get_size(), (31, CANOPY))
        self.assertEqual(wall.get_at((3, 4)), pygame.Color(FASCIA))
        self.assertLess(light(wall.get_at((12, 9))), 60)
        self.assertGreater(light(wall.get_at((28, 20))), 190)
        a, b = self.two.outline[0][11:13]
        spot = a.lerp(b, .3)
        self.assertEqual(self.two.at(spot.x, spot.y, CANOPY-5)[:3], tuple(pygame.Color(FASCIA))[:3])

    def test_the_garden_lies_level_with_the_podium_roof(self):
        sand = self.two.find(SAND)
        self.assertGreater(sand.count(), 3500)
        court = [pygame.Vector2(p) for p in self.two.outline[1]]
        # The near left-hand wing hides the part of the court right behind it.
        spot = court[3]+(20, -20)
        self.assertNotEqual(self.two.at(spot.x, spot.y, PODIUM)[:3], tuple(pygame.Color(SAND))[:3])
        image = pygame.Surface(self.two.scene.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", [p+(MARGIN, TOP-PODIUM) for p in court])
        inside = pygame.mask.from_surface(image)
        self.assertGreater(sand.overlap_area(inside, (0, 0)), 2000)
        outside = pygame.Surface(self.two.scene.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(outside, "white", [p+(MARGIN, TOP-PODIUM) for p in self.two.outline[0]])
        self.assertEqual(sand.overlap_area(pygame.mask.from_surface(outside), (0, 0)), sand.count())

    def test_the_covered_walkway_reaches_one(self):
        roof = self.two.find(WALK_ROOF).get_bounding_rects()
        box = roof[0].unionall(roof[1:]).move(-MARGIN, WALK-TOP)
        near = (self.two.origin.y+box.bottom)/ART_SCALE
        self.assertLess(abs(near-self.one.shape.bounds.top), 4)
        ends = [p+self.one.origin for p in self.one.outline[0]]
        left, right = (self.two.origin.x+box.left)/ART_SCALE, (self.two.origin.x+box.right)/ART_SCALE
        self.assertGreater(left, min(p.x for p in ends)/ART_SCALE)
        self.assertLess(right, max(p.x for p in ends)/ART_SCALE+6)

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Nothing beside the walls reaches where a walker's feet can stand."""
        radius = Player.RADIUS*ART_SCALE
        for hall in self.halls:
            reach = pygame.Surface(hall.scene.get_size(), pygame.SRCALPHA)
            ring = [p+(MARGIN, TOP) for p in _rings(hall.shape)[0]]
            pygame.draw.polygon(reach, "white", ring)
            for a, b in zip(ring, ring[1:]+ring[:1]):
                steps = max(1, round(a.distance_to(b)/2))
                for i in range(steps):
                    pygame.draw.circle(reach, "white", a.lerp(b, i/steps), radius)
            allowed = pygame.mask.from_surface(reach)
            for x in range(hall.scene.get_width()):
                column = [y for y in range(hall.scene.get_height()) if hall.scene.get_at((x, y)).a]
                if column:
                    limit = [y for y in range(hall.scene.get_height()) if allowed.get_at((x, y))]
                    self.assertTrue(limit, (hall.shape.name, x))
                    self.assertLessEqual(max(column), max(limit), (hall.shape.name, x))

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        for hall, walls in ((self.one, ((14, 15), (13, 14), (9, 10))),
                            (self.two, ((3, 4), (5, 6), (11, 12), (9, 10)))):
            view = hall.shape.bounds.inflate(70, 110)
            background = self.renderer._region(view)
            ring = hall.outline[0]
            for i, j in walls:
                for t in (.1, .35, .6, .9):
                    with self.subTest(hall=hall.shape.name, wall=i, at=t):
                        a, b = ring[i], ring[j]
                        out = (b-a).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
                        feet = a.lerp(b, t)+out+hall.origin
                        pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                        if self.covered(hall, pos):
                            continue
                        expected = background.copy()
                        expected.blit(scaled, scaled.get_rect(midbottom=(
                            (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                        frame = self.renderer._region(view, pos, walker)
                        self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                         pygame.image.tobytes(expected, "RGB"))

        view = self.two.shape.bounds.inflate(70, 110)
        far = self.two.outline[0][0].lerp(self.two.outline[0][19], .3)+(0, -14)+self.two.origin
        behind = far.x/ART_SCALE, far.y/ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(self.renderer._region(view, behind, walker), "RGB"))

    def covered(self, hall, pos):
        """一館 and the garden trees stand in front of parts of 二館."""
        if hall is self.two and self.one.shape.bounds.inflate(24, 2*HEIGHT).collidepoint(pos):
            return True
        return any(p.kind in {"樹木", "龍柏"} and p.rect.inflate(30, 50).collidepoint(
            pos[0]*ART_SCALE, pos[1]*ART_SCALE) for p in self.renderer.props)

    def test_shifted_and_reversed_paths_render_identically(self):
        for hall in self.halls:
            rings = tuple((ring[3:]+ring[:3])[::-1] for ring in hall.shape.polygons)
            other = replace(hall.shape, polygons=rings)
            self.assertEqual(pygame.image.tobytes(hall.scene, "RGBA"),
                             pygame.image.tobytes(hall.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        for hall in self.halls:
            first, *rest = hall.shape.polygons
            moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(first))
            for ring in (moved, first[:-1]):
                other = replace(hall.shape, polygons=(ring, *rest))
                self.assertEqual(life_science_props(other, _rings(other), hall.footprint), [])
                self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
