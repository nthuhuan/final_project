"""Tests for the Spacebar sidestep (閃身步) movement, animation, SFX, and UI hints."""
from collections import defaultdict
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import MagicMock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest import audio, game
from nthu_quest.hud import GUIDE_PAGES
from nthu_quest.map_manager import CampusMap
from nthu_quest.phone import Phone
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt
from nthu_quest.progress import Progress
from nthu_quest.user_settings import UserSettings
from shared_maps import campus_map


class OpenMap:
    def can_stand(self, position, radius):
        return True

    def can_move(self, start, end, radius):
        return True


class WallAtX110:
    def can_stand(self, position, radius):
        return position[0] + radius <= 110

    def can_move(self, start, end, radius):
        return self.can_stand(end, radius)


class SidestepUnitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.mixer.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_stationary_sidestep_alternates_left_and_right(self):
        player = Player((200, 200))
        open_map = OpenMap()
        directions = []
        for _ in range(5):
            step_dir, stationary = player.start_sidestep((0, 0))
            self.assertTrue(stationary)
            directions.append(int(step_dir.x))
            # Advance only briefly to simulate rapid 5x presses
            player.update_sidestep(0.05, open_map)
        self.assertEqual(directions, [-1, 1, -1, 1, -1])

        # Let the 5th sidestep finish completely
        for _ in range(20):
            player.update_sidestep(1 / 60, open_map)
        self.assertFalse(player.sidestepping)
        self.assertAlmostEqual(player.position.y, 200.0)
        self.assertLess(player.position.x, 200.0)

    def test_moving_sidestep_follows_movement_direction_including_diagonals(self):
        player = Player((200, 200))
        open_map = OpenMap()
        step_dir, stationary = player.start_sidestep((1, -1))
        self.assertFalse(stationary)
        self.assertAlmostEqual(step_dir.x, 2 ** -0.5, places=5)
        self.assertAlmostEqual(step_dir.y, -(2 ** -0.5), places=5)
        for _ in range(20):
            player.update_sidestep(1 / 60, open_map)
        displacement = player.position - pygame.Vector2(200, 200)
        expected_distance = player.speed * Player.SIDESTEP_DISTANCE_SECONDS
        self.assertAlmostEqual(displacement.length(), expected_distance, places=2)
        self.assertAlmostEqual(displacement.x, -displacement.y, places=2)

    def test_sidestep_respects_wall_collision(self):
        player = Player((100, 100), radius=5)
        wall_map = WallAtX110()
        player.start_sidestep((1, 0))
        for _ in range(20):
            player.update_sidestep(1 / 60, wall_map)
        self.assertLessEqual(player.position.x + player.radius, 110.001)

    def test_player_art_stationary_faces_down_and_resets_on_rapid_presses(self):
        art = PlayerArt()
        art.facing = "right"
        pos = pygame.Vector2(100, 100)
        art.trigger_sidestep((-1, 0), stationary=True, position=pos, duration=0.24)
        self.assertEqual(art.facing, "down")
        self.assertTrue(art.sidestepping)
        launch_sprite = art.render()
        self.assertEqual(launch_sprite.get_size(), (20, 24))

        # Mid-glide phase changes pose and spawns afterimages
        art.update((0, 0), 0.10, moving=True, position=pygame.Vector2(85, 100))
        self.assertEqual(art.facing, "down")
        glide_sprite = art.render()
        self.assertNotEqual(
            pygame.image.tobytes(launch_sprite, "RGBA"),
            pygame.image.tobytes(glide_sprite, "RGBA"),
        )
        self.assertGreaterEqual(len(art.render_afterimages()), 2)

        # Rapid re-trigger resets elapsed to 0 and keeps facing down
        art.trigger_sidestep((1, 0), stationary=True, position=pygame.Vector2(85, 100), duration=0.24)
        self.assertEqual(art.sidestep_elapsed, 0.0)
        self.assertEqual(art.facing, "down")

        # After completion, returns to standard 16x24 sprite
        art.update((0, 0), 0.25, moving=False, position=pygame.Vector2(100, 100))
        self.assertFalse(art.sidestepping)
        self.assertEqual(art.render().get_size(), (16, 24))

    def test_sidestep_audio_asset_and_interruptible_single_channel_retrigger(self):
        self.assertTrue(audio.SIDESTEP_SFX_PATH.is_file())
        sound = pygame.mixer.Sound(str(audio.SIDESTEP_SFX_PATH))
        self.assertGreater(sound.get_length(), 0.4)
        self.assertLess(sound.get_length(), 1.5)

        fake_channel = MagicMock()
        fake_sound = MagicMock()
        with patch.object(pygame.mixer, "Channel", return_value=fake_channel) as channel, \
             patch.object(audio, "_sounds", {"sidestep": fake_sound}), \
             patch.object(audio, "_muted", False), \
             patch.object(audio, "_volume_percent", 80):
            for _ in range(5):
                self.assertTrue(audio.play_sidestep_sfx())
            channel.assert_called_with(0)
        # Every rapid press stops previous playback on the same channel before replaying
        self.assertEqual(fake_channel.stop.call_count, 5)
        self.assertEqual(fake_channel.play.call_count, 5)
        for call in fake_channel.play.call_args_list:
            self.assertEqual(call.args, (fake_sound,))

    def test_hints_describe_sidestep(self):
        guide_text = "\n".join(str(item) for page in GUIDE_PAGES for item in page)
        self.assertIn("閃身步", guide_text)
        phone_guide = Phone(Progress()).view().body
        p = Progress()
        phone = Phone(p)
        phone.opened = True
        phone.go("guide")
        self.assertIn("閃身步", phone.view().body)
        self.assertNotIn("加速奔跑", phone.view().body)
        self.assertIsNotNone(phone_guide)


class SidestepGameLoopTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_rapid_five_space_presses_in_game_loop_retrigger_five_times(self):
        triggers = []
        audio_starts = []

        class RecordingPlayer(Player):
            def start_sidestep(self, direction=(0, 0)):
                res = super().start_sidestep(direction)
                triggers.append((tuple(res[0]), res[1]))
                return res

        class FixedClock:
            def tick(self, rate):
                return 30

        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
             pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        states = [{pygame.K_SPACE: True}] * 5 + [{}]

        with patch.object(sys, "argv", ["main.py", "--scene", "campus"]), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "Player", RecordingPlayer), \
             patch.object(game, "load_user_settings", UserSettings), \
             patch.object(game, "play_sfx") as action, \
             patch.object(game, "play_sidestep_sfx", side_effect=lambda: audio_starts.append(len(triggers))) as play_sfx, \
             patch.object(pygame.time, "Clock", FixedClock), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_pressed", side_effect=[defaultdict(bool, s) for s in states]), \
             patch.object(pygame.key, "get_focused", return_value=True):
            game.main()

        self.assertEqual(
            triggers,
            [
                ((-1.0, 0.0), True),
                ((1.0, 0.0), True),
                ((-1.0, 0.0), True),
                ((1.0, 0.0), True),
                ((-1.0, 0.0), True),
            ],
        )
        self.assertEqual(play_sfx.call_count, 5)
        self.assertEqual(audio_starts, [0, 1, 2, 3, 4])
        action.assert_not_called()

    def test_switch_in_settings_silences_the_sidestep_without_a_restart(self):
        settings = UserSettings(sidestep_sound=False)
        worlds, heard, saved = [], [], []

        class RecordingProgress(Progress):
            def __init__(self, *args):
                super().__init__(*args)
                worlds.append(self)

        class FixedClock:
            def tick(self, rate):
                return 30

        def press(key):
            return pygame.event.Event(pygame.KEYDOWN, key=key)

        release = pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE)
        events = [
            [press(pygame.K_SPACE)],  # A silent sidestep.
            [release, press(pygame.K_o)],
            [press(pygame.K_s)],
            [press(pygame.K_SPACE)],  # Switches the sound on.
            [release, press(pygame.K_ESCAPE)],
            [press(pygame.K_SPACE)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        with patch.object(sys, "argv", ["main.py", "--scene", "campus"]), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "Progress", RecordingProgress), \
             patch.object(game, "load_user_settings", return_value=settings), \
             patch.object(game, "save_user_settings", side_effect=lambda s: saved.append(s.sidestep_sound)), \
             patch.object(game, "play_sfx") as action, \
             patch.object(game, "play_sidestep_sfx", side_effect=lambda: heard.append(worlds[-1].sidesteps)), \
             patch.object(pygame.time, "Clock", FixedClock), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_pressed", side_effect=lambda: defaultdict(bool)), \
             patch.object(pygame.key, "get_focused", return_value=True):
            game.main()

        self.assertEqual(worlds[-1].sidesteps, 2)
        self.assertEqual(heard, [1])  # Only the second one, after the first had been counted.
        action.assert_called_once_with("action")
        self.assertEqual(set(saved), {True})

    def test_space_in_phone_modal_does_not_trigger_sidestep(self):
        triggers = []

        class RecordingPlayer(Player):
            def start_sidestep(self, direction=(0, 0)):
                triggers.append(direction)
                return super().start_sidestep(direction)

        class FixedClock:
            def tick(self, rate):
                return 20

        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, repeat=True)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        states = [{pygame.K_SPACE: True}] * 3 + [{}]

        with patch.object(sys, "argv", ["main.py", "--scene", "campus", "--phone", "home"]), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "Player", RecordingPlayer), \
             patch.object(game, "play_sfx") as action, \
             patch.object(game, "play_sidestep_sfx") as play_sfx, \
             patch.object(pygame.time, "Clock", FixedClock), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_pressed", side_effect=[defaultdict(bool, s) for s in states]), \
             patch.object(pygame.key, "get_focused", return_value=True):
            game.main()

        self.assertEqual(triggers, [])
        action.assert_called_once_with("action")
        self.assertEqual(play_sfx.call_count, 0)


if __name__ == "__main__":
    unittest.main()
