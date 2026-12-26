"""Achievements unlock with their goals, announce once, and survive saving."""
from collections import defaultdict
import json
import os
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame

from nthu_quest import game
from nthu_quest.achievements import ACHIEVEMENTS
from nthu_quest.badge_art import badge_image, badge_path
from nthu_quest.campus_dog import CampusDogs
from nthu_quest.course import CLASS_SCENE, GOOD_MAIL, LECTURE, MailDraft
from nthu_quest.dorm import CAPTCHA, DESCRIPTION, RESIDENCE, ROOM_SCENE, RepairDraft
from nthu_quest.hud import HUD
from nthu_quest.phone import Phone
from nthu_quest.places import NEARBY, PLACES, PlaceWatcher
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt
from nthu_quest.progress import Progress
from nthu_quest.savegame import load_game, save_game
from nthu_quest.slope import SlopeSlide
from shared_maps import campus_map
from test_savegame import _StubScenes


def setUpModule():
    pygame.init()


def finish_class(p):
    for index in range(len(LECTURE)):
        p.acknowledge_class(CLASS_SCENE, index)


def draw(ui, size=(1200, 820)):
    surface = pygame.Surface(size)
    ui.draw(surface, "校園", None, pygame.Vector2(), "")
    return surface


class UnlockTests(unittest.TestCase):
    def test_each_task_achievement_unlocks_only_when_its_own_goal_is_met(self):
        p = Progress()

        def unlocked():
            p.check_completion()
            return set(p.achievements)

        expected = set()
        self.assertEqual(unlocked(), expected)

        finish_class(p)
        expected.add("chinese_genius")
        self.assertEqual(unlocked(), expected)

        p.pickup_notebook()
        p.detour_to_atm("notebook")
        self.assertEqual(unlocked(), expected)  # holding an unpaid notebook is not buying it
        p.withdraw()
        expected.add("money_lover")
        self.assertEqual(unlocked(), expected)
        p.buy_notebook()
        expected.add("wordless_book")
        self.assertEqual(unlocked(), expected)

        p.english.request_original()
        p.english.send_address(p)
        p.advance(80)
        self.assertEqual(unlocked(), expected)  # arrived, but not picked up yet
        p.english.collect(p)
        expected.add("value_parcel")
        self.assertEqual(unlocked(), expected)
        p.english.file_form()
        p.english.load_printer(p)
        p.english.print_documents(p)
        self.assertEqual(unlocked(), expected)
        p.english.submit(p, "ielts_original")
        expected.add("wow_damn")
        self.assertEqual(unlocked(), expected)

        m = p.enrollment
        m.course_known = True
        m.send_mail(p, MailDraft(**GOOD_MAIL))
        p.advance(30)
        m.read_reply(0)
        self.assertEqual(unlocked(), expected)  # the teacher agreeing is not the end of it
        m.confirmed = True
        expected.add("course_add_master")
        self.assertEqual(unlocked(), expected)

        p.repair.transition(p, ROOM_SCENE, "li-dorm-1f")
        p.repair.transition(p, "li-dorm-1f", ROOM_SCENE)
        self.assertEqual(unlocked(), expected)
        p.repair.submit(p, RepairDraft(True, *RESIDENCE, RESIDENCE, "照明", "日光燈", DESCRIPTION, True, CAPTCHA))
        expected.add("edison")
        self.assertEqual(unlocked(), expected)

        p.card.lose(p)
        p.card.known = True
        p.card.report(p, reason=True, details=True, refund="none", immediate=True)
        p.card.pay(p)
        self.assertEqual(unlocked(), expected)
        p.advance(p.card.ready_at - p.minutes)
        p.card.collect(p)
        expected.add("six_seven")
        self.assertEqual(unlocked(), expected)

    def test_place_achievements_unlock_on_arrival(self):
        for place, achievement in (("construction", "construction_ruins"), ("chenggong_lake", "dyy_love")):
            with self.subTest(place=place):
                p = Progress()
                p.visited.add(place)
                p.check_completion()
                self.assertEqual(p.achievements, {achievement})

    def test_expedition_needs_both_the_garden_and_the_tomb(self):
        for first, second in (("mei_garden", "mei_tomb"), ("mei_tomb", "mei_garden")):
            with self.subTest(first=first):
                p = Progress()
                p.visited.add(first)
                p.check_completion()
                self.assertEqual(p.achievements, set())
                p.visited.add(second)
                p.check_completion()
                self.assertEqual(p.achievements, {"mei_yiqi_expedition"})

    def test_sidestep_master_needs_ten(self):
        p = Progress()
        p.sidesteps = 9
        p.check_completion()
        self.assertEqual(p.achievements, set())
        p.sidesteps = 10
        p.check_completion()
        self.assertEqual(p.achievements, {"sidestep_master"})

    def test_no_condition_says_first_time(self):
        for achievement in ACHIEVEMENTS:
            self.assertNotIn("第一次", achievement.name + achievement.condition)

    def test_unlock_is_announced_once_with_its_badge(self):
        p = Progress()
        finish_class(p)
        for _ in range(3):
            p.check_completion()
        notes = [n for n in p.notifications if n.badge]
        self.assertEqual([(n.title, n.body, n.badge) for n in notes],
                         [("解鎖成就：中文小天才", "上完中文課", "chinese_genius")])

    def test_new_game_starts_grey_again(self):
        p = Progress()
        finish_class(p)
        p.visited.add("chenggong_lake")
        p.sidesteps = 10
        p.check_completion()
        p.reset()
        p.check_completion()
        self.assertEqual(p.achievements, set())


