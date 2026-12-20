"""Verify instant overview switching and the schematic campus map with live route."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest.camera import Camera, MapView
from nthu_quest.map_manager import CampusMap
from nthu_quest.road_navigation import RoadRoute
from nthu_quest.schematic_map import CampusSchematicMap


class SchematicMapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_camera_toggle_instant_skips_zoom_animation(self):
        cam = Camera(follow_zoom=6.0)
        self.assertFalse(cam.overview)
        self.assertEqual(cam.blend, 0.0)
        cam.toggle_instant()
        self.assertTrue(cam.overview)
        self.assertEqual(cam.blend, 1.0)
        self.assertEqual(cam.velocity, 0.0)
        cam.update(0.016)
        self.assertEqual(cam.blend, 1.0)
        cam.toggle_instant()
        self.assertFalse(cam.overview)
        self.assertEqual(cam.blend, 0.0)
        self.assertEqual(cam.velocity, 0.0)

    def test_keyboard_and_drag_pan_a_clamped_floor_plan_and_recenter_on_reopen(self):
        camera = Camera(follow_zoom=6)
        viewport = pygame.Rect(0, 0, 800, 600)
        camera.toggle_instant((400, 300))
        def project():
            return camera.transform((800, 600), (400, 300), viewport)
        scale, start = project()
        self.assertGreater(scale, 1.5)
        view = camera.map_view
        view.pan((1, 0), .05, viewport)
        _, left = project()
        self.assertAlmostEqual(left.x, start.x - 30)
        view.mouse(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(100, 100)))
        view.mouse(pygame.event.Event(pygame.MOUSEMOTION, pos=(130, 120)))
        view.mouse(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1))
        view.mouse(pygame.event.Event(pygame.MOUSEMOTION, pos=(200, 200)))
        self.assertEqual(project()[1], start + (0, 20))
        for _ in range(100):
            view.pan((-1, -1), .1, viewport)
        self.assertEqual(project()[1], (0, 0))
        camera.toggle_instant()
        camera.toggle_instant((400, 300))
        self.assertEqual(project()[1], start)

    def test_floor_wheel_keeps_cursor_on_world_point_and_limits_zoom(self):
        camera = Camera(follow_zoom=6)
        camera.toggle_instant((400, 300))
        viewport = pygame.Rect(0, 0, 800, 600)
        mouse = pygame.Vector2(500, 310)
        def scroll(amount):
            camera.map_view.mouse(pygame.event.Event(pygame.MOUSEWHEEL, y=amount, pos=mouse))
            return camera.transform((800, 600), (400, 300), viewport)
        scale, origin = scroll(0)
        point = (mouse - origin) / scale
        larger, shifted = scroll(1)
        self.assertGreater(larger, scale)
        self.assertEqual(point * larger + shifted, mouse)
        self.assertAlmostEqual(scroll(-1)[0], scale)
        self.assertAlmostEqual(scroll(-100)[0], scale / 2)
        self.assertAlmostEqual(scroll(100)[0], scale * 3)

    def test_schematic_map_renders_buildings_roads_player_and_navigation_route(self):
        with TemporaryDirectory() as directory:
            svg_path = Path(directory) / "campus.svg"
            svg_path.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" '
                'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
                'viewBox="0 0 1200 1200">'
                '<g inkscape:label="terrain"><rect x="80" y="80" width="1040" height="1040"/></g>'
                '<g inkscape:label="road"><rect x="160" y="560" width="880" height="80"/></g>'
                '<g inkscape:label="road_mid"><path id="r1" d="M 180 600 L 1020 600" fill="none" stroke="#000" stroke-width="4"/></g>'
                '<g inkscape:label="buildings">'
                '<rect id="b1" inkscape:label="劉炯朗館" x="220" y="240" width="160" height="120"/>'
                '<rect id="b2" inkscape:label="小吃部" x="780" y="760" width="160" height="120"/>'
                "</g>"
                "</svg>",
                encoding="utf-8",
            )
            campus = CampusMap(svg_path)
            smap = CampusSchematicMap(campus, ui_scale=1.0, text_scale=1.0)
            screen = pygame.Surface((1000, 760))
            viewport = screen.get_rect()

            route = RoadRoute(
                points=(pygame.Vector2(60, 150), pygame.Vector2(240, 150)),
                length=180.0,
                start=None,
                end=None,
            )
            target = ("campus", pygame.Vector2(240, 150), "劉炯朗館 125 · 中文課")
            player_pos = pygame.Vector2(60, 150)

            smap.draw(screen, viewport, player_pos, route=route, target=target, pulse_time=0.5)
            # Sample midpoint of the navigation route on screen — must show route yellow/orange
            mid_x, mid_y = smap._project_point((150, 150))
            route_color = screen.get_at((round(mid_x), round(mid_y)))
            self.assertGreater(route_color.r, 200)
            self.assertGreater(route_color.g, 150)

            # Sample player dot position — must show player red marker
            px, py = smap._project_point(player_pos)
            player_color = screen.get_at((round(px), round(py)))
            self.assertEqual(player_color[:3], pygame.Color(CampusSchematicMap.PLAYER_COLOR)[:3])

            view = MapView((150, 150))
            atlas = smap._map_surface
            self.assertGreater(atlas.get_height(), viewport.h)
            for _ in range(30):
                view.pan((1, 1), .1, viewport)
            smap.draw(screen, viewport, player_pos, view=view, parked_oloo=(275, 275))
            self.assertIs(atlas, smap._map_surface)
            self.assertEqual(smap._project_point((300, 300)), smap._map_rect.bottomright)
            center = tuple(map(round, smap._project_point((275, 275))))
            self.assertEqual(screen.get_at(center), pygame.Color(smap.OLOO_COLOR))

            view = MapView((150, 150))
            cursor = (550, 370)
            for steps in (1, 2, -10, 10):
                view.mouse(pygame.event.Event(pygame.MOUSEWHEEL, y=steps, pos=cursor))
                scale, origin = smap.draw(screen, viewport, (150, 150), view=view, route=route,
                                          target=target, parked_oloo=(160, 160))
                self.assertIs(atlas, smap._map_surface)
                self.assertGreaterEqual(scale, smap._fit)
                self.assertLessEqual(scale, 6 * smap._fit)
                self.assertEqual(screen.get_at(tuple(map(round, smap._project_point((150, 150))))),
                                 pygame.Color(smap.PLAYER_COLOR))

            # Resize triggers clean rebuild without error
            resized = pygame.Surface((800, 600))
            smap.draw(resized, resized.get_rect(), player_pos, route=route, target=target, pulse_time=1.0)
            self.assertEqual(smap._base_surface.get_size(), (800, 600))


if __name__ == "__main__":
    unittest.main()
