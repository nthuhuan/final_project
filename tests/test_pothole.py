"""One pothole throws the rider once, somewhere into a brisk ride on asphalt."""
from collections import defaultdict
import os
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest import audio, game, hud
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.campus_weather import CampusPlane, WindGust
from nthu_quest.map_manager import CampusMap
from nthu_quest.oloo import Oloo
from nthu_quest.oloo_art import pothole_sprite
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt, character_frame
from nthu_quest.pothole import PotholeSpill
from nthu_quest.progress import Progress
from shared_maps import campus_map, interior_map


def road_and_path():
    """A long road above a long footpath, with a wall across the road's far end."""
    with TemporaryDirectory() as directory:
        source = Path(directory) / "campus.svg"
        source.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" '
            'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" viewBox="0 0 4000 1200">'
            '<g inkscape:label="terrain"><rect width="4000" height="1200" fill="white"/></g>'
            '<g inkscape:label="buildings"><rect x="3200" y="100" width="100" height="400"/></g>'
            '<g inkscape:label="road"><rect y="200" width="3200" height="160"/></g>'
            '<g inkscape:label="小徑"><rect y="800" width="3200" height="160"/></g>'
            '<g id="campus-oloo" stroke="green"><path d="M40 1100 h200"/></g></svg>', encoding="utf-8")
        return CampusMap(source)


class PotholeSpillTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = road_and_path()

    def start(self, position=(100, 70), velocity=(2, 0), left=10):
        rental = Oloo(self.campus, rng=Random(1))
        rental.mode = "riding"
        rental.velocity.update(velocity)
        spill = PotholeSpill(rental, Random(2))
        spill.left = left
        return rental, spill, Player(position, radius=1, speed=45), Progress()

    def test_distance_is_random_within_the_first_rides(self):
        lengths = [PotholeSpill(None, Random(seed)).left for seed in range(200)]
        self.assertTrue(all(500 <= length <= 1500 for length in lengths))
        self.assertGreater(max(lengths) - min(lengths), 800)

    def test_the_rider_is_thrown_once_and_the_scooter_falls_over_ahead(self):
        rental, spill, player, progress = self.start()
        self.assertFalse(spill.ride(player, 9, progress))
        self.assertIsNone(spill.hole)
        self.assertTrue(rental.riding)
        self.assertTrue(spill.ride(player, 2, progress))
        self.assertEqual(rental.mode, "parked")
        self.assertEqual(spill.hole, (105, 70))
        self.assertEqual(progress.achievements, {"pothole"})
        self.assertEqual([n.body for n in progress.notifications if n.badge], ["騎 oloo 壓到坑洞摔車"])
        for _ in range(60):
            rental.update_parked(1 / 60, WindGust())
        self.assertIn(rental.fallen, (-1, 1))
        self.assertGreater(rental.parked.x, 110)
        # Riding on for any distance never opens another one.
        rental.mode, spill.left = "riding", 0
        rental.velocity.update(2, 0)
        self.assertFalse(spill.ride(player, 1e6, progress))

    def test_only_brisk_riding_on_open_asphalt_counts(self):
        for label, position, velocity in (("slow", (100, 70), (1, 0)), ("path", (100, 220), (2, 0)),
                                          ("ground", (100, 130), (2, 0))):
            with self.subTest(label):
                rental, spill, player, progress = self.start(position, velocity)
                self.assertFalse(spill.ride(player, 500, progress))
                self.assertEqual(spill.left, 10)
                self.assertFalse(progress.achievements)

    def test_nobody_is_thrown_against_a_wall(self):
        rental, spill, player, progress = self.start((795, 70))
        self.assertFalse(spill.ride(player, 500, progress))
        self.assertTrue(rental.riding)
        player.position.update(700, 70)
        self.assertTrue(spill.ride(player, 1, progress))

    def test_the_rider_skids_then_sits_for_about_a_second_at_any_frame_rate(self):
        ends = []
        for fps in (12, 30, 120):
            rental, spill, player, progress = self.start()
            spill.ride(player, 20, progress)
            seconds = 0
            while spill.update(player, self.campus, 1 / fps):
                seconds += 1 / fps
            self.assertAlmostEqual(seconds, 1.1, delta=1 / fps)
            self.assertFalse(spill.active)
            ends.append(player.position.copy())
            self.assertAlmostEqual(player.position.distance_to((100, 70)), 8, delta=.6)
            self.assertGreater(player.position.x, 105)
        self.assertLess(max(a.distance_to(ends[0]) for a in ends), .8)

    def test_the_hole_is_drawn_flat_on_the_road_under_everyone(self):
        renderer = CampusRenderer(self.campus)
        world = pygame.Rect(80, 50, 60, 40)
        plain = renderer._region(world)
        renderer.pothole = pygame.Vector2(110, 70)
        broken = renderer._region(world)
        spot = (110 - world.x) * 2, (70 - world.y) * 2
        self.assertLess(sum(broken.get_at(spot)[:3]), sum(plain.get_at(spot)[:3]) - 60)
        self.assertEqual(broken.get_at((4, 4)), plain.get_at((4, 4)))
        sprite = PlayerArt().render()
        covered = renderer._region(world, pygame.Vector2(110, 76), sprite)
        self.assertNotEqual(covered.get_at(spot), broken.get_at(spot))
        self.assertGreater(pothole_sprite().get_width(), pothole_sprite().get_height())

    def test_the_sitting_pose_faces_the_way_the_rider_fell(self):
        art = PlayerArt()
        right, left = art.render(sliding=True), art.render(sliding=True, flip=True)
        self.assertEqual(pygame.image.tobytes(right, "RGBA"), pygame.image.tobytes(character_frame("slide"), "RGBA"))
        self.assertEqual(pygame.image.tobytes(left, "RGBA"),
                         pygame.image.tobytes(pygame.transform.flip(right, True, False), "RGBA"))