class BadgeArtTests(unittest.TestCase):
    def test_every_achievement_has_both_badge_images(self):
        for achievement in ACHIEVEMENTS:
            for unlocked in (True, False):
                self.assertTrue(badge_path(achievement.id, unlocked).is_file(), achievement.id)

    def test_locked_badge_is_grey_and_unlocked_badge_is_not(self):
        def has_colour(image):
            return any(max(c[:3]) - min(c[:3]) > 12 for x in range(0, 64, 4) for y in range(0, 64, 4)
                       if (c := tuple(image.get_at((x, y))))[3] > 200)

        for achievement in ACHIEVEMENTS:
            self.assertTrue(has_colour(badge_image(achievement.id, True, 64)), achievement.id)
            self.assertFalse(has_colour(badge_image(achievement.id, False, 64)), achievement.id)


class PhonePageTests(unittest.TestCase):
    def test_home_opens_the_achievement_page_with_the_unlocked_count(self):
        p = Progress()
        phone = Phone(p)
        option = next(o for o in phone.view().options if o.label == "成就")
        self.assertEqual(option.detail, f"已解鎖 0 / {len(ACHIEVEMENTS)}")
        finish_class(p)
        p.check_completion()
        option.action()
        self.assertEqual((phone.page, phone.view().title, phone.view().subtitle),
                         ("achievements", "成就", f"已解鎖 1 / {len(ACHIEVEMENTS)}"))
        phone.back()
        self.assertEqual(phone.page, "home")

    def test_condition_stays_hidden_until_unlocked(self):
        p = Progress()
        ui = HUD(p)
        ui.phone.opened = True
        ui.phone.go("achievements")

        def texts():
            ui.type.images.clear()
            draw(ui)
            ui.phone_wheel(-100)
            draw(ui)
            ui.phone_wheel(100)
            return {key[0] for key in ui.type.images}

        shown = texts()
        self.assertTrue({a.name for a in ACHIEVEMENTS} <= shown)
        self.assertFalse({a.condition for a in ACHIEVEMENTS} & shown)
        p.achievements.add("money_lover")
        shown = texts()
        self.assertIn("成功領錢", shown)
        self.assertNotIn("上完中文課", shown)

    def test_every_achievement_can_be_scrolled_into_view(self):
        ui = HUD(Progress(), ui_scale=1.4, text_scale=1.2)
        ui.phone.opened = True
        ui.phone.go("achievements")
        ui.progress.achievements = {a.id for a in ACHIEVEMENTS}
        draw(ui)
        ui.phone_wheel(-100)
        ui.type.images.clear()
        draw(ui)
        self.assertIn(ACHIEVEMENTS[-1].name, {key[0] for key in ui.type.images})

    def test_wall_scrolls_by_keyboard_and_wheel_when_the_window_is_small(self):
        ui = HUD(Progress(), text_scale=1.2)
        ui.phone.opened = True
        ui.phone.go("achievements")
        draw(ui, (640, 420))
        self.assertGreater(ui._phone_body_max, 0)
        ui.key(pygame.K_s)
        draw(ui, (640, 420))
        self.assertGreater(ui.phone.scroll, 0)
        ui.key(pygame.K_w)
        draw(ui, (640, 420))
        self.assertEqual(ui.phone.scroll, 0)
        for _ in ACHIEVEMENTS:
            ui.phone_wheel(-1)
        draw(ui, (640, 420))
        self.assertEqual(ui.phone.scroll, ui._phone_body_max)
        # Confirm does nothing here, and leaving still works.
        ui.key(pygame.K_RETURN)
        self.assertEqual(ui.phone.page, "achievements")
        ui.key(pygame.K_a)
        self.assertEqual(ui.phone.page, "home")


