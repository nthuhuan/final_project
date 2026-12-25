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
    DEFAULT_MOVE_SPEED, DEFAULT_RED_LIGHT_SECONDS, DEFAULT_WIND_STRENGTH, OlooMotion, load_dialogue_chars_per_second,
    load_move_speed,
    load_oloo_motion, load_oloo_off_road_decel_seconds,
    load_plane_route, load_plane_scale, load_plane_speed, load_real_seconds_per_game_minute,
    load_red_light_seconds, load_sprint_multiplier, load_wind_strength,
)
from nthu_quest.player import Player


class SpeedSettingsTests(unittest.TestCase):
    def test_dialogue_speed_default_override_and_validation(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "map-settings.json"
            self.assertEqual(load_dialogue_chars_per_second(path), 20)
            path.write_text('{"dialogue_chars_per_second": 12.5}', encoding="utf-8")
            self.assertEqual(load_dialogue_chars_per_second(path), 12.5)
            for value in (0, -1, True, "8", None, math.inf, math.nan):
                path.write_text(json.dumps({"dialogue_chars_per_second": value}), encoding="utf-8")
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, "dialogue_chars_per_second"):
                    load_dialogue_chars_per_second(path)

    def test_game_clock_default_override_and_validation(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "map-settings.json"
            self.assertEqual(load_real_seconds_per_game_minute(path), 8)
            path.write_text("{}", encoding="utf-8")
            self.assertEqual(load_real_seconds_per_game_minute(path), 8)
            path.write_text('{"real_seconds_per_game_minute": 2.5}', encoding="utf-8")
            self.assertEqual(load_real_seconds_per_game_minute(path), 2.5)
            for value in (0, -1, True, "8", None, math.inf, math.nan):
                path.write_text(json.dumps({"real_seconds_per_game_minute": value}), encoding="utf-8")
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, "real_seconds_per_game_minute"):
                    load_real_seconds_per_game_minute(path)

    def test_oloo_motion_defaults_independent_overrides_and_validation(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "map-settings.json"
            self.assertEqual(load_oloo_motion(path), OlooMotion())
            path.write_text('{"oloo_brake_strength":2.5}', encoding="utf-8-sig")
            self.assertEqual(load_oloo_motion(path), OlooMotion(brake_strength=2.5))
            values = {"oloo_acceleration_strength": 2, "oloo_coast_strength": .3,
                      "oloo_brake_strength": 1.5, "oloo_top_speed_multiplier": 4, "oloo_turn_strength": .5}
            path.write_text(json.dumps({**values, "oloo_road_assist": 0}), encoding="utf-8")
            self.assertEqual(load_oloo_motion(path), OlooMotion(2, .3, 1.5, 4, .5, 0))
            for value in (-.1, 1.1, True, "1", None, math.inf, math.nan):
                path.write_text(json.dumps({"oloo_road_assist": value}), encoding="utf-8")
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, "oloo_road_assist"):
                    load_oloo_motion(path)
            for key in values:
                for value in (0, -1, True, "1", None, math.inf, math.nan):
                    path.write_text(json.dumps({key: value}), encoding="utf-8")
                    with self.subTest(key=key, value=value), self.assertRaisesRegex(ValueError, key):
                        load_oloo_motion(path)
            path.write_text('{"oloo_top_speed_multiplier":0.9}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "oloo_top_speed_multiplier"):
                load_oloo_motion(path)

    def test_oloo_off_road_deceleration_settings(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "map-settings.json"
            self.assertEqual(load_oloo_off_road_decel_seconds(path), .7)
            path.write_text("{}", encoding="utf-8")
            self.assertEqual(load_oloo_off_road_decel_seconds(path), .7)
            path.write_text('{"oloo_off_road_decel_seconds": 1.4}', encoding="utf-8-sig")
            self.assertEqual(load_oloo_off_road_decel_seconds(path), 1.4)
            for value in (0, -1, True, "1", None, math.inf, math.nan):
                path.write_text(json.dumps({"oloo_off_road_decel_seconds": value}), encoding="utf-8")
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, "oloo_off_road_decel_seconds"):
                    load_oloo_off_road_decel_seconds(path)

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

    def test_sprint_setting_default_override_and_validation(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            self.assertEqual(load_sprint_multiplier(path), 1.5)
            path.write_text('{"sprint_multiplier": 1}', encoding="utf-8")
            self.assertEqual(load_sprint_multiplier(path), 1)
            for value in (.9, 0, -1, True, "2", None, math.inf, math.nan):
                path.write_text(json.dumps({"sprint_multiplier": value}), encoding="utf-8")
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, "sprint_multiplier"):
                    load_sprint_multiplier(path)

    def test_wind_strength_setting_default_and_validation(self):
        self.assertTrue(0 <= load_wind_strength() <= 1)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            self.assertEqual(load_wind_strength(path), DEFAULT_WIND_STRENGTH)
            path.write_text('{"move_speed": 45}', encoding="utf-8")
            self.assertEqual(load_wind_strength(path), DEFAULT_WIND_STRENGTH)
            for value in (0, 0.25, 1):
                path.write_text(json.dumps({"wind_strength": value}), encoding="utf-8")
                self.assertEqual(load_wind_strength(path), value)
            for value in (-0.1, 1.1, True, "0.4", None, math.inf, math.nan):
                path.write_text(json.dumps({"wind_strength": value}), encoding="utf-8")
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, "wind_strength"):
                    load_wind_strength(path)

    def test_red_light_seconds_default_and_validation(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            self.assertEqual(load_red_light_seconds(path), DEFAULT_RED_LIGHT_SECONDS)
            for value in (1, 12.5, 99):
                path.write_text(json.dumps({"red_light_seconds": value}), encoding="utf-8")
                self.assertEqual(load_red_light_seconds(path), value)
            for value in (0, -1, 100, True, "75", None, math.inf, math.nan):
                path.write_text(json.dumps({"red_light_seconds": value}), encoding="utf-8")
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, "red_light_seconds"):
                    load_red_light_seconds(path)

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
                for sprint, factor in ((False, 1), (True, 1.5), (True, 2)):
                    player = Player((0, 0), speed=speed, sprint_multiplier=max(factor, 1.5))
                    for _ in range(60):
                        player.move(direction, 1/60, OpenMap(), sprint)
                    self.assertAlmostEqual(player.position.length(), speed*factor)
                    # A dash while running goes as much further.
                    player.position.update(0, 0)
                    player.start_sidestep(direction)
                    while player.update_sidestep(1/60, OpenMap(), sprint):
                        pass
                    self.assertAlmostEqual(player.position.length(),
                                           speed*factor*Player.SIDESTEP_DISTANCE_SECONDS)


if __name__ == "__main__":
    unittest.main()
