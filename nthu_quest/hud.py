"""Compact campus HUD, lower-right phone and a horizontal item tray."""
from dataclasses import dataclass
import math
import re

import pygame

from .phone import Phone
from .phone_modern_ui import (
    ModernPhoneController,
    draw_back_arrow_button,
    draw_close_pill_button,
    draw_home_indicator,
    draw_home_pill_button,
)
from .portraits import portrait_image
from .profile import PROTAGONIST
from .progress import ITEMS, Status, TaskView
from .llm import LLMManager, build_progress_context, build_room_context
from .settings_ui import SettingsModal, TextComposerModal
from .text_input import set_ime_scale
from .user_settings import UserSettings

INK = "#183c34"
PANEL = "#213f37"
PAPER = "#f3f1e6"
MUTED = "#a9c5b4"
GOLD = "#f2cc77"

GUIDE_PAGES = (
    (
        "歡迎來到清大校園 · 操作說明",
        "第 1 / 2 頁 · 移動、互動與校園導航",
        (
            ("WASD / 方向鍵", "移動角色", "在校園與建築室內自由走動，探索各館舍與教室。"),
            ("空白鍵", "互動 / 閃身步", "靠近出入口、櫃檯或機器時按一下互動；平常按空白鍵使出閃身步（移動中往移動方向快閃，靜止時左右交替閃身）。"),
            ("M / F8", "地圖 / 背景音樂", "M 立即切換校園簡圖（含道路、館舍與導航路線）或室內樓層平面圖；F8 靜音或恢復背景音樂。"),
        ),
    ),
    (
        "手機、道具欄與核心機制",
        "第 2 / 2 頁 · 手機 App、出示物品與重看說明",
        (
            ("T", "開啟手機", "查看待辦與切換導航、使用通訊／Email／系統，或在「休息與等待」推進時間（W/S 選擇、空白/Enter 確認、A/Esc 返回）。"),
            ("B", "出示隨身物品", "走到櫃檯、閘門、ATM 或影印機前按 B 開道具欄，A/D 選擇物品後按空白鍵出示或交付。"),
            ("H / O / P", "操作說明 / 設定 / 個資", "隨時按 H 重看說明，按 O 調整音量與 OpenAI API，按 P（或點右上角個人名牌）查看主角完整學籍與地址。"),
        ),
    ),
)


_WRAP_TOKEN_RE = re.compile(r"[A-Za-z0-9]+(?:[._@:/-][A-Za-z0-9]+)*|[ \t]+|.")
_NO_LINE_START = set("，。！？、；：」』）】》.,!?;:）…·")
_NO_LINE_END = set("「『（【《(")


