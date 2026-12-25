"""The opening and the ending: their beats, keys, sounds, words and photographs."""
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame

from nthu_quest import audio, cutscene
from nthu_quest.course import CLASS_SCENE, classroom_npcs
from nthu_quest.cutscene import Beat, Cutscene, Line, ending, opening
from nthu_quest.dorm import ROOM_SCENE
from nthu_quest.game import preview_progress
from nthu_quest.photos import Photographer
from nthu_quest.progress import Progress, TASK_IDS
from nthu_quest.quest import ATMQuest, FirstQuest, NotebookQuest
from nthu_quest.strings import tr

SIZES = (1200, 820), (1920, 1017), (960, 640), (700, 900)


def key(code, **more):
    return pygame.event.Event(pygame.KEYDOWN, key=code, **more)


def inked(surface):
    """The box around everything on a black surface that is not black."""
    surface.set_colorkey("black")
    boxes = pygame.mask.from_surface(surface).get_bounding_rects()
    return boxes[0].unionall(boxes[1:]) if boxes else None


def finished_progress():
    p = Progress(FirstQuest(), ATMQuest(), NotebookQuest())
    preview_progress(p, "ending")
    p.finish()
    return p


class CutsceneTests(unittest.TestCase):
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((64, 64))
        self.p = finished_progress()
        self.heard = []
        sounds = patch.object(cutscene, "play_sfx", self.heard.append)
        sounds.start()
        self.addCleanup(sounds.stop)
        self.addCleanup(audio.duck_music, 1.0)

    def scenes(self):
        return opening(), ending(self.p, lambda task: None)

    def test_both_are_short_and_end_by_themselves(self):
        for scene, seconds in zip(self.scenes(), ((18, 24), (28, 38))):
            self.assertGreater(scene.length, seconds[0])
            self.assertLess(scene.length, seconds[1])
            played = 0
            while not scene.over:
                scene.update(1/60)
                played += 1/60
            self.assertAlmostEqual(played, scene.length, delta=.5)

    def test_every_line_stays_long_enough_to_be_read(self):
        for scene in self.scenes():
            for beat in scene.beats:
                for line in beat.lines:
                    self.assertGreaterEqual(beat.length-beat.fade, line.end+1, line.text)

    def test_space_and_clicks_go_on_and_escape_leaves_the_scene(self):
        click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(0, 0))
        scene = opening()
        for event in (key(pygame.K_SPACE), click, key(pygame.K_ESCAPE)):
            scene.handle(event)  # Left over from the time before the scene.
        self.assertEqual((scene.index, scene.over), (0, False))
        scene.update(.1); scene.time = 1
        scene.handle(key(pygame.K_SPACE))
        self.assertEqual((scene.index, scene.time), (1, 0))
        scene.handle(key(pygame.K_SPACE, repeat=1))
        scene.handle(key(pygame.K_a))
        self.assertEqual(scene.index, 1)
        scene.handle(click)
        self.assertEqual((scene.index, scene.over), (2, False))
        scene.handle(key(pygame.K_ESCAPE))
        self.assertTrue(scene.over)
        last = opening()
        last.seek(last.length-.1)
        self.assertEqual(last.index, len(last.beats)-1)
        last.handle(key(pygame.K_RETURN))
        self.assertTrue(last.over)

    def test_the_last_picture_stays_until_the_game_takes_over(self):
        screen = pygame.Surface((640, 400))
        for scene in self.scenes():
            scene.seek(scene.length-.01)
            scene.update(.02)
            self.assertTrue(scene.over)
            scene.draw(screen)
            self.assertLess(sum(screen.get_at((320, 200))[:3]), 12)  # Faded out, not back at the first moment.

    def test_sounds_play_once_and_not_after_skipping(self):
        scene = opening()
        while scene.index == 0:
            scene.update(.05)
        self.assertEqual(self.heard, ["buzz", "buzz"])
        self.heard.clear()
        scene.update(.05)
        scene.handle(key(pygame.K_SPACE))
        while scene.index == 2:
            scene.update(.05)
        self.assertEqual(self.heard, ["message"])
        for scene in self.scenes():
            for beat in scene.beats:
                self.assertEqual([time for time, _ in beat.sounds], sorted(time for time, _ in beat.sounds))
                for time, name in beat.sounds:
                    self.assertIn(name, audio.DEFAULT_AUDIO_VOLUMES)
                    self.assertLess(time, beat.length)

    def test_music_is_quiet_during_a_scene_and_back_to_normal_afterwards(self):
        pygame.mixer.init()
        audio.set_music_volume_percent(80)
        usual = pygame.mixer.music.get_volume()
        scene = opening()
        scene.update(.01)
        self.assertLess(pygame.mixer.music.get_volume(), usual*.1)
        audio.set_music_volume_percent(80)  # The volume setting does not end the quiet.
        self.assertLess(pygame.mixer.music.get_volume(), usual*.1)
        scene.time = 1
        scene.handle(key(pygame.K_ESCAPE))
        self.assertAlmostEqual(pygame.mixer.music.get_volume(), usual, delta=.01)

    def test_every_moment_fits_windows_of_any_shape(self):
        for size in SIZES:
            screen = pygame.Surface(size)
            for scene in self.scenes():
                while not scene.over:
                    scene.draw(screen)
                    scene.time += .45
                    if scene.time >= scene.beat.length:
                        scene.next()

    def test_words_fit_on_the_picture(self):
        """Everything written in a scene leaves the edges of the window free."""
        blank = lambda screen, view, time: None
        for scene in self.scenes():
            for beat in scene.beats:
                for line in beat.lines:
                    for w, h in SIZES:
                        shown = Cutscene([Beat(9, blank, (Line(0, line.text, line.kind, line.who, line.at),))])
                        shown.time = 9
                        screen = pygame.Surface((w, h))
                        with patch.object(cutscene, "tr", return_value=" "):
                            shown.draw(screen)
                        box = inked(screen)
                        self.assertIsNotNone(box, line.text)
                        self.assertTrue(pygame.Rect(0, 0, w, h).inflate(-16, -6).contains(box), (line.text, w, h, box))

    def test_album_shows_every_errand_in_the_order_it_was_done(self):
        order = ["campus", "atm", "notebook", "card", "enrollment", "english", "repair"]
        for i, task in enumerate(order):
            self.p.completed_at[task] = 600+90*i
        asked = []
        def take(task):
            asked.append(task)
            return pygame.Surface((72, 48))
        scene = ending(self.p, take)
        self.assertEqual(asked, [])  # Nothing is photographed before its page.
        album = [beat for beat in scene.beats if beat.sounds and beat.sounds[0][1] == "action"]
        self.assertEqual(len(album), len(TASK_IDS))
        screen = pygame.Surface((960, 640))
        for _ in range(2):
            for beat in album:
                beat.paint(screen, screen.get_rect(), beat.length)
        self.assertEqual(asked, order)  # Once each, however long the page stays open.

    def test_credits_name_everybody_who_made_the_game(self):
        words = [line.text for line in ending(self.p, lambda task: None).beats[-1].lines]
        for name in ("林祐寬", "王柏程", "賴子桓"):
            self.assertTrue(any(name in text for text in words), name)
        self.assertIn(tr('cutscene.title'), words)

    def test_a_lamp_that_was_repaired_shines_only_in_the_ending(self):
        """The tube blinks in the morning, and it is dark in the evening until the message arrives."""
        def tube(scene, time):
            scene.seek(time)
            screen = pygame.Surface((640, 360))
            scene.draw(screen)
            return sum(screen.get_at((81*4, 10*4))[:3])
        start = opening().beats[0].length
        morning = [tube(opening(), start+1.7+i*.06) for i in range(14)]
        self.assertGreater(max(morning)-min(morning), 100)
        scene = ending(self.p, lambda task: None)
        lit = sum(beat.length for beat in scene.beats[:1+len(TASK_IDS)])
        self.assertGreater(tube(ending(self.p, lambda task: None), lit+3), tube(scene, lit+.5)+200)


class PhotographerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((64, 64))
        from shared_maps import campus_map, interior_map
        from nthu_quest.camera import Camera
        from nthu_quest.campus_renderer import CampusRenderer
        from nthu_quest.interactions import WorldActions
        from nthu_quest.interior import IndoorRenderer
        from nthu_quest.player import Player
        from nthu_quest.scenes import (CAMPUS_SECURITY_POINTS, EE_POINTS, FENGYUN_POINTS, GENERAL_2_POINTS,
                                       LI_DORM_POINTS, SceneManager)
        campus = campus_map()
        cls.rooms = {name: interior_map(name) for name in (*FENGYUN_POINTS, *EE_POINTS, *LI_DORM_POINTS,
                                                           *GENERAL_2_POINTS, *CAMPUS_SECURITY_POINTS)}
        cls.scenes = SceneManager(campus, interior_map(), Player((0, 0), radius=2), Camera(), cls.rooms)
        cls.world = WorldActions(cls.scenes, finished_progress(), lambda *args, **kwargs: None)
        cls.outdoors = CampusRenderer(campus)
        cls.indoors = {name: IndoorRenderer(cls.rooms[name], world_scale=cls.scenes.visual_scales.get(name, 1.0))
                       for name in (CLASS_SCENE, ROOM_SCENE, "fengyun-bookshop")}

    def test_every_errand_has_a_picture_with_the_protagonist_in_the_middle(self):
        from nthu_quest.player_art import character_frame
        photographer = Photographer(self.scenes, self.outdoors, self.indoors, self.world, classroom_npcs(self.scenes))
        nobody = pygame.Surface(character_frame("player").get_size(), pygame.SRCALPHA)
        for task in TASK_IDS:
            with self.subTest(task=task):
                picture = photographer.take(task)
                self.assertEqual(picture.get_size(), (432, 288))
                with patch("nthu_quest.photos.character_frame", return_value=nobody):
                    empty = photographer.take(task)
                empty.blit(picture, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
                person = inked(empty)
                self.assertIsNotNone(person, "nobody in the picture")
                self.assertTrue(picture.get_rect().inflate(-40, -40).contains(person), person)

    def test_a_place_that_is_not_loaded_is_left_out(self):
        photographer = Photographer(self.scenes, self.outdoors, {}, self.world)
        self.assertIsNone(photographer.take("notebook"))
        self.assertIsNone(photographer.take("repair"))

    def test_classmates_only_sit_in_the_photograph(self):
        before = self.indoors[CLASS_SCENE].npcs
        Photographer(self.scenes, self.outdoors, self.indoors, self.world, classroom_npcs(self.scenes)).take("campus")
        self.assertIs(self.indoors[CLASS_SCENE].npcs, before)


if __name__ == "__main__":
    unittest.main()
