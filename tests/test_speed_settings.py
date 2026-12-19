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
from nthu_quest.settings import (
    DEFAULT_MOVE_SPEED, load_move_speed, load_plane_route, load_plane_scale, load_plane_speed,
)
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

    def test_jet_settings_defaults_overrides_and_validation(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            path.write_text("{}", encoding="utf-8")
            self.assertEqual((load_plane_speed(path), load_plane_scale(path)), (120, 1))
            path.write_text('{"plane_speed": 75, "plane_scale": 0.5}', encoding="utf-8")
            self.assertEqual((load_plane_speed(path), load_plane_scale(path)), (75, 0.5))
            for key, load in (("plane_speed", load_plane_speed), ("plane_scale", load_plane_scale)):
                for value in (0, -1, True, "45", None, math.inf, math.nan):
                    path.write_text(json.dumps({key: value}), encoding="utf-8")
                    with self.subTest(key=key, value=value), self.assertRaisesRegex(ValueError, key):
                        load(path)
            for scale in (0.24, 3.01):
                path.write_text(json.dumps({"plane_scale": scale}), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "plane_scale"):
                    load_plane_scale(path)

    def test_plane_route_defaults_and_validation(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            self.assertEqual(load_plane_route(path), ((1, 0.8), (0, 0.2)))
            path.write_text('{"plane_end":[0.5, 0.1]}', encoding="utf-8")
            self.assertEqual(load_plane_route(path), ((1, 0.8), (0.5, 0.1)))
            for key in ("plane_start", "plane_end"):
                for value in ([], None, "left", [0], [1, 0, 1], [True, 0], [0, math.nan],
                              [0, 1.1], [-0.1, 0], ["0", 0.5]):
                    path.write_text(json.dumps({key: value}), encoding="utf-8")
                    with self.subTest(key=key, value=value), self.assertRaisesRegex(ValueError, key):
                        load_plane_route(path)
            path.write_text('{"plane_start":[0, 0.2]}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "plane_start.*plane_end"):
                load_plane_route(path)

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