class Type:
    def __init__(self, text_scale=1.0):
        self.name = pygame.font.match_font("microsoftjhenghei,notosanscjk,arialunicode,dejavusans")
        self.text_scale = max(0.5, float(text_scale))
        self.fonts = {}
        self.images = {}

    def set_text_scale(self, scale):
        scale = max(0.5, float(scale))
        if abs(scale - self.text_scale) > 1e-4:
            self.text_scale = scale
            self.fonts.clear()
            self.images.clear()

    def scaled_size(self, size):
        return max(8, round(size * self.text_scale))

    def font(self, size):
        actual = self.scaled_size(size)
        if actual not in self.fonts:
            self.fonts[actual] = pygame.font.Font(self.name, actual)
        return self.fonts[actual]

    def image(self, text, size=18, color=PAPER):
        actual = self.scaled_size(size)
        key = (str(text), actual, color)
        if key not in self.images:
            if len(self.images) > 1500:
                self.images.clear()
            self.images[key] = self.font(size).render(str(text), True, color)
        return self.images[key]

    def draw(self, screen, text, xy, size=18, color=PAPER):
        screen.blit(self.image(text, size, color), xy)

    def fit(self, text, width, size=18):
        font = self.font(size)
        if font.size(text)[0] <= width:
            return text
        while text and font.size(text+"…")[0] > width:
            text = text[:-1]
        return text+"…"

    def wrap(self, text, width, size=18):
        lines = []
        font = self.font(size)
        for paragraph in str(text).split("\n"):
            if not paragraph:
                lines.append("")
                continue
            raw_tokens = _WRAP_TOKEN_RE.findall(paragraph)
            # Group kinsoku punctuation so closing marks stay with previous token and opening marks with next.
            tokens = []
            i = 0
            while i < len(raw_tokens):
                tok = raw_tokens[i]
                while tok in _NO_LINE_END and i + 1 < len(raw_tokens):
                    i += 1
                    tok += raw_tokens[i]
                while i + 1 < len(raw_tokens) and raw_tokens[i + 1] in _NO_LINE_START:
                    i += 1
                    tok += raw_tokens[i]
                if tok in _NO_LINE_START and tokens:
                    tokens[-1] += tok
                else:
                    tokens.append(tok)
                i += 1
            line = ""
            for token in tokens:
                if not line and token.isspace():
                    continue
                candidate = line + token
                if not line or font.size(candidate)[0] <= width:
                    line = candidate
                    continue
                if font.size(token)[0] <= width:
                    lines.append(line.rstrip(" "))
                    line = token.lstrip(" ")
                else:
                    # Single token wider than line width: flush current line if any, then char-wrap token.
                    if line:
                        lines.append(line.rstrip(" "))
                        line = ""
                    for ch in token:
                        if line and font.size(line + ch)[0] > width:
                            lines.append(line)
                            line = ch
                        else:
                            line += ch
            lines.append(line.rstrip(" "))
        return lines

    def paragraph(self, screen, text, rect, size=18, color=PAPER, scroll=0):
        lines = self.wrap(text, rect.w, size)
        height = self.scaled_size(size) + max(5, round(7 * self.text_scale))
        visible = max(1, rect.h//height)
        maximum = max(0, len(lines)-visible)
        scroll = min(maximum, max(0, scroll))
        old_clip = screen.get_clip()
        screen.set_clip(rect.clip(old_clip))
        for index, line in enumerate(lines[scroll:scroll+visible]):
            self.draw(screen, line, (rect.x, rect.y+index*height), size, color)
        screen.set_clip(old_clip)
        return scroll, maximum


@dataclass
class Dialog:
    title: str
    body: str
    choices: list
    index: int = 0
    kind: str = "event"
    speaker: str = ""
    portrait: str = ""
    progress_badge: str = ""


class HUD:
    def __init__(self, progress, *, user_settings=None, llm=None, on_volume_change=None,
                 on_save_settings=None, on_use_item=None, ui_scale=1.0, text_scale=1.0):
        self.progress = progress
        self.user_settings = user_settings if user_settings is not None else UserSettings()
        self.llm = llm if llm is not None else LLMManager()
        self._on_volume_change = on_volume_change
        self._on_save_settings = on_save_settings
        self.on_use_item = on_use_item
        self.ui_scale = max(0.5, float(ui_scale))
        self._active_ui_scale = 1.0
        self._ui_surface = None
        self.type = Type(text_scale=text_scale)
        self.settings_modal = SettingsModal(
            self.user_settings,
            on_volume_change=on_volume_change,
            on_save=on_save_settings,
            on_test=self._test_llm_connection,
        )
        self.composer = TextComposerModal()
        self.modern_phone = ModernPhoneController()
        self.phone = self._build_phone()
        self.bag_open = False
        self.guide_open = False
        self.guide_page = 0
        self.profile_open = False
        self.dialog = None
        self.changed = False
        self._notification_count = 0
        self._toast_time = 0
        self._alarm_time = 0.0
        self._pulse_time = 0.0
        self._mouse_pos = None
        self._dragging_scroll = None
        self._phone_body_max = 0
        self._hud_phone_btn = None
        self._hud_bag_btn = None
        self._hud_profile_btn = None
        self._profile_close_btn = None
        self._profile_ok_btn = None
        self._bag_rect = None
        self._bag_close_btn = None
        self._bag_use_btn = None
        self._bag_slot_hitboxes = []
        self._bag_left_peek = None
        self._bag_right_peek = None
        self._bag_scrollbar = None
        self._bag_overflow_badge = None
        self._bag_visible_slots = 0
        self._bag_hidden_left = 0
        self._bag_hidden_right = 0
        self._phone_rect = None
        self._phone_back_btn = None
        self._phone_close_btn = None
        self._phone_home_btn = None
        self._phone_home_bar = None
        self._phone_option_hitboxes = []
        self._phone_peek_rect = None
        self._phone_peek_index = None
        self._phone_overflow_badge = None
        self._phone_body_rect = None
        self._phone_options_rect = None
        self._phone_body_scrollbar = None
        self._phone_body_cue_rect = None
        self._phone_list_scrollbar = None
        self._phone_visible_options = 0
        self._phone_hidden_above = 0
        self._phone_hidden_below = 0
        self._dialog_option_hitboxes = []
        self._speech_box_rect = None
        self._speech_cancel_rect = None
        self._guide_next_btn = None
        self._guide_prev_btn = None
        self._guide_close_btn = None
        self.navigation_position = None

    def set_ui_scale(self, scale):
        self.ui_scale = max(0.5, float(scale))
        self._ui_surface = None

    def set_text_scale(self, scale):
        self.type.set_text_scale(scale)

    def effective_ui_scale(self, screen_size):
        """Return the active UI scale clamped so logical HUD dimensions stay usable."""
        scale = self.ui_scale
        if abs(scale - 1.0) < 1e-4:
            return 1.0
        w, h = screen_size
        if w <= 0 or h <= 0:
            return 1.0
        if scale > 1.0:
            max_fit = min(w / 640.0, h / 480.0)
            if max_fit < 1.0:
                return 1.0
            scale = min(scale, max_fit)
        return scale if abs(scale - 1.0) >= 1e-4 else 1.0

    def to_ui_pos(self, pos):
        scale = self._active_ui_scale
        if abs(scale - 1.0) < 1e-4:
            return pos
        return (round(pos[0] / scale), round(pos[1] / scale))

    def to_screen_rect(self, rect):
        if rect is None:
            return None
        scale = self._active_ui_scale
        if abs(scale - 1.0) < 1e-4:
            return rect.copy()
        return pygame.Rect(
            round(rect.x * scale),
            round(rect.y * scale),
            max(1, round(rect.w * scale)),
            max(1, round(rect.h * scale)),
        )

    def _begin_ui_layer(self, screen):
        scale = self.effective_ui_scale(screen.get_size())
        self._active_ui_scale = scale
        set_ime_scale(scale)
        if abs(scale - 1.0) < 1e-4:
            return screen
        w, h = screen.get_size()
        lw = max(1, round(w / scale))
        lh = max(1, round(h / scale))
        if self._ui_surface is None or self._ui_surface.get_size() != (lw, lh):
            self._ui_surface = pygame.Surface((lw, lh), pygame.SRCALPHA)
        self._ui_surface.fill((16, 43, 38, 0))
        return self._ui_surface

    def _commit_ui_layer(self, screen, layer):
        if layer is screen:
            return
        scaled = pygame.transform.smoothscale(layer, screen.get_size())
        screen.blit(scaled, (0, 0))

    def _is_hovered(self, rect):
        return self._mouse_pos is not None and rect is not None and rect.collidepoint(self._mouse_pos)

    def _use_selected_item(self):
        if self.on_use_item is not None and self.progress.inventory.selected is not None:
            self.on_use_item(self.progress.inventory.selected)
            return True
        return False

    def configure_settings(self, user_settings, *, on_volume_change=None, on_save_settings=None):
        """Attach persistent user settings and callbacks after construction."""
        self.user_settings = user_settings
        self._on_volume_change = on_volume_change
        self._on_save_settings = on_save_settings
        self.settings_modal = SettingsModal(
            self.user_settings,
            on_volume_change=on_volume_change,
            on_save=on_save_settings,
            on_test=self._test_llm_connection,
        )
        self.phone.user_settings = self.user_settings

    def _build_phone(self):
        return Phone(
            self.progress,
            user_settings=self.user_settings,
            on_open_settings=self.open_settings,
            on_open_chat_input=self.open_chat_composer,
            on_open_free_email=self.open_email_composer,
            is_room_busy=lambda room: room in self.llm.busy_rooms,
        )

    def _test_llm_connection(self, settings):
        def done(value, error):
            if error is not None:
                self.settings_modal.set_test_status(f"測試失敗：{error}", ok=False)
            else:
                self.settings_modal.set_test_status(value, ok=True)
            self.changed = True

        self.llm.test_connection(settings.openai_api_key, settings.openai_model, done)

    def open_settings(self):
        self.bag_open = False
        self.guide_open = False
        self.settings_modal.open()
        self.changed = True

    def open_chat_composer(self, room):
        titles = {
            "roommates": "禮齋 103 室友群",
            "senior": "直屬學長",
            "family": "家人",
            "campus_group": "系上新生通知群",
        }
        room_title = titles.get(room, room)
        if self.phone.opened and self.phone.path[-1] == ("chat_room", room):
            self.modern_phone.focus_chat_input(room)
            self.changed = True
            return

        def submit(user_text):
            self._send_llm_chat(room, room_title, user_text)

        self.composer.open_chat(room_title, submit)
        self.changed = True

    def _send_llm_chat(self, room, room_title, user_text):
        messages = self.progress.english.messages if room == "family" else self.progress.chats.messages[room]
        history_before = list(messages)
        messages.append(("我", user_text))
        self.phone.scroll = 100000
        self.modern_phone.scroll_chat_to_bottom()
        self.changed = True

        context = build_room_context(self.progress, room)

        def done(result, error):
            if error is not None:
                messages.append(("系統", f"（無法取得 AI 回覆：{error}。你仍可使用下方原本選項繼續流程。）"))
            else:
                messages.append((result["speaker"], result["reply"]))
                if room == "family" and result.get("action") and result["action"] != "none":
                    self.progress.english.apply_llm_action(self.progress, result["action"])
                viewing_room = self.phone.opened and self.phone.path[-1] == ("chat_room", room)
                if not viewing_room:
                    self.progress.notify(f"{result['speaker']}傳來訊息", result["reply"])
            if self.phone.path[-1] == ("chat_room", room):
                self.phone.scroll = 100000
                self.modern_phone.scroll_chat_to_bottom()
            self.changed = True

        self.llm.send_chat(
            room,
            history_before,
            user_text,
            context,
            self.user_settings.openai_api_key,
            self.user_settings.openai_model,
            done,
        )

    def _email_history_pairs(self):
        en = self.progress.enrollment
        pairs = []
        reply_by_mail = {rep.mail_index: rep.body for rep in en.replies}
        for idx, sent in enumerate(en.sent):
            if idx in reply_by_mail:
                pairs.append((sent.draft.render(), reply_by_mail[idx]))
        return pairs

    def open_email_composer(self):
        en = self.progress.enrollment

        def submit(subject, body):
            mail_index, msg = en.send_free_mail(
                self.progress, subject, body, wait_for_llm=self.user_settings.llm_enabled
            )
            self.phone.show_result("Email", msg)
            self.changed = True
            if mail_index is not None and self.user_settings.llm_enabled:
                context = build_progress_context(self.progress)
                provided_snapshot = tuple(en.provided_info)
                history_snapshot = self._email_history_pairs()

                def done(result, error):
                    if error is not None:
                        en.apply_llm_review(self.progress, mail_index, None, "", ())
                    else:
                        en.apply_llm_review(
                            self.progress,
                            mail_index,
                            result["approved"],
                            result["reply"],
                            result["missing"],
                            verdict=result.get("verdict", ""),
                            newly_provided=result.get("newly_provided", ()),
                        )
                    self.changed = True

                self.llm.review_email(
                    mail_index,
                    subject,
                    body,
                    context,
                    self.user_settings.openai_api_key,
                    self.user_settings.openai_model,
                    done,
                    already_provided=provided_snapshot,
                    history=history_snapshot,
                )

        self.composer.open_email(
            submit,
            provided_info=en.provided_info,
            missing_hint=en.missing_info(),
        )
        self.changed = True

    @property
    def text_input_active(self):
        inline_chat = (
            self.phone.opened
            and self.phone.page == "chat_room"
            and self.modern_phone.chat_input_focused
            and self.user_settings.llm_enabled
        )
        return self.composer.text_input_active or self.settings_modal.text_input_active or inline_chat

    def trigger_alarm(self):
        self._alarm_time = 0.85
        self.changed = True

    @property
    def modal(self):
        return (self.guide_open or self.profile_open or self.phone.opened or self.bag_open
                or self.dialog is not None or self.settings_modal.opened or self.composer.opened)

    def open_profile(self):
        self.guide_open = False
        self.profile_open = True
        self.modern_phone.blur_chat_input()
        self.changed = True

    def close_profile(self):
        self.profile_open = False
        self.changed = True

    def open_guide(self):
        self.phone.opened = False
        self.bag_open = False
        self.profile_open = False
        self.guide_open = True
        self.guide_page = 0
        self.changed = True

    def close_guide(self):
        self.guide_open = False
        self.progress.guide_seen = True
        self.changed = True

    def begin_frame(self, dt):
        self.changed = False
        if self.llm.poll():
            self.changed = True
        self.modern_phone.reset_for_page(*self.phone.path[-1])
        self._toast_time = max(0, self._toast_time-dt)
        self._alarm_time = max(0.0, self._alarm_time-dt)
        self._pulse_time += max(0.0, float(dt))
        if len(self.progress.notifications) != self._notification_count:
            self._notification_count = len(self.progress.notifications)
            self._toast_time = 6

    def present(self, title, body, choices=(), *, cancel_label=None, kind="event", speaker="", portrait="", progress_badge=""):
        options = list(choices)
        options.append((cancel_label or ("取消" if choices else "知道了"), self.dismiss))
        self.dialog = Dialog(title, body, options, kind=kind, speaker=speaker, portrait=portrait, progress_badge=progress_badge)
        self.changed = True

    def dismiss(self):
        self.dialog = None
        self.changed = True

    def activate(self):
        self.changed = True
        if self.composer.opened or self.text_input_active:
            return True
        if self.settings_modal.opened:
            if not self.settings_modal.text_input_active:
                self.settings_modal.handle_key(pygame.K_SPACE)
            return True
        if self.dialog:
            dialog = self.dialog
            dialog.choices[dialog.index][1]()
        elif self.profile_open:
            self.close_profile()
        elif self.guide_open:
            if self.guide_page < len(GUIDE_PAGES) - 1:
                self.guide_page += 1
            else:
                self.close_guide()
        elif self.phone.opened:
            self.phone.choose()
        return True

    def handle_text_input(self, text):
        if self.composer.opened:
            self.changed = True
            return self.composer.handle_text_input(text)
        if self.settings_modal.text_input_active:
            self.changed = True
            return self.settings_modal.handle_text_input(text)
        if self.phone.opened and self.phone.page == "chat_room" and self.modern_phone.chat_input_focused:
            self.changed = True
            return self.modern_phone.handle_text_input(text)
        return False

    def handle_text_editing(self, text, start=0, length=0):
        if self.composer.opened:
            return self.composer.handle_text_editing(text, start, length)
        if self.settings_modal.text_input_active:
            return self.settings_modal.handle_text_editing(text, start, length)
        if self.phone.opened and self.phone.page == "chat_room" and self.modern_phone.chat_input_focused:
            return self.modern_phone.handle_text_editing(text, start, length)
        return False

    def sync_ime_composition(self, text, start=0):
        """Sync full Win32 IMM32 composition string & cursor when active."""
        if not text:
            return
        field = None
        if self.composer.opened and self.composer.fields:
            field = self.composer.fields[self.composer.active_field][1]
        elif self.settings_modal.text_input_active:
            field = self.settings_modal.field
        elif self.phone.opened and self.phone.page == "chat_room" and self.modern_phone.chat_input_focused:
            field = self.modern_phone.chat_field
        if field is not None and (field.composition != text or field.composition_start != start):
            field.set_composition(text, start, field.composition_length)
            self.changed = True

    def _scrub_scrollbar(self, kind, pos):
        if kind == "bag" and self._bag_scrollbar is not None and self._bag_visible_slots > 0:
            total = len(self.progress.inventory.items)
            max_off = max(0, total - self._bag_visible_slots)
            if max_off > 0:
                r = self._bag_scrollbar
                ratio = max(0.0, min(1.0, (pos[0] - r.x) / max(1, r.w)))
                self.progress.inventory.scroll_window_to(round(ratio * max_off), self._bag_visible_slots)
                return True
        elif kind == "phone_body" and self._phone_body_scrollbar is not None and self._phone_body_max > 0:
            r = self._phone_body_scrollbar
            ratio = max(0.0, min(1.0, (pos[1] - r.y) / max(1, r.h)))
            self.phone.scroll = round(ratio * self._phone_body_max)
            return True
        elif kind == "phone_options" and self._phone_list_scrollbar is not None and self._phone_visible_options > 0:
            total = len(self.phone.view().options)
            max_off = max(0, total - self._phone_visible_options)
            if max_off > 0:
                r = self._phone_list_scrollbar
                ratio = max(0.0, min(1.0, (pos[1] - r.y) / max(1, r.h)))
                self.phone.scroll_options_to(round(ratio * max_off), self._phone_visible_options)
                return True
        return False

    def handle_mouse_down(self, pos, button=1, mod=0):
        pos = self.to_ui_pos(pos)
        self._mouse_pos = pos
        if self.progress.finished:
            return False
        if self.dialog is not None:
            if button != 1:
                return False
            if self.dialog.kind == "speech":
                if self._speech_cancel_rect is not None and self._speech_cancel_rect.collidepoint(pos):
                    self.dismiss()
                    return True
                if self._speech_box_rect is not None and self._speech_box_rect.collidepoint(pos):
                    self.activate()
                    return True
                return True
            for opt_rect, idx in self._dialog_option_hitboxes:
                if opt_rect.collidepoint(pos):
                    self.dialog.index = idx
                    self.activate()
                    return True
            return True
        if self.composer.opened:
            self.changed = True
            return self.composer.handle_mouse_down(pos, button, mod)
        if self.settings_modal.opened:
            self.changed = True
            return self.settings_modal.handle_mouse_down(pos, button, mod)
        if self.profile_open:
            if button != 1:
                return False
            if ((self._profile_close_btn is not None and self._profile_close_btn.collidepoint(pos))
                    or (self._profile_ok_btn is not None and self._profile_ok_btn.collidepoint(pos))):
                self.close_profile()
                return True
            return True
        if self.guide_open:
            if button != 1:
                return False
            if self._guide_close_btn is not None and self._guide_close_btn.collidepoint(pos):
                self.close_guide()
                return True
            if self._guide_prev_btn is not None and self._guide_prev_btn.collidepoint(pos):
                self.guide_page = max(0, self.guide_page - 1)
                self.changed = True
                return True
            if self._guide_next_btn is not None and self._guide_next_btn.collidepoint(pos):
                self.activate()
                return True
            return True
        if self.bag_open:
            if button != 1:
                return False
            bag = self.progress.inventory
            if self._bag_close_btn is not None and self._bag_close_btn.collidepoint(pos):
                self.bag_open = False
                self.changed = True
                return True
            if self._bag_use_btn is not None and self._bag_use_btn.collidepoint(pos):
                self._use_selected_item()
                self.changed = True
                return True
            if self._bag_left_peek is not None and self._bag_left_peek.collidepoint(pos):
                if self._bag_visible_slots > 0:
                    bag.scroll_window(-1, self._bag_visible_slots)
                else:
                    bag.move(-1)
                self.changed = True
                return True
            if self._bag_right_peek is not None and self._bag_right_peek.collidepoint(pos):
                if self._bag_visible_slots > 0:
                    bag.scroll_window(1, self._bag_visible_slots)
                else:
                    bag.move(1)
                self.changed = True
                return True
            if self._bag_scrollbar is not None and self._bag_scrollbar.inflate(4, 10).collidepoint(pos):
                self._dragging_scroll = "bag"
                self._scrub_scrollbar("bag", pos)
                self.changed = True
                return True
            if self._bag_overflow_badge is not None and self._bag_overflow_badge.collidepoint(pos):
                if self._bag_hidden_left and self._bag_hidden_right:
                    delta = -1 if pos[0] < self._bag_overflow_badge.centerx else 1
                elif self._bag_hidden_right:
                    delta = 1
                else:
                    delta = -1
                if self._bag_visible_slots > 0:
                    bag.scroll_window(delta, self._bag_visible_slots)
                else:
                    bag.move(delta)
                self.changed = True
                return True
            for slot_rect, item_index in self._bag_slot_hitboxes:
                if slot_rect.collidepoint(pos):
                    if bag.index == item_index:
                        self._use_selected_item()
                    else:
                        bag.index = item_index
                    self.changed = True
                    return True
            if self._hud_profile_btn is not None and self._hud_profile_btn.collidepoint(pos):
                self.open_profile()
                return True
            return False
        if self.phone.opened:
            phone_hit = self._phone_rect is not None and self._phone_rect.collidepoint(pos)
            if button == 1 and not phone_hit and self._hud_profile_btn is not None and self._hud_profile_btn.collidepoint(pos):
                self.open_profile()
                return True
            if self.modern_phone.handles_page(self.phone.page):
                titles = {
                    "roommates": "禮齋 103 室友群",
                    "senior": "直屬學長",
                    "family": "家人",
                    "campus_group": "系上新生通知群",
                }
                handled = self.modern_phone.handle_mouse_down(
                    pos, button, mod, self.phone,
                    lambda room, txt: self._send_llm_chat(room, titles.get(room, room), txt),
                )
                if handled:
                    self.changed = True
                return handled
            if button == 3:
                if self._phone_rect is not None and self._phone_rect.collidepoint(pos):
                    self.phone.back()
                    self.changed = True
                    return True
                return False
            if button != 1:
                return False
            if self._phone_close_btn is not None and self._phone_close_btn.collidepoint(pos):
                self.modern_phone.blur_chat_input()
                self.phone.opened = False
                self.changed = True
                return True
            if ((self._phone_home_btn is not None and self._phone_home_btn.collidepoint(pos))
                    or (self._phone_home_bar is not None and self._phone_home_bar.collidepoint(pos))):
                self.modern_phone.blur_chat_input()
                self.phone.go_home()
                self.changed = True
                return True
            if self._phone_back_btn is not None and self._phone_back_btn.collidepoint(pos):
                self.modern_phone.blur_chat_input()
                self.phone.back()
                self.changed = True
                return True
            if self._phone_body_scrollbar is not None and self._phone_body_scrollbar.inflate(10, 4).collidepoint(pos):
                self._dragging_scroll = "phone_body"
                self._scrub_scrollbar("phone_body", pos)
                self.changed = True
                return True
            if self._phone_body_cue_rect is not None and self._phone_body_cue_rect.collidepoint(pos):
                if self.phone.scroll < self._phone_body_max:
                    self.phone.scroll = min(self._phone_body_max, self.phone.scroll + 3)
                else:
                    self.phone.scroll = max(0, self.phone.scroll - 3)
                self.changed = True
                return True
            if self._phone_list_scrollbar is not None and self._phone_list_scrollbar.inflate(10, 4).collidepoint(pos):
                self._dragging_scroll = "phone_options"
                self._scrub_scrollbar("phone_options", pos)
                self.changed = True
                return True
            if self._phone_overflow_badge is not None and self._phone_overflow_badge.collidepoint(pos):
                if self._phone_hidden_above and self._phone_hidden_below:
                    delta = -1 if pos[0] < self._phone_overflow_badge.centerx else 1
                elif self._phone_hidden_below:
                    delta = 1
                else:
                    delta = -1
                if self._phone_visible_options > 0:
                    self.phone.scroll_options(delta, self._phone_visible_options)
                else:
                    self.phone.move(delta)
                self.changed = True
                return True
            if self._phone_peek_rect is not None and self._phone_peek_rect.collidepoint(pos):
                if self._phone_peek_index is not None:
                    self.phone.indices[self.phone.path[-1]] = self._phone_peek_index
                else:
                    self.phone.move(1)
                self.changed = True
                return True
            for opt_rect, opt_index in self._phone_option_hitboxes:
                if opt_rect.collidepoint(pos):
                    self.phone.indices[self.phone.path[-1]] = opt_index
                    self.phone.choose()
                    self.changed = True
                    return True
            return False
        if button == 1:
            if self._hud_profile_btn is not None and self._hud_profile_btn.collidepoint(pos):
                self.open_profile()
                return True
            if self._hud_phone_btn is not None and self._hud_phone_btn.collidepoint(pos):
                self.phone.opened = True
                self.bag_open = False
                self.modern_phone.blur_chat_input()
                self.changed = True
                return True
            if self._hud_bag_btn is not None and self._hud_bag_btn.collidepoint(pos):
                self.bag_open = True
                self.phone.opened = False
                self.modern_phone.blur_chat_input()
                self.changed = True
                return True
        return False

    def handle_mouse_motion(self, pos):
        pos = self.to_ui_pos(pos)
        self._mouse_pos = pos
        if self._dragging_scroll is not None:
            return self._scrub_scrollbar(self._dragging_scroll, pos)
        if self.composer.opened:
            return self.composer.handle_mouse_motion(pos)
        if self.settings_modal.opened:
            return self.settings_modal.handle_mouse_motion(pos)
        if self.phone.opened and self.modern_phone.handles_page(self.phone.page):
            return self.modern_phone.handle_mouse_motion(pos, self.phone)
        return False

    def handle_mouse_up(self, button=1):
        if button == 1:
            self._dragging_scroll = None
        if self.composer.opened:
            self.composer.handle_mouse_up(button)
        if self.settings_modal.opened:
            self.settings_modal.handle_mouse_up(button)
        if self.phone.opened:
            self.modern_phone.handle_mouse_up(button)

    def key(self, key, mod=0):
        """Handle overlay navigation; Space uses SceneManager's fresh-press latch."""
        if self.composer.opened:
            self.changed = True
            return self.composer.handle_key(key, mod)
        if self.settings_modal.opened:
            self.changed = True
            return self.settings_modal.handle_key(key, mod)
        if self.phone.opened and self.phone.page == "chat_room" and self.modern_phone.chat_input_focused:
            _, room = self.phone.path[-1]
            titles = {
                "roommates": "禮齋 103 室友群",
                "senior": "直屬學長",
                "family": "家人",
                "campus_group": "系上新生通知群",
            }
            self.changed = True
            return self.modern_phone.handle_chat_key(
                key, mod, lambda txt: self._send_llm_chat(room, titles.get(room, room), txt)
            )
        if self.dialog:
            if key == pygame.K_ESCAPE:
                self.dismiss()
            elif self.dialog.kind != "speech" and key in (pygame.K_w, pygame.K_UP, pygame.K_s, pygame.K_DOWN):
                delta = -1 if key in (pygame.K_w, pygame.K_UP) else 1
                self.dialog.index = (self.dialog.index+delta) % len(self.dialog.choices)
            return True
        if self.profile_open:
            if key in (pygame.K_ESCAPE, pygame.K_p):
                self.close_profile()
            return True
        if self.guide_open:
            if key in (pygame.K_ESCAPE, pygame.K_h):
                self.close_guide()
            elif key in (pygame.K_a, pygame.K_LEFT):
                self.guide_page = max(0, self.guide_page - 1)
            elif key in (pygame.K_d, pygame.K_RIGHT):
                self.guide_page = min(len(GUIDE_PAGES) - 1, self.guide_page + 1)
            return True
        if key == pygame.K_p:
            self.open_profile()
            return True
        if key == pygame.K_h:
            self.open_guide()
            return True
        if key == pygame.K_o and not self.phone.opened and not self.bag_open:
            self.open_settings()
            return True
        if key == pygame.K_t:
            self.phone.opened = not self.phone.opened
            self.modern_phone.blur_chat_input()
            self.bag_open = False
            self.changed = True
            return True
        if key == pygame.K_b:
            self.bag_open = not self.bag_open
            self.phone.opened = False
            self.modern_phone.blur_chat_input()
            self.changed = True
            return True
        if self.phone.opened:
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.phone.view().options:
                    self.phone.choose()
                    self.changed = True
                elif self.phone.page == "chat_room" and self.phone.llm_enabled:
                    _, room = self.phone.path[-1]
                    if not self.phone._room_busy(room):
                        self.modern_phone.focus_chat_input(room)
                        self.changed = True
                return True
            if key in (pygame.K_a, pygame.K_LEFT, pygame.K_ESCAPE):
                self.modern_phone.blur_chat_input()
                self.phone.back()
                self.changed = True
            elif key == pygame.K_HOME and len(self.phone.path) > 1:
                self.modern_phone.blur_chat_input()
                self.phone.go_home()
                self.changed = True
            elif key in (pygame.K_w, pygame.K_UP):
                self.phone.move(-1)
            elif key in (pygame.K_s, pygame.K_DOWN):
                self.phone.move(1)
            elif key in (pygame.K_PAGEUP, pygame.K_PAGEDOWN):
                if self.modern_phone.handles_page(self.phone.page):
                    self.modern_phone.handle_wheel(self.phone.page, 3 if key == pygame.K_PAGEUP else -3)
                else:
                    self.phone.scroll += -5 if key == pygame.K_PAGEUP else 5
            return True
        if self.bag_open:
            if key == pygame.K_ESCAPE:
                self.bag_open = False
                self.changed = True
            elif key in (pygame.K_a, pygame.K_LEFT):
                self.progress.inventory.move(-1)
            elif key in (pygame.K_d, pygame.K_RIGHT):
                self.progress.inventory.move(1)
            return True
        return False

    def focus_lost(self):
        # Preserve app pages/selection, but do not complete an interrupted purchase.
        if self.dialog and len(self.dialog.choices) > 1:
            self.dismiss()
        self.changed = True

    def phone_wheel(self, delta_y):
        """Scroll active composer, inventory tray, or phone body when overflowing; otherwise step options."""
        if not delta_y:
            return
        if self.composer.opened:
            self.composer.handle_wheel(delta_y)
            return
        if self.bag_open and self.dialog is None and not self.settings_modal.opened and not self.guide_open:
            if self.progress.inventory.items:
                self.progress.inventory.move(-1 if delta_y > 0 else 1)
            return
        if not self.phone.opened:
            return
        if self.modern_phone.handles_page(self.phone.page):
            if self.modern_phone.handle_wheel(self.phone.page, delta_y, self.phone):
                return
        over_options = (
            self._mouse_pos is not None
            and self._phone_options_rect is not None
            and self._phone_options_rect.collidepoint(self._mouse_pos)
            and bool(self.phone.view().options)
        )
        over_body = (
            self._mouse_pos is not None
            and self._phone_body_rect is not None
            and self._phone_body_rect.collidepoint(self._mouse_pos)
            and self._phone_body_max > 0
        )
        if over_options and not over_body:
            self.phone.move(-1 if delta_y > 0 else 1)
        elif self._phone_body_max > 0:
            self.phone.scroll -= delta_y * 3
        elif self.phone.view().options:
            self.phone.move(-1 if delta_y > 0 else 1)

    def reset(self):
        self.phone = self._build_phone()
        self.modern_phone = ModernPhoneController()
        self.bag_open = False
        self._dragging_scroll = None
        self._hud_phone_btn = None
        self._hud_bag_btn = None
        self._hud_profile_btn = None
        self._profile_close_btn = None
        self._profile_ok_btn = None
        self.profile_open = False
        self._bag_rect = None
        self._bag_close_btn = None
        self._bag_use_btn = None
        self._bag_slot_hitboxes = []
        self._bag_left_peek = None
        self._bag_right_peek = None
        self._bag_scrollbar = None
        self._bag_overflow_badge = None
        self._phone_rect = None
        self._phone_back_btn = None
        self._phone_close_btn = None
        self._phone_home_btn = None
        self._phone_home_bar = None
        self._phone_option_hitboxes = []
        self._phone_peek_rect = None
        self._phone_overflow_badge = None
        self._phone_body_rect = None
        self._phone_options_rect = None
        self._phone_body_scrollbar = None
        self._phone_body_cue_rect = None
        self._phone_list_scrollbar = None
        self._dialog_option_hitboxes = []
        self._speech_box_rect = None
        self._speech_cancel_rect = None
        self.guide_open = False
        self.guide_page = 0
        self.dialog = None
        self.settings_modal.close(save=False)
        self.composer.close()
        self.changed = True

    def _panel(self, screen, rect, color=PANEL, border=None, radius=12):
        pygame.draw.rect(screen, color, rect, border_radius=radius)
        if border:
            pygame.draw.rect(screen, border, rect, 2, border_radius=radius)

    def draw(self, screen, scene_title, target, player_position, prompt, floor_menu=False,
             *, navigation_position=None):
        layer = self._begin_ui_layer(screen)
        self._draw_ui(layer, scene_title, target, player_position, prompt, floor_menu,
                      navigation_position=navigation_position)
        self._commit_ui_layer(screen, layer)

    def _draw_ui(self, screen, scene_title, target, player_position, prompt, floor_menu=False,
                 *, navigation_position=None):
        p, t = self.progress, self.type
        if p.finished:
            self.draw_ending(screen)
            return
        width, height = screen.get_size()
        task = p.task(p.tracked)
        if p.ending_available:
            task = TaskView("ending", "回宿舍整理紀錄", Status.ACTIVE, "所有待辦已完成！回禮齋 103 室左下角 2 床書桌查看校園生活紀錄。")
        elif p.ready_to_return_home:
            task = TaskView("return_home", "回宿舍休息整理", Status.ACTIVE, "校內待辦都完成了！回禮齋 103 室左下角 2 床書桌整理校園生活紀錄。")
        location_w = min(258, max(184, width // 4))
        loc_line_gap = max(28, t.scaled_size(18) + 10)
        loc_h = max(68, 10 + loc_line_gap + t.scaled_size(15) + 15)
        location = pygame.Rect(width - location_w - 18, 18, location_w, loc_h)
        tracker_w = min(418, max(240, location.left - 36))
        objective_w = max(120, tracker_w - 48)
        lines = t.wrap(task.objective, objective_w, 17)
        obj_line_h = t.scaled_size(17) + max(5, round(7 * t.text_scale))
        tracker_body_y = max(89, 54 + t.scaled_size(23) + 12)
        tracker = pygame.Rect(18, 18, tracker_w, (tracker_body_y + 2) + min(3, len(lines)) * obj_line_h)
        speech_active = self.dialog is not None and self.dialog.kind == "speech"
        self._hud_profile_btn = None
        if not speech_active:
            self._panel(screen, tracker)
            t.draw(screen, "NTHU / CAMPUS QUEST", (36, 30), 13, MUTED)
            status = task.status.value
            status_color = GOLD if task.status != Status.COMPLETE else "#9ce1ad"
            status_image = t.image(status, 16, status_color)
            title_w = max(80, tracker.w - 48 - status_image.get_width())
            t.draw(screen, t.fit(task.title, title_w, 23), (36, 54), 23)
            screen.blit(status_image, (tracker.right - 18 - status_image.get_width(), 60))
            t.paragraph(screen, task.objective, pygame.Rect(36, tracker_body_y, objective_w, tracker.bottom - tracker_body_y - 12), 17, MUTED)

            self._panel(screen, location)
            t.draw(screen, t.fit(scene_title, location.w - 32, 18), (location.x + 16, location.y + 10))
            t.draw(screen, t.fit(p.time_label, location.w - 32, 15), (location.x + 16, location.y + 10 + loc_line_gap), 15, MUTED)

            prof_line2_y = max(32, 8 + t.scaled_size(14) + 10)
            prof_h = max(56, prof_line2_y + t.scaled_size(13) + 11)
            profile_card = pygame.Rect(location.x, location.bottom + 8, location.w, prof_h)
            self._hud_profile_btn = profile_card
            p_hover = self._is_hovered(profile_card)
            self._panel(screen, profile_card, "#2d5347" if p_hover else PANEL, GOLD if p_hover else "#789d86", 10)
            tag_img = t.image("P 個資", 11, INK)
            tag_rect = pygame.Rect(profile_card.right - tag_img.get_width() - 18, profile_card.y + 8,
                                   tag_img.get_width() + 10, max(18, tag_img.get_height() + 4))
            self._panel(screen, tag_rect, "#f8db92" if p_hover else GOLD, radius=5)
            screen.blit(tag_img, tag_img.get_rect(center=tag_rect.center))
            name_w = max(60, tag_rect.left - (profile_card.x + 12) - 6)
            t.draw(screen, t.fit(f"{PROTAGONIST.name} · {PROTAGONIST.department_grade}", name_w, 14),
                   (profile_card.x + 12, profile_card.y + 8), 14, PAPER)
            t.draw(screen, t.fit(f"學號 {PROTAGONIST.student_id} · 禮齋{PROTAGONIST.dorm_room}", profile_card.w - 24, 13),
                   (profile_card.x + 12, profile_card.y + prof_line2_y), 13, GOLD)

            if target is not None:
                _, position, _ = target
                direction_point = self.navigation_position if navigation_position is None else navigation_position
                if direction_point is not None:
                    position = direction_point
                vector = pygame.Vector2(position) - player_position
                if vector.length_squared() > 1:
                    heading = vector.normalize()
                    center = pygame.Vector2(width - 53, profile_card.bottom + 36)
                    side = pygame.Vector2(-heading.y, heading.x)
                    pygame.draw.circle(screen, PANEL, center, 25)
                    pygame.draw.polygon(screen, GOLD, [center + heading * 18, center - heading * 9 + side * 8,
                                                       center - heading * 9 - side * 8])

            if self._toast_time and p.notifications and not (self.phone.opened and self.phone.page == "notifications"):
                note = p.notifications[-1]
                toast_w = location.left - tracker.right - 36
                toast_body_y = max(37, 10 + t.scaled_size(17) + 10)
                toast_line_h = t.scaled_size(14) + max(5, round(7 * t.text_scale))
                toast_h = max(88, toast_body_y + toast_line_h * 2 + 12)
                if not self.phone.opened and toast_w >= 200:
                    rect = pygame.Rect(tracker.right + 18, 18, toast_w, max(93, toast_h))
                else:
                    rect = pygame.Rect(18, tracker.bottom + 12, tracker.w, toast_h)
                self._panel(screen, rect, "#e8ecdc", "#91ad97")
                t.draw(screen, t.fit(note.title, rect.w - 30, 17), (rect.x + 15, rect.y + 10), 17, INK)
                t.paragraph(screen, note.body, pygame.Rect(rect.x + 15, rect.y + toast_body_y, rect.w - 30, rect.h - toast_body_y - 10), 14, INK)

        if prompt and not self.modal and not floor_menu:
            label = t.image(t.fit(prompt, max(160, width - 80), 18), 18, GOLD)
            rect = label.get_rect(midbottom=(width // 2, height - 67)).inflate(30, 20)
            self._panel(screen, rect)
            screen.blit(label, label.get_rect(center=rect.center))

        self._hud_phone_btn = None
        self._hud_bag_btn = None
        if not self.bag_open:
            hint_right = 190 if not self.phone.opened else 116
            hint_h = max(30, t.scaled_size(14) + 12)
            rect = pygame.Rect(18, height - hint_h - 16, max(120, width - hint_right), hint_h)
            self._panel(screen, rect, PANEL, radius=8)
            hint = t.fit("WASD / 方向鍵 移動   空白 互動 / 閃身步   T 手機   B 道具欄   P 個資   M 地圖   O 設定   F8 音樂   H 說明", max(80, rect.w - 24), 14)
            hint_img = t.image(hint, 14, MUTED)
            screen.blit(hint_img, hint_img.get_rect(midleft=(30, rect.centery)))
        if not self.phone.opened and not self.bag_open:
            bag_badge = pygame.Rect(width - 160, height - 67, 68, 51)
            self._hud_bag_btn = bag_badge
            bag_hover = self._is_hovered(bag_badge)
            self._panel(screen, bag_badge, "#2f574a" if bag_hover else PANEL, GOLD if bag_hover else "#789d86")
            bag_lbl = t.image("B 道具", 15, GOLD if bag_hover else PAPER)
            screen.blit(bag_lbl, bag_lbl.get_rect(center=bag_badge.center))

            badge = pygame.Rect(width - 84, height - 67, 66, 51)
            self._hud_phone_btn = badge
            phone_hover = self._is_hovered(badge)
            self._panel(screen, badge, "#f8db92" if phone_hover else GOLD)
            t.draw(screen, "T 手機", (badge.x + 9, badge.y + 17), 15, INK)
            unread = sum(not n.read for n in p.notifications)
            if unread:
                pygame.draw.circle(screen, "#c86d50", (badge.right - 3, badge.top + 3), 11)
                count = t.image(str(min(unread, 99)), 12)
                screen.blit(count, count.get_rect(center=(badge.right - 3, badge.top + 2)))
        if self.bag_open:
            self.draw_inventory(screen)
        if self.phone.opened:
            self.draw_phone(screen)
        if self.guide_open:
            self.draw_guide(screen)
        if self.profile_open:
            self.draw_profile(screen)
        cursor_visible = (int(self._pulse_time * 2) % 2) == 0
        if self.settings_modal.opened:
            self.settings_modal.draw(screen, self.type, self._panel, cursor_visible=cursor_visible)
        if self.composer.opened:
            self.composer.draw(screen, self.type, self._panel, cursor_visible=cursor_visible)
        if self._alarm_time > 0:
            pulse = 0.5 + 0.5 * abs((self._alarm_time * 6) % 2 - 1)
            alpha = int(min(170, 55 + 115 * pulse * min(1.0, self._alarm_time / 0.85)))
            border = pygame.Surface((width, height), pygame.SRCALPHA)
            pygame.draw.rect(border, (212, 54, 46, alpha), border.get_rect(), 14)
            screen.blit(border, (0, 0))
        if self.dialog:
            if self.dialog.kind == "speech":
                self.draw_speech_dialog(screen)
            else:
                self.draw_dialog(screen)

    def draw_guide(self, screen):
        t = self.type
        width, height = screen.get_size()
        shade = pygame.Surface((width, height), pygame.SRCALPHA)
        shade.fill((9, 24, 19, 175))
        screen.blit(shade, (0, 0))
        rect = pygame.Rect(0, 0, min(690, max(360, width - 48)), min(520, max(340, height - 48)))
        rect.center = screen.get_rect().center
        self._panel(screen, rect, PAPER, "#91ad97", 18)
        title, subtitle, rows = GUIDE_PAGES[self.guide_page]
        t.draw(screen, t.fit(title, rect.w - 56, 24), (rect.x + 28, rect.y + 22), 24, INK)
        t.draw(screen, t.fit(subtitle, rect.w - 56, 14), (rect.x + 28, rect.y + 56), 14, "#5a7364")
        pygame.draw.line(screen, "#d4dcce", (rect.x + 28, rect.y + 82), (rect.right - 28, rect.y + 82))

        content_top = rect.y + 92
        if self.guide_page == 0:
            id_h = 78 if rect.h >= 480 else 66
            id_card = pygame.Rect(rect.x + 28, content_top, rect.w - 56, id_h)
            self._panel(screen, id_card, PANEL, GOLD, 12)
            p_size = id_h - 14
            p_rect = pygame.Rect(id_card.x + 10, id_card.y + 7, p_size, p_size)
            pygame.draw.rect(screen, "#122c28", p_rect, border_radius=6)
            inner_p = p_rect.inflate(-4, -4)
            if inner_p.w > 0 and inner_p.h > 0:
                scaled = pygame.transform.scale(portrait_image("protagonist"), inner_p.size)
                screen.blit(scaled, inner_p.topleft)
            pygame.draw.rect(screen, GOLD, p_rect, 1, border_radius=6)
            tx = p_rect.right + 12
            tw = max(120, id_card.right - tx - 12)
            t.draw(screen, t.fit(f"主角：{PROTAGONIST.summary_line}", tw, 15 if id_h >= 74 else 14),
                   (tx, id_card.y + (9 if id_h >= 74 else 6)), 15 if id_h >= 74 else 14, GOLD)
            t.draw(screen, t.fit(f"學校地址：{PROTAGONIST.school_address}  ·  {PROTAGONIST.dorm_full}", tw, 13 if id_h >= 74 else 12),
                   (tx, id_card.y + (34 if id_h >= 74 else 27)), 13 if id_h >= 74 else 12, PAPER)
            t.draw(screen, t.fit("遊戲中隨時按 P、點右上角個人名牌或手機「個人資料」重看", tw, 12 if id_h >= 74 else 11),
                   (tx, id_card.y + (55 if id_h >= 74 else 46)), 12 if id_h >= 74 else 11, MUTED)
            content_top = id_card.bottom + 10

        footer_h = 56
        avail_h = max(120, rect.bottom - footer_h - content_top)
        row_gap = 8 if self.guide_page == 0 else 10
        card_h = max(52, (avail_h - row_gap * (len(rows) - 1)) // len(rows))
        badge_w = min(132, max(92, rect.w // 5))
        for idx, (keycap, heading, desc) in enumerate(rows):
            card = pygame.Rect(rect.x + 28, content_top + idx * (card_h + row_gap), rect.w - 56, card_h)
            self._panel(screen, card, "#e7ebdd", "#c6d3be", 10)
            badge = pygame.Rect(card.x + 12, card.y + (card.h - 36) // 2, badge_w, 36)
            self._panel(screen, badge, PANEL, GOLD, 8)
            cap = t.image(t.fit(keycap, badge.w - 12, 14), 14, GOLD)
            screen.blit(cap, cap.get_rect(center=badge.center))
            text_x = badge.right + 14
            text_w = max(80, card.right - text_x - 14)
            t.draw(screen, t.fit(heading, text_w, 16 if card_h < 76 else 17), (text_x, card.y + (7 if card_h < 76 else 10)),
                   16 if card_h < 76 else 17, INK)
            desc_rect = pygame.Rect(text_x, card.y + (29 if card_h < 76 else 34), text_w, max(20, card.h - (33 if card_h < 76 else 40)))
            t.paragraph(screen, desc, desc_rect, 13 if card_h < 76 else 14, "#355447")

        self._guide_prev_btn = None
        self._guide_next_btn = None
        close_btn = pygame.Rect(rect.right - 54, rect.y + 18, 28, 28)
        self._guide_close_btn = close_btn
        c_hover = self._is_hovered(close_btn)
        self._panel(screen, close_btn, "#d2e1ca" if c_hover else "#e5ece0", "#7fa389" if c_hover else "#c2d0bc", 8)
        c_img = t.image("×", 17, INK)
        screen.blit(c_img, c_img.get_rect(center=close_btn.center))

        is_last = self.guide_page == len(GUIDE_PAGES) - 1
        footer = "A 上一頁 · 空白鍵 開始探索 · Esc / H 關閉" if is_last else "D / 空白鍵 下一頁 · Esc / H 略過"
        btn_label = "開始探索" if is_last else "下一頁 →"
        btn_img = t.image(btn_label, 15, INK)
        btn = pygame.Rect(rect.right - 28 - max(104, btn_img.get_width() + 28), rect.bottom - 46,
                          max(104, btn_img.get_width() + 28), 32)
        self._guide_next_btn = btn
        self._panel(screen, btn, "#f8db92" if self._is_hovered(btn) else GOLD, "#b89643", 8)
        screen.blit(btn_img, btn_img.get_rect(center=btn.center))
        footer_right = btn.left - 12
        if self.guide_page > 0:
            prev_img = t.image("← 上一頁", 14, INK)
            prev_w = max(88, prev_img.get_width() + 22)
            prev_btn = pygame.Rect(btn.left - 10 - prev_w, rect.bottom - 46, prev_w, 32)
            self._guide_prev_btn = prev_btn
            p_hover = self._is_hovered(prev_btn)
            self._panel(screen, prev_btn, "#d2e1ca" if p_hover else "#e5ece0", "#7fa389" if p_hover else "#c2d0bc", 8)
            screen.blit(prev_img, prev_img.get_rect(center=prev_btn.center))
            footer_right = prev_btn.left - 12
        t.draw(screen, t.fit(footer, max(80, footer_right - (rect.x + 28)), 14), (rect.x + 28, rect.bottom - 38), 14, "#5a7364")

    def draw_profile(self, screen):
        """Prominent NTHU student profile card modal accessible anytime via P or top-right HUD badge."""
        t = self.type
        width, height = screen.get_size()
        shade = pygame.Surface((width, height), pygame.SRCALPHA)
        shade.fill((9, 24, 19, 175))
        screen.blit(shade, (0, 0))

        rect = pygame.Rect(0, 0, min(610, max(360, width - 48)), min(446, max(326, height - 48)))
        rect.center = screen.get_rect().center
        self._panel(screen, rect, PAPER, "#91ad97", 18)

        # Forest-green student card header band
        header = pygame.Rect(rect.x, rect.y, rect.w, 68)
        pygame.draw.rect(screen, PANEL, header, border_top_left_radius=18, border_top_right_radius=18)
        pygame.draw.line(screen, GOLD, (header.x, header.bottom - 2), (header.right, header.bottom - 2), 2)
        t.draw(screen, "NTHU / STUDENT PROFILE", (header.x + 24, header.y + 11), 12, GOLD)
        t.draw(screen, t.fit(f"{PROTAGONIST.school_name} · 學生個人資料", header.w - 86, 22),
               (header.x + 24, header.y + 31), 22, PAPER)

        close_btn = pygame.Rect(header.right - 48, header.y + 19, 30, 30)
        self._profile_close_btn = close_btn
        c_hover = self._is_hovered(close_btn)
        self._panel(screen, close_btn, "#396152" if c_hover else "#2c4e41", GOLD if c_hover else "#789d86", 8)
        c_img = t.image("×", 18, GOLD if c_hover else PAPER)
        screen.blit(c_img, c_img.get_rect(center=close_btn.center))

        # Top content: pixel portrait on left, core identity fields on right
        body_y = header.bottom + 18
        p_size = min(108, max(76, rect.h // 4))
        p_rect = pygame.Rect(rect.x + 24, body_y, p_size, p_size)
        self._panel(screen, p_rect, PANEL, "#789d86", 10)
        inner_p = p_rect.inflate(-8, -8)
        if inner_p.w > 0 and inner_p.h > 0:
            scaled = pygame.transform.scale(portrait_image("protagonist"), inner_p.size)
            screen.blit(scaled, inner_p.topleft)
        role_pill = pygame.Rect(p_rect.x, p_rect.bottom + 8, p_rect.w, 24)
        self._panel(screen, role_pill, "#d8e7d3", "#9bb896", 8)
        role_img = t.image("學位生 · 新生", 12, INK)
        screen.blit(role_img, role_img.get_rect(center=role_pill.center))

        info_x = p_rect.right + 18
        info_w = max(140, rect.right - 24 - info_x)
        fields = (
            ("姓名 / 性別", f"{PROTAGONIST.name}（{PROTAGONIST.gender}）"),
            ("學號", PROTAGONIST.student_id),
            ("系級", f"{PROTAGONIST.department_grade} · 英檢 {PROTAGONIST.english_cert}"),
            ("校內信箱", PROTAGONIST.email),
        )
        row_h = max(30, min(35, (p_size + 32) // len(fields)))
        for idx, (label, val) in enumerate(fields):
            ry = body_y + idx * (row_h + 4)
            row_rect = pygame.Rect(info_x, ry, info_w, row_h)
            self._panel(screen, row_rect, "#e7ebdd", "#cfd9c9", 8)
            lbl_w = 78
            t.draw(screen, label, (row_rect.x + 10, row_rect.y + (row_h - 17) // 2), 13, "#526e5f")
            t.draw(screen, t.fit(val, max(60, row_rect.w - lbl_w - 14), 15),
                   (row_rect.x + lbl_w + 6, row_rect.y + (row_h - 20) // 2), 15, INK)

        # Full-width address card below
        addr_y = max(role_pill.bottom, body_y + len(fields) * (row_h + 4)) + 12
        addr_h = max(72, rect.bottom - 62 - addr_y)
        addr_card = pygame.Rect(rect.x + 24, addr_y, rect.w - 48, min(92, addr_h))
        self._panel(screen, addr_card, "#e7ebdd", "#c6d3be", 10)
        t.draw(screen, "學校地址", (addr_card.x + 14, addr_card.y + 12), 13, "#526e5f")
        t.draw(screen, t.fit(PROTAGONIST.school_address, addr_card.w - 104, 15),
               (addr_card.x + 88, addr_card.y + 10), 15, INK)
        pygame.draw.line(screen, "#d4ddce", (addr_card.x + 14, addr_card.y + addr_card.h // 2),
                         (addr_card.right - 14, addr_card.y + addr_card.h // 2))
        t.draw(screen, "宿舍住址", (addr_card.x + 14, addr_card.y + addr_card.h // 2 + 10), 13, "#526e5f")
        t.draw(screen, t.fit(f"{PROTAGONIST.dorm_full}（左下角書桌）", addr_card.w - 104, 15),
               (addr_card.x + 88, addr_card.y + addr_card.h // 2 + 8), 15, INK)

        # Footer note + close button
        ok_btn = pygame.Rect(rect.right - 122, rect.bottom - 46, 98, 32)
        self._profile_ok_btn = ok_btn
        o_hover = self._is_hovered(ok_btn)
        self._panel(screen, ok_btn, "#f8db92" if o_hover else GOLD, "#b89643", 8)
        ok_img = t.image("知道了", 15, INK)
        screen.blit(ok_img, ok_img.get_rect(center=ok_btn.center))

        note = "加簽 Email、自動繳費機、宿舍報修與寄件皆使用此資料 · Esc / P 關閉"
        t.draw(screen, t.fit(note, max(80, ok_btn.left - (rect.x + 24) - 12), 12),
               (rect.x + 24, rect.bottom - 37), 12, "#5a7364")

    def _draw_inventory_slot(self, screen, slot, item, selected, *, hovered=False):
        p, t = self.progress, self.type
        bg = "#3c5c48" if selected else ("#335447" if hovered else "#2b4a3f")
        border = GOLD if selected else ("#84aa92" if hovered else None)
        self._panel(screen, slot, bg, border, 7)
        icon = pygame.Rect(slot.centerx - 18, slot.y + 9, 36, 32)
        self.draw_item_icon(screen, item, icon)
        label = t.image(t.fit(p.item_label(item), max(16, slot.w - 10), 14), 14, GOLD if selected else PAPER)
        screen.blit(label, label.get_rect(midtop=(slot.centerx, slot.y + 52)))

    def _draw_inventory_peek(self, screen, peek_clip, ghost_slot, item, direction, *, hovered=False):
        if peek_clip.w < 12 or peek_clip.h < 12:
            return
        old_clip = screen.get_clip()
        screen.set_clip(peek_clip.clip(old_clip))
        self._draw_inventory_slot(screen, ghost_slot, item, False)
        fade = pygame.Surface(peek_clip.size, pygame.SRCALPHA)
        panel_rgb = pygame.Color(PANEL)[:3]
        denom = max(1, peek_clip.w - 1)
        for col in range(peek_clip.w):
            ratio = (col / denom) if direction == "right" else (1.0 - col / denom)
            alpha = round(65 + 175 * ratio)
            pygame.draw.line(fade, (*panel_rgb, alpha), (col, 0), (col, peek_clip.h - 1))
        screen.blit(fade, peek_clip.topleft)
        screen.set_clip(old_clip)
        if peek_clip.w >= 24:
            cx, cy = peek_clip.center
            pygame.draw.circle(screen, "#264d40" if hovered else "#1a352d", (cx, cy), 12)
            pygame.draw.circle(screen, GOLD if hovered else "#789d86", (cx, cy), 12, 2 if hovered else 1)
            if direction == "right":
                tri = [(cx - 3, cy - 5), (cx - 3, cy + 5), (cx + 5, cy)]
            else:
                tri = [(cx + 3, cy - 5), (cx + 3, cy + 5), (cx - 5, cy)]
            pygame.draw.polygon(screen, GOLD, tri)

    def draw_inventory(self, screen):
        p, t = self.progress, self.type
        width, height = screen.get_size()
        bag = p.inventory
        total = len(bag.items)
        panel_w = max(280, width - 36)
        inner_w = panel_w - 32
        gap = 8
        base_slots = max(4, min(8, inner_w // 90))
        overflow = total > base_slots
        panel_h = 218 if overflow else 188
        rect = pygame.Rect(18, height - panel_h - 16, panel_w, panel_h)
        self._bag_rect = rect
        self._panel(screen, rect, PANEL, "#668574")

        title_y = rect.y + (12 if overflow else 14)
        t.draw(screen, f"隨身道具  {bag.index + 1 if total else 0}/{total}", (rect.x + 20, title_y), 22)
        close_btn = pygame.Rect(rect.right - 78, title_y + 1, 62, 26)
        self._bag_close_btn = close_btn
        c_hover = self._is_hovered(close_btn)
        self._panel(screen, close_btn, "#386050" if c_hover else "#2b4f42", GOLD if c_hover else "#6b8f7a", 7)
        c_img = t.image("× 收起", 13, GOLD if c_hover else PAPER)
        screen.blit(c_img, c_img.get_rect(center=close_btn.center))

        hint_avail = max(60, close_btn.left - (rect.x + 178) - 10)
        hint = t.image(t.fit("A / D 或點擊選擇   空白 / 再點出示", hint_avail, 14), 14, MUTED)
        screen.blit(hint, hint.get_rect(midright=(close_btn.left - 12, close_btn.centery)))

        self._bag_slot_hitboxes = []
        self._bag_left_peek = None
        self._bag_right_peek = None
        self._bag_scrollbar = None
        self._bag_overflow_badge = None
        self._bag_use_btn = None
        self._bag_visible_slots = 0
        self._bag_hidden_left = 0
        self._bag_hidden_right = 0

        row_x = rect.x + 16
        slot_y = rect.y + (47 if overflow else 53)
        slot_h = 84 if overflow else 85

        if not overflow:
            visible_slots = base_slots
            self._bag_visible_slots = visible_slots
            bag.window(visible_slots)
            slot_w = max(48, (inner_w - gap * (visible_slots - 1)) // visible_slots)
            for idx, item in enumerate(bag.items):
                slot = pygame.Rect(row_x + idx * (slot_w + gap), slot_y, slot_w, slot_h)
                self._draw_inventory_slot(screen, slot, item, idx == bag.index, hovered=self._is_hovered(slot))
                self._bag_slot_hitboxes.append((slot, idx))
            desc_y = rect.y + 153
        else:
            visible_slots = max(3, base_slots - 1)
            self._bag_visible_slots = visible_slots
            start = bag.window(visible_slots)
            end = min(total, start + visible_slots)
            hidden_left = start
            hidden_right = total - end
            self._bag_hidden_left = hidden_left
            self._bag_hidden_right = hidden_right
            has_left = hidden_left > 0
            has_right = hidden_right > 0
            n_peeks = int(has_left) + int(has_right)
            total_gaps = (visible_slots - 1 + n_peeks) * gap
            slot_w = max(52, int((inner_w - total_gaps) / (visible_slots + n_peeks * 0.48)))
            rem = max(0, inner_w - total_gaps - visible_slots * slot_w)
            if n_peeks == 2:
                left_peek_w = rem // 2
                right_peek_w = rem - left_peek_w
            else:
                left_peek_w = rem if has_left else 0
                right_peek_w = rem if has_right else 0

            if has_left and left_peek_w >= 12:
                left_clip = pygame.Rect(row_x, slot_y, left_peek_w, slot_h)
                left_ghost = pygame.Rect(left_clip.right - slot_w, slot_y, slot_w, slot_h)
                self._draw_inventory_peek(screen, left_clip, left_ghost, bag.items[start - 1], "left",
                                          hovered=self._is_hovered(left_clip))
                self._bag_left_peek = left_clip

            slots_x = row_x + (left_peek_w + gap if has_left else 0)
            for offset_i, item in enumerate(bag.items[start:end]):
                index = start + offset_i
                slot = pygame.Rect(slots_x + offset_i * (slot_w + gap), slot_y, slot_w, slot_h)
                self._draw_inventory_slot(screen, slot, item, index == bag.index, hovered=self._is_hovered(slot))
                self._bag_slot_hitboxes.append((slot, index))

            if has_right and right_peek_w >= 12:
                right_clip = pygame.Rect(row_x + inner_w - right_peek_w, slot_y, right_peek_w, slot_h)
                right_ghost = pygame.Rect(right_clip.left, slot_y, slot_w, slot_h)
                self._draw_inventory_peek(screen, right_clip, right_ghost, bag.items[end], "right",
                                          hovered=self._is_hovered(right_clip))
                self._bag_right_peek = right_clip

            track = pygame.Rect(row_x, slot_y + slot_h + 7, inner_w, 5)
            self._bag_scrollbar = track
            self._draw_hscrollbar(screen, track, start, visible_slots, total)

            badge = pygame.Rect(row_x, track.bottom + 7, inner_w, 22)
            self._bag_overflow_badge = badge
            b_hover = self._is_hovered(badge)
            self._panel(screen, badge, "#355e4f" if b_hover else "#2b4f42", GOLD if b_hover else "#789d86", 6)
            if hidden_left and hidden_right:
                cue = f"← 左側 {hidden_left} 項 · → 右側還有 {hidden_right} 項 ({bag.index + 1}/{total})"
            elif hidden_right:
                cue = f"→ 右側還有 {hidden_right} 項 · 按 D / 滾輪往右滑 ({bag.index + 1}/{total})"
            else:
                cue = f"← 左側還有 {hidden_left} 項 · 按 A / 滾輪往左滑 ({bag.index + 1}/{total})"
            cue_img = t.image(t.fit(cue, badge.w - 16, 13), 13, GOLD)
            screen.blit(cue_img, cue_img.get_rect(center=badge.center))
            desc_y = rect.y + 184

        if bag.selected:
            use_btn = pygame.Rect(rect.right - 122, desc_y - 4, 106, 28)
            self._bag_use_btn = use_btn
            u_hover = self._is_hovered(use_btn)
            self._panel(screen, use_btn, "#f8db92" if u_hover else GOLD, "#b89643", 8)
            u_img = t.image("出示 / 交付", 14, INK)
            screen.blit(u_img, u_img.get_rect(center=use_btn.center))

            description = ITEMS[bag.selected][1]
            if bag.selected == "notebook" and p.notebook.completed:
                description = "已完成付款；下次上課可以使用。"
            desc_w = max(80, use_btn.left - (rect.x + 20) - 14)
            t.draw(screen, t.fit(description, desc_w, 16), (rect.x + 20, desc_y), 16, MUTED)

    def draw_ending(self, screen):
        p, t = self.progress, self.type
        width, height = screen.get_size()
        shade = pygame.Surface((width, height), pygame.SRCALPHA)
        shade.fill((9, 24, 19, 210))
        screen.blit(shade, (0, 0))
        rect = pygame.Rect(0, 0, min(760, max(360, width-40)), min(660, max(320, height-48)))
        rect.center = screen.get_rect().center
        self._panel(screen, rect, PAPER, "#91ad97", 20)
        t.draw(screen, t.fit("我的清大校園生活", rect.w - 76, 30), (rect.x + 38, rect.y + 30), 30, INK)
        t.draw(screen, t.fit(f"{PROTAGONIST.summary_line} · {PROTAGONIST.dorm_full}", rect.w - 76, 17), (rect.x + 38, rect.y + 79), 17, "#657c69")
        t.paragraph(screen, p.life_record(), pygame.Rect(rect.x+38, rect.y+130, rect.w-76, max(60, rect.h-245)), 21, INK)
        t.draw(screen, t.fit("把紀錄收進書桌，準備迎接接下來的大學生活。", rect.w-76, 20), (rect.x+38, rect.bottom-95), 20, INK)
        t.draw(screen, t.fit("關閉視窗離開", rect.w-76, 18), (rect.x+38, rect.bottom-49), 18, "#657c69")

    def draw_item_icon(self, screen, item, rect):
        if item in {"student_card", "bank_card", "transit_card", "cash"}:
            color = {"student_card": "#95cda4", "bank_card": "#82b9cf", "transit_card": GOLD, "cash": "#8cbd89"}[item]
            pygame.draw.rect(screen, color, rect.inflate(8, -7), border_radius=3)
            pygame.draw.rect(screen, INK, (rect.x+2, rect.y+9, 10, 12), border_radius=2)
            pygame.draw.line(screen, INK, (rect.x+17, rect.y+12), (rect.right-1, rect.y+12), 2)
            pygame.draw.line(screen, INK, (rect.x+17, rect.y+20), (rect.right-1, rect.y+20), 2)
        else:
            paper = rect.inflate(-9, 0)
            pygame.draw.rect(screen, GOLD if item == "notebook" else PAPER, paper, border_radius=2)
            pygame.draw.line(screen, "#809586", (paper.x+5, paper.y+8), (paper.right-4, paper.y+8), 2)
            for y in (15, 21, 27):
                pygame.draw.line(screen, "#809586", (paper.x+5, paper.y+y), (paper.right-4, paper.y+y), 1)

    def _draw_scrollbar(self, screen, track, offset, visible, total):
        if total <= visible or track.h < 12:
            return
        pygame.draw.rect(screen, "#d9e1d3", track, border_radius=3)
        thumb_h = max(18, round(track.h * visible / total))
        span = max(0, track.h - thumb_h)
        max_offset = max(1, total - visible)
        thumb_y = track.y + round(span * max(0, min(offset, max_offset)) / max_offset)
        pygame.draw.rect(screen, "#7a9782", pygame.Rect(track.x, thumb_y, track.w, thumb_h), border_radius=3)

    def _draw_hscrollbar(self, screen, track, offset, visible, total,
                         *, track_color="#17302a", thumb_color="#89ae97"):
        if total <= visible or track.w < 12:
            return
        pygame.draw.rect(screen, track_color, track, border_radius=3)
        thumb_w = max(24, round(track.w * visible / total))
        span = max(0, track.w - thumb_w)
        max_offset = max(1, total - visible)
        thumb_x = track.x + round(span * max(0, min(offset, max_offset)) / max_offset)
        pygame.draw.rect(screen, thumb_color, pygame.Rect(thumb_x, track.y, thumb_w, track.h), border_radius=3)

    def _draw_phone_option(self, screen, rect, option, lines, selected, *, hovered=False):
        t = self.type
        bg = "#cfe5d5" if selected else ("#f3f4ea" if hovered else "#e9ecdf")
        border = "#3c8a65" if selected else None
        self._panel(screen, rect, bg, border, 7)
        if not selected and hovered:
            pygame.draw.rect(screen, "#d4ddce", rect, 1, border_radius=7)
        if selected:
            pygame.draw.rect(screen, "#266b4c", pygame.Rect(rect.x + 2, rect.y + 6, 4, max(8, rect.h - 12)), border_radius=2)
        x = rect.x + 12
        if option.icon:
            icon = pygame.Rect(x, rect.y + 8, 32, 32)
            self._panel(screen, icon, INK, radius=7)
            label = t.image(option.icon, 17)
            screen.blit(label, label.get_rect(center=icon.center))
            if option.unread:
                pygame.draw.circle(screen, "#d14d3a", (icon.right - 2, icon.top + 2), 5)
            x += 43
        right_pad = 12
        if option.badge > 0:
            badge_text = str(min(option.badge, 99))
            badge_img = t.image(badge_text, 12, "#ffffff")
            bw = max(22, badge_img.get_width() + 12)
            badge_rect = pygame.Rect(rect.right - 10 - bw, rect.centery - 11, bw, 22)
            pygame.draw.rect(screen, "#d14d3a", badge_rect, border_radius=11)
            screen.blit(badge_img, badge_img.get_rect(center=badge_rect.center))
            right_pad = bw + 18
        elif option.unread:
            pygame.draw.circle(screen, "#d14d3a", (rect.right - 16, rect.centery), 5)
            right_pad = 28
        opt_line_h = t.scaled_size(16) + 5
        for line_index, line in enumerate(lines):
            t.draw(screen, t.fit(line, max(20, rect.right - x - right_pad), 16), (x, rect.y + 7 + line_index * opt_line_h), 16, INK)
        if option.detail:
            detail_color = "#a83c2b" if (option.unread or option.badge > 0) else "#657c69"
            t.draw(screen, t.fit(option.detail, max(20, rect.right - x - right_pad), 12),
                   (x, rect.y + 9 + len(lines) * opt_line_h), 12, detail_color)

    def draw_phone(self, screen):
        phone, t = self.phone, self.type
        view = phone.view()
        width, height = screen.get_size()
        case_w = min(382, max(280, width - 36))
        case_h = min(632, max(320, height - 36))
        case = pygame.Rect(width - case_w - 18, height - case_h - 18, case_w, case_h)
        self._phone_rect = case
        self._phone_back_btn = None
        self._phone_close_btn = None
        self._phone_home_btn = None
        self._phone_home_bar = None
        self._phone_option_hitboxes = []
        self._phone_peek_rect = None
        self._phone_peek_index = None
        self._phone_overflow_badge = None
        self._phone_body_rect = None
        self._phone_options_rect = None
        self._phone_body_scrollbar = None
        self._phone_body_cue_rect = None
        self._phone_list_scrollbar = None
        self._phone_visible_options = 0
        self._phone_hidden_above = 0
        self._phone_hidden_below = 0

        self._panel(screen, case.move(5, 6), "#102b26", radius=28)
        self._panel(screen, case, "#122c28", "#91ad97", 26)
        inner = case.inflate(-18, -18)
        self._panel(screen, inner, PAPER, radius=20)
        if self.modern_phone.handles_page(phone.page):
            self.modern_phone.reset_for_page(*phone.path[-1])
            cursor_visible = (int(self._pulse_time * 2) % 2) == 0
            self.modern_phone.draw(
                screen, inner, phone, self.progress, t, self._panel,
                pulse_time=self._pulse_time, cursor_visible=cursor_visible,
            )
            self._phone_body_max = 0
            return
        t.draw(screen, f"{self.progress.minutes%1440//60:02}:{self.progress.minutes%60:02}", (inner.x + 16, inner.y + 10), 13, INK)
        pygame.draw.rect(screen, "#122c28", (inner.centerx - 38, inner.y + 6, 76, 13), border_radius=7)
        close_btn = pygame.Rect(inner.right - 64, inner.y + 7, 52, 20)
        self._phone_close_btn = close_btn
        draw_close_pill_button(screen, close_btn, t, hovered=self._is_hovered(close_btn))
        nested = len(phone.path) > 1
        if nested and close_btn.left - 46 >= inner.centerx + 40:
            home_btn = pygame.Rect(close_btn.left - 44, inner.y + 7, 40, 20)
            self._phone_home_btn = home_btn
            draw_home_pill_button(screen, home_btn, t, hovered=self._is_hovered(home_btn))

        back_btn = pygame.Rect(inner.x + 14, inner.y + 39, 34, 34)
        self._phone_back_btn = back_btn
        draw_back_arrow_button(screen, back_btn, hovered=self._is_hovered(back_btn))

        header_x = back_btn.right + 10
        header_w = max(80, inner.right - 16 - header_x)
        if view.subtitle:
            t.draw(screen, t.fit(view.title, header_w, 21), (header_x, inner.y + 36), 21, INK)
            t.draw(screen, t.fit(view.subtitle, header_w, 13), (header_x, inner.y + 67), 13, "#647b6b")
        else:
            t.draw(screen, t.fit(view.title, header_w, 21), (header_x, inner.y + 42), 21, INK)
        pygame.draw.line(screen, "#d4dcce", (inner.x + 16, inner.y + 96), (inner.right - 16, inner.y + 96))

        content = pygame.Rect(inner.x + 16, inner.y + 106, inner.w - 32, max(120, inner.h - 140))
        options = view.options

        opt_line_h = t.scaled_size(16) + 5
        opt_detail_h = t.scaled_size(12) + 5
        body_line_h = t.scaled_size(16) + max(5, round(7 * t.text_scale))

        def measure_options(card_width):
            wrapped = [t.wrap(option.label, max(80, card_width - 24 - (43 if option.icon else 0)), 16)[:3]
                       for option in options]
            height_each = max([47, *[max(47, len(lines) * opt_line_h + 16 + (opt_detail_h if option.detail else 0))
                                     for option, lines in zip(options, wrapped)]])
            return wrapped, height_each

        body_wrap_w = max(80, content.w - 14)
        body_lines = len(t.wrap(view.body, body_wrap_w, 16)) if view.body else 0
        full_body_h = body_lines * body_line_h
        gap = 10 if (body_lines and options) else 0

        labels, option_height = measure_options(content.w)
        options_overflow = False
        list_indicator_h = 0
        if options:
            min_body = min(full_body_h, max(0, content.h - option_height - gap - 22), 69) if body_lines else 0
            avail_options = content.h - (min_body + gap if min_body else 0)
            if len(options) * option_height <= avail_options:
                max_visible = len(options)
                body_height = min(full_body_h, max(0, content.h - max_visible * option_height - gap)) if body_lines else 0
            else:
                options_overflow = True
                list_indicator_h = 24
                labels, option_height = measure_options(content.w - 11)
                min_body = min(full_body_h, max(0, content.h - option_height - gap - list_indicator_h), 69) if body_lines else 0
                avail_options = max(option_height, content.h - (min_body + gap if min_body else 0) - list_indicator_h)
                max_visible = min(len(options), max(1, avail_options // option_height))
                body_height = min(full_body_h, max(0, content.h - max_visible * option_height - list_indicator_h - gap)) if body_lines else 0
        else:
            max_visible = 0
            body_height = min(full_body_h, content.h) if body_lines else 0

        maximum = 0
        body_bottom = content.y
        if body_height:
            self._phone_body_rect = pygame.Rect(content.x, content.y, content.w, body_height)
            body_overflow = full_body_h > body_height
            hint_h = 16 if (body_overflow and body_height >= 39) else 0
            text_rect = pygame.Rect(content.x, content.y, body_wrap_w if body_overflow else content.w, body_height - hint_h)
            phone.scroll, maximum = t.paragraph(screen, view.body, text_rect, 16, INK, phone.scroll)
            if maximum:
                visible_lines = max(1, text_rect.h // body_line_h)
                track = pygame.Rect(content.right - 5, text_rect.y, 5, text_rect.h)
                self._phone_body_scrollbar = track
                self._draw_scrollbar(screen, track, phone.scroll, visible_lines, visible_lines + maximum)
                if hint_h:
                    if phone.scroll < maximum:
                        body_cue = f"▼ 下方尚有內容（滾輪 / 點擊） {phone.scroll+1}/{maximum+1}"
                    else:
                        body_cue = f"▲ 上方尚有內容（滾輪 / 點擊） {phone.scroll+1}/{maximum+1}"
                    cue_rect = pygame.Rect(content.x, text_rect.bottom + 1, content.w, hint_h)
                    self._phone_body_cue_rect = cue_rect
                    t.draw(screen, t.fit(body_cue, content.w, 11), (content.x, text_rect.bottom + 2), 11,
                           "#244d3e" if self._is_hovered(cue_rect) else "#557161")
            body_bottom = content.y + body_height
        self._phone_body_max = maximum

        if options:
            top = body_bottom + (gap if body_height else 0)
            self._phone_options_rect = pygame.Rect(content.x, top, content.w, max(0, content.bottom - top))
            card_w = content.w - 11 if options_overflow else content.w
            start = phone.option_window(len(options), max_visible)
            end = min(len(options), start + max_visible)
            hidden_above = start
            hidden_below = len(options) - end
            self._phone_visible_options = max_visible
            self._phone_hidden_above = hidden_above
            self._phone_hidden_below = hidden_below
            for index in range(start, end):
                rect = pygame.Rect(content.x, top + (index - start) * option_height, card_w, option_height - 6)
                self._phone_option_hitboxes.append((rect, index))
                self._draw_phone_option(screen, rect, options[index], labels[index], index == phone.index,
                                        hovered=self._is_hovered(rect))

            list_limit = content.bottom - list_indicator_h
            peek_top = top + (end - start) * option_height
            peek_h = list_limit - 4 - peek_top
            if options_overflow and hidden_below > 0 and peek_h >= 12:
                peek_clip = pygame.Rect(content.x, peek_top, card_w, min(peek_h, option_height - 6))
                self._phone_peek_rect = peek_clip
                self._phone_peek_index = end
                old_clip = screen.get_clip()
                screen.set_clip(peek_clip.clip(old_clip))
                peek_rect = pygame.Rect(content.x, peek_top, card_w, option_height - 6)
                self._draw_phone_option(screen, peek_rect, options[end], labels[end], False)
                fade = pygame.Surface(peek_clip.size, pygame.SRCALPHA)
                paper_rgb = pygame.Color(PAPER)[:3]
                for row in range(peek_clip.h):
                    alpha = round(65 + 175 * (row / max(1, peek_clip.h - 1)))
                    pygame.draw.line(fade, (*paper_rgb, alpha), (0, row), (peek_clip.w - 1, row))
                screen.blit(fade, peek_clip.topleft)
                screen.set_clip(old_clip)

            if options_overflow:
                track_h = max(12, list_limit - 4 - top)
                track = pygame.Rect(content.right - 5, top, 5, track_h)
                self._phone_list_scrollbar = track
                self._draw_scrollbar(screen, track, start, max_visible, len(options))
                badge = pygame.Rect(content.x, content.bottom - 20, content.w, 20)
                self._phone_overflow_badge = badge
                b_hover = self._is_hovered(badge)
                self._panel(screen, badge, "#d2e2ca" if b_hover else "#dfe8d8", "#8fb384" if b_hover else "#b2c7a7", 6)
                hidden_below_badges = sum(o.badge for o in options[end:])
                below_suffix = f"（含 {hidden_below_badges} 未讀）" if hidden_below_badges else ""
                if hidden_above and hidden_below:
                    cue = f"▲ 上方 {hidden_above} 項 · ▼ 下方 {hidden_below} 項{below_suffix} ({phone.index+1}/{len(options)})"
                elif hidden_below:
                    cue = f"▼ 下方還有 {hidden_below} 項{below_suffix} · 按 S / 滾輪往下 ({phone.index+1}/{len(options)})"
                else:
                    cue = f"▲ 上方還有 {hidden_above} 項 · 按 W / 滾輪往上 ({phone.index+1}/{len(options)})"
                cue_img = t.image(t.fit(cue, badge.w - 14, 12), 12, "#294d3f")
                screen.blit(cue_img, cue_img.get_rect(center=badge.center))

        footer = "W/S 或點擊選擇 · 空白/Enter 確認 · A/Esc 返回"
        if maximum:
            footer = "滾輪捲文 · 空白/Enter 確認 · A/Esc 返回"
        t.draw(screen, t.fit(footer, inner.w - 32, 12), (inner.x + 16, inner.bottom - 28), 12, "#657c69")
        self._phone_home_bar = draw_home_indicator(
            screen, inner, clickable=nested,
            hovered=self._is_hovered(pygame.Rect(inner.centerx - 58, inner.bottom - 18, 116, 18)),
        )

    def draw_speech_dialog(self, screen):
        """RPG-style top dialogue box with pixel portrait and advancing arrow."""
        dialog, t = self.dialog, self.type
        width, height = screen.get_size()
        margin_x = max(16, min(32, width // 34))
        box_w = max(320, width - margin_x * 2)
        box_h = min(230, max(168, int(height * 0.30)))
        rect = pygame.Rect(margin_x, 16, box_w, box_h)
        self._speech_box_rect = rect
        self._speech_cancel_rect = None

        # Retro outer dark outline + warm dark espresso box + golden amber border.
        pygame.draw.rect(screen, "#160c07", rect.inflate(4, 4), border_radius=4)
        pygame.draw.rect(screen, "#361c0c", rect, border_radius=3)
        pygame.draw.rect(screen, "#c8964c", rect, 3, border_radius=3)

        # Left pixel-art portrait inside a crisp square frame.
        pad = 16
        p_size = min(rect.h - pad * 2, max(84, min(148, rect.w // 5)))
        p_rect = pygame.Rect(rect.x + pad, rect.y + (rect.h - p_size) // 2, p_size, p_size)
        raw_portrait = portrait_image(dialog.portrait or "protagonist")
        inner = p_rect.inflate(-6, -6)
        if inner.w > 0 and inner.h > 0:
            scaled = pygame.transform.scale(raw_portrait, inner.size)
            screen.blit(scaled, inner.topleft)
        pygame.draw.rect(screen, "#160c07", p_rect.inflate(2, 2), 2)
        pygame.draw.rect(screen, "#c8964c", p_rect, 2)

        # Right dialogue text area.
        text_x = p_rect.right + 22
        text_w = max(120, rect.right - text_x - 38)
        speaker = dialog.speaker or dialog.title
        t.draw(screen, t.fit(speaker, text_w - 110 if dialog.progress_badge else text_w, 16),
               (text_x, rect.y + 16), 16, "#f2cc77")
        if dialog.progress_badge:
            badge_img = t.image(t.fit(dialog.progress_badge, max(60, text_w // 2), 14), 14, "#c7a882")
            screen.blit(badge_img, badge_img.get_rect(topright=(rect.right - 22, rect.y + 18)))

        body_size = 21 if width >= 860 else 15
        body_rect = pygame.Rect(text_x, rect.y + 44, text_w, max(48, rect.h - 72))
        t.paragraph(screen, dialog.body, body_rect, body_size, "#faf4e8")

        # Bottom-right animated pixel advance arrow + compact clickable hint.
        bob = round(math.sin(self._pulse_time * 5.0) * 2.5)
        ax, ay = rect.right - 20 + bob, rect.bottom - 22
        pygame.draw.polygon(screen, "#d9c09e", [(ax - 7, ay - 7), (ax - 7, ay + 7), (ax + 4, ay)])
        hint_right = rect.right - 36
        if len(dialog.choices) > 1:
            cancel_img = t.image("Esc 暫停", 12, "#e8cfa9")
            cancel_w = cancel_img.get_width() + 14
            cancel_rect = pygame.Rect(hint_right - cancel_w, rect.bottom - 33, cancel_w, 22)
            self._speech_cancel_rect = cancel_rect
            c_hover = self._is_hovered(cancel_rect)
            pygame.draw.rect(screen, "#5a3218" if c_hover else "#492712", cancel_rect, border_radius=5)
            pygame.draw.rect(screen, "#d9a95c" if c_hover else "#9e7342", cancel_rect, 1, border_radius=5)
            screen.blit(cancel_img, cancel_img.get_rect(center=cancel_rect.center))
            hint_right = cancel_rect.left - 10
        hint_img = t.image(t.fit("空白鍵 / 點擊 繼續", max(80, hint_right - text_x), 13), 13, "#b89872")
        screen.blit(hint_img, hint_img.get_rect(midright=(hint_right, rect.bottom - 22)))

    def draw_dialog(self, screen):
        dialog, t = self.dialog, self.type
        width, height = screen.get_size()
        shade = pygame.Surface((width, height), pygame.SRCALPHA)
        shade.fill((9, 24, 19, 145))
        screen.blit(shade, (0, 0))
        dialog_w = min(568, max(320, width - 40))
        lines = t.wrap(dialog.body, dialog_w - 60, 19)
        dlg_line_h = t.scaled_size(19) + max(5, round(7 * t.text_scale))
        opt_h = max(40, t.scaled_size(18) + 18)
        opt_step = opt_h + 9
        rect = pygame.Rect(0, 0, dialog_w, 138 + len(lines) * dlg_line_h + len(dialog.choices) * opt_step)
        rect.h = min(rect.h, max(220, height - 48))
        rect.center = screen.get_rect().center
        self._panel(screen, rect, PAPER, "#91ad97", 16)
        t.draw(screen, t.fit(dialog.title, rect.w - 56, 23), (rect.x + 28, rect.y + 23), 23, INK)
        body_top = max(74, 23 + t.scaled_size(23) + 18)
        body_h = max(dlg_line_h, rect.h - (body_top + 55) - len(dialog.choices) * opt_step)
        body = pygame.Rect(rect.x + 28, rect.y + body_top, rect.w - 56, body_h)
        t.paragraph(screen, dialog.body, body, 19, INK)
        top = rect.bottom - 49 - len(dialog.choices) * opt_step
        self._dialog_option_hitboxes = []
        for index, (label, _) in enumerate(dialog.choices):
            option = pygame.Rect(rect.x + 28, top + index * opt_step, rect.w - 56, opt_h)
            self._dialog_option_hitboxes.append((option, index))
            selected = index == dialog.index
            hovered = self._is_hovered(option)
            bg = "#cddfc6" if selected else ("#dce7d6" if hovered else "#e4e8da")
            border = "#91ad97" if (selected or hovered) else None
            self._panel(screen, option, bg, border, 6)
            lbl_img = t.image(t.fit(label, option.w - 28, 18), 18, INK)
            screen.blit(lbl_img, lbl_img.get_rect(midleft=(option.x + 14, option.centery)))
        t.draw(screen, t.fit("點擊或 W / S 選擇 · 空白確認 · Esc 返回", rect.w - 56, 13), (rect.x + 28, rect.bottom - 29), 13, "#657c69")

    def draw_floor_menu(self, screen, scenes):
        layer = self._begin_ui_layer(screen)
        self._draw_floor_menu_ui(layer, scenes)
        self._commit_ui_layer(screen, layer)

    def _draw_floor_menu_ui(self, screen, scenes):
        t = self.type
        width, height = screen.get_size()
        shade = pygame.Surface((width, height), pygame.SRCALPHA)
        shade.fill((13, 29, 25, 200))
        screen.blit(shade, (0, 0))
        count = max(1, len(scenes.floor_choices))
        dialog_w = min(520, max(300, width-40))
        max_h = max(220, height-48)
        step = min(55, max(36, (max_h-120)//count))
        option_h = min(44, step-8)
        dialog = pygame.Rect(0, 0, dialog_w, min(max_h, 142+step*count))
        dialog.center = screen.get_rect().center
        self._panel(screen, dialog, PAPER, "#91ad97", 16)
        t.draw(screen, t.fit(scenes.floor_menu_title, dialog.w-56, 24), (dialog.x+28, dialog.y+24), 24, INK)
        for index, (scene, label) in enumerate(scenes.floor_choices):
            option = pygame.Rect(dialog.x+28, dialog.y+79+index*step, dialog.w-56, option_h)
            if index == scenes.selected_floor:
                self._panel(screen, option, "#cddfc6", "#91ad97", 6)
            text = t.fit(label+("（目前樓層）" if scene == scenes.scene else ""), option.w-28, 18)
            t.draw(screen, text, (option.x+14, option.y+max(4, (option.h-24)//2)), 18, INK)
        t.draw(screen, t.fit("W / S 選擇 · 空白確認 · Esc 返回", dialog.w-56, 14), (dialog.x+28, dialog.bottom-32), 14, "#657c69")