class ToastTests(unittest.TestCase):
    @staticmethod
    def tick(ui, dt):
        draw(ui)
        ui.begin_frame(dt)

    def ui(self):
        ui = HUD(Progress())
        ui.begin_frame(0)
        self.tick(ui, 10)  # let the welcome note expire
        return ui

    def show_next(self, ui):
        self.tick(ui, 6)
        return ui._toast.title if ui._toast_time else None

    def test_achievements_take_turns_before_the_newest_ordinary_note(self):
        ui = self.ui()
        p = ui.progress
        p.notify("舊通知", "")
        p.notify("任務完成", "")
        p.notify("成就一", "", badge="chinese_genius")
        p.notify("成就二", "", badge="money_lover")
        self.assertEqual([self.show_next(ui) for _ in range(4)], ["成就一", "成就二", "任務完成", None])

    def test_an_ordinary_note_does_not_cut_an_achievement_short(self):
        ui = self.ui()
        ui.progress.notify("成就一", "", badge="chinese_genius")
        self.tick(ui, 1)
        ui.progress.notify("任務完成", "")
        self.tick(ui, 1)
        self.assertEqual(ui._toast.title, "成就一")
        self.tick(ui, 6)
        self.assertEqual(ui._toast.title, "任務完成")

    @patch("nthu_quest.hud.play_sfx")
    def test_each_badge_chimes_once_when_visible_after_speech(self, play):
        ui = self.ui()
        ui.progress.notify("成就一", "", badge="chinese_genius")
        ui.progress.notify("成就二", "", badge="money_lover")
        ui.present("老師", "下課", kind="speech")
        ui.activate()
        self.tick(ui, 0)
        self.tick(ui, 10)
        play.assert_not_called()
        ui.dismiss()
        self.tick(ui, 0)
        self.tick(ui, 1)
        play.assert_called_once_with("achievement")
        self.tick(ui, 5)
        self.tick(ui, 0)
        self.tick(ui, 6)
        self.assertEqual(play.call_count, 2)
        play.assert_called_with("achievement")

    def test_ordinary_notes_still_replace_each_other_at_once(self):
        ui = self.ui()
        ui.progress.notify("第一則", "")
        self.tick(ui, 1)
        ui.progress.notify("第二則", "")
        self.tick(ui, 1)
        self.assertEqual((ui._toast.title, ui._toast_queue), ("第二則", []))

    @patch("nthu_quest.hud.play_sfx")
    def test_new_notices_wait_for_a_crash_but_the_current_one_stays(self, play):
        ui = self.ui()
        ui.progress.notify("舊通知", "")
        self.tick(ui, 1)
        ui.hold_toasts(.9)
        ui.progress.notify("成就一", "", badge="pothole")
        for _ in range(8):
            self.tick(ui, .1)
            self.assertEqual(ui._toast.title, "舊通知")
        play.assert_not_called()
        self.tick(ui, .11)
        self.assertEqual((ui._toast.title, ui._toast_time), ("成就一", 6))
        self.tick(ui, .1)
        play.assert_called_once_with("achievement")

    def test_toast_waits_while_a_speech_box_covers_it(self):
        ui = self.ui()
        ui.progress.notify("成就一", "", badge="chinese_genius")
        self.tick(ui, 0)
        ui.present("承辦人", "你好", kind="speech")
        self.tick(ui, 30)
        ui.dismiss()
        self.assertEqual((ui._toast.title, ui._toast_time), ("成就一", 6))

    def test_toast_waits_while_the_campus_map_hides_the_hud(self):
        ui = self.ui()
        ui.progress.notify("成就一", "", badge="dyy_love")
        ui.begin_frame(0)
        for _ in range(10):
            ui.begin_frame(1)  # the map draws instead of the HUD
        self.assertEqual((ui._toast.title, ui._toast_time), ("成就一", 6))


class PlaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.watcher = PlaceWatcher(cls.campus)

    def shape(self, place):
        return next(shape for name, shape, _ in self.watcher.areas if name == place)

    def standing(self, place):
        """A spot on foot that counts as being at `place`."""
        _, reach = PLACES[place]
        area = self.shape(place).bounds.inflate(reach * 2, reach * 2)
        for x in range(area.left, area.right, 3):
            for y in range(area.top, area.bottom, 3):
                if place in self.watcher.at((x, y)) and self.campus.can_stand(pygame.Vector2(x, y), 1):
                    return x, y

    def test_every_place_is_on_the_map_and_can_be_walked_to(self):
        self.assertEqual({place for place, _, _ in self.watcher.areas}, set(PLACES))
        self.assertEqual(sum(place == "construction" for place, _, _ in self.watcher.areas), 2)
        for place in PLACES:
            self.assertIsNotNone(self.standing(place), place)

    def test_being_near_the_lake_is_enough_but_only_up_to_the_limit(self):
        shape = self.shape("chenggong_lake")
        edge = shape.bounds.topleft + pygame.Vector2(max(shape.mask.outline()))  # easternmost water
        self.assertIn("chenggong_lake", self.watcher.at(edge + (NEARBY, 0)))
        self.assertNotIn("chenggong_lake", self.watcher.at(edge + (NEARBY + 1, 0)))

    def test_the_garden_has_to_be_entered(self):
        shape = self.shape("mei_garden")
        edge = shape.bounds.topleft + pygame.Vector2(min(shape.mask.outline()))  # westernmost grass
        self.assertIn("mei_garden", self.watcher.at(edge))
        self.assertNotIn("mei_garden", self.watcher.at(edge - (1, 0)))

    def test_the_rest_of_campus_is_nowhere_special(self):
        self.assertEqual(self.watcher.at(self.campus.landmarks["新齋"].entrance), set())
        self.assertEqual(self.watcher.at((0, 0)), set())

    def test_playing_by_the_lake_and_sidestepping_unlocks_both(self):
        worlds = []

        class RecordingProgress(Progress):
            def __init__(self, *args):
                super().__init__(*args)
                worlds.append(self)

        class FixedClock:
            def tick(self, rate):
                return 1

        space = [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
                 pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)]
        events = [*[space] * 10, [pygame.event.Event(pygame.QUIT)]]
        x, y = self.standing("chenggong_lake")
        with patch.object(sys, "argv", ["main.py", "--scene", "campus", "--at", str(x), str(y)]), \
             patch.object(game, "CampusMap", return_value=self.campus), \
             patch.object(game, "Progress", RecordingProgress), \
             patch.object(game, "play_sidestep_sfx"), \
             patch.object(pygame.time, "Clock", FixedClock), \
             patch.object(pygame.event, "get", side_effect=events), \
             patch.object(pygame.key, "get_pressed", side_effect=lambda: defaultdict(bool)), \
             patch.object(pygame.key, "get_focused", return_value=True):
            game.main()
        pygame.init()
        self.assertEqual(worlds[-1].sidesteps, 10)
        self.assertEqual(worlds[-1].achievements, {"dyy_love", "sidestep_master"})


