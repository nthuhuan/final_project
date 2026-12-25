"""The sports fields and the western yard: real places, and every way still open."""
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest import deck_art, ground_art, road_marking_art, sports_art, stadium_art, street_art
from nthu_quest.art_types import ART_SCALE, RenderShape
from nthu_quest.map_manager import BARRIERS, OBSTACLES
from nthu_quest.player import Player
from nthu_quest.special_art import special_ground, special_props


def mean(image):
    return pygame.transform.average_color(image, consider_alpha=False)[:3]


def barrier(name, *points, width=2):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    bounds = pygame.Rect(min(xs)-width, min(ys)-width, max(xs)-min(xs)+2*width, max(ys)-min(ys)+2*width)
    return RenderShape("test-"+name, BARRIERS, name, bounds, pygame.Mask(bounds.size, fill=True), ((list(points), False),))


class SportsQuarterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shapes = cls.campus.render_shapes
        cls.solid = [s for s in cls.shapes if s.kind in OBSTACLES | {BARRIERS} and s.id.startswith("west-")]
        cls.fields = {s.name: s for s in cls.shapes if s.name in sports_art.FIELDS}

    def test_new_solids_leave_ways_buildings_and_parking_clear(self):
        ways = {}
        for shape in self.shapes:
            if shape.kind in ("road", "小徑", "階梯", "buildings", "停車位"):
                ways.setdefault(shape.kind, pygame.Mask(self.campus.size)).draw(shape.mask, shape.bounds.topleft)
        self.assertGreater(len(self.solid), 300)
        for shape in self.solid:
            for kind, mask in ways.items():
                self.assertEqual(mask.overlap_area(shape.mask, shape.bounds.topleft), 0, (shape.id, shape.name, kind))

    def test_new_solids_stay_out_of_every_doorway(self):
        for checkpoint in self.campus.checkpoints.values():
            for shape in self.solid:
                offset = shape.bounds.x-checkpoint.bounds.x, shape.bounds.y-checkpoint.bounds.y
                self.assertIsNone(checkpoint.mask.overlap(shape.mask, offset), (checkpoint.name, shape.id))

    def test_fields_yards_and_car_parks_can_be_reached(self):
        spots = {"球場前道路": (2541, 2529), "排球場": (2560, 2380), "排球場停車場": (2600, 2482), "看台前": (2760, 2546),
                 "司令台旁出入口": (2706, 2495), "跑道": (2684, 2430), "操場草皮": (2784, 2380), "棒球場內野": (2930, 2800),
                 "棒球場外野": (2940, 2680), "外野左側": (2800, 2700), "校友體育館前道路": (2984, 2527), "本壘": (2930, 2875), "網球場": (3160, 2776), "紅色網球場": (3222, 2826),
                 "網球場旁步道": (3240, 2741), "網球場旁停車場": (3268, 2850), "材料科技館前草坪": (2720, 3112),
                 "材料實驗室旁停車場": (2985, 3040), "西院中央綠地": (3190, 3084), "西院停車場": (3272, 3098),
                 "水源街口": (3400, 3168), "二招停車場": (2960, 3152)}
        region = self.campus.walkable.connected_component(spots["球場前道路"])
        for name, spot in spots.items():
            self.assertTrue(region.get_at(spot), name)
            self.assertTrue(any(self.campus.can_stand((spot[0]+dx, spot[1]+dy), Player.RADIUS)
                                for dx in (-3, 0, 3) for dy in (-3, 0, 3)), name)

    def test_the_track_measures_four_hundred_metres(self):
        """One world unit is about .426 metres; the outer kerb is 176 by 92 metres."""
        track = self.fields["操場"]
        points = [pygame.Vector2(p) for p in track.polygons[0]]
        axis = pygame.Vector2(1, 0).rotate(50)
        along, across = ([p.dot(a) for p in points] for a in (axis, axis.rotate(90)))
        self.assertAlmostEqual((max(along)-min(along))*.426, 176, delta=3)
        self.assertAlmostEqual((max(across)-min(across))*.426, 92, delta=2)
        self.assertTrue(track.mask.get_at((2784-track.bounds.x, 2380-track.bounds.y)))

    def test_fields_show_the_surfaces_of_the_orthophoto(self):
        def at(name, x, y):
            shape = self.fields[name]
            art = special_ground(shape)
            u, v = (x-shape.bounds.x)*ART_SCALE, (y-shape.bounds.y)*ART_SCALE
            return mean(art.subsurface((u, v, 16, 16)))
        red, green, blue = at("棒球場", 2925, 2796)
        self.assertGreater(red, green+45)                   # A clay infield near the lower corner ...
        red, green, blue = at("棒球場", 2935, 2680)
        self.assertGreater(green, red+20)                   # ... and turf beyond it.
        red, green, blue = at("網球場", 3176, 2728)
        self.assertGreater(blue, red+40)
        red, green, blue = at("排球場", 2512, 2396)
        self.assertGreater(green, red+30)
        red, green, blue = at("操場", 2700, 2262)
        self.assertGreater(red, green+40)                   # The apron behind the goal.
        self.assertEqual(set(self.fields), sports_art.FIELDS-{"田徑場"})

    def test_a_field_moves_as_a_whole(self):
        shape = self.fields["網球場"]
        shift = 40, 26
        moved = RenderShape(shape.id, shape.kind, shape.name, shape.bounds.move(shift), shape.mask, (),
                            tuple(tuple((x+shift[0], y+shift[1]) for x, y in ring) for ring in shape.polygons))
        first, second = special_ground(shape), special_ground(moved)
        self.assertEqual(pygame.image.tobytes(first, "RGBA"), pygame.image.tobytes(second, "RGBA"))
        for a, b in zip(special_props(shape), special_props(moved)):
            self.assertEqual((b.rect.x-a.rect.x, b.rect.y-a.rect.y), (shift[0]*ART_SCALE, shift[1]*ART_SCALE))

    def test_nets_and_goals_stand_on_their_courts(self):
        for name, least in (("排球場", 6), ("網球場", 4), ("紅色網球場", 1), ("操場", 6)):
            shape = self.fields[name]
            props = special_props(shape)
            self.assertGreaterEqual(len(props), least, name)
            for prop in props:
                self.assertTrue(shape.bounds.top <= prop.depth <= shape.bounds.bottom, name)
                self.assertTrue(shape.bounds.left*ART_SCALE-8 <= prop.rect.centerx <= shape.bounds.right*ART_SCALE+8, name)

    def test_long_stands_are_cut_into_sorted_slices(self):
        for name in stadium_art.LONG:
            shape = barrier(name, (100, 100), (160, 172))
            props = street_art.street_props(shape)
            self.assertGreater(len(props), 20, name)
            self.assertEqual({p.occluder_id for p in props}, {("street", shape.id)})
            self.assertTrue(all(p.rect.w == stadium_art.SLICE for p in props))
            left = [p.rect.x for p in props]
            self.assertEqual(left, sorted(set(left)))
            backwards = street_art.street_props(barrier(name, (160, 172), (100, 100)))
            self.assertEqual([p.depth for p in props], [p.depth for p in backwards])

    def test_the_player_hides_behind_the_stand_but_not_before_it(self):
        stand = barrier("看台", (100, 100), (160, 172))
        middle = next(p for p in street_art.street_props(stand) if p.rect.x <= 130*ART_SCALE < p.rect.right)
        lane, track = 136+12, 136-12
        self.assertLess(middle.depth, lane)
        self.assertGreater(middle.depth, track)

    def test_fences_let_the_ground_shine_through(self):
        for name in stadium_art.FENCES:
            props = street_art.street_props(barrier(name, (10, 60), (70, 60)))
            self.assertGreater(len(props), 5, name)
            image = props[2].image
            seen = [image.get_at((x, y)).a for x in range(4, image.get_width()-4) for y in range(4, image.get_height()-6)]
            self.assertGreater(sum(0 < a < 200 for a in seen), sum(a >= 200 for a in seen), name)

    def test_a_seamless_walk_keeps_the_paving_below_it(self):
        walks = [s for s in self.shapes if s.kind == "小徑" and s.name == deck_art.SEAMLESS]
        self.assertEqual({s.id for s in walks}, {"path108", "path109", "path110"})
        for walk in walks:
            self.assertTrue(deck_art.is_deck(walk))
            self.assertEqual(pygame.mask.from_surface(deck_art.deck_image(walk)).count(), 0)

    def test_walks_still_meet_the_roads(self):
        walks = {s.id: s.lines[0][0] for s in self.shapes if s.id in ("path108", "path109", "path110")}
        close = lambda a, b: pygame.Vector2(a).distance_to(b) < .5
        self.assertTrue(close(walks["path109"][-1], walks["path110"][0]))
        self.assertTrue(any(close(walks["path108"][-1], p) for p in walks["path110"]))
        self.assertTrue(close(walks["path108"][0], (2593.4625, 2590.094)))
        self.assertTrue(close(walks["path109"][0], (2540.76275, 2528.8025)))

    def test_the_road_to_the_gymnasium_lies_where_the_orthophoto_shows_it(self):
        """Middle of the road, read off the NLSC orthophoto in world coordinates."""
        road = next(s for s in self.shapes if s.kind == "road")
        on_road = lambda x, y: road.mask.get_at((round(x)-road.bounds.x, round(y)-road.bounds.y))
        for x, y in ((2740, 2695), (2789, 2662), (2836, 2629), (2893, 2590), (2936, 2558), (2984, 2527)):
            self.assertTrue(on_road(x, y), (x, y))
        for x, y in ((2770, 2734), (2850, 2664), (2930, 2598)):         # Where it used to run.
            self.assertFalse(on_road(x, y), (x, y))
        edges = [e for e in self.campus.road_network.edges if e.path_id == "road-mid-086"]
        self.assertGreater(len(edges), 5)
        for edge in edges:
            for point in edge.points[:-1]:
                if point.x < 3020:                                      # The last stretch joins the walk behind the hall.
                    self.assertTrue(on_road(*point), tuple(point))

    def test_the_moved_junction_joins_the_main_road_and_the_walk_behind_the_hall(self):
        anchors = {}
        for edge in self.campus.road_network.edges:
            anchors.setdefault(edge.path_id, set()).update((edge.start, edge.end))
        self.assertTrue(anchors["road-mid-086"] & anchors["road-mid-073"])
        self.assertTrue(anchors["road-mid-086"] & anchors["path102"])
        self.assertTrue(anchors["road-mid-073"] & anchors["road-mid-082"])

    def test_both_foul_lines_end_at_the_corners_of_the_outfield(self):
        field = self.fields["棒球場"]
        plate = pygame.Vector2(field.bounds.w, field.bounds.h)/2+sports_art.PLATE+field.bounds.topleft
        self.assertLess(plate.distance_to((2930, 2868)), 3)             # The plate of the orthophoto.
        for direction in ((-1, -1), (1, -1)):
            corner = plate+pygame.Vector2(direction).normalize()*212
            self.assertTrue(field.mask.get_at((round(corner.x)-field.bounds.x, round(corner.y)-field.bounds.y)), tuple(corner))
            self.assertGreater(plate.distance_to(corner)*.426, 88)      # Metres down the line.

    def test_arrows_point_along_their_line(self):
        def paint(*points):
            image = pygame.Surface((120, 80), pygame.SRCALPHA)
            road_marking_art.draw_marking(image, RenderShape("m", "路面標線", "白箭頭", pygame.Rect(0, 0, 60, 40),
                                                             pygame.Mask((60, 40), fill=True), ((list(points), False),)), (0, 0))
            return pygame.mask.from_surface(image)
        right = paint((10, 20), (30, 20))
        self.assertGreater(right.centroid()[0], 38)
        self.assertEqual(paint((10, 20), (10, 20)).count(), 0)

    def test_granite_apron_is_pale_and_neutral(self):
        red, green, blue = mean(ground_art.ground_tile("granite"))
        self.assertLess(max(red, green, blue)-min(red, green, blue), 20)
        self.assertGreater(red, 140)


if __name__ == "__main__":
    unittest.main()
