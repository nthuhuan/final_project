"""Choosing a language, keeping it in the save file, and an English version without gaps."""
import json
import os
from pathlib import Path
import re
from string import Formatter
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame

from nthu_quest import language, strings
from nthu_quest.course import _asks_to_add
from nthu_quest.hud import Dialog
from nthu_quest.interior import IndoorRenderer
from nthu_quest.llm import _ask, build_chat_messages, build_email_review_messages, parse_chat_response
from nthu_quest.phone import Phone
from nthu_quest.player_art import PlayerArt
from nthu_quest.progress import Progress
from nthu_quest.savegame import save_game
from nthu_quest.scenes import INDOOR_SCENES
from nthu_quest.schematic_map import CampusSchematicMap
from nthu_quest.text import Type
from shared_maps import campus_map, interior_map
from test_savegame import _StubScenes

CHINESE = re.compile(r"[\u3000-\u303f\u3400-\u9fff\uff00-\uffef]")
# The team keeps its own names, and the notes for the AI quote what it must repeat.
MAY_QUOTE_CHINESE = {"cutscene.made_by", "llm.chat_language", "llm.email_language"}


def english():
    return strings.TextCatalog(strings.LANGUAGES["en"])


def speaking(code):
    """The texts of another language for this test. Constants read on import stay Chinese."""
    return patch.multiple(strings, _catalog=strings.TextCatalog(strings.LANGUAGES[code]), _language=code)


def press(key):
    return pygame.event.Event(pygame.KEYDOWN, key=key)


class EnglishTextTests(unittest.TestCase):
    def test_every_text_has_an_english_one_that_uses_only_its_parameters(self):
        def parameters(template):
            found = set()
            for _, name, spec, _ in Formatter().parse(template):
                if name is not None:
                    found |= {name} | parameters(spec)
            return found

        chinese, translated = strings.TextCatalog(), english()
        self.assertEqual(set(translated.messages), set(chinese.messages))
        for key, text in translated.messages.items():
            with self.subTest(key=key):
                if key in MAY_QUOTE_CHINESE:
                    continue
                self.assertIsNone(CHINESE.search(text))
                if key != "llm.raw_01":  # Shown to the model as it stands, braces and all.
                    self.assertLessEqual(parameters(text), parameters(chinese.messages[key]))

    def test_every_name_that_the_game_can_show_is_translated(self):
        campus = campus_map()
        names = {label["text"] for scene in (None, *INDOOR_SCENES) for label in interior_map(scene).labels}
        names |= {point.name for scene in (None, *INDOOR_SCENES) for point in interior_map(scene).checkpoints.values()}
        names |= {point.name for point in campus.checkpoints.values()} | set(campus.landmarks) | set(campus.atms)
        code = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "nthu_quest").glob("*.py"))
        names |= {name for name in strings.TextCatalog().labels if len(name) > 1 and f'"{name}"' in code}
        translated = english()
        for name in sorted(names):
            # Stairs that one walks through are never named on screen.
            if CHINESE.search(name) and not name.startswith("樓梯換層"):
                with self.subTest(name=name):
                    self.assertIsNone(CHINESE.search(translated.label(name)))
        self.assertLessEqual(set(translated.map_labels), set(campus.landmarks))
        self.assertFalse([name for name in translated.map_labels.values() if CHINESE.search(name)])

    def test_the_english_game_shows_no_chinese_and_cuts_no_heading(self):
        """In a process of its own, because most texts are read when the game is imported."""
        script = r'''
import os, re, sys
sys.path[:0] = [r"%s", r"%s"]
import pygame
from nthu_quest import strings
strings.set_language("en")
drawn = set()
class Spy(pygame.font.Font):
    def render(self, text, *args, **kwargs):
        drawn.add(text)
        return super().render(text, *args, **kwargs)
pygame.font.Font = Spy
pygame.init()
screen = pygame.display.set_mode((1680, 952))
from nthu_quest import cutscene, game
from nthu_quest.hud import HUD
from nthu_quest.progress import Progress
pages = ("home", "tasks", "achievements", "browser", "form", "email", "enrollment", "compose", "card_system", "card_report",
         "wait", "repair_home", "repair_form", "repair_record", "guide", "profile", "notifications")
for stage in (None, "after-class", "mail-replied", "card-lost", "card-ready", "accepted", "repair-fault", "ending"):
    for page in (None, *pages):
        progress = Progress()
        if stage:
            game.preview_progress(progress, stage)
        ui = HUD(progress)
        ui.set_ui_scale(1.4)
        ui.set_text_scale(1.2)
        if page is None:
            ui.bag_open = True
        else:
            ui.phone.opened = True
            if page != "home":
                ui.phone.go(page)
        ui.begin_frame(.02)
        ui.draw(screen, strings.tr("scenes.scene_titles_10"), None, pygame.Vector2(), strings.tr("interactions.prompt_04", value=2, value_2=4))
scene = cutscene.opening()
while not scene.over:
    scene.update(.1)
    scene.draw(screen)
left = sorted(text for text in drawn if re.search("[\u3400-\u9fff]", text))
cut = sorted(text for text in drawn if text.endswith("\u2026") and len(text) < 26)
print(ascii((left, cut)))
''' % (ROOT, ROOT / ".deps")
        result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, env=dict(os.environ))
        self.assertEqual(result.returncode, 0, result.stderr[-2000:])
        self.assertEqual(result.stdout.strip().splitlines()[-1], "([], [])")


class ChoiceTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.save = Path(folder.name) / "savegame.json"

    def settled(self, *argv):
        return language.settled(["--save-file", str(self.save), *argv])

    def write(self, **data):
        self.save.write_text(json.dumps({"version": 1, "progress": {}, **data}), encoding="utf-8")

    def test_a_new_game_asks_and_a_saved_one_never_does(self):
        self.assertIsNone(self.settled())
        self.write(language="en")
        self.assertEqual(self.settled(), "en")
        self.assertIsNone(self.settled("--new-game"))
        self.save.unlink()  # All it takes for the next player.
        self.assertIsNone(self.settled())

    def test_older_saves_are_chinese_and_unreadable_ones_begin_anew(self):
        self.write()
        self.assertEqual(self.settled(), "zh")
        self.write(language="tlh")
        self.assertEqual(self.settled(), "zh")
        for text in ("{", "[]", "{}", ""):
            self.save.write_text(text, encoding="utf-8")
            with self.subTest(text=text):
                self.assertIsNone(self.settled())

    def test_previews_never_ask_and_leave_the_players_save_alone(self):
        with patch.object(language, "SAVE_PATH", self.save):
            self.write(language="en")
            self.assertEqual(language.settled([]), "en")
            self.assertEqual(language.settled(["--overview"]), "en")
            for argv in (["--smoke-test"], ["--scene", "campus", "--at", "1", "2"], ["--quest", "3"]):
                with self.subTest(argv=argv):
                    self.assertEqual(language.settled(argv), "zh")
                    self.assertEqual(language.settled([*argv, "--language", "en"]), "en")

    def test_the_language_is_part_of_the_save(self):
        progress = Progress()
        for code in strings.LANGUAGES:
            with speaking(code):
                save_game(self.save, _StubScenes(), progress, Phone(progress), PlayerArt(), saved_at=1.0)
            self.assertEqual(json.loads(self.save.read_text(encoding="utf-8"))["language"], code)
            self.assertEqual(self.settled(), code)


