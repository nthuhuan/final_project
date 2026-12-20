"""Audio cues use separate channels and respect the common mute and volume."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame

from nthu_quest import audio
from nthu_quest.course import AFTER_CLASS_STORY, GOOD_MAIL, MailDraft
from nthu_quest.hud import HUD
from nthu_quest.progress import Progress
from nthu_quest.settings import load_audio_volumes, load_sidestep_start_ms


class AudioTests(unittest.TestCase):
    def setUp(self):
        pygame.init()
        state = patch.multiple(audio, _sounds={}, _loop_levels={}, _volumes=audio.DEFAULT_AUDIO_VOLUMES.copy(),
                               _volume_percent=80, _muted=False)
        state.start()
        self.addCleanup(state.stop)
        self.addCleanup(pygame.mixer.stop)
        self.addCleanup(pygame.mixer.music.set_volume, pygame.mixer.music.get_volume())
        audio.set_music_volume_percent(80)

    def test_individual_volumes_merge_and_validate(self):
        defaults = audio.DEFAULT_AUDIO_VOLUMES
        with TemporaryDirectory() as directory:
            path = Path(directory) / "map-settings.json"
            self.assertEqual(load_audio_volumes(defaults, path), defaults)
            path.write_text('{"audio_volumes":{"wind":0,"voice_2":1}}', encoding="utf-8")
            self.assertEqual(load_audio_volumes(defaults, path), {**defaults, "wind": 0, "voice_2": 1})
            for bad in (None, [], {"unknown": 0.1}, {"door": True}, {"wind": -1}, {"plane": 1.01},
                        {"voice_1": "0.5"}, {"bgm": float("nan")}):
                path.write_text(json.dumps({"audio_volumes": bad}), encoding="utf-8")
                with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "audio_volumes"):
                    load_audio_volumes(defaults, path)

    def test_master_adjustment_preserves_each_voice_and_loop_mix(self):
        audio._volumes.update(voice_0=0.64, voice_3=0.08, plane=0.4, wind=0)
        self.assertTrue(audio.play_sfx("voice_0"))
        voice = pygame.mixer.Channel(3)
        self.assertAlmostEqual(voice.get_volume(), 0.64, delta=0.01)
        audio.set_music_volume_percent(40)
        self.assertAlmostEqual(voice.get_volume(), 0.32, delta=0.01)
        self.assertTrue(audio.play_sfx("voice_3"))
        self.assertAlmostEqual(voice.get_volume(), 0.04, delta=0.01)
        self.assertFalse(audio.loop_sfx("wind"))
        with patch.object(pygame.mixer, "Channel") as channel:
            self.assertTrue(audio.loop_sfx("plane", gain=0.5, pan=0.5))
            channel.return_value.set_volume.assert_called_with(0.05, 0.1)

    def test_sidestep_offset_validation_and_legacy_default(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "map-settings.json"
            self.assertEqual(load_sidestep_start_ms(path), 100)
            for value in (0, 85.5, 120, 700):
                path.write_text(json.dumps({"sidestep_start_ms": value}), encoding="utf-8")
                self.assertEqual(load_sidestep_start_ms(path), value)
            for value in (True, "95", -1, 701, float("nan"), None):
                path.write_text(json.dumps({"sidestep_start_ms": value}), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "sidestep_start_ms"):
                    load_sidestep_start_ms(path)

    def test_sidestep_offset_skips_whole_frames_only_once_and_preserves_the_tail(self):
        self.addCleanup(pygame.mixer.music.stop)
        rate, bits, channels = pygame.mixer.get_init()
        frame_bytes = abs(bits) // 8 * channels
        original = pygame.mixer.Sound(str(audio.SIDESTEP_SFX_PATH)).get_raw()
        for ms in (100, 0, 120.5, 700):
            audio.start_background_music(80, sidestep_start_ms=ms)
            sound = audio._sounds["sidestep"]
            expected = original[round(ms * rate / 1000) * frame_bytes:]
            actual = sound.get_raw()
            self.assertEqual(len(actual), len(expected))
            ramp = round(rate * .002) * frame_bytes if ms else 0
            self.assertTrue(actual[ramp:] == expected[ramp:])
            for _ in range(2):
                self.assertTrue(audio.play_sidestep_sfx())
                self.assertIs(pygame.mixer.Channel(0).get_sound(), sound)

    def test_sidestep_is_decoded_before_first_input_even_when_muted(self):
        self.addCleanup(pygame.mixer.music.stop)
        self.assertTrue(audio.start_background_music(0))
        self.assertIsNotNone(audio._sounds.get("sidestep"))
        with patch.object(pygame.mixer, "Sound") as decode:
            self.assertFalse(audio.play_sidestep_sfx())
            audio.set_music_volume_percent(80)
            self.assertTrue(audio.play_sidestep_sfx())
            self.assertTrue(audio.play_sidestep_sfx())
            decode.assert_not_called()

    def test_silent_music_does_not_disable_effects_or_f8(self):
        self.addCleanup(pygame.mixer.music.stop)
        volumes = dict(audio.DEFAULT_AUDIO_VOLUMES, bgm=0, alarm=0)
        self.assertTrue(audio.start_background_music(80, volumes=volumes))
        self.assertFalse(audio.play_sfx("alarm"))
        self.assertTrue(audio.play_sfx("action"))
        audio.toggle_music_mute()
        self.assertFalse(audio.play_sfx("action"))
        audio.toggle_music_mute()
        self.assertTrue(audio.play_sfx("action"))
        self.assertEqual(pygame.mixer.music.get_volume(), 0)

    @patch("nthu_quest.audio.play_sfx")
    def test_phone_buttons_click_once_and_empty_space_and_scroll_are_silent(self, play):
        ui = HUD(Progress())
        screen = pygame.Surface((640, 480))
        ui.draw(screen, "校園", None, pygame.Vector2(100, 100), None)

        def click(rect):
            play.reset_mock()
            self.assertTrue(ui.handle_mouse_down(rect.center))
            play.assert_called_once_with("action")
            ui.draw_phone(screen)

        click(ui._hud_phone_btn)
        click(ui._phone_option_hitboxes[1][0])
        click(ui.modern_phone._option_hitboxes[0][0])
        click(ui.modern_phone._option_hitboxes[0][0])
        click(ui.modern_phone._home_btn)
        click(ui._phone_option_hitboxes[4][0])
        play.reset_mock()
        ui.handle_mouse_down(ui._phone_list_scrollbar.center)
        ui.handle_mouse_up()
        ui.phone_wheel(-1)
        ui.handle_mouse_down(ui._phone_rect.topleft)
        play.assert_not_called()
        click(ui._phone_back_btn)
        click(ui._phone_close_btn)

    @patch("nthu_quest.audio.play_sfx")
    def test_email_click_sound_requires_an_actual_submission(self, play):
        ui = HUD(Progress())
        ui.composer.open_email(lambda subject, body: None)
        screen = pygame.Surface((1200, 820))
        ui.composer.draw(screen, ui.type, ui._panel)
        send = ui.composer._send_btn.center
        ui.handle_mouse_down(send)
        play.assert_not_called()
        ui.handle_text_input("老師您好")
        ui.handle_mouse_down(send)
        play.assert_called_once_with("action")

    def test_bundled_sounds_decode_and_alarm_matches_the_flash(self):
        for name, (_, path, _) in audio._EFFECTS.items():
            sound = pygame.mixer.Sound(str(path))
            self.assertGreater(sound.get_length(), 0, name)
            self.assertTrue(any(sound.get_raw()), name)
        ui = HUD(Progress())
        with patch("nthu_quest.hud.play_sfx") as play:
            ui.trigger_alarm()
            ui.begin_frame(0)
            play.assert_called_once_with("alarm")
        self.assertAlmostEqual(ui._alarm_time, pygame.mixer.Sound(str(audio._EFFECTS["alarm"][1])).get_length(), places=3)

    def test_alarm_and_sidestep_mix_and_mute_together(self):
        self.assertTrue(audio.play_sfx("alarm"))
        self.assertTrue(audio.play_sidestep_sfx())
        alarm = pygame.mixer.Channel(1)
        self.assertIs(alarm.get_sound(), audio._sounds["alarm"])
        self.assertIs(pygame.mixer.Channel(0).get_sound(), audio._sounds["sidestep"])
        gain = alarm.get_volume()
        audio.set_music_volume_percent(40)
        self.assertAlmostEqual(alarm.get_volume(), gain / 2, delta=0.01)
        audio.toggle_music_mute()
        self.assertFalse(alarm.get_busy())
        self.assertFalse(audio.play_sfx("alarm"))
        audio.toggle_music_mute()
        self.assertTrue(audio.play_sfx("alarm"))
        audio.set_music_volume_percent(0)
        self.assertFalse(audio.play_sfx("alarm"))

    def test_doors_and_dialogue_mix_even_with_fewer_initial_channels(self):
        self.addCleanup(pygame.mixer.set_num_channels, pygame.mixer.get_num_channels())
        pygame.mixer.set_num_channels(4)
        self.assertTrue(audio.play_sfx("door"))
        self.assertTrue(audio.play_sfx("voice_0"))
        self.assertIs(pygame.mixer.Channel(7).get_sound(), audio._sounds["door"])
        audio.toggle_music_mute()
        self.assertFalse(pygame.mixer.Channel(7).get_busy())

    def test_missing_sample_or_device_does_not_stop_play(self):
        with patch.object(pygame.mixer, "get_init", return_value=None):
            self.assertFalse(audio.play_sfx("alarm"))
        with patch.object(pygame.mixer, "Sound", side_effect=pygame.error("missing")) as load, \
             patch("sys.stderr"):
            self.assertFalse(audio.play_sfx("alarm"))
            self.assertFalse(audio.play_sfx("alarm"))
            load.assert_called_once()
        self.assertTrue(audio.play_sidestep_sfx())

    @patch("nthu_quest.hud.play_sfx")
    def test_incoming_chats_ping_once_per_batch_not_on_send_or_reread(self, play):
        p = Progress()
        ui = HUD(p)
        p.english.say("我", "你好")
        p.notify("普通任務", "完成")
        ui.begin_frame(0)
        play.assert_not_called()
        p.english.greet_family()
        p.chats.reply("roommates", "checkin")
        ui.begin_frame(0)
        play.assert_called_once_with("message")
        ui.phone.go("chat_room", "roommates")
        p.chats.reply("roommates", "checkin")
        ui.begin_frame(1)
        self.assertEqual(play.call_count, 1)
        p.chats.note_lamp_broken()
        ui.begin_frame(0)
        self.assertEqual(play.call_count, 2)

    @patch("nthu_quest.hud.play_sfx")
    def test_teacher_email_pings_only_on_arrival(self, play):
        p = Progress()
        p.first.completed = True
        p.started.add("enrollment")
        ui = HUD(p)
        p.enrollment.send_mail(p, MailDraft(**GOOD_MAIL))
        ui.begin_frame(0)
        play.assert_not_called()
        p.advance(30)
        ui.begin_frame(0)
        p.enrollment.read_reply(0)
        ui.begin_frame(0)
        play.assert_called_once_with("message")

    def test_voice_follows_new_characters_not_redraws_spaces_or_punctuation(self):
        ui = HUD(Progress())
        screen = pygame.Surface((640, 480))
        for portrait in ("teacher", "clerk", "protagonist"):
            with self.subTest(portrait=portrait), patch("nthu_quest.hud.play_sfx") as play:
                ui.present("測試", "你，好 嗎？", kind="speech", portrait=portrait)
                ui.begin_frame(0.05)
                self.assertEqual(ui.dialog.revealed, 1)
                self.assertTrue(play.call_args.args[0].startswith("voice_"))
                ui.draw_speech_dialog(screen)
                rect = ui._speech_box_rect.copy()
                ui.begin_frame(0.05)
                self.assertEqual(ui.dialog.revealed, 2)
                ui.begin_frame(0.10)
                ui.draw_speech_dialog(screen)
                self.assertEqual(play.call_count, 1)
                ui.begin_frame(0.02)
                self.assertEqual(ui.dialog.revealed, 3)
                ui.begin_frame(0.05)
                self.assertEqual(ui.dialog.revealed, 5)
                self.assertEqual(play.call_count, 3)
                ui.begin_frame(1)
                self.assertFalse(ui.dialog.typing)
                ui.draw_speech_dialog(screen)
                self.assertEqual(ui._speech_box_rect, rect)
                self.assertEqual(play.call_count, 3)

    @patch("nthu_quest.hud.play_sfx")
    def test_dialogue_speed_scales_first_character_and_punctuation(self, play):
        ui = HUD(Progress())
        for speed in (10, 40):
            ui.dialogue_chars_per_second = speed
            ui.present("測試", "甲，乙。丙", kind="speech")
            for intervals, count in ((0.9, 0), (0.1, 1), (1, 2), (2.3, 2), (0.1, 3),
                                     (1, 4), (3.9, 4), (0.1, 5)):
                ui.begin_frame(intervals / speed)
                self.assertEqual(ui.dialog.revealed, count)
        self.assertEqual(play.call_count, 6)

    def test_skipping_speech_and_event_dialogs_never_play_a_backlog(self):
        ui = HUD(Progress())
        with patch("nthu_quest.hud.play_sfx") as play:
            ui.present("下課", AFTER_CLASS_STORY, kind="speech", portrait="protagonist")
            ui.activate()
            self.assertEqual(ui.dialog.revealed, len(AFTER_CLASS_STORY))
            ui.begin_frame(1)
            ui.activate()
            self.assertIsNone(ui.dialog)
            ui.present("確認", "確定嗎？")
            ui.begin_frame(1)
            self.assertFalse(ui.dialog.typing)
            ui.activate()
            self.assertIsNone(ui.dialog)
            play.assert_not_called()
