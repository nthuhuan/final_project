"""Verify unified indoor magnification, two-layer scale calibration, and matching visual speed."""
import json
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.camera import Camera
from nthu_quest.interior import IndoorRenderer, InteriorMap
from nthu_quest.map_assets import indoor_map_path
from nthu_quest.map_manager import CampusMap
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt
from nthu_quest.scenes import (
    EE_FLOORS,
    FENGYUN_FLOORS,
    LIBRARY_FLOORS,
    SceneManager,
    _bounds_geom_size,
)
from nthu_quest.settings import (
    DEFAULT_INDOOR_SCALE,
    MAX_INDOOR_SCALE,
    MIN_INDOOR_SCALE,
    load_indoor_scale,
)
from shared_maps import campus_map, interior_map


class IndoorScaleCalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()
        cls.foodcourt = interior_map()
        cls.interiors = {
            scene: interior_map(scene)
            for scene in (
                *FENGYUN_FLOORS,
                "fengyun-bookshop",
                "learning-center-1f",
                *LIBRARY_FLOORS,
                "li-dorm-1f",
                "li-dorm-103",
                *EE_FLOORS,
                "ee-125",
                "campus-security-1f",
                "administration-1f-main",
            )
        }
        cls.camera = Camera(follow_zoom=6.0)
        cls.player = Player(cls.campus.landmarks["新齋"].entrance, radius=1, speed=45.0)
        cls.scenes = SceneManager(
            cls.campus, cls.foodcourt, cls.player, cls.camera, cls.interiors, indoor_scale=2.5
        )

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_indoor_scale_setting_validation(self):
        configured = load_indoor_scale()
        self.assertGreaterEqual(configured, MIN_INDOOR_SCALE)
        self.assertLessEqual(configured, MAX_INDOOR_SCALE)

        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "map-settings.json"
            path.write_text(json.dumps({"follow_zoom": 6.0}), encoding="utf-8")
            self.assertEqual(load_indoor_scale(path), DEFAULT_INDOOR_SCALE)

            for val in (0.5, 1.0, 2.5, 6.0):
                path.write_text("\ufeff" + json.dumps({"indoor_scale": val}), encoding="utf-8")
                self.assertAlmostEqual(load_indoor_scale(path), float(val))

            for bad in (0, -1, 0.2, 8.0, True, "2.5", None):
                path.write_text(json.dumps({"indoor_scale": bad}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_indoor_scale(path)

    def test_whole_floor_and_two_layer_scales_match_geometry(self):
        self.assertEqual(self.scenes.scene_scales["campus"], 1.0)
        for scene_id, landmark_name in (
            ("foodcourt-1f", "小吃部"),
            ("fengyun-1f", "風雲樓"),
            ("learning-center-1f", "學習資源中心"),
            ("li-dorm-1f", "禮齋"),
            ("ee-1f", "劉炯朗館"),
            ("campus-security-1f", "駐警隊"),
        ):
            expected = math.sqrt(
                self.scenes.maps[scene_id].floor_mask.count()
                / self.campus.landmarks[landmark_name].mask.count()
            )
            self.assertAlmostEqual(self.scenes.scene_scales[scene_id], expected, places=5)

        # Partial wing administration-1f-main uses long-side ratio (~10.5x, larger than whole-area 7.3x)
        self.assertGreater(self.scenes.scene_scales["administration-1f-main"], 9.5)

        # Two-layer hall -> sub-building: library chains learning-center * (library-1f / library-envelope)
        lc_scale = self.scenes.scene_scales["learning-center-1f"]
        env_size = _bounds_geom_size(self.interiors["learning-center-1f"], "library-envelope")
        lib_expected = lc_scale * (math.sqrt(self.interiors["library-1f"].floor_mask.count()) / env_size)
        for floor in LIBRARY_FLOORS:
            self.assertAlmostEqual(self.scenes.scene_scales[floor], lib_expected, places=5)
        self.assertGreater(lib_expected, lc_scale * 1.3)

        # Multi-floor buildings and 1:1 sub-wings share a consistent scale
        for floor in FENGYUN_FLOORS:
            self.assertEqual(self.scenes.scene_scales[floor], self.scenes.scene_scales["fengyun-1f"])
        self.assertEqual(self.scenes.scene_scales["fengyun-bookshop"], self.scenes.scene_scales["fengyun-1f"])
        for floor in EE_FLOORS:
            self.assertEqual(self.scenes.scene_scales[floor], self.scenes.scene_scales["ee-1f"])

        # Two-layer single-room detail maps (ee-125, li-dorm-103) match chair screen size of campus-security-1f
        sec_chair_scr = (
            _bounds_geom_size(self.interiors["campus-security-1f"], "campus-security-1f-station-1-chair")
            * self.scenes.cameras["campus-security-1f"].follow_zoom
        )
        for room_id, chair_id in (
            ("ee-125", "ee-125-r01-g01-chair-1"),
            ("li-dorm-103", "li-dorm-103-bed-1-chair"),
        ):
            chair_scr = _bounds_geom_size(self.interiors[room_id], chair_id) * self.scenes.cameras[room_id].follow_zoom
            self.assertAlmostEqual(chair_scr, sec_chair_scr, places=3)

    def test_unified_indoor_magnification_and_matching_visual_speed(self):
        outdoor_zoom = self.camera.follow_zoom
        indoor_scale = self.scenes.indoor_scale
        outdoor_screen_speed = 45.0 * outdoor_zoom

        for scene_id in (
            "foodcourt-1f", "fengyun-bookshop", "learning-center-1f", "library-1f",
            "ee-1f", "ee-125", "li-dorm-1f", "li-dorm-103", "campus-security-1f", "administration-1f-main",
        ):
            self.scenes.enter_scene(scene_id)
            r = self.scenes.active_scale
            vis = self.scenes.active_visual_scale
            self.assertAlmostEqual(vis, r / indoor_scale, places=6)
            # Screen pixels per outdoor real-world unit are identical across EVERY indoor scene
            zoom = self.scenes.camera.follow_zoom
            self.assertAlmostEqual(zoom * r, outdoor_zoom * indoor_scale, places=5)

            # Visual screen-pixel walking speed indoors matches outdoors 1:1
            class OpenMap:
                def can_stand(self, pos, rad):
                    return True

            p = Player((0, 0), radius=1, speed=45.0)
            p.move((1, 0), 0.1, OpenMap(), speed_scale=vis)
            indoor_screen_speed = (p.position.x / 0.1) * zoom
            self.assertAlmostEqual(indoor_screen_speed, outdoor_screen_speed, places=4)

    def test_indoor_renderer_draws_cleanly_with_visual_scale(self):
        self.scenes.enter_scene("library-1f")
        renderer = IndoorRenderer(
            self.scenes.active_map,
            text_scale=1.2,
            player_scale=1.4,
            world_scale=self.scenes.active_visual_scale,
        )
        screen = pygame.Surface((1200, 820))
        zoom, origin = renderer.draw(
            screen, self.scenes.camera, self.player.position, screen.get_rect(), PlayerArt().render()
        )
        self.assertAlmostEqual(zoom, self.camera.follow_zoom / self.scenes.active_visual_scale, places=5)
        self.assertIsNotNone(origin)


if __name__ == "__main__":
    unittest.main()
