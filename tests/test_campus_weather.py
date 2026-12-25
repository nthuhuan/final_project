"""Outdoor events obey movement, visibility, pause, audio and save semantics."""
import os
from collections import defaultdict
from pathlib import Path
from random import Random
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame

from nthu_quest import audio, game
from nthu_quest.campus_weather import CampusPlane, WindGust
from nthu_quest.player import Player
from nthu_quest.progress import Progress
import test_achievements as achievement_tests
from shared_maps import campus_map, interior_map


def setUpModule():
    pygame.init()


class OpenMap:
    elevation = "ground"

    def can_stand(self, position, radius):
        return True


def gust(direction=(1, 0)):
    wind = WindGust(Random(12))
    wind.direction.update(direction)
    wind.duration = wind.remaining = 5
    wind.elapsed = 1
    return wind


class WindTests(unittest.TestCase):
    def test_idle_player_is_blown_at_forty_percent_in_every_direction(self):
        for speed in (45, 87.75):
            for angle in range(0, 360, 45):
                player = Player((0, 0), speed=speed)
                direction = pygame.Vector2(1, 0).rotate(angle)
                wind = gust(direction)
                progress = Progress()
                for _ in range(10):
                    wind.apply(player, OpenMap(), progress, 0.1)
                self.assertLess(player.position.distance_to(direction * speed * 0.4), 1e-7)
                self.assertEqual(progress.achievements, {"strong_wind"})
                self.assertEqual(len([n for n in progress.notifications if n.badge]), 1)

    def test_the_configured_strength_scales_the_push(self):
        for strength in (0, 0.25, 1):
            player, wind, progress = Player((0, 0), speed=45), gust(), Progress()
            wind.strength = strength
            wind.apply(player, OpenMap(), progress, 0.1)
            self.assertAlmostEqual(player.position.x, 4.5 * strength)
            self.assertEqual("strong_wind" in progress.achievements, strength > 0)

    def test_upwind_and_downwind_movement_keep_input_and_drift(self):
        for movement, expected in (((1, 0), 63), ((-1, 0), -27)):
            player = Player((0, 0), speed=45)
            wind = gust()
            for _ in range(10):
                wind.apply(player, OpenMap(), Progress(), 0.1, movement)
            self.assertAlmostEqual(player.position.x, expected)

    def test_input_and_wind_are_combined_before_the_wall_collision(self):
        class Wall(OpenMap):
            def can_stand(self, position, radius):
                return position.x <= 20

        player, wind, progress = Player((20, 0), speed=45), gust((-1, 0)), Progress()
        for _ in range(10):
            wind.apply(player, Wall(), progress, 0.1, (1, 0))
            self.assertAlmostEqual(player.position.x, 20)
        self.assertFalse(progress.achievements)

    def test_sidestep_keeps_its_normal_distance_plus_wind_drift(self):
        player, wind = Player((0, 0), speed=45), gust((0, 1))
        player.start_sidestep((1, 0))
        for _ in range(6):
            wind.apply(player, OpenMap(), Progress(), 0.04)
        self.assertAlmostEqual(player.position.x, 45 * player.SIDESTEP_DISTANCE_SECONDS)
        self.assertAlmostEqual(player.position.y, 45 * 0.4 * 0.24)

    def test_stopped_by_a_wall_does_not_unlock_or_tunnel(self):
        class Wall(OpenMap):
            def can_stand(self, position, radius):
                return position.x <= 20

        player, progress, wind = Player((20, 0), radius=1), Progress(), gust()
        wind.apply(player, Wall(), progress, 0.1)
        self.assertFalse(progress.achievements)
        player.position.x = 18
        wind.apply(player, Wall(), progress, 100)
        self.assertLessEqual(player.position.x, 20)
        self.assertIn("strong_wind", progress.achievements)

    def test_diagonal_wind_slides_along_the_wall(self):
        class Wall(OpenMap):
            def can_stand(self, position, radius):
                return position.x <= 20

        player = Player((20, 0), speed=45)
        wind = gust(pygame.Vector2(1, 1).normalize())
        for _ in range(10):
            wind.apply(player, Wall(), Progress(), 0.1)
        self.assertLessEqual(player.position.x, 20)
        self.assertAlmostEqual(player.position.y, 18 / 2**0.5, places=5)

    def test_gusts_repeat_with_different_directions_and_pause_their_timers(self):
        wind = WindGust(Random(13))
        directions = []
        for _ in range(8):
            wind.wait = 0
            wind.update(0.1)
            self.assertTrue(wind.active)
            self.assertAlmostEqual(wind.direction.length(), 1)
            directions.append(tuple(round(v, 5) for v in wind.direction))
            state = (wind.remaining, wind.elapsed, wind.wait)
            wind.update(99, enabled=False)
            self.assertEqual((wind.remaining, wind.elapsed, wind.wait), state)
            for _ in range(71):
                wind.update(0.1)
            self.assertFalse(wind.active)
            self.assertGreater(wind.wait, 0)
        self.assertTrue(all(a != b for a, b in zip(directions, directions[1:])))

    def test_no_wind_before_the_random_wait_and_no_award_without_a_timestep(self):
        wind, player, progress = WindGust(Random(1)), Player((0, 0)), Progress()
        wind.update(0.1)
        wind.apply(player, OpenMap(), progress, 0.1)
        self.assertEqual(player.position, (0, 0))
        self.assertFalse(progress.achievements)
        wind = gust()
        wind.apply(player, OpenMap(), progress, 0)
        self.assertFalse(progress.achievements)

    def test_wind_pixels_follow_the_force_and_drawing_does_not_change_randomness(self):
        wind = gust((0, -1))
        screen = pygame.Surface((640, 480), pygame.SRCALPHA)
        rng_state = wind.rng.getstate()
        wind.draw(screen, screen.get_rect())
        self.assertGreater(pygame.mask.from_surface(screen, 20).count(), 0)
        self.assertEqual(wind.rng.getstate(), rng_state)


