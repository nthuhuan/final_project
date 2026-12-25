"""Doors say where they lead instead of the number they carry on the map."""
import os
from pathlib import Path
import re
import sys
from types import SimpleNamespace
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest import scenes as scene_module
from nthu_quest.place_names import DOOR_REACH, HALLS, PLACES, door_label, labelled_door
from nthu_quest.strings import label


def links():
    """Every authored door as (scene, name on the map, scene behind it), in both directions."""
    found = [("campus", f"小吃部{n}", "foodcourt-1f") for n in (1, 2, 3)]
    for name in dir(scene_module):
        if name.endswith("_LINKS"):
            found += [(first[0], first[1], second[0]) for first, second in getattr(scene_module, name)]
    return found + [(there, name, here) for here, name, there in found]


class DoorTests(unittest.TestCase):
    def label(self, here, name, there):
        scenes = SimpleNamespace(portal_links={(here, "door"): (there, "other")})
        return door_label(scenes, here, SimpleNamespace(id="door", name=name))

    def test_every_door_tells_what_it_does_without_a_number_from_the_map(self):
        for here, name, there in links():
            with self.subTest(here=here, there=there):
                text = self.label(here, name, there)
                self.assertRegex(text, "^(進入|離開)")
                self.assertNotEqual(text[2:], name if name[-1].isdigit() else None)
                if name not in ("103", "劉炯朗館125"):
                    self.assertIsNone(re.search(r"\d", text), text)

    def test_going_in_and_out_name_the_same_place(self):
        for here, name, there, going, coming in (
                ("campus", "學習資源中心1", "learning-center-1f", "進入學習資源中心", "離開學習資源中心"),
                ("campus", "第一綜合大樓2", "administration-1f-main", "進入行政大樓", "離開行政大樓"),
                ("learning-center-1f", "圖書館", "library-1f", "進入圖書館", "離開圖書館"),
                ("fengyun-1f", "水木書苑", "fengyun-bookshop", "進入水木書苑", "離開水木書苑"),
                ("li-dorm-1f", "103", "li-dorm-103", "進入 103 寢室", "離開 103 寢室"),
                ("ee-1f", "劉炯朗館125", "ee-125", "進入 125 教室", "離開 125 教室")):
            with self.subTest(name):
                self.assertEqual(self.label(here, name, there), going)
                self.assertEqual(self.label(there, name, here), coming)
        self.assertLessEqual({*HALLS, *HALLS.values()}, set(PLACES))

    def test_lifts_and_counters_keep_their_marker_with_a_readable_name(self):
        scenes = SimpleNamespace(portal_links={})
        for name, shown in (("選擇樓層2", "搭電梯"), ("第二綜合大樓206", "綜二 R206"), ("繳費機2", "自動繳費機"), ("影印機", "影印機")):
            self.assertEqual(label(door_label(scenes, "library-1f", SimpleNamespace(id="x", name=name))), shown)

    def test_only_the_nearest_door_in_reach_speaks(self):
        doors = [SimpleNamespace(center=pygame.Vector2(x, 0), name=str(x)) for x in (0, 30, 200)]
        scenes = SimpleNamespace(checkpoints=doors, player=SimpleNamespace(position=pygame.Vector2(20, 0)))
        self.assertIs(labelled_door(scenes), doors[1])
        scenes.player.position.update(200 + DOOR_REACH + 1, 0)
        self.assertIsNone(labelled_door(scenes))
        self.assertIsNone(labelled_door(SimpleNamespace(checkpoints=[], player=scenes.player)))


if __name__ == "__main__":
    unittest.main()
