"""The gate, the great lawn and their surroundings: dressing that never blocks a way."""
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
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.map_manager import BARRIERS, MARKINGS, OBSTACLES
from nthu_quest.player import Player
from nthu_quest.special_art import special_ground
from nthu_quest.tree_species_art import TREE_LAYERS


def line(name, *points, closed=False, width=2):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    bounds = pygame.Rect(min(xs)-width, min(ys)-width, max(xs)-min(xs)+2*width, max(ys)-min(ys)+2*width)
    return RenderShape("test-"+name, BARRIERS, name, bounds, pygame.Mask(bounds.size, fill=True),
                       ((list(points), closed),))


def coloured(image, color, spread=12):
    return pygame.mask.from_threshold(image, pygame.Color(color), (spread, spread, spread, 255)).count()


class NorthCampusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shapes = cls.campus.render_shapes
        cls.added = [s for s in cls.shapes if s.id.startswith("north-")]
        cls.solid = [s for s in cls.shapes if s.kind in OBSTACLES | {BARRIERS}
                     and (s.id.startswith("north-") or s.kind in TREE_LAYERS)]
        cls.renderer = CampusRenderer(cls.campus)

    def test_new_solids_leave_roads_paths_stairs_and_buildings_clear(self):
        ways = {}
        for shape in self.shapes:
            if shape.kind in ("road", "小徑", "階梯", "buildings"):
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

    def test_the_gate_the_plaza_and_the_groves_can_be_walked(self):
        walkable = self.campus.walkable
        spots = {"大門進": (1840, 3850), "大門出": (1878, 3850), "中央大道": (1848, 3500), "大草坪": (1935, 3450),
                 "化工館廣場": (2090, 3537), "機車停車場": (2110, 3805), "左側石板廣場": (1660, 3825),
                 "綜四後側小徑": (1612, 3600), "湖邊停車場": (1720, 3250), "竹屋前": (2338, 3470)}
        region = walkable.connected_component(spots["中央大道"])
        for name, spot in spots.items():
            self.assertTrue(region.get_at(spot), name)
            self.assertTrue(any(self.campus.can_stand((spot[0]+dx, spot[1]+dy), Player.RADIUS)
                                for dx in (-3, 0, 3) for dy in (-3, 0, 3)), name)

    def test_every_added_name_has_its_own_artwork(self):
        added = [s for s in self.shapes if s.id.startswith(("north-", "central-", "dorm-", "south-", "west-")) or s.name in street_art.NAMES]
        for shape in added:
            if shape.kind == BARRIERS:
                self.assertIn(shape.name, street_art.NAMES)
                self.assertTrue(street_art.street_props(shape), shape.id)
            elif shape.kind == "特別渲染":
                self.assertIn(shape.name, ground_art.GROUNDS)
                self.assertGreater(pygame.mask.from_surface(special_ground(shape)).count(), 0, shape.id)
        self.assertEqual({s.name for s in added if s.kind == BARRIERS}, street_art.NAMES)
        self.assertEqual({s.name for s in added if s.kind == "特別渲染"}, ground_art.GROUNDS)
        self.assertEqual({s.name for s in self.shapes if s.kind == MARKINGS},
                         {"斑馬線", "黃網線", "雙黃線", "紅線", "停止線", "白虛線", "減速標線", "機車格", "廣場白線",
                          "黃虛線", "白實線", "白漆字", "白箭頭"})

    def test_unknown_barriers_keep_the_wooden_fence(self):
        self.assertEqual(street_art.street_props(line("路障", (10, 10), (40, 10))), [])
        self.assertEqual(street_art.street_props(RenderShape("x", BARRIERS, "旗桿", pygame.Rect(0, 0, 4, 4),
                                                             pygame.Mask((4, 4), fill=True))), [])

    def test_single_objects_stand_on_their_stroke(self):
        for name in street_art.OBJECTS:
            shape = line(name, (100, 100), (101, 100))
            prop, = street_art.street_props(shape)
            self.assertAlmostEqual(prop.rect.centerx/ART_SCALE, shape.bounds.centerx, delta=1, msg=name)
            foot = max(r.bottom for r in pygame.mask.from_surface(prop.image, 200).get_bounding_rects())
            self.assertAlmostEqual((prop.rect.top+foot)/ART_SCALE, prop.depth, delta=2, msg=name)

    def test_the_shed_fades_as_one_and_sorts_by_rows(self):
        shed = next(s for s in self.added if s.name == "機車棚")
        props = street_art.street_props(shed)
        self.assertEqual(len({p.occluder_id for p in props}), 1)
        self.assertEqual([p.depth for p in props], sorted(p.depth for p in props))
        self.assertGreater(props[-1].depth-props[0].depth, 20)

    def test_paint_appears_on_the_finished_road(self):
        image = self.renderer._region(pygame.Rect(1826, 3868, 68, 24))
        self.assertGreater(coloured(image, road_marking_art.WHITE), 300)
        image = self.renderer._region(pygame.Rect(2101, 3594, 30, 20))
        self.assertGreater(coloured(image, road_marking_art.YELLOW), 100)

    def test_marking_patterns(self):
        def paint(name, *points, closed=False):
            image = pygame.Surface((200, 120), pygame.SRCALPHA)
            road_marking_art.draw_marking(image, line(name, *points, closed=closed), (0, 0))
            return image
        crossing = paint("斑馬線", (10, 30), (60, 30))
        row = [crossing.get_at((x, 60)).a > 0 for x in range(20, 120)]
        self.assertGreater(sum(a != b for a, b in zip(row, row[1:])), 20)   # Bars and gaps alternate.
        box = paint("黃網線", (20, 10), (70, 10), (70, 50), (20, 50), closed=True)
        self.assertEqual(box.get_at((10, 60)).a, 0)
        self.assertGreater(coloured(box.subsurface((44, 24, 92, 72)), road_marking_art.YELLOW), 300)
        double = paint("雙黃線", (10, 30), (90, 30))
        self.assertEqual([double.get_at((100, y)).a > 0 for y in (59, 60, 61)], [True, False, True])
        self.assertEqual(coloured(paint("斑馬線", (10, 30), (10, 30)), road_marking_art.WHITE), 0)

    def test_grass_pavers_replace_asphalt_under_the_lakeside_bays(self):
        bays = [s for s in self.shapes if s.kind == "停車位" and s.name == "植草磚車格"]
        self.assertEqual(len(bays), 49)                      # Four of them beside the tanks of 儒齋.
        self.assertTrue(all(tile in ground_art.TILES for name, tile in ground_art.SURFACES.items() if tile not in ("road", "lawn")))
        for kind in ground_art.TILES:
            tile = ground_art.ground_tile(kind)
            self.assertEqual(tile.get_size(), (ground_art.SIZE,)*2)


if __name__ == "__main__":
    unittest.main()
