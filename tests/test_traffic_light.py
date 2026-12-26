"""The lights in front of 小吃部 turn red on arrival, hold everybody back and reward the wait."""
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
from nthu_quest.oloo import Oloo
from nthu_quest.player import Player
from nthu_quest.progress import Progress
from nthu_quest.traffic_light import TrafficLight
from shared_maps import campus_map, interior_map

BRIDGE, FOODCOURT = (2184, 2594), (2105, 2598)  # Beside the junction, off the road.
AWAY = (2080, 2625)  # On the way out of 小吃部.


class TrafficLightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()

    def setUp(self):
        self.light = TrafficLight(self.campus)
        self.progress = Progress()

    def stay(self, seconds, position=BRIDGE):
        for _ in range(round(seconds * 20)):
            self.light.update(.05, position, self.progress)

    def state(self):
        return self.light.walkers, self.light.cars, self.light.seconds

    def walk(self, player, goal, seconds, *, sprint=False):
        """Head for a place as the game does, and list where the feet were after every frame."""
        places = []
        for _ in range(round(seconds * 60)):
            before = player.position.copy()
            player.move(pygame.Vector2(goal) - before, 1/60, self.campus, sprint)
            self.light.hold(player, before)
            self.light.update(1/60, player.position, self.progress)
            places.append(player.position.copy())
        return places

    def test_nobody_waits_until_the_player_walks_up(self):
        self.stay(200, AWAY)
        self.assertEqual(self.state(), ("green", "red", None))
        self.assertFalse(self.light.waiting)
        self.stay(.05)
        self.assertEqual(self.state(), ("red", "green", 15))

    def test_a_full_wait_unlocks_the_achievement_once(self):
        self.stay(14.5)
        self.assertEqual(self.state(), ("red", "yellow", 1))
        self.assertEqual(self.progress.achievements, set())
        self.stay(1)
        self.assertEqual((self.light.walkers, self.light.cars), ("green", "red"))
        self.assertEqual(self.progress.achievements, {"red_light_wait"})
        self.stay(200)
        self.assertEqual([n.title for n in self.progress.notifications if n.badge], ["解鎖成就：虛度光陰"])

    def test_green_ends_and_the_next_red_can_be_waited_for_too(self):
        self.stay(16)
        self.progress.achievements.clear()
        self.stay(20)
        self.assertEqual(self.light.walkers, "red")
        self.stay(15.5)
        self.assertEqual((self.light.walkers, self.progress.achievements), ("green", {"red_light_wait"}))

    def test_only_leaving_starts_the_wait_again(self):
        self.stay(10)
        self.stay(2, FOODCOURT)  # Pacing up and down beside the junction does not.
        self.assertEqual(self.light.seconds, 3)
        self.stay(.05, AWAY)
        self.stay(.05)
        self.assertEqual(self.light.seconds, 15)
        self.assertEqual(self.progress.achievements, set())

    def test_going_indoors_ends_the_wait(self):
        self.stay(10)
        self.light.leave()
        self.assertEqual(self.state(), ("green", "red", None))
        self.stay(6)
        self.assertEqual((self.light.walkers, self.progress.achievements), ("red", set()))

    def test_red_holds_everybody_back_on_every_road_and_kerb(self):
        sides = {"bridge": BRIDGE, "food court": FOODCOURT, "south-east": (2196, 2642), "south": (2140, 2668),
                 "west": (2092, 2634), "north": (2156, 2560)}
        for name, start in sides.items():
            for sprint in (False, True):
                with self.subTest(side=name, sprint=sprint):
                    self.light.leave()
                    self.assertTrue(self.campus.can_stand(start, 1))
                    player = Player(start, radius=1, speed=45)
                    waited = self.walk(player, self.light.centre, 14.5, sprint=sprint)
                    self.assertTrue(self.light.waiting and self.light.held)
                    self.assertFalse(any(self.light.crossing(place) for place in waited))
                    self.assertTrue(all(self.campus.can_stand(place, 1) for place in waited))
                    self.assertLess(self.light.centre.distance_to(player.position), self.light.NEAR)
                    self.walk(player, self.light.centre, 3, sprint=sprint)
                    self.assertFalse(self.light.waiting or self.light.held)
                    self.assertTrue(self.light.crossing(player.position))

    def test_the_road_beside_the_crossing_is_no_way_round(self):
        # From the kerb in front of 小吃部 straight down, past the end of the stripes.
        player = Player((2104, 2602), radius=1, speed=45)
        self.stay(.05, player.position)
        for place in self.walk(player, (2104, 2650), 5):
            self.assertLess(place.y, 2612)
        # Getting off the road is always possible.
        player = Player((2107, 2622), radius=1, speed=45)
        self.walk(player, (2104, 2596), 2)
        self.assertLess(player.position.y, 2604)

    def test_whoever_is_on_the_way_across_may_finish(self):
        player = Player(BRIDGE, radius=1, speed=45)
        self.stay(35.5)
        self.light.left = .4
        self.walk(player, FOODCOURT, .3)
        self.light.walkers, self.light.left = "red", 15
        player.position.update(self.light.centre)
        self.walk(player, FOODCOURT, 2)
        self.assertLess(player.position.distance_to(FOODCOURT), 2)
        self.walk(player, self.light.centre, 5)
        self.assertFalse(self.light.crossing(player.position))
        self.assertTrue(self.light.held)

    def test_each_post_stands_at_a_corner_without_blocking_a_crossing(self):
        ends = [pygame.Vector2(p) for s in self.campus.render_shapes if s.name == "斑馬線" for line, _ in s.lines
                for p in line if self.light.centre.distance_to(p) < TrafficLight.NEAR]
        self.assertEqual((len(self.light.posts), len(ends)), (4, 8))
        corners = [min(range(4), key=lambda k: self.light.feet[k].distance_to(end)) for end in ends]
        self.assertEqual(sorted(corners), [0, 0, 1, 1, 2, 2, 3, 3])
        for end, corner in zip(ends, corners):
            self.assertLess(self.light.feet[corner].distance_to(end), 20)
            self.assertTrue(any(self.campus.can_stand(end + (dx, dy), 1) for dx in (-3, 0, 3) for dy in (-3, 0, 3)))
        for spot in (BRIDGE, FOODCOURT):
            self.assertTrue(self.campus.can_stand(spot, 1))
            self.assertFalse(self.light.crossing(spot))
        self.assertTrue(all(self.light.crossing(end) for end in ends))

    def test_a_map_without_lights_never_turns_red(self):
        empty = type("Campus", (), {"render_shapes": ()})()
        light = TrafficLight(empty)
        light.update(1, (0, 0), self.progress)
        self.assertEqual((light.walkers, light.lamps()), ("green", []))
        self.assertFalse(light.hold(Player((1, 1)), pygame.Vector2()))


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
        light.update(.01, BRIDGE, Progress())
        after = shown(junction), shown(elsewhere)
        self.assertNotEqual(before[0], after[0])
        self.assertEqual(before[1], after[1])
        image = renderer._region(junction, animation_time=0.0)
        self.assertGreater(self.count(image, traffic_light_art.RED), 80)  # Four figures with two digits each.


