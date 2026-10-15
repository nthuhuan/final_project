import os
import sys
from pathlib import Path
import unittest
from collections import deque

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame
from nthu_quest.map_manager import CampusMap, contours
from nthu_quest.player import Player
from nthu_quest.quest import FirstQuest
from svgelements import Path as SvgPath


class PrototypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = CampusMap()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_real_svg_and_approaches(self):
        self.assertEqual(self.campus.size, (4000, 4000))
        self.assertEqual(self.campus.shape_count, 107)
        self.assertEqual(len(self.campus.landmarks), 101)
        for name in ("新齋", "第四綜合大樓"):
            self.assertTrue(self.campus.can_stand(self.campus.landmarks[name].entrance))
        self.assertFalse(self.campus.can_stand((-1, 0)))
        self.assertFalse(self.campus.can_stand((0, 0)))

    def test_curves_and_separate_contours(self):
        polygons = list(contours(SvgPath("M0 0 h100 v100 h-100 z M20 20 h20 v20 h-20 z")))
        self.assertEqual(len(polygons), 2)
        curve = list(contours(SvgPath("M0 0 C0 100 100 100 100 0 Z")))[0]
        self.assertGreater(len(curve), 10)
        self.assertGreater(max(y for _, y in curve), 15)

    def test_normalized_speed_and_collision(self):
        class EmptyMap:
            def can_stand(self, p, radius):
                return p.x <= 20 and p.y <= 20
        cardinal, diagonal = Player((0, 0)), Player((0, 0))
        cardinal.move((1, 0), 0.1, EmptyMap())
        diagonal.move((1, 1), 0.1, EmptyMap())
        self.assertAlmostEqual(cardinal.position.length(), diagonal.position.length())
        cardinal.move((1, 1), 10, EmptyMap(), sprint=True)
        self.assertLessEqual(cardinal.position.x, 20)
        self.assertGreater(cardinal.position.y, 0)  # Slide along the wall.
        self.assertLessEqual(cardinal.position.length(), 40)

    def test_arrival_latches_and_resets(self):
        quest = FirstQuest()
        destination = pygame.Vector2(100, 100)
        quest.update(pygame.Vector2(0, 0), destination)
        self.assertFalse(quest.completed)
        quest.update(destination + (24, 0), destination)
        self.assertTrue(quest.completed)
        quest.update(pygame.Vector2(0, 0), destination)
        self.assertTrue(quest.completed)
        quest.reset()
        self.assertFalse(quest.completed)

    def test_walk_from_start_to_destination(self):
        """Find a real route, then replay it through the actual movement system."""
        campus = self.campus
        start = campus.landmarks["新齋"].entrance
        target = campus.landmarks["第四綜合大樓"].entrance
        step = 10
        frontier = deque([(0, 0)])
        previous = {(0, 0): None}
        found = None
        while frontier:
            node = frontier.popleft()
            point = start + pygame.Vector2(node) * step
            if point.distance_to(target) <= 18:
                found = node
                break
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                neighbor = (node[0]+dx, node[1]+dy)
                if neighbor in previous:
                    continue
                candidate = start + pygame.Vector2(neighbor)*step
                # Radius 7 covers the swept corridor between adjacent samples.
                if not campus.can_stand(candidate, radius=7):
                    continue
                previous[neighbor] = node
                frontier.append(neighbor)
        self.assertIsNotNone(found, "The first quest must have a traversable route")
        route = []
        while found is not None:
            route.append(found)
            found = previous[found]
        player = Player(start)
        quest = FirstQuest()
        for node in reversed(route):
            waypoint = start + pygame.Vector2(node)*step
            player.move(waypoint-player.position, step / player.SPEED, campus)
            self.assertLess(player.position.distance_to(waypoint), 0.01)
            quest.update(player.position, target)
        self.assertTrue(quest.completed)


if __name__ == "__main__":
    unittest.main()