class ScooterCrashGameTests(unittest.TestCase):
    FRAME = .016

    def setUp(self):
        pygame.init()
        self.addCleanup(pygame.init)
        self.campus = campus_map()
        self.rental = Oloo(self.campus)
        roads = self.rental.roads
        self.start = next(p for edge in roads.network.edges if edge.kind == "road_mid" for p in edge.points[::40]
                          if roads.on_asphalt(p) and all(roads.on_asphalt(p + (x, 0)) and roads.can_move(p, p + (x, 0), 1)
                                                         for x in range(0, 60, 5)))
        self.progress, self.keys = Progress(), defaultdict(bool)
        self.wind = WindGust(Random(1))
        self.wind.wait = 1e9
        self.frame, self.sounds = 0, []  # (seconds, name) of every effect
        self.ride_left = 1e9  # No pothole unless a test asks for one.

    def press(self, code):
        return [pygame.event.Event(kind, key=code) for kind in (pygame.KEYDOWN, pygame.KEYUP)]

    def heard(self, name):
        return [at for at, sound in self.sounds if sound == name]

    def play(self, script):
        """Run the real loop; every yield of the script is one frame and hands over its events."""
        self.spill = self.art = None

        def make_spill(oloo):
            self.spill = PotholeSpill(oloo, Random(3))
            self.spill.left = self.ride_left
            return self.spill

        def make_art():
            self.art = PlayerArt()
            return self.art

        def events():
            yield from script
            yield [pygame.event.Event(pygame.QUIT)]

        frames = events()

        def next_events():
            self.frame += 1
            return next(frames)

        def sound(name):
            self.sounds.append((self.frame * self.FRAME, name))

        with patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "Progress", return_value=self.progress), \
             patch.object(game, "INDOOR_SCENES", ()), \
             patch.object(game, "InteriorMap", return_value=interior_map()), \
             patch.object(game, "Oloo", return_value=self.rental), \
             patch.object(game, "PotholeSpill", side_effect=make_spill), \
             patch.object(game, "PlayerArt", side_effect=make_art), \
             patch.object(game, "WindGust", return_value=self.wind), \
             patch.object(game, "CampusPlane", return_value=CampusPlane(Random(1))), \
             patch.object(game, "start_background_music", return_value=False), \
             patch.object(game, "play_sfx", side_effect=sound), \
             patch.object(hud, "play_sfx", side_effect=sound), \
             patch.object(pygame.time, "Clock") as clock, \
             patch.object(pygame.event, "get", side_effect=next_events), \
             patch.object(pygame.key, "get_pressed", return_value=self.keys), \
             patch.object(pygame.key, "get_focused", return_value=True):
            clock.return_value.tick.return_value = self.FRAME * 1000
            game.main(["--scene", "campus", "--at", str(self.start.x), str(self.start.y), "--no-card-loss"])

    def assert_badge_waits_for_the_crash(self):
        crash, = self.heard("scooter_fall")
        chimes = self.heard("achievement")
        self.assertTrue(chimes)
        self.assertGreaterEqual(min(chimes) - crash, game.CRASH_SECONDS)
        self.assertLess(min(chimes) - crash, game.CRASH_SECONDS + .1)

    def test_spill_locks_the_keys_then_lets_the_player_ride_on(self):
        rental, keys = self.rental, self.keys
        rental.mode, self.ride_left = "riding", 12

        def script():
            spill = self.spill
            keys[pygame.K_d] = True
            for _ in range(60):
                yield []
                if spill.active:
                    break
            self.assertTrue(spill.active)
            self.assertFalse(rental.riding)
            self.assertIn("pothole", self.progress.achievements)
            self.assertEqual(len(self.heard("scooter_fall")), 1)
            with patch.object(self.art, "render", wraps=self.art.render) as render:
                # Neither remounting nor a sidestep works while sitting down.
                yield self.press(pygame.K_f) + self.press(pygame.K_SPACE)
                self.assertTrue(render.call_args.kwargs["sliding"])
            self.assertFalse(rental.riding)
            self.assertEqual(self.progress.sidesteps, 0)
            keys.clear()
            for _ in range(80):
                yield []
            self.assertFalse(spill.active)
            self.assertTrue(rental.fallen)
            # The scooter toppling after the throw belongs to the same crash.
            self.assert_badge_waits_for_the_crash()
            yield self.press(pygame.K_f)
            self.assertTrue(rental.riding)

        self.play(script())

    def test_jumping_off_at_speed_crashes_as_the_scooter_topples(self):
        rental = self.rental
        rental.mode = "riding"

        def script():
            self.keys[pygame.K_d] = True
            for _ in range(40):
                yield []
            self.assertTrue(rental.falls_at(rental.velocity.length()))
            self.keys.clear()
            yield self.press(pygame.K_f)
            for _ in range(60):
                self.assertEqual(len(self.heard("scooter_fall")), int(bool(rental.fallen)))
                yield []
            self.assertTrue(rental.fallen)

        self.play(script())
        self.assertEqual(len(self.heard("scooter_fall")), 1)

    def blow_over(self, distance):
        """A crosswind gust against a scooter parked this far from the player."""
        rental = self.rental

        def script():
            yield []
            rental.facing = "right"
            rental._park_at(Player(self.start), self.start + (distance, 0), "ground")
            yield []
            self.wind.direction.update(0, 1)
            self.wind.remaining = self.wind.duration = 3
            for _ in range(80):
                yield []
            self.assertTrue(rental.fallen)

        self.play(script())
        self.assertIn("strong_wind", self.progress.achievements)

    def test_a_gust_crashes_the_scooter_before_its_own_badge_chimes(self):
        self.blow_over(12)
        self.assert_badge_waits_for_the_crash()

    def test_a_scooter_blown_over_out_of_earshot_is_silent(self):
        self.blow_over(game.CRASH_HEARING + 5)
        self.assertEqual(self.heard("scooter_fall"), [])
        self.assertTrue(self.heard("achievement"))

    def test_badges_wait_as_long_as_the_crash_lasts(self):
        sound = pygame.mixer.Sound(str(audio.AUDIO_DIR / "scooter_fall.wav"))
        self.assertAlmostEqual(sound.get_length(), game.CRASH_SECONDS, delta=.01)
        # The rider is still sitting on the road when it ends.
        self.assertLess(game.CRASH_SECONDS, PotholeSpill.SECONDS)


if __name__ == "__main__":
    unittest.main()