class PlaneTests(unittest.TestCase):
    def setUp(self):
        self.screen = pygame.Surface((1200, 820), pygame.SRCALPHA)
        self.viewport = self.screen.get_rect()

    def flight(self):
        plane = CampusPlane(Random(8))
        plane.grace = plane.wait = 0
        plane.update(0.1, self.viewport)
        return plane

    def test_jet_is_compact_antialiased_and_cached(self):
        plane = self.flight()
        sprite, rect = plane.frame(self.viewport)
        self.assertEqual(rect.w, 158)
        self.assertIs(sprite, plane.frame(self.viewport)[0])
        self.assertGreater(pygame.mask.from_surface(sprite, 0).count(),
                           pygame.mask.from_surface(sprite, 254).count())

    def test_scale_and_speed_are_independent(self):
        for scale in (0.5, 1.0, 2.0):
            plane = CampusPlane(speed=75, scale=scale)
            plane.active, plane.fraction = True, 0.5
            _, rect = plane.frame(self.viewport)
            self.assertEqual(rect.w, round(158 * scale))
            plane.update(1, self.viewport)
            end = plane.frame(self.viewport)[1].center
            self.assertAlmostEqual(pygame.Vector2(rect.center).distance_to(end), 75, delta=1.5)

    def test_same_screen_distance_at_high_and_low_frame_rates(self):
        for size in ((640, 480), (1200, 820), (1920, 1080)):
            viewport = pygame.Rect((0, 0), size)
            for fps in (60, 5, 1):
                with self.subTest(size=size, fps=fps):
                    plane = self.flight()
                    plane.fraction = 0.5
                    start = pygame.Vector2(plane.frame(viewport)[1].center)
                    for _ in range(fps):
                        plane.update(1 / fps, viewport)
                    end = plane.frame(viewport)[1].center
                    self.assertAlmostEqual(start.distance_to(end), 120, delta=1.5)

    def test_departure_climbs_steadily_to_the_upper_left(self):
        plane = self.flight()
        centers = []
        for fraction in (0, 0.25, 0.5, 0.75, 1):
            plane.fraction = fraction
            centers.append(plane.frame(self.viewport)[1].center)
        self.assertTrue(all(b[0] < a[0] and b[1] < a[1] for a, b in zip(centers, centers[1:])))

    def test_only_a_visible_flight_awards_the_badge_once(self):
        plane, progress = self.flight(), Progress()
        self.assertFalse(plane.draw(self.screen, self.viewport, progress))
        self.assertFalse(progress.achievements)
        plane.fraction = 0.5
        self.assertTrue(plane.draw(self.screen, self.viewport, progress))
        plane.draw(self.screen, self.viewport, progress)
        self.assertEqual(progress.achievements, {"hawaii_jet"})
        self.assertEqual(len([n for n in progress.notifications if n.badge]), 1)

    def test_covered_view_does_not_award_and_a_pause_holds_the_flight(self):
        plane, progress = self.flight(), Progress()
        plane.fraction = 0.5
        plane.draw(self.screen, self.viewport)  # A phone or dialog covers the view.
        self.assertFalse(progress.achievements)
        before = plane.fraction
        plane.update(99, self.viewport, enabled=False)
        self.assertEqual(plane.fraction, before)
        self.assertTrue(plane.active)

    def test_never_in_the_first_three_real_minutes_then_after_some_outdoor_play(self):
        for enabled in (True, False):  # Time indoors and in menus counts as well.
            with self.subTest(enabled=enabled):
                plane = CampusPlane(Random(8))
                self.assertTrue(16 <= plane.wait <= 32)
                for _ in range(1799):
                    plane.update(0.1, self.viewport, enabled=enabled)
                    self.assertFalse(plane.active)
                wait = plane.wait
                self.assertTrue(16 <= wait <= 32)
                plane.update(0.2, self.viewport, enabled=False)
                # Coming outside does not bring it at once either.
                plane.update(wait - 0.1, self.viewport)
                self.assertFalse(plane.active)
                plane.update(0.2, self.viewport)
                self.assertTrue(plane.active)

    def test_one_flight_per_game_and_none_after_a_saved_sighting(self):
        plane = self.flight()
        while plane.active:
            plane.update(0.1, self.viewport)
        for seen in (plane, CampusPlane(Random(8), flown=True)):
            for _ in range(100):
                seen.update(60, self.viewport)
                self.assertFalse(seen.active)
            self.assertFalse(seen.draw(self.screen, self.viewport))

    def test_summon_flies_at_once_and_replaces_the_scheduled_flight(self):
        plane = CampusPlane(Random(8))
        plane.summon(self.viewport)
        self.assertTrue(self.viewport.contains(plane.frame(self.viewport)[1]))
        self.assertTrue(plane.draw(self.screen, self.viewport))
        plane.update(20, self.viewport)
        self.assertFalse(plane.active)
        plane.update(1000, self.viewport)
        plane.update(1000, self.viewport)
        self.assertFalse(plane.active)

    def test_interior_endpoints_follow_the_viewport(self):
        plane = CampusPlane(start=(0.2, 0.3), end=(0.8, 0.6))
        viewport = pygame.Rect(20, 30, 1000, 500)
        plane.summon(viewport)
        self.assertEqual(plane.frame(viewport)[1].center, (220, 180))
        plane.fraction = 1
        self.assertEqual(plane.frame(viewport)[1].center, (820, 330))
        viewport.size = (500, 400)
        self.assertEqual(plane.frame(viewport)[1].center, (420, 270))

    def test_edge_routes_enter_from_any_side_and_preview_on_screen(self):
        for start, end in [((0, 0.4), (1, 0.4)), ((0.5, 0), (0.5, 1)),
                           ((0.5, 1), (0.5, 0)), ((0, 1), (1, 0))]:
            with self.subTest(start=start, end=end):
                plane = CampusPlane(start=start, end=end)
                for fraction in (0, 1):
                    plane.fraction = fraction
                    self.assertFalse(plane.frame(self.viewport)[1].colliderect(self.viewport))
                plane.summon(self.viewport)
                sprite, rect = plane.frame(self.viewport)
                self.assertTrue(self.viewport.contains(rect))
                self.assertEqual(sprite.get_height() > sprite.get_width(), start[0] == end[0])
                plane.update(1, self.viewport)
                step = pygame.Vector2(plane.frame(self.viewport)[1].center) - rect.center
                self.assertAlmostEqual(step.length(), 120, delta=1.5)
                self.assertGreater(step.dot(pygame.Vector2(end) - start), 0)

    def test_resize_preserves_flight_progress_and_both_ends_are_offscreen(self):
        plane = self.flight()
        for size in ((640, 480), (1200, 820), (1800, 1000)):
            viewport = pygame.Rect((0, 0), size)
            for fraction in (0, 1):
                plane.fraction = fraction
                self.assertFalse(plane.frame(viewport)[1].colliderect(viewport))
            plane.fraction = 0.5
            self.assertEqual(plane.frame(viewport)[1].centerx, viewport.centerx)
            self.assertAlmostEqual(plane.fraction, 0.5)

    def test_new_badges_survive_saving_and_do_not_announce_again(self):
        progress = Progress()
        wind = gust()
        wind.apply(Player((0, 0)), OpenMap(), progress, 0.1)
        plane = self.flight()
        plane.fraction = 0.5
        plane.draw(self.screen, self.viewport, progress)
        loaded = achievement_tests.SaveTests().reload(progress)
        wind.apply(Player((0, 0)), OpenMap(), loaded, 0.1)
        plane.draw(self.screen, self.viewport, loaded)
        self.assertEqual(loaded.achievements, {"strong_wind", "hawaii_jet"})
        self.assertEqual(len([n for n in loaded.notifications if n.badge]), 2)
        loaded.reset()
        self.assertFalse(loaded.achievements)


