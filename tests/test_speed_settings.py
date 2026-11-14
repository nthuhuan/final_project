import json
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame
from nthu_quest.settings import load_move_speed, DEFAULT_MOVE_SPEED
from nthu_quest.player import Player


class SpeedSettingsTests(unittest.TestCase):
    def test_speed_setting_legacy_default_and_validation(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            self.assertEqual(load_move_speed(path), DEFAULT_MOVE_SPEED)
            path.write_text('{"follow_zoom": 5}', encoding="utf-8")
            self.assertEqual(load_move_speed(path), DEFAULT_MOVE_SPEED)
            for value in (0, -1, True, "45", None, math.inf, math.nan):
                path.write_text(json.dumps({"move_speed": value}), encoding="utf-8")
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, "move_speed"):
                    load_move_speed(path)
            path.write_text(json.dumps({"move_speed": 45}), encoding="utf-8-sig")
            self.assertEqual(load_move_speed(path), 45)

    def test_configured_speed_controls_distance_and_sprint(self):
        class OpenMap:
            def can_stand(self, position, radius):
                return True
        for speed in (22.5, 45, 87.75):
            for direction in ((1, 0), (1, 1)):
                for sprint in (False, True):
                    player = Player((0, 0), speed=speed)
                    for _ in range(60):
                        player.move(direction, 1/60, OpenMap(), sprint)
                    self.assertAlmostEqual(player.position.length(), speed*(1.65 if sprint else 1))


if __name__ == "__main__":
    unittest.main()