class GameLoopTests(unittest.TestCase):
    def play(self, frames, start, *, pressed=(), scooter=False):
        """Run the real loop at 20 frames a second beside the lights, with three seconds of red."""
        pygame.init()
        self.addCleanup(pygame.init)
        made, places, prompts = {}, [], []
        draw = game.HUD.draw

        def recorded(kind):
            def build(*args, **kwargs):
                made[kind] = kind(*args, **kwargs)
                return made[kind]
            return build

        def events():
            for frame in range(frames):
                if scooter and not frame:
                    made[Oloo].mode = "riding"
                places.append(made[Player].position.copy())
                yield []
            yield [pygame.event.Event(pygame.QUIT)]

        def watched(ui, screen, title, target, position, prompt, *args, **kwargs):
            prompts.append(prompt)
            draw(ui, screen, title, target, position, prompt, *args, **kwargs)

        due = WindGust(Random(1))
        due.wait = .06  # The next gust would rise in the second frame.
        with patch.object(game, "CampusMap", return_value=campus_map()), \
             patch.object(game, "INDOOR_SCENES", ()), \
             patch.object(game, "InteriorMap", return_value=interior_map()), \
             patch.object(game, "Progress", recorded(Progress)), \
             patch.object(game, "Oloo", recorded(Oloo)), \
             patch.object(game, "Player", side_effect=recorded(Player), RADIUS=Player.RADIUS), \
             patch.object(game, "WindGust", return_value=due), \
             patch.object(game, "load_red_light_seconds", return_value=3.0), \
             patch.object(game, "start_background_music", return_value=False), \
             patch.object(game.HUD, "draw", watched), \
             patch.object(pygame.time, "Clock") as clock, \
             patch.object(pygame.event, "get", side_effect=events()), \
             patch.object(pygame.key, "get_pressed", side_effect=lambda: defaultdict(bool, dict.fromkeys(pressed, True))), \
             patch.object(pygame.key, "get_focused", return_value=True):
            clock.return_value.tick.return_value = 50
            game.main(["--scene", "campus", "--at", *map(str, start), "--no-card-loss"])
        return made, places, prompts

    def test_waiting_in_the_game_unlocks_the_achievement_undisturbed_by_the_wind(self):
        made, places, prompts = self.play(70, BRIDGE)
        self.assertIn("red_light_wait", made[Progress].achievements)
        # The gust came only once the walkers had green, and pushed as usual.
        self.assertIn("strong_wind", made[Progress].achievements)
        titles = [note.title for note in made[Progress].notifications if note.badge]
        self.assertLess(titles.index("解鎖成就：虛度光陰"), titles.index("解鎖成就：(風)好大受不了啦"))
        self.assertEqual(places[50], BRIDGE)
        self.assertNotEqual(places[-1], BRIDGE)
        self.assertFalse(any("紅燈" in (prompt or "") for prompt in prompts))  # Nobody tried to cross.

    def test_the_game_stops_walkers_and_scooters_and_tells_them_how_long(self):
        light = TrafficLight(campus_map())
        for scooter, start in ((False, BRIDGE), (True, (2205, 2662))):
            with self.subTest(scooter=scooter):
                keys = (pygame.K_a, pygame.K_w) if scooter else (pygame.K_a,)
                made, places, prompts = self.play(80, start, pressed=keys, scooter=scooter)
                turned = next(i for i, prompt in enumerate(prompts) if prompt and "紅燈" in prompt)
                waiting = [prompt for prompt in prompts if prompt and prompt.startswith("紅燈，還要等")]
                self.assertIn("紅燈，還要等 1 秒才能過馬路", waiting)
                self.assertFalse(any(light.crossing(place) for place in places[:turned+len(waiting)]))
                self.assertNotIn("紅燈", prompts[turned+len(waiting)+1] or "")
                self.assertTrue(any(light.crossing(place) for place in places), "green lets everybody go on")


if __name__ == "__main__":
    unittest.main()