class ScreenTests(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.addCleanup(strings.set_language, "zh")

    def ask(self, *events):
        with patch.object(pygame.event, "get", side_effect=[list(group) for group in events]):
            return language.ask()

    def test_keys_and_the_mouse_choose(self):
        self.assertEqual(self.ask([press(pygame.K_SPACE)]), "zh")
        self.assertEqual(self.ask([], [press(pygame.K_d)], [press(pygame.K_RETURN)]), "en")
        self.assertEqual(self.ask([press(pygame.K_RIGHT), press(pygame.K_LEFT)], [press(pygame.K_SPACE)]), "zh")
        page = language.LanguageScreen()
        page.draw(pygame.Surface((1200, 820)))
        for code, card in zip(strings.LANGUAGES, page.cards):
            page.chosen = None
            page.handle(pygame.event.Event(pygame.MOUSEMOTION, pos=card.center))
            self.assertEqual((page.codes[page.index], page.chosen), (code, None))
            page.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=card.center, button=1))
            self.assertEqual(page.chosen, code)
        page.chosen = None
        page.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(2, 2), button=1))
        self.assertIsNone(page.chosen)

    def test_closing_the_window_starts_nothing(self):
        self.assertIsNone(self.ask([], [pygame.event.Event(pygame.QUIT)]))
        with patch.object(language, "settled", return_value=None), patch.object(language, "ask", return_value=None):
            self.assertFalse(language.choose([]))
        with patch.object(language, "settled", return_value=None), patch.object(language, "ask", return_value="en"):
            self.assertTrue(language.choose([]))
        self.assertEqual((strings.language(), strings.tr("language.name")), ("en", "English"))

    def test_everything_fits_in_small_and_wide_windows(self):
        for size in ((640, 480), (1200, 820), (1680, 1000), (2400, 700)):
            for scale in (.6, 1.68):
                screen = pygame.Surface(size)
                page = language.LanguageScreen(scale)
                page.draw(screen)
                with self.subTest(size=size, scale=scale):
                    self.assertTrue(all(screen.get_rect().contains(card) for card in page.cards))
                    self.assertFalse(page.cards[0].colliderect(page.cards[1]))
        self.assertEqual(strings.language(), "zh")  # Looking up both languages changes nothing.

    def test_main_imports_the_game_only_after_the_choice_and_can_start_over(self):
        script = '''
import sys
sys.path.insert(0, r"%s")
import main
from nthu_quest import language
language.ask = lambda: None
main.main(["--new-game"])
assert "nthu_quest.game" not in sys.modules
started = []
main.subprocess.Popen = started.append
main.restart(["--save-file", "x y.json", "--new-game"])
assert started[0][0] == sys.executable and started[0][1].endswith("main.py")
assert started[0][2:] == ["--save-file", "x y.json", "--new-game"]
language.ask = lambda: "en"
import nthu_quest.game as game
seen = []
game._run = lambda argv: seen.append(list(argv)) or "new-game"
main.main(["--save-file", "x.json", "--new-game"])
assert seen == [["--save-file", "x.json", "--new-game"]] and len(started) == 2, (seen, started)
''' % ROOT
        result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, env=dict(os.environ))
        self.assertEqual(result.returncode, 0, result.stderr[-2000:])


class ReadingEnglishTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def test_lines_break_between_words(self):
        text = Type()
        sentence = "Don't pay NT$1,000 for the \"Student ID reissue\" (it isn't due)."
        words = {"Don't", "pay", "NT$1,000", "for", "the", "\"Student", "ID", "reissue\"", "(it", "isn't", "due)."}
        for width in range(90, 400, 10):
            lines = text.wrap(sentence, width, 16)
            with self.subTest(width=width):
                self.assertEqual(" ".join(lines), sentence)
                self.assertLessEqual({word for line in lines for word in line.split()}, words)

    def test_letters_appear_faster_but_the_voice_keeps_its_rhythm(self):
        def read(code, body, seconds):
            with speaking(code), patch("nthu_quest.hud.play_sfx") as sound:
                dialog = Dialog("", body, [], kind="speech", portrait="teacher")
                for _ in range(round(seconds * 60)):
                    dialog.advance_speech(1/60, 20 * strings.pace())
            return dialog.revealed, sound.call_count

        self.assertEqual(read("zh", "字" * 200, 5), (100, 100))
        letters, notes = read("en", "x" * 500, 5)
        self.assertAlmostEqual(letters, 260, delta=2)
        self.assertLess(notes, 100)
        # A full stop gives time to breathe; the one in a number does not.
        self.assertLess(read("en", "One. Two. Three. Four.", .3)[0], read("en", "One.Two.Three.Four", .3)[0])

    def test_signs_in_both_languages_are_not_doubled(self):
        floor = interior_map("learning-center-1f")
        written = [label["text"] for group in IndoorRenderer(floor).label_groups for label in group]
        self.assertLessEqual({"圖書館", "Library", "NTHU Gift Shop"}, set(written))
        with speaking("en"):
            shown = [strings.label(label["text"]) for group in IndoorRenderer(floor).label_groups for label in group]
        for name in ("Library", "NTHU Gift Shop", "Louisa Coffee", "International Conference Hall"):
            self.assertEqual(shown.count(name), 1, name)
        self.assertNotIn("LOUISA COFFEE", shown)

    def test_the_overview_names_every_place_that_a_task_leads_to(self):
        for code in strings.LANGUAGES:
            with speaking(code):
                overview = CampusSchematicMap(campus_map(), ui_scale=1.4, text_scale=1.2)
                overview._build_base(pygame.Rect(0, 0, 1680, 952))
            with self.subTest(language=code):
                self.assertLessEqual({"劉炯朗館", "學習資源中心", "第一綜合大樓", "第二綜合大樓", "風雲樓", "小吃部", "禮齋", "駐警隊"},
                                     set(overview.labelled))

    def test_an_email_in_either_language_can_ask_for_the_course(self):
        for text, asks in (("我想加簽中文課", True), ("I would like to add the Chinese course", True),
                           ("Please let me ENROLL in Chinese", True), ("我想加簽", False), ("Chinese is fun", False),
                           ("Please add me", False)):
            with self.subTest(text=text):
                self.assertIs(_asks_to_add(text), asks)

    def test_only_the_english_game_asks_the_ai_for_english(self):
        def prompts():
            return (build_chat_messages("family", [], "Hi", "")[0]["content"],
                    build_email_review_messages("Hello", "Hi", "")[0]["content"])

        self.assertFalse(any("[Language]" in prompt for prompt in prompts()))
        with speaking("en"):
            chat, email = prompts()
            senior = build_chat_messages("senior", [], "Hi", "")[0]["content"]
        self.assertIn("natural English", chat)
        self.assertIn("\"speaker\"", chat)
        self.assertIn("family_stage", chat.partition("[Language]")[2])
        self.assertNotIn("family_stage", senior)
        for name in ("年級", "科系", "學號", "姓名", "理由"):  # The game looks for exactly these.
            self.assertIn(name, email.partition("[Language]")[2])

    def test_an_english_reply_with_a_chinese_phrase_is_asked_for_once_more(self):
        def ask(*replies):
            """The reply shown when the AI answers like this one time after the other, and how often it was asked."""
            left = list(replies)
            answer = _ask(lambda *args, **kwargs: json.dumps({"speaker": "家人", "reply": left.pop(0)}), "key", "model", [],
                          lambda raw: parse_chat_response("family", raw))
            return answer["reply"], len(replies)-len(left)

        with speaking("en"):
            self.assertEqual(ask("We'll pack it.", "unused"), ("We'll pack it.", 1))
            self.assertEqual(ask("We'll整理好 it.", "We'll pack it."), ("We'll pack it.", 2))
            self.assertEqual(ask("We'll整理好 it.", "整理好就寄", "unused"), ("We'll整理好 it.", 2))
            self.assertEqual(ask("We'll整理好 it."), ("We'll整理好 it.", 1))  # The second call fails.
        self.assertEqual(ask("整理好就寄出！", "unused"), ("整理好就寄出！", 1))

    def test_a_list_that_ends_in_an_abbreviation_gets_no_second_full_stop(self):
        with speaking("en"):
            missing = strings.listed(["姓名", "學號"])
            self.assertTrue(missing.endswith("No."))
            texts = [strings.tr(key, value=missing) for key in ("llm.reply_02", "llm.reply_04", "course.clean_reply_02", "course.body_02")]
            texts.append(strings.tr("course.body_05")+missing+strings.tr("course.body_06"))
        for text in texts:
            self.assertNotIn("..", text)


if __name__ == "__main__":
    unittest.main()
