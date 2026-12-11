"""Verify SVG polygon checkpoints use exact mask hit detection and circle markers at centroids."""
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
from nthu_quest.markers import draw_markers
from nthu_quest.interior import InteriorMap
from nthu_quest.map_manager import CampusMap
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt
from nthu_quest.scenes import SceneManager


class PolygonCheckpointMarkerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def _build_scene_pair(self, tmp):
        # Asymmetric L-shaped / curved polygon checkpoint in 互動點 (viewBox 800x800 -> 200x200 world)
        campus_svg = Path(tmp) / "campus.svg"
        campus_svg.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" '
            'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            'viewBox="0 0 800 800">'
            '<g inkscape:label="terrain"><rect x="0" y="0" width="800" height="800"/></g>'
            '<g inkscape:label="buildings">'
            '<rect id="b1" inkscape:label="新齋" x="40" y="40" width="80" height="80"/>'
            "</g>"
            '<g inkscape:label="互動點">'
            '<path id="poly-portal" inkscape:label="小吃部1" '
            'd="M 240 240 L 480 240 C 520 300 520 380 480 440 L 240 440 Z" '
            'fill="#d45347" stroke="none"/>'
            "</g>"
            "</svg>",
            encoding="utf-8",
        )
        indoor_svg = Path(tmp) / "foodcourt.svg"
        indoor_svg.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" '
            'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            'viewBox="0 0 400 400">'
            '<g inkscape:label="地板"><rect x="40" y="40" width="320" height="320" fill="#eee"/></g>'
            '<g inkscape:label="牆面"/><g inkscape:label="裝飾"/><g inkscape:label="文字"/>'
            '<g inkscape:label="互動點">'
            '<rect id="in-portal" inkscape:label="小吃部1" x="160" y="160" width="80" height="80" fill="#d45347"/>'
            "</g>"
            "</svg>",
            encoding="utf-8",
        )
        campus = CampusMap(campus_svg)
        indoor = InteriorMap(indoor_svg)
        camera = Camera(follow_zoom=6.0)
        player = Player(campus.landmarks["新齋"].entrance, radius=1, speed=45.0)
        scenes = SceneManager(campus, indoor, player, camera)
        return campus, indoor, camera, player, scenes

    def test_polygon_checkpoint_triggers_strictly_inside_svg_mask(self):
        with TemporaryDirectory() as tmp:
            campus, _, _, player, scenes = self._build_scene_pair(tmp)
            cp = campus.checkpoints["poly-portal"]
            # Inside the curved polygon (world x=65..125, y=60..110)
            player.position.update(70, 85)
            self.assertIs(scenes.nearby_checkpoint(), cp)
            player.position.update(120, 85)
            self.assertIs(scenes.nearby_checkpoint(), cp)
            # Outside the polygon mask (even nearby) must NOT trigger
            player.position.update(54, 85)
            self.assertIsNone(scenes.nearby_checkpoint())
            player.position.update(85, 54)
            self.assertIsNone(scenes.nearby_checkpoint())

    def test_draw_markers_renders_circle_at_polygon_centroid(self):
        with TemporaryDirectory() as tmp:
            campus, _, camera, player, scenes = self._build_scene_pair(tmp)
            cp = campus.checkpoints["poly-portal"]
            centroid = cp.center
            # Move player away so the marker is not overlapped by the player sprite
            player.position.update(20, 20)
            screen = pygame.Surface((800, 600))
            bg = pygame.Color("#172b28")
            screen.fill(bg)
            zoom, origin = camera.transform(campus.size, centroid, screen.get_rect())
            font = pygame.font.Font(None, 20)
            draw_markers(screen, scenes, PlayerArt(), None, screen.get_rect(), zoom, origin, None, font)

            # Circle ring of radius 12 around projected centroid is drawn, while the
            # polygon's far corner (outside the circle) remains background color.
            cx, cy = round(centroid.x * zoom + origin.x), round(centroid.y * zoom + origin.y)
            self.assertNotEqual(screen.get_at((cx + 11, cy))[:3], bg[:3])
            self.assertEqual(screen.get_at((cx, cy))[:3], bg[:3])  # Hollow circle center
            far_corner_x = round(cp.bounds.left * zoom + origin.x)
            far_corner_y = round(cp.bounds.bottom * zoom + origin.y)
            self.assertEqual(screen.get_at((far_corner_x, far_corner_y))[:3], bg[:3])


if __name__ == "__main__":
    unittest.main()
