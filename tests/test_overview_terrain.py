import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))
import pygame

from nthu_quest.art_types import Prop
from nthu_quest.map_manager import CampusMap
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.camera import Camera


class OverviewTerrainTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def scene(self, terrain, extra=""):
        with TemporaryDirectory() as directory:
            path = Path(directory)/"overview.svg"
            path.write_text('<svg xmlns="http://www.w3.org/2000/svg" '
                'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
                'viewBox="0 0 800 800"><g inkscape:label="terrain">'
                f'{terrain}</g>{extra}</svg>', encoding="utf-8")
            return CampusMap(path)

    def test_overview_alpha_matches_terrain_outline_and_holes(self):
        campus = self.scene('<path fill-rule="evenodd" '
            'd="M80 80 H720 V400 L480 720 H80 Z M240 240 H320 V320 H240 Z"/>')
        renderer = CampusRenderer(campus)
        image = renderer._region(pygame.Rect(0, 0, 200, 200), terrain_only=True)
        actual = pygame.mask.from_surface(image)
        expected = campus.terrain_mask.scale((400, 400))
        self.assertEqual(actual.count(), expected.count())
        self.assertEqual(actual.overlap_area(expected, (0, 0)), expected.count())
        self.assertEqual(image.get_at((20, 20)).a, 0)
        self.assertEqual(image.get_at((140, 140)).a, 0)  # Terrain hole.
        self.assertTrue(renderer._forest_allowed(10, 10))  # Normal view unchanged.
        normal = renderer._region(pygame.Rect(0, 0, 20, 20))
        self.assertEqual(normal.get_at((20, 20)).a, 255)

    def test_exterior_tree_crowns_do_not_leak_inside_overview(self):
        renderer = CampusRenderer(self.scene('<rect x="240" y="240" width="320" height="320"/>'))
        tree = pygame.Surface((40, 60), pygame.SRCALPHA); tree.fill("red")
        outside_tree = Prop(tree, pygame.Rect(99, 160, 40, 60), 100, "樹木")
        world = pygame.Rect(50, 70, 50, 40)
        with patch.object(renderer, "_forest", return_value=[outside_tree]):
            normal = renderer._region(world)
            overview = renderer._region(world, terrain_only=True)
        self.assertEqual(normal.get_at((30, 40)), pygame.Color("red"))
        self.assertNotEqual(overview.get_at((30, 40)), pygame.Color("red"))

    def test_construction_white_does_not_restore_paper_outside_terrain(self):
        renderer = CampusRenderer(self.scene('<rect x="240" y="240" width="320" height="320"/>',
            '<g inkscape:label="打造未來的清華"><rect x="160" y="320" width="160" height="80"/></g>'))
        class FixedCamera:
            overview = False
            def transform(self, size, position, viewport):
                return 2, pygame.Vector2(0, 0)
        camera = FixedCamera()
        normal, overview = pygame.Surface((400, 400)), pygame.Surface((400, 400))
        renderer.draw(normal, camera, (100, 100), normal.get_rect())
        camera.overview = True
        renderer.draw(overview, camera, (100, 100), overview.get_rect())
        self.assertEqual(overview.get_at((100, 180)), pygame.Color("#172b28"))
        inside = overview.get_at((140, 180))
        self.assertNotEqual(inside, pygame.Color("#172b28"))
        self.assertGreaterEqual(min(inside.r, inside.g, inside.b), 185)

    def test_invisible_actor_patch_does_not_change_transparent_terrain_edge(self):
        renderer = CampusRenderer(self.scene('<path d="M80 80 H720 V400 L480 720 H80 Z"/>'))
        class FixedCamera:
            overview = True
            def transform(self, size, position, viewport):
                return .5, pygame.Vector2(0, 0)
        normal, actor = pygame.Surface((100, 100)), pygame.Surface((100, 100))
        invisible = pygame.Surface((16, 24), pygame.SRCALPHA)
        renderer.draw(normal, FixedCamera(), (170, 113), normal.get_rect())
        renderer.draw(actor, FixedCamera(), (170, 113), actor.get_rect(), invisible)
        self.assertEqual(pygame.image.tobytes(normal, "RGB"), pygame.image.tobytes(actor, "RGB"))

    def test_low_follow_zoom_keeps_forest_until_m_is_pressed(self):
        renderer = CampusRenderer(self.scene('<rect x="240" y="240" width="320" height="320"/>'))
        camera = Camera(follow_zoom=.5)
        normal, overview = pygame.Surface((100, 100)), pygame.Surface((100, 100))
        renderer.draw(normal, camera, (100, 100), normal.get_rect())
        self.assertFalse(renderer.terrain_only)
        self.assertNotEqual(normal.get_at((5, 5)), pygame.Color("#172b28"))
        camera.toggle(); camera.update(2)
        renderer.draw(overview, camera, (100, 100), overview.get_rect())
        self.assertTrue(renderer.terrain_only)
        self.assertEqual(overview.get_at((25, 25)), pygame.Color("#172b28"))
        self.assertIsNot(renderer.overview, renderer.normal_overview)


if __name__ == "__main__":
    unittest.main()
