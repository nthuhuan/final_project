"""The south campus: overgrown ponds, shaded roads, car parks and the cleared hillside."""
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest import deck_art, ground_art, street_art, vegetation_art
from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import building_props
from nthu_quest.campus_renderer import BAYS, CampusRenderer
from nthu_quest.map_manager import BARRIERS, MARKINGS, OBSTACLES
from nthu_quest.player import Player
from nthu_quest.tree_species_art import TREE_LAYERS


BOARDWALK = "奕園木棧道"


def mean(image):
    return pygame.transform.average_color(image, consider_alpha=False)[:3]


class SouthCampusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shapes = cls.campus.render_shapes
        cls.solid = [s for s in cls.shapes if s.kind in (OBSTACLES | {BARRIERS})-{"water", "山壁"}
                     and s.id.startswith("south-")]
        cls.renderer = CampusRenderer(cls.campus)

    def named(self, name, kind=None):
        return [s for s in self.shapes if s.name == name and kind in (None, s.kind)]

    def test_new_solids_leave_ways_buildings_and_parking_clear(self):
        ways = {}
        for shape in self.shapes:
            if shape.kind in ("road", "小徑", "階梯", "buildings", "停車位"):
                ways.setdefault(shape.kind, pygame.Mask(self.campus.size)).draw(shape.mask, shape.bounds.topleft)
        self.assertGreater(len(self.solid), 500)
        for shape in self.solid:
            for kind, mask in ways.items():
                self.assertEqual(mask.overlap_area(shape.mask, shape.bounds.topleft), 0, (shape.id, kind))

    def test_new_solids_stay_out_of_every_doorway(self):
        for checkpoint in self.campus.checkpoints.values():
            for shape in self.solid:
                offset = shape.bounds.x-checkpoint.bounds.x, shape.bounds.y-checkpoint.bounds.y
                self.assertIsNone(checkpoint.mask.overlap(shape.mask, offset), (checkpoint.name, shape.id))

    def test_groves_walks_and_car_parks_can_be_reached(self):
        spots = {"南校門": (1804, 510), "環路": (1700, 667), "大草坪": (1860, 780), "奕園步道": (1580, 1348),
                 "奕園木棧道": (1636, 1110), "棧道盡頭": (1669, 1164), "櫻花林": (1857, 990), "奕園停車場": (1500, 1470),
                 "工科新館後草地": (1690, 1450), "生科停車場": (1800, 1600), "荷塘旁": (1700, 1920), "工科館前草地": (2100, 1720),
                 "李存敏館下方停車場": (1960, 2045), "相思湖旁": (2290, 1775), "女舍": (2170, 2200), "整地中的山坡": (2330, 700),
                 "梅園": (2443, 2220)}
        region = self.campus.walkable.connected_component(spots["環路"])
        for name, spot in spots.items():
            self.assertTrue(region.get_at(spot), name)
            self.assertTrue(any(self.campus.can_stand((spot[0]+dx, spot[1]+dy), Player.RADIUS)
                                for dx in (-4, 0, 4) for dy in (-4, 0, 4)), name)

    def test_boardwalk_crosses_the_pond_and_joins_the_network(self):
        walk, = self.named(BOARDWALK, "小徑")
        self.assertTrue(deck_art.is_deck(walk))
        pond, = self.named("奕園生態池", "water")
        over = walk.mask.overlap_area(pond.mask, (pond.bounds.x-walk.bounds.x, pond.bounds.y-walk.bounds.y))
        self.assertGreater(over, walk.mask.count()*.4)
        rails = pygame.Mask(self.campus.size)
        for rail in self.named("奕園木欄杆"):
            rails.draw(rail.mask, rail.bounds.topleft)
        for x, y in ((1580, 1085), (1600, 1084)):        # Railed on both sides above the water.
            self.assertTrue(any(rails.get_at((x, y-d)) for d in range(8, 16)), (x, y))
            self.assertTrue(any(rails.get_at((x, y+d)) for d in range(8, 16)), (x, y))
        network = self.campus.road_network
        route = network.shortest_route(network.project((1384, 1450)), network.project((1669, 1168), target=True))
        self.assertIsNotNone(route)
        self.assertLess(pygame.Vector2(route.points[-1]).distance_to((1669, 1168)), 12)
        for point in route.points:                       # Nothing stands on the walk itself.
            self.assertTrue(self.campus.can_stand(point, Player.RADIUS), tuple(point))

    def test_the_ponds_are_overgrown(self):
        """奕園 is a meadow with a few pools; 荷塘 lies under duckweed and lotus."""
        for name, least, most in ((ground_art.MARSH, .02, .25), (ground_art.LOTUS, .05, .60)):
            cover, = self.named(name, "特別渲染")
            image = self.renderer.specials[cover.id]
            pond = cover.mask.scale(image.get_size())
            open_water = pond.count()-pygame.mask.from_surface(image, 127).overlap_area(pond, (0, 0))
            self.assertTrue(least < open_water/pond.count() < most, (name, open_water/pond.count()))
        for spot in ((1640, 1300), (1790, 1985)):
            self.assertFalse(self.campus.walkable.get_at(spot))
            red, green, blue = mean(self.renderer._region(pygame.Rect(spot[0]-20, spot[1]-20, 40, 40)))
            self.assertGreater(green, max(red, blue)+15)

    def test_only_the_lotus_pond_has_water_of_its_own(self):
        for lake in ("相思湖", "靜齋旁水塘", "奕園生態池"):
            self.assertTrue(self.named(lake, "water"), lake)
            self.assertIs(vegetation_art.water_texture(0, lake), vegetation_art.water_texture(0), lake)
        self.assertTrue(self.named("荷塘", "water"))
        red, green, blue = mean(vegetation_art.water_texture(0, "荷塘"))
        self.assertGreater(green, max(red, blue))

    def test_bare_soil_never_hides_a_road(self):
        roads = pygame.Mask(self.campus.size)
        for shape in self.shapes:
            if shape.kind == "road":
                roads.draw(shape.mask, shape.bounds.topleft)
        cleared = self.named("裸土地面")+self.named("黑網整地")
        self.assertGreater(sum(s.mask.count() for s in cleared), 90000)
        for shape in cleared:
            self.assertLess(roads.overlap_area(shape.mask, shape.bounds.topleft), shape.mask.count()*.01, shape.id)
        soil, net = (mean(ground_art.ground_tile(kind)) for kind in ("earth", "netting"))
        self.assertGreater(soil[0], soil[2]+60)
        self.assertLess(sum(net), 300)

    def test_cherries_stand_in_an_orchard_one_can_stroll_through(self):
        trees = [s for s in self.shapes if s.kind == "櫻花樹" and pygame.Rect(1760, 870, 200, 210).contains(s.bounds)]
        self.assertEqual(len(trees), 67)
        self.assertEqual(sum(s.id.startswith("path232") for s in trees), 60)  # The others were planted later.
        # Trees grow in groups. The lanes between them lead from the meadow right up to most trunks.
        step, area = 2, pygame.Rect(1750, 860, 220, 230)
        start = 1890, 875
        reached, border = {start}, [start]
        while border:
            x, y = border.pop()
            for spot in ((x+step, y), (x-step, y), (x, y+step), (x, y-step)):
                if spot not in reached and area.collidepoint(spot) and self.campus.can_stand(spot, Player.RADIUS):
                    reached.add(spot)
                    border.append(spot)
        close = [tree for tree in trees
                 if any(pygame.Vector2(tree.bounds.center).distance_to(spot) <= 14 for spot in reached)]
        self.assertGreater(len(close), 50)

    def test_the_wood_mixes_species_and_keeps_every_old_tree(self):
        wood = pygame.Rect(1338, 680, 620, 880)
        old = [s for s in self.shapes if s.id.startswith("path232") and s.kind != "櫻花樹" and wood.contains(s.bounds)]
        self.assertGreater(len(old), 220)
        kinds = {s.kind for s in old}
        self.assertLessEqual({"樹木", "榕樹", "木麻黃", "松樹"}, kinds)
        self.assertGreater(sum(s.kind == "榕樹" for s in old), 40)
        planted = [s for s in self.shapes if s.id.startswith("south-") and s.kind in TREE_LAYERS | {"樹木", "龍柏"}]
        self.assertGreater(len(planted), 400)

    def test_car_park_of_the_garden_is_laid_in_brick(self):
        bays = self.named("紅磚車格", "停車位")
        self.assertGreater(len(bays), 30)
        self.assertEqual(BAYS["紅磚車格"], "brick")
        bay = min(bays, key=lambda s: s.bounds.x)
        red, green, blue = mean(self.renderer._region(bay.bounds))
        self.assertGreater(red, green+25)
        self.assertGreater(red, blue+25)

    def test_ring_road_is_marked_and_shaded(self):
        ring = pygame.Rect(1300, 640, 830, 1450)
        marks = [s for s in self.shapes if s.kind == MARKINGS and s.id.startswith("south-") and ring.colliderect(s.bounds)]
        self.assertLessEqual({"黃虛線", "雙黃線", "白實線", "斑馬線", "減速標線"}, {s.name for s in marks})
        avenue = [s for s in self.shapes if s.kind == "樹木" and s.id.startswith("south-")
                  and pygame.Rect(2010, 740, 140, 240).contains(s.bounds)]
        self.assertGreater(len(avenue), 12)

    def test_three_buildings_keep_their_chosen_places(self):
        """The plant above its lane and the museum by the lake's car park; 駐警隊 stays across the road from its car park."""
        ways = pygame.Mask(self.campus.size)
        for shape in self.shapes:
            if shape.kind in ("road", "小徑"):
                ways.draw(shape.mask, shape.bounds.topleft)
        for name, spot in (("駐警隊", (2110, 2113)), ("廢水處理場", (1427, 1360)), ("王默人周安儀文學館", (2234, 1696))):
            hall, = self.named(name, "buildings")
            self.assertLess(pygame.Vector2(hall.bounds.center).distance_to(spot), 8, name)
            self.assertEqual(ways.overlap_area(hall.mask, hall.bounds.topleft), 0, name)
            self.assertEqual(self.campus.construction_mask.overlap_area(hall.mask, hall.bounds.topleft), 0, name)
        door = next(c for c in self.campus.checkpoints.values() if c.name == "駐警隊")
        office, = self.named("駐警隊", "buildings")
        self.assertTrue(office.bounds.inflate(16, 16).collidepoint(door.center))
        region = self.campus.walkable.connected_component((1700, 667))
        self.assertTrue(region.get_at((round(door.center[0]), round(door.center[1]))))
        self.assertTrue(region.get_at((1430, 1393)))         # The plant's lane is open again.
        trail = next(s for s in self.shapes if s.id == "path111")
        for point in trail.lines[0][0][-3:]:
            self.assertTrue(self.campus.can_stand(point, Player.RADIUS), point)

    def test_new_furniture_is_drawn_from_its_name(self):
        for name in ("南門警衛亭", "南門校名牆", "葉子雕塑", "棋譜碑", "奕園石標", "荷塘告示牌", "湖區路線圖", "高桿路燈",
                     "梅園涼亭", "石門柱", "水泥長椅", "土地公廟"):
            found = self.named(name, BARRIERS)
            self.assertTrue(found, name)
            prop, = street_art.street_props(found[0])
            self.assertEqual(prop.kind, "street")
            self.assertTrue(found[0].bounds.top-1 <= prop.depth <= found[0].bounds.bottom+1, name)
            art = pygame.mask.from_surface(prop.image).get_bounding_rects()
            self.assertLess(max(r.right for r in art)-min(r.left for r in art), prop.image.get_width(), name)
            self.assertGreater(min(r.top for r in art), 0, name)
        for name in ("奕園木欄杆", "綠鐵欄杆", "湖畔石樁", "杜鵑叢", "施工護欄"):
            found = self.named(name, BARRIERS)
            self.assertTrue(found, name)
            longest = max(found, key=lambda s: max(s.bounds.size))
            props = street_art.street_props(longest)
            self.assertGreater(len(props), 1, name)
            for prop in props:
                self.assertTrue(longest.bounds.top-1 <= prop.depth <= longest.bounds.bottom+1, name)

    def test_humanities_roofs_are_weathered_concrete(self):
        college, = self.named("人文社會學院", "buildings")
        total, count = [0, 0, 0], 0
        top = college.bounds.h*ART_SCALE*.35                 # The wings at the back, seen from above.
        for prop in building_props(college):
            if prop.kind == "building-roof" and prop.rect.y < college.bounds.y*ART_SCALE+top:
                area = pygame.mask.from_surface(prop.image).count()
                color = pygame.transform.average_color(prop.image, consider_alpha=True)
                total = [t+c*area for t, c in zip(total, color)]
                count += area
        self.assertGreater(count, 0)
        self.assertGreater(total[0]/count, total[2]/count+4)


if __name__ == "__main__":
    unittest.main()
