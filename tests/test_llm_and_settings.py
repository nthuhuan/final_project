"""Tests for user settings, BGM volume, rich TextField, modern Chat/Email UI, and 3-state LLM flows."""
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame

from nthu_quest.audio import BGM_VOLUME, get_music_volume_percent, set_music_volume_percent
from nthu_quest.course import CLASS_SCENE, ENROLLMENT_INFO_FIELDS, IMPOLITE_REPLY, LECTURE
from nthu_quest.hud import HUD
from nthu_quest.llm import (
    LLMManager,
    ROOM_PERSONAS,
    build_room_context,
    parse_chat_response,
    parse_email_review_response,
)
from nthu_quest.progress import Progress
from nthu_quest.text_input import TextField
from nthu_quest.ui_common import cjk_font_path
from nthu_quest.user_settings import (
    DEFAULT_BGM_VOLUME_PERCENT,
    DEFAULT_OPENAI_MODEL,
    UserSettings,
    bgm_percent_to_gain,
    load_user_settings,
    save_user_settings,
)


def _wait_for_poll(hud, predicate, timeout=2.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        hud.begin_frame(0.016)
        if predicate():
            return True
        time.sleep(0.01)
    return predicate()


class SettingsAndLLMTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((1000, 720))

    def finish_class(self, progress):
        for idx in range(len(LECTURE)):
            progress.acknowledge_class(CLASS_SCENE, idx)

    def test_bgm_volume_mapping_and_settings_persistence(self):
        self.assertAlmostEqual(bgm_percent_to_gain(80), BGM_VOLUME, places=6)
        self.assertAlmostEqual(bgm_percent_to_gain(0), 0.0, places=6)
        self.assertAlmostEqual(bgm_percent_to_gain(100), 0.25, places=6)
        self.assertEqual(UserSettings(bgm_volume_percent=150).bgm_volume_percent, 100)
        self.assertEqual(UserSettings(bgm_volume_percent=-20).bgm_volume_percent, 0)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "user-settings.json"
            self.assertEqual(load_user_settings(path).bgm_volume_percent, DEFAULT_BGM_VOLUME_PERCENT)
            self.assertFalse(load_user_settings(path).llm_enabled)

            saved = UserSettings(bgm_volume_percent=65, openai_api_key="sk-test-1234567890", openai_model="gpt-4.1-mini")
            save_user_settings(saved, path)
            reloaded = load_user_settings(path)
            self.assertEqual(reloaded.bgm_volume_percent, 65)
            self.assertEqual(reloaded.openai_api_key, "sk-test-1234567890")
            self.assertEqual(reloaded.openai_model, "gpt-4.1-mini")
            self.assertTrue(reloaded.llm_configured)
            self.assertFalse(reloaded.llm_enabled)
            self.assertIn("sk-t", reloaded.masked_api_key())
            self.assertIn("7890", reloaded.masked_api_key())

        set_music_volume_percent(55)
        self.assertEqual(get_music_volume_percent(), 55)
        set_music_volume_percent(80)

    def test_sidestep_sound_stays_on_unless_the_file_says_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "user-settings.json"
            self.assertTrue(load_user_settings(path).sidestep_sound)
            path.write_text('{"bgm_volume_percent": 25}', encoding="utf-8")  # Saved before the switch existed.
            self.assertTrue(load_user_settings(path).sidestep_sound)
            for value, expected in ((True, True), (False, False), (None, True), ("off", True)):
                path.write_text(json.dumps({"bgm_volume_percent": 25, "sidestep_sound": value}), encoding="utf-8")
                settings = load_user_settings(path)
                self.assertIs(settings.sidestep_sound, expected)
                self.assertEqual(settings.bgm_volume_percent, 25)
                save_user_settings(settings, path)
                self.assertIs(json.loads(path.read_text(encoding="utf-8"))["sidestep_sound"], expected)

    def test_sidestep_switch_saves_at_once_and_leaves_the_volume_alone(self):
        saved = []
        settings = UserSettings(bgm_volume_percent=40)
        ui = HUD(Progress(), user_settings=settings, on_save_settings=lambda s: saved.append(s.sidestep_sound))
        ui.key(pygame.K_o)
        ui.key(pygame.K_s)
        ui.key(pygame.K_d)  # Already on.
        self.assertEqual(saved, [])
        ui.key(pygame.K_a)
        ui.key(pygame.K_LEFT)
        self.assertEqual(saved, [False])
        ui.key(pygame.K_RIGHT)
        ui.activate()  # Space
        ui.key(pygame.K_RETURN)
        self.assertEqual(saved, [False, True, False, True])

        ui.draw(pygame.Surface((1000, 720)), "清華大學校園", None, pygame.Vector2(0, 0), None)
        ui.settings_modal.index = 0
        ui.handle_mouse_down(dict(ui.settings_modal._row_rects)["sidestep"].center)
        self.assertEqual(ui.settings_modal.ITEMS[ui.settings_modal.index], "sidestep")
        self.assertFalse(settings.sidestep_sound)
        self.assertEqual(settings.bgm_volume_percent, 40)
        self.assertTrue(ui.settings_modal.opened)

    def test_settings_rows_fit_above_the_status_message_in_every_window(self):
        for size in ((640, 480), (896, 672), (1200, 820), (1680, 1148)):
            with self.subTest(size=size):
                ui = HUD(Progress(), ui_scale=1.4, text_scale=1.2)
                ui.open_settings()
                ui.settings_modal.set_test_status("測試失敗", ok=False)
                with patch.object(ui.type, "paragraph") as paragraph:
                    ui.draw(pygame.Surface(size), "清華大學校園", None, pygame.Vector2(0, 0), None)
                names, rows = zip(*ui.settings_modal._row_rects)
                self.assertEqual(names, ui.settings_modal.ITEMS)
                status = paragraph.call_args.args[2]
                for above, below in zip(rows, (*rows[1:], status)):
                    self.assertGreater(above.h, ui.type.font(16).get_ascent())
                    self.assertLess(above.bottom, below.top)
                self.assertTrue(rows[0].contains(ui.settings_modal._volume_bar_rect))

    def test_textfield_cursor_selection_ime_and_whitespace_strip(self):
        field = TextField("你好清華大學", multiline=True)
        # Shift+Left selects last 2 characters
        field.handle_edit_key(pygame.K_LEFT, pygame.KMOD_SHIFT)
        field.handle_edit_key(pygame.K_LEFT, pygame.KMOD_SHIFT)
        self.assertEqual(field.selected_text, "大學")
        # Inserting text replaces selection
        field.insert("校園")
        self.assertEqual(field.text, "你好清華校園")
        self.assertFalse(field.has_selection)

        # Ctrl+A selects all and Backspace clears
        field.handle_edit_key(pygame.K_a, pygame.KMOD_CTRL)
        self.assertEqual(field.selected_text, "你好清華校園")
        field.handle_edit_key(pygame.K_BACKSPACE)
        self.assertEqual(field.text, "")

        # IME composition pauses Enter until committed, tracks long strings & live cursor
        long_comp = "老師您好我想要加簽這學期的中文課請問可以嗎"
        field.set_composition(long_comp, start=6, length=2)
        display, c_start, c_end, caret_disp = field._composed_string_and_bounds()
        self.assertEqual(display, long_comp)
        self.assertEqual(caret_disp, 6)
        self.assertTrue(field.handle_edit_key(pygame.K_RETURN))
        self.assertTrue(field.handle_edit_key(pygame.K_LEFT))
        field.insert("中")
        self.assertEqual(field.composition, "")
        self.assertEqual(field.text, "中")

        # API key field strips whitespace automatically
        key_field = TextField("", multiline=False, allow_whitespace=False)
        key_field.insert("sk-proj-abc 123\n456")
        self.assertEqual(key_field.text, "sk-proj-abc123456")

    def test_typed_words_move_to_the_next_line_in_one_piece(self):
        font = pygame.font.Font(cjk_font_path(), 19)
        letter = ("Dear Professor, I hope to add your class because I enjoyed the first lecture. "
                  "我是資工系一年級的學生，學號191104029，謝謝老師！")
        for width in (150, 260, 540):
            lines = TextField(letter, multiline=True).wrap_visual_lines(font, width)
            self.assertEqual("".join(line.text for line in lines), letter)
            self.assertEqual([line.start for line in lines[1:]], [line.end for line in lines[:-1]])
            for line in lines[:-1]:
                with self.subTest(width=width, line=line.text):
                    self.assertFalse(all(char.isascii() and char.isalnum() for char in letter[line.end-1:line.end+1]))
                    self.assertLessEqual(font.size(line.text.rstrip())[0], width)
        # A word longer than a line still has to break.
        self.assertGreater(len(TextField("a"*80, multiline=True).wrap_visual_lines(font, 150)), 1)

    def test_settings_modal_shortcuts_volume_and_key_editing(self):
        p = Progress()
        volumes = []
        saved_snapshots = []
        settings = UserSettings()
        ui = HUD(
            p,
            user_settings=settings,
            llm=LLMManager(caller=lambda *a, **kw: '{"ok":true}'),
            on_volume_change=volumes.append,
            on_save_settings=lambda s: saved_snapshots.append(s.to_dict()),
        )
        ui.key(pygame.K_o)
        self.assertTrue(ui.settings_modal.opened)
        ui.key(pygame.K_a)
        self.assertEqual(settings.bgm_volume_percent, 75)
        self.assertEqual(volumes[-1], 75)
        ui.key(pygame.K_d)
        self.assertEqual(settings.bgm_volume_percent, 80)

        ui.key(pygame.K_s)  # The sidestep switch.
        ui.key(pygame.K_s)
        ui.key(pygame.K_RETURN)
        self.assertTrue(ui.text_input_active)
        ui.handle_text_input("sk-live-abcdef 1234")
        ui.key(pygame.K_RETURN)
        self.assertFalse(ui.text_input_active)
        self.assertEqual(settings.openai_api_key, "sk-live-abcdef1234")
        self.assertEqual(settings.llm_status, "testing")
        self.assertTrue(_wait_for_poll(ui, lambda: settings.llm_enabled))

        ui.key(pygame.K_ESCAPE)
        self.assertFalse(ui.settings_modal.opened)
        self.assertTrue(saved_snapshots)

        ui.key(pygame.K_t)
        options = ui.phone.view().options
        idx = next(i for i, opt in enumerate(options) if opt.label == "設定")
        ui.phone.indices[ui.phone.path[-1]] = idx
        ui.phone.choose()
        self.assertTrue(ui.settings_modal.opened)

    def test_unavailable_model_never_unlocks_chat_and_manual_retry_is_allowed(self):
        settings = UserSettings(openai_api_key="test-secret", openai_model="removed")
        attempts = []

        def caller(key, model, messages, **kwargs):
            attempts.append((model, messages[-1]["content"]))
            if len(attempts) == 1:
                raise RuntimeError("找不到模型 " + key)
            return '{"ok":true}'

        ui = HUD(Progress(), user_settings=settings, llm=LLMManager(caller))
        ui.phone.opened = True
        ui.phone.go("chat")
        self.assertFalse(ui.phone.llm_enabled)
        self.assertTrue(_wait_for_poll(ui, lambda: settings.llm_status == "failed"))
        for _ in range(5):
            ui.begin_frame(0.016)
        ui.phone.go("chat_room", "family")
        ui.open_chat_composer("family")
        ui._send_llm_chat("family", "家人", "不能送出")
        self.assertFalse(ui.text_input_active)
        self.assertNotIn("自由輸入訊息", [o.label for o in ui.phone.view().options])
        self.assertIn("請家人寄成績單正本", [o.label for o in ui.phone.view().options])
        self.assertEqual(attempts, [("removed", "ping")])
        self.assertIn("失敗", ui.phone.llm_notice)
        ui.open_settings()
        self.assertIn("找不到模型", ui.settings_modal.status_message)
        self.assertNotIn("test-secret", ui.settings_modal.status_message)
        ui.settings_modal.index = ui.settings_modal.ITEMS.index("test")
        ui.key(pygame.K_RETURN)
        self.assertTrue(_wait_for_poll(ui, lambda: ui.phone.llm_enabled))
        self.assertEqual(len(attempts), 2)

    def test_changing_models_during_test_discards_stale_success(self):
        settings = UserSettings(openai_api_key="test-key", openai_model="old")
        llm = LLMManager()
        ui = HUD(Progress(), user_settings=settings, llm=llm)
        ui.phone.opened = True
        ui.phone.go("chat_room", "family")
        with patch.object(llm, "_spawn") as spawn:
            ui.begin_frame(0)
            ui.begin_frame(0)
            self.assertEqual(spawn.call_count, 1)
            self.assertEqual(settings.llm_status, "testing")
            self.assertFalse(ui.phone.llm_enabled)
            ui.open_settings()
            ui.settings_modal.index = ui.settings_modal.ITEMS.index("model")
            ui.key(pygame.K_RETURN)
            ui.settings_modal.field.clear()
            ui.handle_text_input("new")
            ui.key(pygame.K_RETURN)
            spawn.call_args.args[1]("舊模型成功", None)
            self.assertEqual(spawn.call_count, 2)
            self.assertEqual(settings.llm_status, "testing")
            self.assertFalse(ui.phone.llm_enabled)
            spawn.call_args.args[1]("新模型成功", None)
            self.assertTrue(ui.phone.llm_enabled)
            settings.openai_api_key = ""
            self.assertFalse(ui.phone.llm_enabled)

    def test_removed_model_preflight_explains_how_to_recover(self):
        settings = UserSettings(openai_api_key="test-key", openai_model="removed-model")
        ui = HUD(Progress(), user_settings=settings)
        ui.phone.opened = True
        ui.phone.go("chat")
        error = HTTPError("https://example.invalid", 404, "Not Found", {}, io.BytesIO(
            b'{"error":{"code":"model_not_found"}}'))
        with patch("nthu_quest.llm.urllib.request.urlopen", side_effect=error) as request:
            self.assertTrue(_wait_for_poll(ui, lambda: settings.llm_status == "failed"))
            body = json.loads(request.call_args.args[0].data)
            self.assertEqual(body["model"], "removed-model")
            self.assertEqual(body["messages"][-1]["content"], "ping")
        self.assertIn("更換模型", settings.llm_error)
        self.assertFalse(ui.phone.llm_enabled)

    def test_json_without_positive_test_result_does_not_enable_ai(self):
        settings = UserSettings(openai_api_key="test-key")
        ui = HUD(Progress(), user_settings=settings, llm=LLMManager(lambda *a, **kw: '{"ok":false}'))
        ui.phone.opened = True
        ui.phone.go("chat")
        self.assertTrue(_wait_for_poll(ui, lambda: settings.llm_status == "failed"))
        self.assertFalse(ui.phone.llm_enabled)

    def test_offline_mode_keeps_original_chat_and_email_options_only(self):
        p = Progress()
        self.finish_class(p)
        ui = HUD(p, user_settings=UserSettings(openai_api_key=""))
        ui.phone.go("chat_room", "family")
        labels = [o.label for o in ui.phone.view().options]
        self.assertNotIn("自由輸入訊息", labels)
        self.assertIn("請家人寄成績單正本", labels)

        ui.phone.back()
        ui.phone.go("email")
        email_labels = [o.label for o in ui.phone.view().options]
        self.assertEqual(email_labels.count("撰寫加簽 Email"), 1)
        ui.phone.choose()
        self.assertEqual(ui.phone.page, "compose")
        self.assertIn("預覽並寄出", [o.label for o in ui.phone.view().options])

    def test_configured_email_never_exposes_templates_even_when_validation_fails(self):
        p = Progress()
        self.finish_class(p)
        settings = UserSettings(openai_api_key="test-key")
        ui = HUD(p, user_settings=settings, llm=LLMManager(lambda *a, **kw: '{"ok":false}'))
        ui.phone.opened = True
        ui.phone.go("email")
        settings.begin_llm_check()
        for state in ("testing", "failed"):
            self.assertEqual(settings.llm_status, state)
            self.assertEqual([o.label for o in ui.phone.view().options], [
                "撰寫加簽 Email", "教授回覆", "已寄出的信件", "查詢授課教師資訊",
            ])
            ui.phone.choose()
            self.assertTrue(ui.settings_modal.opened)
            self.assertFalse(ui.composer.opened)
            ui.settings_modal.close(save=False)
            settings.finish_llm_check(RuntimeError("測試失敗"))
        for page in ("compose", "mail_field", "mail_preview"):
            ui.phone.go(page)
            self.assertEqual(ui.phone.page, "email")
            ui.phone.back()
        settings.openai_api_key = ""
        ui.phone.choose()
        self.assertEqual(ui.phone.page, "compose")

    def test_key_added_while_phone_is_closed_leaves_the_template_and_keeps_the_draft(self):
        p = Progress()
        self.finish_class(p)
        ui = HUD(p, llm=LLMManager(lambda *a, **kw: '{"ok":true}'))
        ui.key(pygame.K_t)
        ui.phone.go("email")
        ui.phone.choose()
        ui.phone.go("mail_preview")
        draft = ui.phone.mail_draft
        ui.key(pygame.K_t)
        ui.key(pygame.K_o)
        ui.key(pygame.K_s)
        ui.key(pygame.K_s)
        ui.key(pygame.K_RETURN)
        ui.handle_text_input("test-key")
        ui.key(pygame.K_RETURN)
        self.assertTrue(_wait_for_poll(ui, lambda: ui.phone.llm_enabled))
        ui.key(pygame.K_ESCAPE)
        ui.key(pygame.K_t)
        self.assertEqual(ui.phone.page, "email")
        self.assertIs(ui.phone.mail_draft, draft)
        ui.phone.choose()
        self.assertEqual(ui.composer.mode, "email")
        self.assertFalse(p.enrollment.sent)

    def test_inline_chat_input_bar_and_family_task_progression(self):
        p = Progress()
        responses = iter([
            '{"ok":true}',
            json.dumps({"speaker": "家人", "reply": "好喔，把你的姓名、學號跟禮齋寢室號碼給我！", "action": "request_original"}),
            json.dumps({"speaker": "家人", "reply": "收到禮齋 103 室的資料了，媽媽整理好馬上寄出！", "action": "send_address"}),
            json.dumps({"speaker": "室友阿翰", "reply": "走啊！晚上一起去小吃部吃宵夜！"}),
        ])
        llm = LLMManager(caller=lambda *args, **kwargs: next(responses))
        settings = UserSettings(openai_api_key="sk-test-key", openai_model=DEFAULT_OPENAI_MODEL)
        ui = HUD(p, user_settings=settings, llm=llm)

        ui.phone.opened = True
        ui.phone.go("chat")
        self.assertTrue(_wait_for_poll(ui, lambda: ui.phone.llm_enabled))
        ui.phone.go("chat_room", "family")
        labels = [o.label for o in ui.phone.view().options]
        self.assertEqual(labels[-1], "自由輸入訊息")
        self.assertIn("請家人寄成績單正本", labels)

        # Focusing chat input in chat_room uses inline bottom input bar, NOT popup modal
        ui.open_chat_composer("family")
        self.assertFalse(ui.composer.opened)
        self.assertTrue(ui.modern_phone.chat_input_focused)
        self.assertTrue(ui.text_input_active)
        ui.handle_text_input("媽可以幫我寄雅思成績單正本嗎？")
        ui.key(pygame.K_RETURN)
        self.assertTrue(_wait_for_poll(ui, lambda: p.english.family == "address"))
        self.assertEqual(p.english.messages[-1][0], "家人")

        # Send dorm address inline -> transitions to packing
        ui.handle_text_input("寄到清大禮齋一樓 103 室，我的姓名學號都寫好了")
        ui.key(pygame.K_RETURN)
        self.assertTrue(_wait_for_poll(ui, lambda: p.english.family == "packing"))
        self.assertIsNotNone(p.english.dispatch_at)
        self.assertIsNotNone(p.english.arrival_at)

        # Esc blurs inline input bar so A goes back
        ui.key(pygame.K_ESCAPE)
        self.assertFalse(ui.modern_phone.chat_input_focused)
        ui.phone.back()
        ui.phone.go("chat_room", "roommates")
        ui.key(pygame.K_RETURN)  # Enter focuses inline chat input immediately
        self.assertTrue(ui.modern_phone.chat_input_focused)
        ui.handle_text_input("晚上要不要去吃宵夜？")
        ui.key(pygame.K_RETURN)
        self.assertTrue(_wait_for_poll(ui, lambda: p.chats.messages["roommates"][-1][0] == "室友阿翰"))

    def test_email_three_state_review_cumulative_info_and_impolite_recovery(self):
        p = Progress()
        self.finish_class(p)
        responses = iter([
            '{"ok":true}',
            # 1) Impolite email -> exact verbatim rejection
            json.dumps({
                "verdict": "impolite",
                "newly_provided": [],
                "missing": list(ENROLLMENT_INFO_FIELDS),
                "reply": "隨便寫什麼都會被強制覆寫成指定台詞",
            }),
            # 2) Polite apology + partial info (年級、科系、姓名)
            json.dumps({
                "verdict": "incomplete",
                "newly_provided": ["年級", "科系", "姓名"],
                "missing": ["學號", "理由"],
                "reply": "沒關係，感謝你的道歉。麻煩再補上學號與修課理由即可，年級、科系和姓名不用再重寫。",
            }),
            # 3) Follow-up providing ONLY missing info (學號、理由) -> cumulative approved!
            json.dumps({
                "verdict": "approved",
                "newly_provided": ["學號", "理由"],
                "missing": [],
                "reply": "收到，資料齊全了！我同意你加簽中文課，請到加簽系統送出申請並確認課表。",
            }),
        ])
        llm = LLMManager(caller=lambda *args, **kwargs: next(responses))
        settings = UserSettings(openai_api_key="sk-test-key")
        ui = HUD(p, user_settings=settings, llm=llm)
        ui.phone.opened = True
        ui.phone.go("email")
        self.assertTrue(_wait_for_poll(ui, lambda: ui.phone.llm_enabled))

        # 1) Impolite email
        self.assertEqual([o.label for o in ui.phone.view().options], [
            "撰寫加簽 Email", "教授回覆", "已寄出的信件", "查詢授課教師資訊",
        ])
        ui.phone.choose()
        self.assertEqual(ui.composer.title, "撰寫加簽 Email")
        self.assertEqual(ui.phone.page, "email")
        ui.handle_text_input("快點幫我加簽啦廢話少說")
        ui.key(pygame.K_RETURN, pygame.KMOD_CTRL)
        self.assertTrue(_wait_for_poll(ui, lambda: not p.enrollment.sent[0].llm_pending))
        p.advance(30)
        self.assertEqual(len(p.enrollment.replies), 1)
        self.assertFalse(p.enrollment.replies[0].approved)
        self.assertEqual(p.enrollment.replies[0].verdict, "impolite")
        self.assertEqual(p.enrollment.replies[0].body, IMPOLITE_REPLY)
        self.assertEqual(p.enrollment.provided_info, set())

        # Reply screen offers recovery option
        ui.phone.go("mail_reply", 0)
        reply_opts = [o.label for o in ui.phone.view().options]
        self.assertEqual(reply_opts, ["重新寫信道歉並申請", "查看加簽說明"])

        # 2) Polite apology with partial info
        ui.phone.choose()
        ui.handle_text_input("老師對不起剛剛語氣不好。我是大一資工系王小明，誠心想申請加簽中文課。")
        ui.key(pygame.K_RETURN, pygame.KMOD_CTRL)
        self.assertTrue(_wait_for_poll(ui, lambda: not p.enrollment.sent[1].llm_pending))
        p.advance(30)
        self.assertEqual(len(p.enrollment.replies), 2)
        self.assertFalse(p.enrollment.replies[1].approved)
        self.assertEqual(p.enrollment.replies[1].verdict, "incomplete")
        self.assertEqual(p.enrollment.provided_info, {"年級", "科系", "姓名"})
        self.assertEqual(p.enrollment.missing_info(), ("學號", "理由"))

        # 3) Follow-up with ONLY missing fields -> automatically approved via cumulative memory
        ui.phone.go("mail_reply", 1)
        self.assertEqual([o.label for o in ui.phone.view().options], ["回信補充缺少資訊", "查看加簽說明"])
        ui.phone.choose()
        self.assertEqual(set(ui.composer.provided_info), {"年級", "科系", "姓名"})
        ui.handle_text_input("老師您好，補上我的學號 113062101，想加強寫作與閱讀表達，謝謝老師！")
        ui.key(pygame.K_RETURN, pygame.KMOD_CTRL)
        self.assertTrue(_wait_for_poll(ui, lambda: not p.enrollment.sent[2].llm_pending))
        p.advance(30)
        self.assertEqual(len(p.enrollment.replies), 3)
        self.assertTrue(p.enrollment.replies[2].approved)
        self.assertEqual(p.enrollment.replies[2].verdict, "approved")
        self.assertTrue(p.enrollment.consent)
        self.assertEqual(p.enrollment.provided_info, set(ENROLLMENT_INFO_FIELDS))

    def test_parsers_and_modern_ui_rendering_smoke(self):
        parsed_chat = parse_chat_response("roommates", '```json\n{"speaker": "未知角色", "reply": "嗨！"}\n```')
        self.assertEqual(parsed_chat["speaker"], "室友阿翰")
        self.assertEqual(parsed_chat["reply"], "嗨！")

        # Cumulative parser test: even if LLM forgets to flip verdict when all 5 are cumulatively provided
        parsed_cum = parse_email_review_response(
            '{"verdict": "incomplete", "newly_provided": ["理由"], "missing": [], "reply": ""}',
            already_provided=("年級", "科系", "學號", "姓名"),
        )
        self.assertEqual(parsed_cum["verdict"], "approved")
        self.assertTrue(parsed_cum["approved"])

        parsed_rude = parse_email_review_response('{"verdict": "impolite", "reply": "whatever"}')
        self.assertEqual(parsed_rude["verdict"], "impolite")
        self.assertEqual(parsed_rude["reply"], IMPOLITE_REPLY)

        # Render every modern Phone Chat / Email screen and modal without error
        screen = pygame.display.get_surface()
        p = Progress()
        self.finish_class(p)
        p.enrollment.send_free_mail(p, "中文課加簽", "老師您好", wait_for_llm=False)
        p.enrollment.apply_llm_review(p, 0, False, IMPOLITE_REPLY, verdict="impolite")
        p.advance(30)

        ui = HUD(p, user_settings=UserSettings(openai_api_key="sk-test"),
                 llm=LLMManager(lambda *a, **kw: '{"ok":true}'))
        ui.phone.opened = True
        ui.phone.go("chat")
        self.assertTrue(_wait_for_poll(ui, lambda: ui.phone.llm_enabled))
        for page_spec in (
            ("chat", None),
            ("chat_room", "family"),
            ("chat_room", "roommates"),
            ("email", None),
            ("mail_inbox", None),
            ("mail_outbox", None),
            ("mail_reply", 0),
            ("mail_sent", 0),
        ):
            ui.phone.path = [("home", None), page_spec]
            ui.draw(screen, "清華大學校園", None, pygame.Vector2(0, 0), None)

        ui.open_settings()
        ui.draw(screen, "清華大學校園", None, pygame.Vector2(0, 0), None)
        ui.settings_modal.close(save=False)

        ui.open_email_composer()
        ui.handle_text_input("測試中文選字輸入")
        ui.draw(screen, "清華大學校園", None, pygame.Vector2(0, 0), None)

    def test_ai_replies_keep_to_characters_the_game_can_draw(self):
        for reply, shown in (
            ("Glad you\u2019ve settled in \U0001f60a Take your time.", "Glad you've settled in. Take your time."),
            ("We kept the \u201coriginal\u201d for you \u2764\ufe0f", 'We kept the "original" for you.'),
            ("Nice to meet you! \U0001f44b I'm Han", "Nice to meet you! I'm Han"),
            ("Hello,\n\nI approve.\n\nBest regards,\n", "Hello,\n\nI approve."),
            ("Hello,\n\nI approve.\n\nBest regards.", "Hello,\n\nI approve."),
            ("Hello,\n\nI approve.\n\nBest regards,\nProfessor", "Hello,\n\nI approve.\n\nBest regards,\nProfessor"),
            ("安頓好了就好\U0001f60a有事再跟我們說", "安頓好了就好。有事再跟我們說"),
            ("他說\u201c好\u201d，走吧！\U0001f389", "他說\u201c好\u201d，走吧！"),
        ):
            with self.subTest(reply=reply):
                raw = json.dumps({"speaker": "家人", "reply": reply, "verdict": "approved"})
                self.assertEqual(parse_chat_response("family", raw)["reply"], shown)
                self.assertEqual(parse_email_review_response(raw)["reply"], shown)

    def test_the_teacher_counts_only_what_the_student_wrote(self):
        letter = "I am Lin Cheng-Huan, a CS freshman, 191104029. I want to write better."
        quotes = {"年級": "freshman", "科系": "CS", "學號": "191104029", "姓名": "Lin Cheng-Huan", "理由": "to write better"}

        def review(quotes, email):
            return parse_email_review_response(json.dumps({
                "quotes": quotes, "verdict": "approved", "newly_provided": list(ENROLLMENT_INFO_FIELDS), "missing": [], "reply": "Hello, approved.",
            }), email=email)

        self.assertTrue(review(quotes, letter)["approved"])
        # The AI found no words for an item, or it took the number from the student record.
        for name, found, email in (("科系", {**quotes, "科系": None}, letter), ("學號", quotes, letter.replace(", 191104029", ""))):
            with self.subTest(missing=name):
                result = review(found, email)
                self.assertEqual((result["verdict"], result["missing"]), ("incomplete", (name,)))
                self.assertNotIn("approved", result["reply"])

    def test_the_family_sends_the_parcel_it_has_promised(self):
        for stage, said, action, after in (
            ("new", "mom send my ielts to li 103", "send_address", "packing"),
            ("new", "幫我把英檢成績單寄到禮齋 103 室", "send_address", "packing"),
            ("new", "Can you mail me some snacks to Li 103?", "send_address", "new"),
            ("address", "Please mail it to Li 103", "request_original_and_address", "packing"),
            ("shipped", "Send my IELTS certificate to Li 103", "request_original_and_address", "shipped"),
        ):
            with self.subTest(stage=stage, said=said):
                p = Progress()
                p.english.family = stage
                p.english.messages.append(("我", said))
                p.english.apply_llm_action(p, action)
                self.assertEqual(p.english.family, after)

    def test_family_and_chat_contexts_do_not_leak_quest_spoilers(self):
        p = Progress()
        fam_ctx = build_room_context(p, "family")
        for spoiler in ("英文免修", "線上表單", "影列印", "中文課", "學生證", "筆記本", "日光燈", "IELTS"):
            self.assertNotIn(spoiler, fam_ctx)
        self.assertIn("family_stage", fam_ctx)
        self.assertIn("嚴禁爆雷", ROOM_PERSONAS["family"]["prompt"])
        self.assertIn("防爆雷", ROOM_PERSONAS["senior"]["prompt"])
        self.assertIn("防爆雷", ROOM_PERSONAS["roommates"]["prompt"])

        senior_ctx = build_room_context(p, "senior")
        self.assertNotIn("英文免修", senior_ctx)
        self.assertNotIn("中文課", senior_ctx)


if __name__ == "__main__":
    unittest.main()
