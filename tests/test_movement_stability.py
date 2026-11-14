"""Regressions for frame-to-frame sliding, corners, and contact release."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame

from nthu_quest.map_manager import CampusMap
from nthu_quest.player import Player


class MovementStabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def scene(self, layers):
        contents = '<g inkscape:label="terrain"><rect width="800" height="800"/></g>'
        contents += ''.join(f'<g inkscape:label="{name}">{shapes}</g>' for name, shapes in layers)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "movement.svg"
            path.write_text('<svg xmlns="http://www.w3.org/2000/svg" '
                            'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
                            f'viewBox="0 0 800 800">{contents}</svg>', encoding="utf-8")
            return CampusMap(path)

    @staticmethod
    def wall(angle):
        normal = pygame.Vector2(1, 0).rotate(angle)
        tangent = normal.rotate(90)
        center = pygame.Vector2(256, 256)
        campus = CampusMap.__new__(CampusMap)
        campus.size = (512, 512)
        campus.collision_edges, campus.barrier_lines = {}, {}
        a, b = center-tangent*1000, center+tangent*1000
        campus._index_edges([[a, b]], closed=False)
        image = pygame.Surface(campus.size, pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", [a, b, b-normal*1000, a-normal*1000])
        campus.walkable = pygame.mask.from_surface(image)
        return campus, center, normal, tangent

    def move_safely(self, player, direction, dt, campus):
        previous = player.position.copy()
        player.move(direction, dt, campus)
        self.assertTrue(campus.can_stand(player.position, player.radius), tuple(player.position))
        return player.position-previous

    def test_diagonal_contacts_do_not_cycle_inward_and_outward_each_frame(self):
        for angle in (15, 27, 35, 60, 75, 85):
            campus, center, normal, tangent = self.wall(angle)
            for direction in ((1, 0), (1, 1)):
                for radius in (1, 3):
                    for speed in (22.5, 45, 87.75):
                        with self.subTest(angle=angle, direction=direction, radius=radius, speed=speed):
                            player = Player(center-normal*(radius+1), radius=radius, speed=speed)
                            expected = pygame.Vector2(direction).normalize().dot(tangent)*player.speed/60
                            for frame in range(90):
                                displacement = self.move_safely(player, direction, 1/60, campus)
                                if frame >= 45:
                                    # Clearance may grow slightly over a new raster
                                    # step, but must never be pushed inward again.
                                    self.assertLessEqual(displacement.dot(normal), .00001)
                                    self.assertAlmostEqual(displacement.dot(tangent), expected, delta=.00001)

    def test_sliding_distance_is_stable_with_different_frame_times(self):
        campus, center, normal, tangent = self.wall(27)
        for speed in (22.5, 45, 87.75):
            distances = []
            for pattern in ((1/30,), (1/60,), (1/144,), (1/144, 1/40, 1/75, 1/50)):
                player = Player(center-normal*2, radius=1, speed=speed)
                elapsed, index = 0.0, 0
                while elapsed < 1.5-1e-10:
                    dt = min(pattern[index % len(pattern)], 1.5-elapsed)
                    self.move_safely(player, (1, 1), dt, campus)
                    elapsed += dt
                    index += 1
                distances.append((player.position-center).dot(tangent))
            with self.subTest(speed=speed):
                self.assertLess(max(distances)-min(distances), .002)

    def test_corner_ignores_the_nearer_wall_that_input_moves_away_from(self):
        campus = self.scene([("buildings", '<rect x="80" y="320" width="520" height="40.8"/>'
                              '<rect x="400" y="320" width="40" height="360"/>')])
        player = Player((98.4, 91.51), radius=1)
        # The ceiling is nearer than the right wall, but down/right input
        # retreats from that ceiling and must slide freely down the right wall.
        self.assertLess(campus.wall_normal(player.position, 1).y, -.9)
        for frame in range(25):
            displacement = self.move_safely(player, (1, 1), 1/60, campus)
            self.assertGreater(displacement.y, 1.0)
        self.assertLess(player.position.x, 98.501)
        self.assertGreater(player.position.y, 117)
        away = self.move_safely(player, (-1, 0), 1/60, campus)
        self.assertAlmostEqual(away.x, -player.speed/60, places=6)
        self.assertAlmostEqual(away.y, 0, places=6)

    def test_contact_releases_after_an_open_fence_endpoint_without_crossing_it(self):
        campus = self.scene([("圍欄障壁", '<path d="M400 200 V400" fill="none" '
                              'stroke="black" stroke-width=".4"/>')])
        player = Player((97, 90), radius=1)
        for frame in range(35):
            previous = player.position.copy()
            self.move_safely(player, (1, 1), 1/60, campus)
            self.assertTrue(campus.can_move(previous, player.position, player.radius))
            if previous.x <= 100 < player.position.x:
                fraction = (100-previous.x)/(player.position.x-previous.x)
                crossing_y = previous.y+(player.position.y-previous.y)*fraction
                self.assertGreater(crossing_y, 100)
        self.assertGreater(player.position.x, 115)
        self.assertGreater(player.position.y, 120)

    def test_curved_obstacles_keep_the_full_player_disk_clear_and_release_contact(self):
        campus = self.scene([("樹木", '<circle cx="400" cy="400" r="120"/>')])
        for radius in (1, 3, 5):
            with self.subTest(radius=radius):
                player = Player((65, 112), radius=radius)
                last = []
                for frame in range(85):
                    displacement = self.move_safely(player, (1, 0), 1/60, campus)
                    self.assertGreater(displacement.length(), .1)
                    if frame >= 75:
                        last.append(displacement)
                self.assertGreater(player.position.x, 150)
                for displacement in last:
                    self.assertAlmostEqual(displacement.x, player.speed/60, places=6)
                    self.assertAlmostEqual(displacement.y, 0, places=6)

    def test_a_walkway_releases_building_contact_and_preserves_priority(self):
        campus = self.scene([
            ("buildings", '<rect x="400" y="200" width="100" height="400"/>'),
            ("road", '<rect x="240" y="432" width="480" height="64"/>'),
        ])
        player = Player((97, 100), radius=1)
        for frame in range(50):
            self.move_safely(player, (1, 1), 1/60, campus)
        self.assertGreater(player.position.x, 130)
        self.assertGreater(player.position.y, 125)


if __name__ == "__main__":
    unittest.main()