class AmbientAudioTests(unittest.TestCase):
    def setUp(self):
        pygame.init()
        state = patch.multiple(audio, _sounds={}, _loop_levels={}, _volume_percent=80, _muted=False)
        state.start()
        self.addCleanup(state.stop)
        self.addCleanup(pygame.mixer.stop)

    def test_loops_mix_with_achievements_and_resume_after_mute(self):
        self.assertTrue(audio.loop_sfx("wind", gain=0.7, pan=-0.3))
        self.assertTrue(audio.loop_sfx("plane", gain=0.8, pan=0.3))
        self.assertTrue(audio.play_sfx("achievement"))
        for name in ("wind", "plane", "achievement"):
            channel = pygame.mixer.Channel(audio._EFFECTS[name][0])
            self.assertIs(channel.get_sound(), audio._sounds[name])
        with patch.object(audio, "_set_loop_volume") as volume:
            audio.set_music_volume_percent(40)
            self.assertEqual([c.args[2:] for c in volume.call_args_list], [(0.7, -0.3), (0.8, 0.3)])
        with patch.object(audio, "_muted", True):
            self.assertFalse(audio.loop_sfx("wind"))
            self.assertFalse(pygame.mixer.Channel(8).get_busy())
        self.assertTrue(audio.loop_sfx("wind"))
        audio.stop_sfx("wind")
        self.assertFalse(pygame.mixer.Channel(8).get_busy())

    def test_maintaining_a_loop_does_not_restart_the_channel(self):
        channel = Mock()
        channel.get_busy.return_value = True
        sound = Mock()
        channel.get_sound.return_value = sound
        with patch.object(pygame.mixer, "Channel", return_value=channel), \
             patch.object(audio, "_load_sound", return_value=sound):
            self.assertTrue(audio.loop_sfx("plane", gain=0.5))
            channel.play.assert_not_called()

    @patch("nthu_quest.campus_weather.stop_sfx")
    @patch("nthu_quest.campus_weather.loop_sfx")
    def test_pause_stops_both_loops_and_plane_sound_follows_its_position(self, loop, stop):
        wind, plane = gust(), CampusPlane(Random(1))
        wind.sync_audio(audible=False)
        plane.sync_audio(pygame.Rect(0, 0, 1200, 820), audible=False)
        self.assertEqual([c.args[0] for c in stop.call_args_list], ["wind", "plane"])
        loop.assert_not_called()
        plane.active = True
        pans, gains = [], []
        for fraction in (0.2, 0.5, 0.8):
            plane.fraction = fraction
            plane.sync_audio(pygame.Rect(0, 0, 1200, 820), audible=True)
            pans.append(loop.call_args.kwargs["pan"])
            gains.append(loop.call_args.kwargs["gain"])
        self.assertGreater(pans[0], 0)
        self.assertLess(pans[-1], 0)
        self.assertGreater(gains[1], gains[0])
        self.assertGreater(gains[1], gains[2])


