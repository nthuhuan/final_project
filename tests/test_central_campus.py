"""The lakes, the general buildings and the courts: dressing that never blocks a way."""
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest import deck_art, ground_art, vegetation_art
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.foot_paths import FootPaths
from nthu_quest.map_manager import BARRIERS, OBSTACLES
from nthu_quest.oloo import RidingMap
from nthu_quest.player import Player
from nthu_quest.tree_species_art import TREE_LAYERS


def mean(image):
    return pygame.transform.average_color(image, consider_alpha=False)[:3]


class CentralCampusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shapes = cls.campus.render_shapes
        cls.by_id = {s.id: s for s in cls.shapes}
        cls.solid = [s for s in cls.shapes if s.kind in OBSTACLES | {BARRIERS} and s.id.startswith("central-")]
        cls.renderer = CampusRenderer(cls.campus)

    def test_new_solids_leave_ways_buildings_and_parking_clear(self):
        ways = {}
        for shape in self.shapes:
            if shape.kind in ("road", "小徑", "階梯", "buildings", "停車位"):
                ways.setdefault(shape.kind, pygame.Mask(self.campus.size)).draw(shape.mask, shape.bounds.topleft)
        self.assertGreater(len(self.solid), 200)
        for shape in self.solid:
            for kind, mask in ways.items():
                self.assertEqual(mask.overlap_area(shape.mask, shape.bounds.topleft), 0, (shape.id, kind))

    def test_new_solids_stay_out_of_every_doorway(self):
        for checkpoint in self.campus.checkpoints.values():
            for shape in self.solid:
                offset = shape.bounds.x-checkpoint.bounds.x, shape.bounds.y-checkpoint.bounds.y
                self.assertIsNone(checkpoint.mask.overlap(shape.mask, offset), (checkpoint.name, shape.id))

    def test_squares_shores_and_the_platform_on_the_lake_can_be_walked(self):
        spots = {"中央道路": (2126, 2680), "親水廣場": (1925, 3060), "水上平台": (1846, 2945), "平台左端": (1826, 2975),
                 "平台右端": (1866, 2975), "一二綜中庭": (2200, 2980), "昆明湖旁紅磚道": (2560, 2990),
                 "三綜停車場": (2350, 3110), "三角林地": (1880, 2900), "紅磚球場": (2280, 2612)}
        region = self.campus.walkable.connected_component(spots["中央道路"])
        for name, spot in spots.items():
            self.assertTrue(region.get_at(spot), name)
            self.assertTrue(any(self.campus.can_stand((spot[0]+dx, spot[1]+dy), Player.RADIUS)
                                for dx in (-3, 0, 3) for dy in (-3, 0, 3)), name)

    def test_shallows_change_the_look_but_not_the_water(self):
        shallows = next(s for s in self.shapes if s.name == ground_art.WETLAND)
        water = pygame.Mask(self.campus.size)
        for shape in self.shapes:
            if shape.kind == "water":
                water.draw(shape.mask, shape.bounds.topleft)
        wet = shallows.mask.overlap_mask(water, (-shallows.bounds.x, -shallows.bounds.y))
        self.assertGreater(wet.count(), 10000)
        walk = pygame.Mask(self.campus.size)
        for shape in self.shapes:
            if shape.kind in ("小徑", "階梯"):
                walk.draw(shape.mask, shape.bounds.topleft)
        wet.erase(walk, (-shallows.bounds.x, -shallows.bounds.y))
        self.assertEqual(self.campus.walkable.overlap_area(wet, shallows.bounds.topleft), 0)

    def test_the_lakes_share_one_blue(self):
        self.assertEqual({s.name for s in self.shapes if s.kind == "water"} & {"成功湖", "昆明湖"}, {"成功湖", "昆明湖"})
        blue = mean(vegetation_art.water_texture(0))
        self.assertGreater(blue[2], blue[1])
        for lake in ("成功湖", "昆明湖"):
            self.assertIs(vegetation_art.water_texture(0, lake), vegetation_art.water_texture(0))
        shown = mean(self.renderer._region(pygame.Rect(1640, 2850, 60, 60)))
        self.assertTrue(all(abs(a-b) < 12 for a, b in zip(shown, blue)), (shown, blue))

    def test_the_lake_walk_and_platform_keep_their_own_decks(self):
        names = {s.name for s in self.shapes if s.kind == "小徑"}
        self.assertLessEqual({deck_art.LAKE_WALK, deck_art.LAKE_STAGE}, names)
        for name in (deck_art.LAKE_WALK, deck_art.LAKE_STAGE):
            self.assertTrue(deck_art.is_deck(next(s for s in self.shapes if s.name == name)))
        concrete = mean(self.renderer._region(pygame.Rect(1682, 2727, 8, 6)))
        timber = mean(self.renderer._region(pygame.Rect(1577, 2880, 6, 8)))    # Boards only, no lake.
        self.assertLess(max(concrete)-min(concrete), 30)
        self.assertGreater(timber[0], timber[2]+20)

    def test_a_wooden_bridge_leads_from_the_junction_to_the_square(self):
        bridge = self.by_id["central-bridge-01"]
        self.assertTrue(deck_art.is_deck(bridge))
        road, start, middle, end, square = map(pygame.Vector2, (
            (2152, 2595.75), (2174.5, 2594.2), (2188.5, 2592.3), (2202.5, 2590.4), (2235, 2598)))
        for radius in (1, Player.RADIUS):
            for a, b in ((road, start), (start, middle), (middle, end), (end, square)):
                self.assertTrue(self.campus.can_move(a, b, radius), (radius, tuple(a)))
                self.assertTrue(self.campus.can_move(b, a, radius), (radius, tuple(b)))
        # The railings and the old fence still keep everyone off the green strip.
        for spot in ((2190, 2612), (2174, 2578)):
            self.assertFalse(self.campus.can_move(middle, spot, 1), spot)
        for kerb, spot in (((2160, 2570), (2174, 2577)), ((2186, 2622), (2196, 2614)), ((2231, 2621), (2216, 2630))):
            self.assertTrue(self.campus.can_stand(kerb, 1), kerb)
            self.assertFalse(self.campus.can_move(kerb, spot, 1), kerb)
        riding = RidingMap(self.campus)
        self.assertTrue(riding.on_route(middle) and riding.can_move(start, end, 1))

    def test_guidance_crosses_the_bridge_to_the_square(self):
        paths = FootPaths.of(self.campus.road_network, self.campus, 1)
        junction = min(paths.samples_near((2145, 2612), 20), key=lambda s: s.point.distance_to((2145, 2612)))
        _, link = paths.approach((2280, 2600)).from_road(junction)
        self.assertEqual(link.projection.path_id, "central-bridge-01")

    def test_no_tree_hides_the_bridge(self):
        bridge = self.by_id["central-bridge-01"]
        deck = bridge.mask.scale((bridge.bounds.w*2, bridge.bounds.h*2))
        area = pygame.Rect(bridge.bounds.x*2, bridge.bounds.y*2, bridge.bounds.w*2, bridge.bounds.h*2)
        cover = pygame.Mask(area.size)
        for prop in self.renderer.visible_props(area):
            if prop.kind == "tree":
                cover.draw(pygame.mask.from_surface(prop.image), (prop.rect.x-area.x, prop.rect.y-area.y))
        self.assertLess(cover.overlap_area(deck, (0, 0)), deck.count()*.1)

    def test_grove_trees_left_the_even_rows(self):
        grove = pygame.Rect(1857, 2885, 190, 160)
        trees = [s for s in self.shapes if s.id.startswith("path232") and grove.contains(s.bounds)]
        self.assertGreater(len(trees), 25)
        self.assertGreaterEqual(sum(s.kind == "榕樹" for s in trees), 15)
        self.assertGreater(len({s.bounds.w for s in trees}), 2)
        lawn = pygame.Rect(1880, 2892, 30, 30)
        self.assertFalse([s.id for s in self.shapes if s.kind in TREE_LAYERS | {"樹木"} and s.bounds.colliderect(lawn)])


if __name__ == "__main__":
    unittest.main()
