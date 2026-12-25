"""The dormitory quarter: groves, courts and car parks that keep every way open."""
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest import ground_art, road_marking_art, street_art
from nthu_quest.art_types import ART_SCALE, RenderShape
from nthu_quest.building_art import building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.flat_roof_art import FlatRoof
from nthu_quest.map_manager import BARRIERS, OBSTACLES
from nthu_quest.player import Player
from nthu_quest.portals import safe_spawn


def mean(image):
    return pygame.transform.average_color(image, consider_alpha=False)[:3]


def roof_colour(props):
    """The mean colour of the pixels that a building shows from above."""
    total, count = [0, 0, 0], 0
    for prop in props:
        if prop.kind != "building-roof":
            continue
        area = pygame.mask.from_surface(prop.image).count()
        color = pygame.transform.average_color(prop.image, consider_alpha=True)
        total = [t+c*area for t, c in zip(total, color)]
        count += area
    return [t/count for t in total]


class DormQuarterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shapes = cls.campus.render_shapes
        cls.buildings = {s.name: s for s in cls.shapes if s.kind == "buildings"}
        cls.solid = [s for s in cls.shapes if s.kind in OBSTACLES | {BARRIERS} and s.id.startswith("dorm-")]
        cls.renderer = CampusRenderer(cls.campus)

    def test_new_solids_leave_ways_buildings_and_parking_clear(self):
        ways = {}
        for shape in self.shapes:
            if shape.kind in ("road", "小徑", "階梯", "buildings", "停車位"):
                ways.setdefault(shape.kind, pygame.Mask(self.campus.size)).draw(shape.mask, shape.bounds.topleft)
        self.assertGreater(len(self.solid), 180)
        for shape in self.solid:
            for kind, mask in ways.items():
                self.assertEqual(mask.overlap_area(shape.mask, shape.bounds.topleft), 0, (shape.id, kind))

    def test_new_solids_stay_out_of_every_doorway(self):
        for checkpoint in self.campus.checkpoints.values():
            for shape in self.solid:
                offset = shape.bounds.x-checkpoint.bounds.x, shape.bounds.y-checkpoint.bounds.y
                self.assertIsNone(checkpoint.mask.overlap(shape.mask, offset), (checkpoint.name, shape.id))

    def test_courts_walks_and_the_new_car_park_can_be_reached(self):
        spots = {"女舍路": (1400, 2658), "信齋步道": (1155, 2600), "信齋步道上段": (1146, 2540), "碩齋停車場": (1052, 2826),
                 "碩齋旁步道": (1119, 2736), "禮齋前草坡": (1262, 2578), "烤肉亭旁": (1338, 2440), "儒齋車道": (1400, 2336),
                 "清齋中庭": (1642, 2264), "清齋新齋廣場": (1780, 2280), "往學齋的路": (1530, 2076), "善齋後方": (1745, 2465),
                 "交誼廳前石階": (1470, 2588), "外環道路": (1970, 2197)}
        region = self.campus.walkable.connected_component(spots["女舍路"])
        for name, spot in spots.items():
            self.assertTrue(region.get_at(spot), name)
            self.assertTrue(any(self.campus.can_stand((spot[0]+dx, spot[1]+dy), Player.RADIUS)
                                for dx in (-3, 0, 3) for dy in (-3, 0, 3)), name)

    def test_the_banyan_walk_replaces_the_bare_paving(self):
        grove = pygame.Rect(1092, 2510, 95, 270)
        trees = [s for s in self.shapes if s.kind in ("榕樹", "樹木", "木麻黃") and grove.contains(s.bounds)]
        self.assertGreater(len(trees), 15)
        self.assertGreaterEqual(sum(s.kind == "榕樹" for s in trees), 5)
        ground = next(s for s in self.shapes if s.name == "樹林地面" and s.bounds.contains(grove.inflate(-40, -80)))
        surface = self.renderer.specials[ground.id]
        x, y = (1126-ground.bounds.x)*ART_SCALE, (2570-ground.bounds.y)*ART_SCALE
        earth = mean(surface.subsurface((x, y, 40, 40)))
        self.assertGreater(earth[0], earth[2]+30, earth)     # Litter and soil, not grey slabs.

    def test_the_barbecue_stands_in_a_clearing(self):
        pavilion = next(s for s in self.shapes if s.name == "烤肉亭")
        prop, = street_art.street_props(pavilion)
        front = [p for p in self.renderer.visible_props(prop.rect) if p.depth > prop.depth and p.kind != "street"]
        hidden = pygame.Mask(prop.rect.size)
        for other in front:
            hidden.draw(pygame.mask.from_surface(other.image), (other.rect.x-prop.rect.x, other.rect.y-prop.rect.y))
        shown = pygame.mask.from_surface(prop.image, 200)
        self.assertLess(shown.overlap_area(hidden, (0, 0)), shown.count()*.35)

    def test_ring_road_stays_visible_between_its_banyans(self):
        rect = pygame.Rect(1890, 2095, 130, 150)
        view = self.renderer._region(rect)
        road = next(s for s in self.shapes if s.kind == "road")
        seen = sum(road.mask.get_at((x-road.bounds.x, y-road.bounds.y)) and
                   view.get_at(((x-rect.x)*ART_SCALE, (y-rect.y)*ART_SCALE))[2] >= view.get_at(((x-rect.x)*ART_SCALE, (y-rect.y)*ART_SCALE))[1]
                   for x in range(rect.x, rect.right, 2) for y in range(rect.y, rect.bottom, 2))
        total = sum(road.mask.get_at((x-road.bounds.x, y-road.bounds.y))
                    for x in range(rect.x, rect.right, 2) for y in range(rect.y, rect.bottom, 2))
        self.assertGreater(seen, total*.4)

    def test_sheds_banks_and_planters_follow_their_strokes(self):
        for name in ("腳踏車棚", "卵石擋土牆", "橘磚花台", "橫木柵欄"):
            shapes = [s for s in self.solid if s.name == name]
            self.assertTrue(shapes, name)
            props = street_art.street_props(shapes[0])
            self.assertGreater(len(props), 2, name)
            bounds = shapes[0].bounds
            for prop in props:
                self.assertTrue(bounds.top-1 <= prop.depth <= bounds.bottom+1, (name, prop.depth))

    def test_lettering_and_dashed_centre_line(self):
        def paint(name, *points):
            image = pygame.Surface((200, 80), pygame.SRCALPHA)
            path = [pygame.Vector2(p) for p in points]
            shape = RenderShape("m", "路面標線", name, pygame.Rect(0, 0, 100, 40), pygame.Mask((100, 40), fill=True),
                                ((path, False),), ())
            road_marking_art.draw_marking(image, shape, (0, 0))
            return image
        text = pygame.mask.from_surface(paint("白漆字", (10, 20), (50, 20)))
        self.assertEqual(len([r for r in text.get_bounding_rects() if r.w > 4]), 8)
        self.assertEqual(pygame.mask.from_surface(paint("白漆字", (10, 20), (10, 20))).count(), 0)
        dashes = paint("黃虛線", (0, 20), (100, 20))
        row = [dashes.get_at((x, 40)).a > 0 for x in range(200)]
        self.assertGreater(sum(a != b for a, b in zip(row, row[1:])), 15)
        self.assertEqual(dashes.get_at((2, 40)), pygame.Color(road_marking_art.YELLOW))

    def test_square_beside_xin_dorm_mixes_red_and_grey_pavers(self):
        tile = ground_art.ground_tile("plaid")
        red = sum(tile.get_at((x, y))[0] > tile.get_at((x, y))[1]+25 for x in range(0, 192, 3) for y in range(0, 192, 3))
        self.assertAlmostEqual(red/64**2, .5, delta=.08)

    def test_roofs_match_the_orthophoto(self):
        """Concrete, moss and whitewash took the place of blue tiles."""
        for name in ("信齋", "禮齋", "仁齋", "實齋", "誠齋", "義齋", "華齋", "水木生活中心"):
            red, _, blue = roof_colour(building_props(self.buildings[name]))
            self.assertGreater(red, blue-6, name)
        self.assertGreater(min(roof_colour(building_props(self.buildings["風雲樓"]))), 165)
        self.assertGreater(min(roof_colour(building_props(self.buildings["學生閱讀活動室"]))), 165)
        red, green, blue = roof_colour(building_props(self.buildings["小吃部"]))
        self.assertGreater(green, max(red, blue))

    def test_round_end_of_fengyun_spans_the_drive_but_not_the_door(self):
        hall = self.buildings["風雲樓"]
        right = hall.bounds.right*ART_SCALE
        beyond = [p for p in building_props(hall) if p.rect.right > right+20]
        self.assertGreater(len(beyond), 15)
        drive = pygame.Vector2(1625, 2675)
        self.assertTrue(self.campus.can_stand(drive, Player.RADIUS))
        door = next(p for p in self.campus.checkpoints.values() if p.name == "風雲樓1")
        actor = pygame.Rect(0, 0, 12, 22)
        actor.midbottom = safe_spawn(self.campus, door, 2)*ART_SCALE
        for prop in beyond:
            self.assertFalse(prop.rect.colliderect(actor) and prop.depth > actor.bottom/ART_SCALE)

    def test_flat_roof_covers_its_mask_and_leaves_it_alone(self):
        from random import Random
        mask = pygame.Mask((80, 60))
        mask.draw(pygame.Mask((60, 40), fill=True), (10, 10))
        before = mask.count()
        deck = FlatRoof(mask.get_size(), (10, 10), (1, 0), Random(1))
        deck.solar(4, 4, 20, 12)
        deck.tank(40, 20)
        deck.awning(30, 2, 20, 8)
        roof = pygame.mask.from_surface(deck.finish(mask))
        self.assertEqual((roof.count(), mask.count()), (before, before))
        self.assertEqual(roof.overlap_area(mask, (0, 0)), before)


if __name__ == "__main__":
    unittest.main()