class SaveTests(unittest.TestCase):
    def reload(self, p, edit=None):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "savegame.json"
            save_game(path, _StubScenes(), p, Phone(p), PlayerArt(), saved_at=1000.0)
            if edit:
                data = json.loads(path.read_text(encoding="utf-8"))
                edit(data)
                path.write_text(json.dumps(data), encoding="utf-8")
            loaded = Progress()
            ok, _, _ = load_game(path, _StubScenes(), loaded, Phone(loaded), PlayerArt(), now=1000.0)
        self.assertTrue(ok)
        return loaded

    def test_slide_follows_the_real_steps_and_only_happens_once_per_save(self):
        campus = campus_map()
        for start in ((1675, 2370), (1663, 2422)):
            with self.subTest(start=start):
                slide = SlopeSlide(campus)
                p = Progress()
                player = Player(start, radius=1)
                player.start_sidestep((0, -1))
                self.assertTrue(slide.update(player, p, 1/60))
                self.assertFalse(player.sidestepping)
                self.assertFalse(p.achievements)
                for _ in range(100):
                    before = player.position.copy()
                    self.assertTrue(slide.update(player, p, 1/60))
                    self.assertTrue(campus.can_move(before, player.position, player.radius))
                    self.assertLessEqual(before.distance_to(player.position), 3)
                    if not slide.active:
                        break
                self.assertLess(player.position.distance_to((1720, 2505)), 1)
                self.assertEqual(p.achievements, {"two_one_slope"})
                loaded = self.reload(p)
                player.position.update(start)
                self.assertFalse(SlopeSlide(campus).update(player, loaded, 1/60))
                self.assertEqual([n.title for n in loaded.notifications if n.badge], ["解鎖成就：唉呦我去"])
                loaded.reset()
                self.assertTrue(slide.update(player, loaded, 1/60))

    def test_other_stairs_and_the_lower_landing_do_not_trigger_a_slide(self):
        slide = SlopeSlide(campus_map())
        for point in ((1844, 2543), (1720, 2505), (1680, 2410)):
            self.assertFalse(slide.update(Player(point, radius=1), Progress(), 0.1))

    def test_dog_encounter_needs_a_clear_path_on_the_same_level_and_survives_reload(self):
        campus = campus_map()
        pair = CampusDogs.spawn(campus, Random(1))
        dog, companion = pair.dogs
        p = Progress()
        near = dog.position + (-11, 7)
        pair.update(0.1, dog.position + (NEARBY + 1, 0), p)
        with patch.object(campus, "elevation", "bridge"):
            pair.update(0.1, near, p)
        with patch.object(campus, "can_move", return_value=False):
            pair.update(0.1, near, p)
        self.assertFalse(p.achievements)
        pair.update(0.1, near, p)
        self.assertEqual(p.achievements, {"woof_woof"})
        loaded = self.reload(p)
        self.assertEqual(loaded.achievements, {"woof_woof"})
        pair.update(0.1, companion.position, loaded)
        self.assertEqual([n.title for n in loaded.notifications if n.badge], ["解鎖成就：汪汪汪"])

    def test_either_dog_can_greet_the_player(self):
        campus = campus_map()
        for index in (0, 1):
            pair = CampusDogs.spawn(campus, Random(1))
            dog, other = pair.dogs[index], pair.dogs[1-index]
            self.assertGreater(dog.position.distance_to(other.position), NEARBY)
            p = Progress()
            pair.update(0.1, dog.position, p)
            self.assertEqual(p.achievements, {"woof_woof"})
            self.assertGreater(dog.pause, other.pause)

    def test_dogs_take_turns_leading_and_stopping(self):
        pair = CampusDogs.spawn(campus_map(), Random(1))
        first, second = pair.dogs
        p = Progress()
        leads, stops = set(), set()
        for _ in range(300):
            pair.update(0.1, (0, 0), p)
            gap = first.distance - second.distance
            if abs(gap) > 10:
                leads.add(gap > 0)
            if first.moving != second.moving:
                stops.add(first.moving)
            self.assertLess(first.position.distance_to(second.position), 40)
        self.assertEqual(leads, {True, False})
        self.assertEqual(stops, {True, False})

    def test_dog_wanders_on_walkable_roads_even_when_player_is_on_bridge(self):
        campus = campus_map()
        p = Progress()
        destinations = []
        with patch.object(campus, "elevation", "bridge"):
            for seed in (0, 1):
                pair = CampusDogs.spawn(campus, Random(seed))
                start = pair.dogs[0].position.copy()
                for _ in range(350):
                    before = [dog.position.copy() for dog in pair.dogs]
                    pair.update(0.1, (0, 0), p)
                    for pos, dog in zip(before, pair.dogs):
                        self.assertLessEqual(pos.distance_to(dog.position), 2.501)
                        self.assertTrue(campus._stand_at_level(dog.position, 1, "ground"))
                    self.assertEqual(campus.elevation, "bridge")
                for dog in pair.dogs:
                    self.assertGreater(start.distance_to(dog.position), 100)
                destinations.append(pair.dogs[0].position)
        self.assertNotEqual(*destinations)

    def test_unlocked_achievements_survive_a_reload_without_a_second_announcement(self):
        p = Progress()
        finish_class(p)
        p.check_completion()
        loaded = self.reload(p)
        before = len(loaded.notifications)
        loaded.check_completion()
        self.assertEqual(loaded.achievements, {"chinese_genius"})
        self.assertEqual(len(loaded.notifications), before)
        self.assertEqual([n.badge for n in loaded.notifications if n.badge], ["chinese_genius"])

    def test_saves_from_before_achievements_light_up_silently(self):
        p = Progress()
        finish_class(p)

        def strip(data):
            del data["progress"]["achievements"]
            for note in data["progress"]["notifications"]:
                del note["badge"]

        loaded = self.reload(p, strip)
        before = len(loaded.notifications)
        loaded.check_completion()
        self.assertEqual(loaded.achievements, {"chinese_genius"})
        self.assertEqual(len(loaded.notifications), before)

    def test_partial_progress_survives_a_reload(self):
        p = Progress()
        p.visited.add("mei_garden")
        p.sidesteps = 7
        loaded = self.reload(p)
        self.assertEqual((loaded.visited, loaded.sidesteps), ({"mei_garden"}, 7))

        def strip(data):
            del data["progress"]["visited"], data["progress"]["sidesteps"]

        loaded = self.reload(p, strip)
        self.assertEqual((loaded.visited, loaded.sidesteps), (set(), 0))

    def test_unknown_achievements_in_a_save_are_dropped(self):
        def edit(data):
            data["progress"]["visited"] = ["moon"]
            data["progress"]["achievements"] = ["edison", "made_up"]
            data["progress"]["notifications"][0]["badge"] = "made_up"

        loaded = self.reload(Progress(), edit)
        self.assertEqual(loaded.achievements, {"edison"})
        self.assertEqual(loaded.visited, set())
        self.assertEqual(loaded.notifications[0].badge, "")


if __name__ == "__main__":
    unittest.main()
