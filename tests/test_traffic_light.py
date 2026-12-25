"""The lights in front of 小吃部 turn red on arrival and reward a full wait."""
from collections import defaultdict
import os
from pathlib import Path
from random import Random
import sys
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest import game, traffic_light_art
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.campus_weather import WindGust
from nthu_quest.player import Player
from nthu_quest.progress import Progress
from nthu_quest.traffic_light import TrafficLight
from shared_maps import campus_map, interior_map

BRIDGE_CORNER, FOODCOURT_CORNER = (2170, 2600), (2122, 2597)
AWAY = (2080, 2625)  # On the way out of 小吃部.


class TrafficLightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()

    def setUp(self):
        self.light = TrafficLight(self.campus)
        self.progress = Progress()

    def stay(self, seconds, position=BRIDGE_CORNER):
        for _ in range(round(seconds * 20)):
            self.light.update(.05, position, self.progress)

    def state(self):
        return self.light.walkers, self.light.cars, self.light.seconds

    def test_nobody_waits_until_the_player_walks_up(self):
        self.stay(200, AWAY)
        self.assertEqual(self.state(), ("green", "red", None))
        self.assertFalse(self.light.waiting)
        self.stay(.05)
        self.assertEqual(self.state(), ("red", "green", 75))

    def test_a_full_wait_unlocks_the_achievement_once(self):
        self.stay(74.5)
        self.assertEqual(self.state(), ("red", "yellow", 1))
        self.assertEqual(self.progress.achievements, set())
        self.stay(1)
        self.assertEqual((self.light.walkers, self.light.cars), ("green", "red"))
        self.assertEqual(self.progress.achievements, {"red_light_wait"})
        self.stay(200)
        self.assertEqual([n.title for n in self.progress.notifications if n.badge], ["解鎖成就：虛度光陰"])

    def test_green_ends_and_the_next_red_can_be_waited_for_too(self):
        self.stay(76)
        self.progress.achievements.clear()
        self.stay(20)
        self.assertEqual(self.light.walkers, "red")
        self.stay(75.5)
        self.assertEqual((self.light.walkers, self.progress.achievements), ("green", {"red_light_wait"}))

    def test_leaving_or_crossing_on_red_starts_the_wait_again(self):
        for position in (AWAY, FOODCOURT_CORNER):
            with self.subTest(position=position):
                self.light.leave()
                self.stay(70)
                self.stay(.05, position)
                self.stay(.05)
                self.assertEqual(self.light.seconds, 75)
                self.stay(70)
                self.assertEqual(self.progress.achievements, set())

    def test_crossing_on_green_does_not_bring_the_red_back(self):
        self.stay(76)
        self.stay(5, FOODCOURT_CORNER)
        self.assertEqual(self.light.walkers, "green")

    def test_going_indoors_ends_the_wait(self):
        self.stay(70)
        self.light.leave()
        self.assertEqual(self.state(), ("green", "red", None))
        self.stay(6)
        self.assertEqual((self.light.walkers, self.progress.achievements), ("red", set()))

    def test_each_post_stands_at_a_corner_without_blocking_a_crossing(self):
        ends = [pygame.Vector2(p) for s in self.campus.render_shapes if s.name == "斑馬線" for line, _ in s.lines
                for p in line if self.light.centre.distance_to(p) < TrafficLight.NEAR]
        self.assertEqual((len(self.light.posts), len(ends)), (4, 8))
        corners = [min(range(4), key=lambda k: self.light.feet[k].distance_to(end)) for end in ends]
        self.assertEqual(sorted(corners), [0, 0, 1, 1, 2, 2, 3, 3])
        for end, corner in zip(ends, corners):
            self.assertLess(self.light.feet[corner].distance_to(end), 20)
            self.assertTrue(any(self.campus.can_stand(end + (dx, dy), 1) for dx in (-3, 0, 3) for dy in (-3, 0, 3)))
        for spot in (BRIDGE_CORNER, FOODCOURT_CORNER):
            self.assertTrue(self.campus.can_stand(spot, 1))

    def test_a_map_without_lights_never_turns_red(self):
        empty = type("Campus", (), {"render_shapes": ()})()
        light = TrafficLight(empty)
        light.update(1, (0, 0), self.progress)
        self.assertEqual((light.walkers, light.lamps()), ("green", []))


class LampTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()
        cls.posts = TrafficLight(cls.campus).posts

    @staticmethod
    def count(image, color):
        return pygame.mask.from_threshold(image, pygame.Color(color), (1, 1, 1, 255)).count()

    def test_exactly_one_lamp_and_the_walkers_figure_shine(self):
        art = traffic_light_art
        colors = {"red": art.RED, "yellow": art.YELLOW, "green": art.GREEN}
        for post in self.posts:
            dark = art.signal_post(post)[0].image
            self.assertFalse(any(self.count(dark, color) for color in colors.values()))
            for cars, walkers in (("green", "red"), ("yellow", "red"), ("red", "green")):
                lit = art.signal_light(post, cars, walkers).image
                self.assertEqual({name for name, color in colors.items() if self.count(lit, color)}, {cars, walkers})

    def test_every_number_on_the_sign_looks_different(self):
        images = {pygame.image.tobytes(traffic_light_art.signal_light(self.posts[0], "green", "red", n).image, "RGBA")
                  for n in range(100)}
        self.assertEqual(len(images), 100)

    def test_lamps_cover_their_post_and_fade_with_it(self):
        for post in self.posts:
            pole, lamps = traffic_light_art.signal_post(post)[0], traffic_light_art.signal_light(post)
            self.assertEqual((lamps.rect, lamps.depth, lamps.occluder_id), (pole.rect, pole.depth, pole.occluder_id))
            body = pygame.mask.from_surface(pole.image)
            lit = pygame.mask.from_surface(lamps.image)
            self.assertEqual(body.overlap_area(lit, (0, 0)), lit.count())

    def test_the_junction_shows_the_countdown_and_the_rest_stays_the_same(self):
        renderer = CampusRenderer(self.campus)
        light = renderer.traffic_light = TrafficLight(self.campus)
        junction, elsewhere = pygame.Rect(2100, 2540, 90, 110), pygame.Rect(2100, 2660, 90, 60)

        def shown(area):
            return pygame.image.tobytes(renderer._region(area, animation_time=0.0), "RGB")

        before = shown(junction), shown(elsewhere)
        light.update(.01, BRIDGE_CORNER, Progress())
        after = shown(junction), shown(elsewhere)
        self.assertNotEqual(before[0], after[0])
        self.assertEqual(before[1], after[1])
        image = renderer._region(junction, animation_time=0.0)
        self.assertGreater(self.count(image, traffic_light_art.RED), 80)  # Four figures with two digits each.


class GameLoopTests(unittest.TestCase):
    def test_waiting_in_the_game_unlocks_the_achievement_undisturbed_by_the_wind(self):
        pygame.init()
        self.addCleanup(pygame.init)
        worlds, players = [], []

        def recorded(kind, log):
            def build(*args, **kwargs):
                log.append(kind(*args, **kwargs))
                return log[-1]
            return build

        due = WindGust(Random(1))
        due.wait = .06  # The next gust would rise in the second frame.
        events = [[] for _ in range(70)] + [[pygame.event.Event(pygame.QUIT)]]
        with patch.object(game, "CampusMap", return_value=campus_map()), \
             patch.object(game, "INDOOR_SCENES", ()), \
             patch.object(game, "InteriorMap", return_value=interior_map()), \
             patch.object(game, "Progress", recorded(Progress, worlds)), \
             patch.object(game, "Player", side_effect=recorded(Player, players), RADIUS=Player.RADIUS), \
             patch.object(game, "WindGust", return_value=due), \
             patch.object(game, "load_red_light_seconds", return_value=3.0), \
             patch.object(game, "start_background_music", return_value=False), \
             patch.object(pygame.time, "Clock") as clock, \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_pressed", side_effect=lambda: defaultdict(bool)), \
             patch.object(pygame.key, "get_focused", return_value=True):
            clock.return_value.tick.return_value = 50
            game.main(["--scene", "campus", "--at", *map(str, BRIDGE_CORNER), "--no-card-loss"])
        self.assertIn("red_light_wait", worlds[-1].achievements)
        # The gust came only once the walkers had green, and pushed as usual.
        self.assertIn("strong_wind", worlds[-1].achievements)
        titles = [note.title for note in worlds[-1].notifications if note.badge]
        self.assertLess(titles.index("解鎖成就：虛度光陰"), titles.index("解鎖成就：(風)好大受不了啦"))
        self.assertNotEqual(players[-1].position, BRIDGE_CORNER)


if __name__ == "__main__":
    unittest.main()