class GameLoopTests(unittest.TestCase):
    def test_a_save_that_has_seen_the_plane_never_gets_another(self):
        pygame.init()
        self.addCleanup(pygame.init)
        campus = campus_map()
        for seen in (False, True):
            class SavedProgress(Progress):
                def __init__(self, *args):
                    super().__init__(*args)
                    if seen:
                        self.achievements.add("hawaii_jet")

            with patch.object(game, "CampusMap", return_value=campus), \
                 patch.object(game, "Progress", SavedProgress), \
                 patch.object(game, "INDOOR_SCENES", ()), \
                 patch.object(game, "InteriorMap", return_value=interior_map()), \
                 patch.object(game, "CampusPlane", wraps=CampusPlane) as planes, \
                 patch.object(game, "start_background_music", return_value=False), \
                 patch.object(pygame.event, "get", side_effect=[[pygame.event.Event(pygame.QUIT)]]):
                game.main(["--scene", "campus", "--no-card-loss"])
            self.assertEqual(planes.call_args.kwargs["flown"], seen)

    def test_phone_keeps_campus_and_audio_running_without_moving_player(self):
        pygame.init()
        self.addCleanup(pygame.init)
        campus = campus_map()
        start = next(p for p in campus.road_network.nodes
                     if campus.can_move(p, p + (4, 0), radius=1))
        wind, plane = gust(), CampusPlane(Random(1))
        wind.update = Mock(wraps=wind.update)
        wind.apply = Mock(wraps=wind.apply)
        wind.draw = Mock(wraps=wind.draw)
        wind.sync_audio = Mock()
        plane.sync_audio = Mock()
        dogs = Mock(dogs=[])
        plane.summon = Mock(wraps=plane.summon)
        plane.update = Mock(wraps=plane.update)
        worlds = []

        class RecordingProgress(Progress):
            def __init__(self, *args):
                super().__init__(*args)
                worlds.append(self)

        summon = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F9)
        phone = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_t)
        events = [[summon], [phone], [summon], [], [phone], [pygame.event.Event(pygame.QUIT)]]
        with patch.object(game, "CampusMap", return_value=campus), \
             patch.object(game, "Progress", RecordingProgress), \
             patch.object(game, "WindGust", return_value=wind) as gusts, \
             patch.object(game, "load_wind_strength", return_value=0.25), \
             patch.object(game, "CampusPlane", return_value=plane), \
             patch.object(game.CampusDogs, "spawn", return_value=dogs), \
             patch.object(game.Oloo, "update_parked") as parked, \
             patch.object(game, "start_background_music", return_value=False), \
             patch.object(pygame.time, "Clock") as clock, \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_pressed", side_effect=lambda: defaultdict(bool)), \
             patch.object(pygame.key, "get_focused", side_effect=[True, True, True, False, True, True]):
            clock.return_value.tick.return_value = 16
            game.main(["--scene", "campus", "--at", str(start.x), str(start.y), "--no-card-loss"])
        self.assertTrue({"strong_wind", "hawaii_jet"} <= worlds[-1].achievements)
        gusts.assert_called_once_with(strength=0.25)
        plane.summon.assert_called_once()
        self.assertEqual(wind.apply.call_count, 2)
        self.assertEqual(wind.draw.call_count, 5)
        self.assertEqual(dogs.update.call_count, 5)
        self.assertEqual(parked.call_count, 5)
        for event in (wind, plane):
            active = [True, True, True, False, True, True]
            self.assertEqual([c.kwargs["enabled"] for c in event.update.call_args_list],
                             active)
            self.assertEqual([c.kwargs["audible"] for c in event.sync_audio.call_args_list], active)


if __name__ == "__main__":
    unittest.main()
