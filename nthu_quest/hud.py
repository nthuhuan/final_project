"""Compact campus HUD, lower-right phone and a horizontal item tray."""
from .strings import pace, tr, label as display_name
from dataclasses import dataclass, field
import math

import pygame

from .achievements import ACHIEVEMENTS
from .audio import play_click_sfx, play_sfx
from .badge_art import badge_image
from .form_art import draw_count, draw_form
from .phone import Phone
from . import inventory_art, phone_art
from .phone_modern_ui import ModernPhoneController
from .portraits import portrait_image
from .profile import PROTAGONIST
from .progress import CHAT_ROOM_TITLES, ITEMS, Status, TaskView
from .hud_llm import HUDMessaging
from .llm import LLMManager
from .settings import DEFAULT_DIALOGUE_CHARS_PER_SECOND
from .settings_ui import SettingsModal, TextComposerModal
from .text import Type
from .text_input import set_ime_scale
from .ui_common import GOLD, INK, MUTED, PANEL, PAPER
from .user_settings import UserSettings


HOME_DIRECTIONS = {
    pygame.K_a: (-1, 0), pygame.K_LEFT: (-1, 0),
    pygame.K_d: (1, 0), pygame.K_RIGHT: (1, 0),
    pygame.K_w: (0, -1), pygame.K_UP: (0, -1),
    pygame.K_s: (0, 1), pygame.K_DOWN: (0, 1),
}


GUIDE_PAGES = (
    (
        tr('hud.guide_pages_01'),
        tr('hud.guide_pages_02'),
        (
            (tr('hud.guide_pages_03'), tr('hud.guide_pages_04'), tr('hud.guide_pages_05')),
            (tr('hud.guide_pages_06'), tr('hud.guide_pages_07'), tr('hud.guide_pages_08')),
            (tr('hud.guide_map_keys'), tr('hud.guide_pages_09'), tr('hud.guide_pages_10')),
        ),
    ),
    (
        tr('hud.guide_pages_11'),
        tr('hud.guide_pages_12'),
        (
            (tr('hud.guide_phone_key'), tr('hud.guide_pages_13'), tr('hud.guide_pages_14')),
            (tr('hud.guide_bag_key'), tr('hud.guide_pages_15'), tr('hud.guide_pages_16')),
            (tr('hud.guide_settings_keys'), tr('hud.guide_pages_17'), tr('hud.guide_pages_18')),
        ),
    ),
)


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
    revealed: int = 0
    delay: float = 1.0  # In character intervals, including the first character.
    fields: list = field(default_factory=list)  # DigitFields above the choices.
    focus: int | None = None  # The field being typed; None while the choices have the focus.
    error: str = ""

    def move(self, delta):
        """Step through the fields and then the choices, round and round."""
        place = len(self.fields) + self.index if self.focus is None else self.focus
        place = (place + delta) % (len(self.fields) + len(self.choices))
        self.focus = place if place < len(self.fields) else None
        if self.focus is None:
            self.index = place - len(self.fields)

    def confirm(self):
        """Run the selected choice. A finished field first leads to one that is not."""
        if self.focus is None:
            self.choices[self.index][1]()
            return
        missing = [i for i, item in enumerate(self.fields) if not item.complete]
        if missing and self.focus not in missing:
            self.focus = missing[0]
        else:
            self.choices[0][1]()

    @property
    def typing(self):
        return self.kind == "speech" and self.revealed < len(self.body)

    def advance_speech(self, dt, chars_per_second):
        if not self.typing:
            return
        self.delay -= dt * chars_per_second
        voice, letters = None, pace()
        while self.typing and self.delay <= 1e-9:
            char = self.body[self.revealed]
            self.revealed += 1
            # Letters fly by faster than Chinese characters, so not each of them gets a note.
            if char.isalnum() and not self.revealed % round(letters):
                # Neighbouring pitches give each speaker a consistent register.
                base = {"teacher": 0, "protagonist": 2}.get(self.portrait, 1)
                voice = f"voice_{base + ord(char) % 2}"
            if char in "。！？!?…" or char == "." and not self.body[self.revealed:self.revealed+1].strip():
                self.delay += 4.0 * letters
            elif char in "，、；：,\n":
                self.delay += 2.4 * letters
            elif not char.isspace():
                self.delay += 1.0
        # After a slow frame catch the text up without playing a burst of notes.
        if voice:
            play_sfx(voice)


class HUD(HUDMessaging):
    def __init__(self, progress, *, user_settings=None, llm=None, on_volume_change=None,
                 on_save_settings=None, on_use_item=None, ui_scale=1.0, text_scale=1.0):
        self.progress = progress
        self.dialogue_chars_per_second = DEFAULT_DIALOGUE_CHARS_PER_SECOND
        self.oloo = None
        self.user_settings = user_settings if user_settings is not None else UserSettings()
        self.llm = llm if llm is not None else LLMManager()
        self._on_volume_change = on_volume_change
        self._on_save_settings = on_save_settings
        self.on_use_item = on_use_item
        self.ui_scale = max(0.5, float(ui_scale))
        self._active_ui_scale = 1.0
        self._ui_surface = None
        self.type = Type(text_scale=text_scale)
        self._large_phone_controls = None
        self._shades = {}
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
        self._toast = None  # notification on screen while _toast_time lasts
        self._toast_queue = []
        self._toast_time = 0
        self._toast_shown = False
        self._toast_hold = 0
        self._badge_sound_pending = False
        self._alarm_time = 0.0
        self._pulse_time = 0.0
        self._mouse_pos = None
        self._dragging_scroll = None
        self._phone_body_max = 0
        self._hud_phone_btn = None
        self._hud_bag_btn = None
        self._hud_profile_btn = None
        self._hud_navigation_btn = None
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
        self._dialog_field_hitboxes = []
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

    @property
    def phone_controls(self):
        if self.type.text_scale <= phone_art.MAX_CONTROL_SCALE:
            return self.type
        if self._large_phone_controls is None:
            self._large_phone_controls = Type(text_scale=phone_art.MAX_CONTROL_SCALE)
        return self._large_phone_controls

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
        # The HUD layer is mostly transparent. Scale only vertical runs of
        # bands that contain pixels; runs are separated by fully transparent
        # bands, so padding into them never blends content twice.
        lw, lh = layer.get_size()
        sw, sh = screen.get_size()
        fx, fy = sw / lw, sh / lh
        bounds = layer.get_rect()
        band = 48
        regions, current = [], None
        for top in range(0, lh, band):
            strip = pygame.Rect(0, top, lw, min(band, lh - top))
            content = layer.subsurface(strip).get_bounding_rect()
            if content.w and content.h:
                content.move_ip(0, top)
                current = content if current is None else current.union(content)
            elif current is not None:
                regions.append(current)
                current = None
        if current is not None:
            regions.append(current)
        for region in regions:
            src = region.inflate(4, 4).clip(bounds)
            left, top = math.floor(src.x * fx), math.floor(src.y * fy)
            size = (max(1, math.ceil(src.right * fx) - left), max(1, math.ceil(src.bottom * fy) - top))
            screen.blit(pygame.transform.smoothscale(layer.subsurface(src), size), (left, top))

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
        self.phone.sync_email_mode()

    def _build_phone(self):
        return Phone(
            self.progress,
            user_settings=self.user_settings,
            on_open_settings=self.open_settings,
            on_open_chat_input=self.open_chat_composer,
            on_open_free_email=self.open_email_composer,
            is_room_busy=lambda room: room in self.llm.busy_rooms,
        )

    def open_settings(self):
        self.bag_open = False
        self.guide_open = False
        self.settings_modal.open()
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
        play_sfx("alarm")
        self.changed = True

    @property
    def pauses_campus(self):
        return (self.guide_open or self.profile_open or self.bag_open or self.dialog is not None
                or self.settings_modal.opened or (self.composer.opened and not self.phone.opened))

    @property
    def modal(self):
        return self.phone.opened or self.pauses_campus

    def open_profile(self):
        self.guide_open = False
        self.profile_open = True
        self.modern_phone.blur_chat_input()
        self.changed = True

    def close_profile(self):
        self.profile_open = False
        self.changed = True

    @property
    def guiding(self):
        """Whether the player asked for any guidance, towards a task or a scooter."""
        return self.progress.navigation_on or bool(self.oloo and self.oloo.navigation_target)

    def toggle_navigation(self):
        self.progress.navigation_on = not self.guiding
        if self.oloo:
            self.oloo.navigation_target = None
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
        if self.dialog:
            self.dialog.advance_speech(dt, self.dialogue_chars_per_second)
        # Only contact the API when its features are used, never on the title screen.
        if (self.phone.opened and self.phone.page in ("chat", "chat_room", "email", "mail_reply")
                and self.user_settings.llm_status == "untested"):
            self._test_llm_connection(self.user_settings)
        if self.llm.poll():
            self.changed = True
        if self.progress.phone_alert_pending:
            self.progress.phone_alert_pending = False
            play_sfx("message")
        self.modern_phone.reset_for_page(*self.phone.path[-1])
        # Only time on screen counts: a speech box or the campus map may be
        # covering the toast, and it should not run out unseen.
        if self._toast_shown or (self.phone.opened and self.phone.page == "notifications"):
            if self._badge_sound_pending:
                play_sfx("achievement")
                self._badge_sound_pending = False
            self._toast_time = max(0, self._toast_time-dt)
        self._toast_shown = False
        self._alarm_time = max(0.0, self._alarm_time-dt)
        self._pulse_time += max(0.0, float(dt))
        self._toast_hold = max(0, self._toast_hold-dt)
        if self._toast_hold:
            return
        notes = self.progress.notifications
        if len(notes) != self._notification_count:
            # A shorter list means the game was reset; show only its newest note.
            fresh = notes[self._notification_count:] or notes[-1:]
            self._notification_count = len(notes)
            self._queue_toasts(fresh)
        if not self._toast_time and self._toast_queue:
            self._toast = self._toast_queue.pop(0)
            self._toast_time = 6
            self._badge_sound_pending = bool(self._toast.badge)

    def hold_toasts(self, seconds):
        """Keep new notices, and their chimes, from talking over a loud moment."""
        self._toast_hold = seconds

    def _queue_toasts(self, fresh):
        """Achievements each get their turn; of the ordinary notes only the newest is worth showing."""
        showing = [self._toast] if self._toast_time else []
        notes = [*showing, *self._toast_queue, *fresh]
        self._toast_queue = [n for n in notes if n.badge] + [n for n in notes if not n.badge][-1:]
        if showing and showing[0].badge:
            self._toast_queue.remove(showing[0])  # let it finish its turn
        else:
            self._toast_time = 0

    def present(self, title, body, choices=(), *, cancel_label=None, kind="event", speaker="", portrait="", progress_badge="",
                fields=(), focus=0, error=""):
        title, body = display_name(title), display_name(body)
        options = list(choices)
        options.append((cancel_label or (tr('hud.present_01') if choices else tr('hud.present_02')), self.dismiss))
        self.dialog = Dialog(title, body, options, kind=kind, speaker=speaker, portrait=portrait, progress_badge=progress_badge,
                             fields=list(fields), focus=focus if fields else None, error=error)
        self._dialog_field_hitboxes = []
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
            if dialog.typing:
                dialog.revealed = len(dialog.body)
                return True
            dialog.confirm()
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

    def _hud_card_clicked(self, pos):
        """The task and identity cards also respond beside the phone and item tray."""
        if self._hud_navigation_btn is not None and self._hud_navigation_btn.collidepoint(pos):
            play_click_sfx()
            self.toggle_navigation()
            return True
        if self._hud_profile_btn is not None and self._hud_profile_btn.collidepoint(pos):
            self.open_profile()
            return True
        return False

    def _phone_clicked(self):
        play_click_sfx()
        self.changed = True
        return True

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
            for field_rect, idx in self._dialog_field_hitboxes:
                if field_rect.collidepoint(pos):
                    self.dialog.focus = idx
                    return True
            for opt_rect, idx in self._dialog_option_hitboxes:
                if opt_rect.collidepoint(pos):
                    self.dialog.index, self.dialog.focus = idx, None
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
            return self._hud_card_clicked(pos)
        if self.phone.opened:
            phone_hit = self._phone_rect is not None and self._phone_rect.collidepoint(pos)
            if button == 1 and not phone_hit and self._hud_card_clicked(pos):
                return True
            if self.modern_phone.handles_page(self.phone.page):
                titles = CHAT_ROOM_TITLES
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
                    return self._phone_clicked()
                return False
            if button != 1:
                return False
            if self._phone_close_btn is not None and self._phone_close_btn.collidepoint(pos):
                self.modern_phone.blur_chat_input()
                self.phone.opened = False
                return self._phone_clicked()
            if ((self._phone_home_btn is not None and self._phone_home_btn.collidepoint(pos))
                    or (self._phone_home_bar is not None and self._phone_home_bar.collidepoint(pos))):
                self.modern_phone.blur_chat_input()
                self.phone.go_home()
                return self._phone_clicked()
            if self._phone_back_btn is not None and self._phone_back_btn.collidepoint(pos):
                self.modern_phone.blur_chat_input()
                self.phone.back()
                return self._phone_clicked()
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
                return self._phone_clicked()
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
                return self._phone_clicked()
            if self._phone_peek_rect is not None and self._phone_peek_rect.collidepoint(pos):
                if self._phone_peek_index is not None:
                    self.phone.indices[self.phone.path[-1]] = self._phone_peek_index
                else:
                    self.phone.move(1)
                return self._phone_clicked()
            for opt_rect, opt_index in self._phone_option_hitboxes:
                if opt_rect.collidepoint(pos):
                    self.phone.indices[self.phone.path[-1]] = opt_index
                    if not (self.phone.form and self.phone.form.code_row(opt_index)):  # A digit is typed, not chosen.
                        self.phone.choose()
                    return self._phone_clicked()
            return False
        if button == 1:
            if self._hud_card_clicked(pos):
                return True
            if self._hud_phone_btn is not None and self._hud_phone_btn.collidepoint(pos):
                self.phone.opened = True
                self.bag_open = False
                self.modern_phone.blur_chat_input()
                return self._phone_clicked()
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
            titles = CHAT_ROOM_TITLES
            self.changed = True
            return self.modern_phone.handle_chat_key(
                key, mod, lambda txt: self._send_llm_chat(room, titles.get(room, room), txt)
            )
        if self.dialog:
            if key == pygame.K_ESCAPE:
                self.dismiss()
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.activate()
            elif self.dialog.kind == "speech":
                pass
            elif key in (pygame.K_w, pygame.K_UP) or (key == pygame.K_TAB and mod & pygame.KMOD_SHIFT):
                self.dialog.move(-1)
            elif key in (pygame.K_s, pygame.K_DOWN, pygame.K_TAB):
                self.dialog.move(1)
            elif self.dialog.focus is not None:
                self.dialog.fields[self.dialog.focus].handle_key(key)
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
        if key == pygame.K_n:
            self.toggle_navigation()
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
            if key == pygame.K_ESCAPE or (key in (pygame.K_a, pygame.K_LEFT) and self.phone.left_goes_back):
                self.modern_phone.blur_chat_input()
                self.phone.back()
                self.changed = True
            elif self.phone.page == "home" and key in HOME_DIRECTIONS:
                self.phone.move_home(*HOME_DIRECTIONS[key])
                self.changed = True
            elif key in HOME_DIRECTIONS and self.phone.form and self.phone.form.rows:
                self.phone.move_form(*HOME_DIRECTIONS[key])
                self.changed = True
            elif self.phone.type_code(key):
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
        # Preserve app pages/selection and typed numbers, but do not complete
        # an interrupted purchase.
        if self.dialog and len(self.dialog.choices) > 1 and not self.dialog.fields:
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
        self._toast_queue = []
        self._toast_time = 0
        self._toast_hold = 0
        self._badge_sound_pending = False
        self._hud_phone_btn = None
        self._hud_bag_btn = None
        self._hud_profile_btn = None
        self._hud_navigation_btn = None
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
        self._dialog_field_hitboxes = []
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
        hint = None
        if self.oloo and self.oloo.navigation_target:
            name = self.oloo.navigation_target[2]
            action = tr('hud.action_01') if self.oloo.parked else tr('hud.action_02')
            task = TaskView("oloo", name, Status.ACTIVE, action)
            hint = tr('hud.hint_01') if p.navigation_on else tr('hud.hint_06')
        elif p.ending_available:
            task = TaskView("ending", tr('hud.task_01'), Status.ACTIVE, tr('hud.task_02'))
        elif p.ready_to_return_home:
            task = TaskView("return_home", tr('hud.task_03'), Status.ACTIVE, tr('hud.task_04'))
        else:
            step = p.phone_step()
            hint = tr('hud.hint_02', step=(step)) if step else p.waiting_hint()
        location_w = min(258, max(184, width // 4))
        loc_line_gap = max(28, t.scaled_size(18) + 10)
        loc_h = max(68, 10 + loc_line_gap + t.scaled_size(15) + 15)
        location = pygame.Rect(width - location_w - 18, 18, location_w, loc_h)
        tracker_w = min(418, max(240, location.left - 36))
        objective_w = max(120, tracker_w - 48)
        lines = t.wrap(task.objective, objective_w, 17)
        obj_line_h = t.scaled_size(17) + max(5, round(7 * t.text_scale))
        tracker_body_y = max(89, 54 + t.scaled_size(23) + 12)
        hint_lines = t.wrap(hint, objective_w, 15)[:2] if hint else []
        hint_line_h = t.scaled_size(15) + max(4, round(5 * t.text_scale))
        objective_h = min(3, len(lines)) * obj_line_h
        tracker = pygame.Rect(18, 18, tracker_w, (tracker_body_y + 2) + objective_h + len(hint_lines) * hint_line_h)
        speech_active = self.dialog is not None and self.dialog.kind == "speech"
        self._hud_profile_btn = None
        self._hud_navigation_btn = None
        if not speech_active:
            self._panel(screen, tracker)
            t.draw(screen, tr('hud.draw_ui_01'), (36, 30), 13, MUTED)
            self._hud_navigation_btn = self._draw_navigation_switch(screen, tracker)
            status = task.status.value
            status_color = GOLD if task.status != Status.COMPLETE else "#9ce1ad"
            status_image = t.image(status, 16, status_color)
            title_w = max(80, tracker.w - 48 - status_image.get_width())
            t.draw(screen, t.fit(task.title, title_w, 23), (36, 54), 23)
            screen.blit(status_image, (tracker.right - 18 - status_image.get_width(), 60))
            t.paragraph(screen, task.objective, pygame.Rect(36, tracker_body_y, objective_w, objective_h + 8), 17, MUTED)
            for index, line in enumerate(hint_lines):
                t.draw(screen, line, (36, tracker_body_y + objective_h + index * hint_line_h), 15, GOLD)

            self._panel(screen, location)
            title_size = t.shrink(scene_title, location.w - 32, 18, 14)
            t.draw(screen, t.fit(scene_title, location.w - 32, title_size), (location.x + 16, location.y + 10), title_size)
            t.draw(screen, t.fit(p.time_label, location.w - 32, 15), (location.x + 16, location.y + 10 + loc_line_gap), 15, MUTED)

            prof_line2_y = max(32, 8 + t.scaled_size(14) + 10)
            prof_h = max(56, prof_line2_y + t.scaled_size(13) + 11)
            profile_card = pygame.Rect(location.x, location.bottom + 8, location.w, prof_h)
            self._hud_profile_btn = profile_card
            p_hover = self._is_hovered(profile_card)
            self._panel(screen, profile_card, "#2d5347" if p_hover else PANEL, GOLD if p_hover else "#789d86", 10)
            tag_img = t.image(tr('hud.tag_img_01'), 11, INK)
            tag_rect = pygame.Rect(profile_card.right - tag_img.get_width() - 18, profile_card.y + 8,
                                   tag_img.get_width() + 10, max(18, tag_img.get_height() + 4))
            self._panel(screen, tag_rect, "#f8db92" if p_hover else GOLD, radius=5)
            screen.blit(tag_img, tag_img.get_rect(center=tag_rect.center))
            name_w = max(60, tag_rect.left - (profile_card.x + 12) - 6)
            t.draw(screen, t.fit(tr('hud.format_05', name=(PROTAGONIST.name), department_grade=(PROTAGONIST.department_grade)), name_w, 14),
                   (profile_card.x + 12, profile_card.y + 8), 14, PAPER)
            t.draw(screen, t.fit(tr('hud.draw_ui_02', student_id=(PROTAGONIST.student_id), dorm_room=(PROTAGONIST.dorm_room)), profile_card.w - 24, 13),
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

            if self._toast_time and not (self.phone.opened and self.phone.page == "notifications"):
                note = self._toast
                self._toast_shown = True
                toast_w = location.left - tracker.right - 36
                toast_body_y = max(37, 10 + t.scaled_size(17) + 10)
                toast_line_h = t.scaled_size(14) + max(5, round(7 * t.text_scale))
                toast_h = max(88, toast_body_y + toast_line_h * 2 + 12)
                if not self.phone.opened and toast_w >= 200:
                    rect = pygame.Rect(tracker.right + 18, 18, toast_w, max(93, toast_h))
                else:
                    rect = pygame.Rect(18, tracker.bottom + 12, tracker.w, toast_h)
                self._panel(screen, rect, "#e8ecdc", "#91ad97")
                text_x = rect.x + 15
                if note.badge:
                    badge_size = min(72, rect.h - 16)
                    screen.blit(badge_image(note.badge, True, badge_size), (rect.x + 10, rect.centery - badge_size // 2))
                    text_x = rect.x + 10 + badge_size + 12
                text_w = rect.right - 15 - text_x
                title_size = t.shrink(note.title, text_w, 17, 13)
                t.draw(screen, t.fit(note.title, text_w, title_size), (text_x, rect.y + 10), title_size, INK)
                t.paragraph(screen, note.body, pygame.Rect(text_x, rect.y + toast_body_y, text_w, rect.h - toast_body_y - 10), 14, INK)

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
            controls = tr('hud.controls_01')
            if self.oloo and self.oloo.riding:
                controls = tr('hud.controls_02')
            elif self.oloo and self.oloo.pushing:
                controls = tr('hud.controls_03')
            elif self.oloo and (scene_title == "校園" or self.oloo.parked is not None or self.oloo.navigation_target):
                controls += tr('hud.controls_oloo', action=(tr('hud.draw_ui_03') if self.oloo.navigation_target else tr('hud.draw_ui_04')))
            hint = t.fit(controls + tr('hud.hint_03'), max(80, rect.w - 24), 14)
            hint_img = t.image(hint, 14, MUTED)
            screen.blit(hint_img, hint_img.get_rect(midleft=(30, rect.centery)))
        if not self.phone.opened and not self.bag_open:
            bag_badge = pygame.Rect(width - 160, height - 67, 68, 51)
            self._hud_bag_btn = bag_badge
            bag_hover = self._is_hovered(bag_badge)
            self._panel(screen, bag_badge, "#2f574a" if bag_hover else PANEL, GOLD if bag_hover else "#789d86")
            backpack = inventory_art.icon("bag", 36)
            screen.blit(backpack, backpack.get_rect(center=(bag_badge.x + 23, bag_badge.centery)))
            key = self.phone_controls.image(tr('hud.key_01'), 16, GOLD if bag_hover else PAPER)
            screen.blit(key, key.get_rect(center=(bag_badge.right - 15, bag_badge.centery)))

            badge = pygame.Rect(width - 84, height - 67, 66, 51)
            self._hud_phone_btn = badge
            phone_hover = self._is_hovered(badge)
            self._panel(screen, badge, "#ffecaf" if phone_hover else GOLD)
            glyph = phone_art.icon("手機", 35)
            screen.blit(glyph, glyph.get_rect(center=(badge.x + 22, badge.centery)))
            key = self.phone_controls.image(tr('hud.key_02'), 16, INK)
            screen.blit(key, key.get_rect(center=(badge.right - 15, badge.centery)))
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

    def _draw_navigation_switch(self, screen, card):
        """The N key's switch in the corner of the task card: gold while guidance shows."""
        on = self.guiding
        text = self.type.image(tr('hud.navigation_on') if on else tr('hud.navigation_off'), 11, INK if on else MUTED)
        rect = pygame.Rect(0, card.y + 9, text.get_width() + 14, text.get_height() + 6)
        rect.right = card.right - 14
        hover = self._is_hovered(rect)
        fill = ("#f8db92" if hover else GOLD) if on else ("#2d5347" if hover else PANEL)
        self._panel(screen, rect, fill, None if on else "#789d86", 5)
        screen.blit(text, text.get_rect(center=rect.center))
        return rect

    def _shade(self, screen, rgba):
        """Full-screen translucent veil, reused while the window size is unchanged."""
        key = (screen.get_size(), rgba)
        veil = self._shades.get(key)
        if veil is None:
            if len(self._shades) > 8:
                self._shades.clear()
            veil = self._shades[key] = pygame.Surface(key[0], pygame.SRCALPHA)
            veil.fill(rgba)
        screen.blit(veil, (0, 0))

    def draw_guide(self, screen):
        t = self.type
        width, height = screen.get_size()
        self._shade(screen, (9, 24, 19, 175))
        # Tall enough for two lines under every heading at the usual text size.
        rect = pygame.Rect(0, 0, min(690, max(360, width - 48)), min(560, max(340, height - 48)))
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
                scaled = portrait_image("protagonist", inner_p.size)
                screen.blit(scaled, inner_p.topleft)
            pygame.draw.rect(screen, GOLD, p_rect, 1, border_radius=6)
            tx = p_rect.right + 12
            tw = max(120, id_card.right - tx - 12)
            t.draw(screen, t.fit(tr('hud.draw_guide_01', summary_line=(PROTAGONIST.summary_line)), tw, 15 if id_h >= 74 else 14),
                   (tx, id_card.y + (9 if id_h >= 74 else 6)), 15 if id_h >= 74 else 14, GOLD)
            t.draw(screen, t.fit(tr('hud.draw_guide_02', school_address=(PROTAGONIST.school_address), dorm_full=(PROTAGONIST.dorm_full)), tw, 13 if id_h >= 74 else 12),
                   (tx, id_card.y + (34 if id_h >= 74 else 27)), 13 if id_h >= 74 else 12, PAPER)
            t.draw(screen, t.fit(tr('hud.draw_guide_03'), tw, 12 if id_h >= 74 else 11),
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
        footer = tr('hud.footer_01') if is_last else tr('hud.footer_02')
        btn_label = tr('hud.btn_label_01') if is_last else tr('hud.btn_label_02')
        btn_img = t.image(btn_label, 15, INK)
        btn = pygame.Rect(rect.right - 28 - max(104, btn_img.get_width() + 28), rect.bottom - 46,
                          max(104, btn_img.get_width() + 28), 32)
        self._guide_next_btn = btn
        self._panel(screen, btn, "#f8db92" if self._is_hovered(btn) else GOLD, "#b89643", 8)
        screen.blit(btn_img, btn_img.get_rect(center=btn.center))
        footer_right = btn.left - 12
        if self.guide_page > 0:
            prev_img = t.image(tr('hud.prev_img_01'), 14, INK)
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
        self._shade(screen, (9, 24, 19, 175))

        rect = pygame.Rect(0, 0, min(610, max(360, width - 48)), min(446, max(326, height - 48)))
        rect.center = screen.get_rect().center
        self._panel(screen, rect, PAPER, "#91ad97", 18)

        # Forest-green student card header band
        header = pygame.Rect(rect.x, rect.y, rect.w, 68)
        pygame.draw.rect(screen, PANEL, header, border_top_left_radius=18, border_top_right_radius=18)
        pygame.draw.line(screen, GOLD, (header.x, header.bottom - 2), (header.right, header.bottom - 2), 2)
        t.draw(screen, tr('hud.draw_profile_01'), (header.x + 24, header.y + 11), 12, GOLD)
        t.draw(screen, t.fit(tr('hud.draw_profile_02', school_name=(PROTAGONIST.school_name)), header.w - 86, 22),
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
            scaled = portrait_image("protagonist", inner_p.size)
            screen.blit(scaled, inner_p.topleft)
        role_pill = pygame.Rect(p_rect.x, p_rect.bottom + 8, p_rect.w, 24)
        self._panel(screen, role_pill, "#d8e7d3", "#9bb896", 8)
        role_img = t.image(tr('hud.role_img_01'), 12, INK)
        screen.blit(role_img, role_img.get_rect(center=role_pill.center))

        info_x = p_rect.right + 18
        info_w = max(140, rect.right - 24 - info_x)
        fields = (
            (tr('hud.fields_01'), tr('hud.format_02', name=(PROTAGONIST.name), gender=(PROTAGONIST.gender))),
            ("學號", PROTAGONIST.student_id),
            (tr('hud.fields_05'), tr('hud.fields_06', id_code=(PROTAGONIST.id_code), birthday=(PROTAGONIST.birthday))),
            (tr('hud.fields_02'), tr('hud.fields_03', department_grade=(PROTAGONIST.department_grade), english_cert=(PROTAGONIST.english_cert))),
            (tr('hud.fields_04'), PROTAGONIST.email),
        )
        row_h = max(30, min(35, (p_size + 32) // len(fields)))
        lbl_w = max(t.font(13).size(display_name(label))[0] for label, _ in fields) + 12
        for idx, (label, val) in enumerate(fields):
            ry = body_y + idx * (row_h + 4)
            row_rect = pygame.Rect(info_x, ry, info_w, row_h)
            self._panel(screen, row_rect, "#e7ebdd", "#cfd9c9", 8)
            t.draw(screen, label, (row_rect.x + 10, row_rect.y + (row_h - 17) // 2), 13, "#526e5f")
            t.draw(screen, t.fit(val, max(60, row_rect.w - lbl_w - 20), 15),
                   (row_rect.x + lbl_w + 10, row_rect.y + (row_h - 20) // 2), 15, INK)

        # Full-width address card below
        addr_y = max(role_pill.bottom, body_y + len(fields) * (row_h + 4)) + 12
        addr_h = max(72, rect.bottom - 62 - addr_y)
        addr_card = pygame.Rect(rect.x + 24, addr_y, rect.w - 48, min(92, addr_h))
        self._panel(screen, addr_card, "#e7ebdd", "#c6d3be", 10)
        t.draw(screen, tr('hud.draw_profile_03'), (addr_card.x + 14, addr_card.y + 12), 13, "#526e5f")
        t.draw(screen, t.fit(PROTAGONIST.school_address, addr_card.w - 104, 15),
               (addr_card.x + 88, addr_card.y + 10), 15, INK)
        pygame.draw.line(screen, "#d4ddce", (addr_card.x + 14, addr_card.y + addr_card.h // 2),
                         (addr_card.right - 14, addr_card.y + addr_card.h // 2))
        t.draw(screen, tr('hud.draw_profile_04'), (addr_card.x + 14, addr_card.y + addr_card.h // 2 + 10), 13, "#526e5f")
        t.draw(screen, t.fit(tr('hud.draw_profile_05', dorm_full=(PROTAGONIST.dorm_full)), addr_card.w - 104, 15),
               (addr_card.x + 88, addr_card.y + addr_card.h // 2 + 8), 15, INK)

        # Footer note + close button
        ok_btn = pygame.Rect(rect.right - 122, rect.bottom - 46, 98, 32)
        self._profile_ok_btn = ok_btn
        o_hover = self._is_hovered(ok_btn)
        self._panel(screen, ok_btn, "#f8db92" if o_hover else GOLD, "#b89643", 8)
        ok_img = t.image(tr('hud.present_02'), 15, INK)
        screen.blit(ok_img, ok_img.get_rect(center=ok_btn.center))

        note = tr('hud.note_01')
        t.draw(screen, t.fit(note, max(80, ok_btn.left - (rect.x + 24) - 12), 12),
               (rect.x + 24, rect.bottom - 37), 12, "#5a7364")

    def _draw_inventory_slot(self, screen, slot, item, selected):
        t = self.phone_controls
        hover = self._is_hovered(slot)
        fill = "#475c45" if selected else ("#386b60" if hover else phone_art.HEADER)
        line = phone_art.GOLD if selected else ("#ade5ca" if hover else "#417165")
        pygame.draw.rect(screen, phone_art.STATUS, slot.move(0, 3), border_radius=12)
        pygame.draw.rect(screen, fill, slot, border_radius=12)
        pygame.draw.rect(screen, line, slot, 3 if selected else 1, border_radius=12)
        size = min(64, slot.h - 32)
        pic = inventory_art.icon(item, size)
        center = slot.centerx, slot.y + (slot.h - 26) // 2
        shadow = pygame.Rect(0, 0, size * 3 // 4, 6)
        shadow.center = (slot.centerx, center[1] + size * 7 // 16)
        pygame.draw.ellipse(screen, "#203c39", shadow)
        screen.blit(pic, pic.get_rect(center=center))
        label = self.progress.item_label(item)
        if t.font(14).size(label)[0] > slot.w - 10:
            label = inventory_art.SHORT_LABELS.get(item, ITEMS[item][0])
        name_size = t.shrink(label, slot.w - 10, 14, 11)
        name = t.image(t.fit(label, slot.w - 10, name_size), name_size, phone_art.GOLD if selected else "white")
        screen.blit(name, name.get_rect(center=(slot.centerx, slot.bottom - 15)))
        if selected:
            x, y = slot.x + 13, slot.y + 13
            pygame.draw.polygon(screen, phone_art.GOLD, [(x-5, y), (x, y-5), (x+5, y), (x, y+5)])

    def _inventory_arrow(self, screen, rect, direction, enabled):
        if not enabled:
            return None
        hover = self._is_hovered(rect)
        pygame.draw.rect(screen, phone_art.GOLD if hover else phone_art.HEADER, rect, border_radius=10)
        x, y = rect.center
        dx = 4 * direction
        pygame.draw.lines(screen, phone_art.NAVY if hover else phone_art.GOLD, False,
                          [(x-dx, y-8), (x+dx, y), (x-dx, y+8)], 3)
        return rect

    def draw_inventory(self, screen):
        p, t = self.progress, self.phone_controls
        bag = p.inventory
        total = len(bag.items)
        width = min(screen.get_width() - 32, max(576, 48 + total * 126), 1008)
        width -= width % 2
        inner = width - 48
        capacity = min(8, max(3, (inner + 8) // 110))
        overflow = total > capacity
        visible = max(1, capacity - 1 if overflow else min(total, capacity))
        start = bag.window(visible)
        end = min(total, start + visible)
        self._bag_visible_slots = visible
        self._bag_hidden_left = start
        self._bag_hidden_right = total - end
        self._bag_slot_hitboxes = []
        self._bag_left_peek = self._bag_right_peek = None
        self._bag_scrollbar = self._bag_overflow_badge = self._bag_use_btn = None

        compact = screen.get_height() < 550
        row_top, row_height = (52, 74) if compact else (60, 100)
        rect = pygame.Rect(0, 0, width, row_top + row_height + (96 if overflow else 82))
        rect.midbottom = (screen.get_width() // 2, screen.get_height() - 14)
        self._bag_rect = rect
        screen.blit(inventory_art.tray(rect.size), rect)
        left, right, cy = rect.x + 24, rect.right - 24, rect.y + row_top // 2 + 5
        backpack = inventory_art.icon("bag", 32 if compact else 36)
        screen.blit(backpack, backpack.get_rect(midleft=(left, cy)))
        title = t.image(tr('hud.title_01'), 18, "#fff7df")
        title_rect = title.get_rect(midleft=(left + 43, cy))
        screen.blit(title, title_rect)
        screen.blit(title, title_rect.move(1, 0))
        counter = t.image(tr('hud.format_01', value=(bag.index + 1 if total else 0), total=(total)), 14, phone_art.GOLD)
        counter_rect = counter.get_rect(midleft=(title_rect.right + 12, cy))
        screen.blit(counter, counter_rect)
        close = pygame.Rect(right - 74, cy - 14, 74, 28)
        self._bag_close_btn = close
        hover = self._is_hovered(close)
        pygame.draw.rect(screen, phone_art.GOLD if hover else "#39645b", close, border_radius=12)
        text = t.image(tr('hud.text_01'), 13, phone_art.NAVY if hover else "white")
        screen.blit(text, text.get_rect(center=close.center))

        hint_end = close.x - 14
        if overflow:
            cues = []
            if start:
                cues.append(tr('hud.draw_inventory_01', start=(start)))
            if end < total:
                cues.append(tr('hud.draw_inventory_02', value=(total-end)))
            cue = t.image("    ".join(cues), 13, phone_art.GOLD)
            badge = cue.get_rect(midright=(hint_end - 10, cy)).inflate(20, 8)
            self._bag_overflow_badge = badge
            pygame.draw.rect(screen, "#386b60" if self._is_hovered(badge) else "#2b4f42",
                             badge, border_radius=9)
            screen.blit(cue, cue.get_rect(center=badge.center))
            hint_end = badge.left - 14
        space = hint_end - counter_rect.right - 10
        for hint in (tr('hud.draw_inventory_03'), tr('hud.draw_inventory_04'), tr('hud.draw_inventory_05')):
            if t.font(13).size(hint)[0] <= space:
                text = t.image(hint, 13, "#bfddd0")
                screen.blit(text, text.get_rect(midright=(hint_end, cy)))
                break

        row = pygame.Rect(left, rect.y + row_top, inner, row_height)
        if overflow:
            # Leave both arrow lanes in place so items never jump under the cursor.
            arrow = pygame.Rect(row.left, row.centery - 26, 32, 52)
            self._bag_left_peek = self._inventory_arrow(screen, arrow, -1, start > 0)
            self._bag_right_peek = self._inventory_arrow(screen, arrow.move(inner - 32, 0), 1, end < total)
            row.inflate_ip(-80, 0)
            track = pygame.Rect(left, row.bottom + 10, inner, 6)
            self._bag_scrollbar = track
            self._draw_hscrollbar(screen, track, start, visible, total)
        for i, item in enumerate(bag.items[start:end]):
            x = row.x + (row.w + 8) * i // visible
            x2 = row.x + (row.w + 8) * (i+1) // visible - 8
            slot = pygame.Rect(x, row.y, x2-x, row.h)
            self._draw_inventory_slot(screen, slot, item, start+i == bag.index)
            self._bag_slot_hitboxes.append((slot, start+i))
        if not bag.selected:
            empty = t.image(tr('hud.empty_01'), 16, "#bfddd0")
            screen.blit(empty, empty.get_rect(center=row.center))
            return

        detail = pygame.Rect(left, rect.bottom - 70, inner, 52)
        use = pygame.Rect(right - 144, detail.y + 4, 144, 44)
        self._bag_use_btn = use
        pygame.draw.rect(screen, "#ad683a", use.move(0, 3), border_radius=10)
        pygame.draw.rect(screen, "#ffedab" if self._is_hovered(use) else phone_art.GOLD,
                         use, border_radius=10)
        text = t.image(tr('hud.text_02'), 14, phone_art.NAVY)
        screen.blit(text, text.get_rect(center=use.center))

        description = ITEMS[bag.selected][1]
        label = p.item_label(bag.selected)
        if bag.selected == "notebook" and p.notebook.completed:
            description = tr('hud.description_01')
        elif bag.selected == "student_card":
            label += tr('hud.format_03', name=(PROTAGONIST.name), student_id=(PROTAGONIST.student_id))
            description = tr('hud.description_02')
        detail_width = use.x - left - 12
        name_size = t.shrink(label, detail_width, 16, 13)
        name = t.image(t.fit(label, detail_width, name_size), name_size, phone_art.GOLD)
        screen.blit(name, name.get_rect(midleft=(left, detail.centery - 12)))
        size = 14 if t.font(14).size(description)[0] <= detail_width else 13
        text = t.image(t.fit(description, detail_width, size), size, "#d4eade")
        screen.blit(text, text.get_rect(midleft=(left, detail.centery + 13)))

    def draw_ending(self, screen):
        p, t = self.progress, self.type
        width, height = screen.get_size()
        self._shade(screen, (9, 24, 19, 210))
        record, tallest = p.life_record(), max(320, height-48)
        rect = pygame.Rect(0, 0, min(760, max(360, width-40)), min(660, tallest))
        # A long record makes the page taller. In a low window its letters get smaller instead.
        needed = len(t.wrap(record, rect.w-76, 18))*t.line_height(18)
        rect.h = min(tallest, max(rect.h, 245+needed))
        rect.center = screen.get_rect().center
        self._panel(screen, rect, PAPER, "#91ad97", 20)
        t.draw(screen, t.fit(tr('hud.draw_ending_01'), rect.w - 76, 30), (rect.x + 38, rect.y + 30), 30, INK)
        t.draw(screen, t.fit(tr('hud.format_04', summary_line=(PROTAGONIST.summary_line), dorm_full=(PROTAGONIST.dorm_full)), rect.w - 76, 17), (rect.x + 38, rect.y + 79), 17, "#657c69")
        body = pygame.Rect(rect.x+38, rect.y+130, rect.w-76, max(60, rect.h-245))
        t.paragraph(screen, record, body, t.shrink_lines(record, body.w, body.h, 18, 11), INK)
        t.draw(screen, t.fit(tr('hud.draw_ending_02'), rect.w-76, 20), (rect.x+38, rect.bottom-95), 20, INK)
        t.draw(screen, t.fit(tr('hud.draw_ending_03'), rect.w-76, 18), (rect.x+38, rect.bottom-49), 18, "#657c69")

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
        t = self.phone_controls
        phone_art.row_background(screen, rect, selected, hovered)
        x = rect.x + 12
        if option.icon:
            center = x + 16, rect.centery
            art = phone_art.icon(option.icon, 32)
            if art:
                screen.blit(art, art.get_rect(center=center))
            elif option.icon == "完":
                cx, cy = center
                pygame.draw.circle(screen, "#247971", center, 14)
                pygame.draw.lines(screen, "white", False, [(cx-7, cy), (cx-2, cy+5), (cx+7, cy-5)], 3)
            else:
                pygame.draw.rect(screen, phone_art.INK, (x, rect.centery - 16, 32, 32), border_radius=9)
                label = t.image(option.icon, 16, "white")
                screen.blit(label, label.get_rect(center=center))
            x += 43
        right = rect.right - 12
        if option.badge > 0:
            badge_img = t.image(str(min(option.badge, 99)), 12, "white")
            bw = max(22, badge_img.get_width() + 12)
            badge_rect = pygame.Rect(rect.right - 10 - bw, rect.centery - 11, bw, 22)
            pygame.draw.rect(screen, "#dd443f", badge_rect, border_radius=11)
            screen.blit(badge_img, badge_img.get_rect(center=badge_rect.center))
            right = badge_rect.left - 8
        elif option.unread:
            pygame.draw.circle(screen, "#dd443f", (rect.right - 16, rect.centery), 5)
            right -= 16
        line_h = t.scaled_size(16) + 5
        detail_h = t.scaled_size(12) + 5 if option.detail else 0
        y = rect.centery - (len(lines) * line_h + detail_h) // 2
        for line in lines:
            image = t.image(t.fit(line, right - x, 16), 16, phone_art.INK)
            screen.blit(image, image.get_rect(midleft=(x, y + line_h // 2)))
            y += line_h
        if option.detail:
            color = "#a83c2b" if (option.unread or option.badge > 0) else phone_art.MUTED
            image = t.image(t.fit(option.detail, right - x, 12), 12, color)
            screen.blit(image, image.get_rect(midleft=(x, y + detail_h // 2)))

    def draw_phone(self, screen):
        phone, t = self.phone, self.phone_controls
        view = phone.view()
        case, inner = phone_art.phone_rects(screen.get_size())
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

        screen.fill(phone_art.PAPER, inner)
        self._phone_body_max = 0
        if phone.page == "home":
            self._phone_back_btn, self._phone_close_btn, self._phone_option_hitboxes = phone_art.home_screen(
                screen, inner, t, self.progress, view.options, phone.index, self._is_hovered)
            self._phone_visible_options = len(view.options)
        elif self.modern_phone.handles_page(phone.page):
            self.modern_phone.reset_for_page(*phone.path[-1])
            cursor_visible = (int(self._pulse_time * 2) % 2) == 0
            self.modern_phone.draw(
                screen, inner, phone, self.progress, t, self._panel, body_type=self.type,
                pulse_time=self._pulse_time, cursor_visible=cursor_visible,
            )
        else:
            self._draw_phone_page(screen, inner, view)
        phone_art.draw_case(screen, case)

    def _draw_phone_page(self, screen, inner, view):
        phone, t = self.phone, self.phone_controls
        nested = len(phone.path) > 1
        self._phone_close_btn, self._phone_home_btn = phone_art.status_bar(
            screen, inner, t, self.progress, self._is_hovered)
        app = phone.path[1][0] if nested else phone.page
        self._phone_back_btn, top = phone_art.app_header(
            screen, inner, t, view.title, view.subtitle, self._is_hovered,
            symbol=phone_art.PAGE_ICONS.get(app), height=66)
        content = pygame.Rect(inner.x + 14, top + 10, inner.w - 28, max(120, inner.h - 140))
        if view.form is not None:
            self._draw_phone_form(screen, inner, content, view)
            return
        options = view.options

        opt_line_h = t.scaled_size(16) + 5
        opt_detail_h = t.scaled_size(12) + 5
        body_line_h = self.type.line_height(16)

        def measure_options(card_width):
            wrapped = []
            for option in options:
                extra = 36 if option.badge else (16 if option.unread else 0)
                text_w = card_width - 24 - (43 if option.icon else 0) - extra
                wrapped.append(t.wrap(option.label, max(80, text_w), 16)[:3])
            height_each = max([47, *[max(47, len(lines) * opt_line_h + 16 + (opt_detail_h if option.detail else 0))
                                     for option, lines in zip(options, wrapped)]])
            return wrapped, height_each

        body_wrap_w = max(80, content.w - 14)
        body_lines = len(self.type.wrap(view.body, body_wrap_w, 16)) if view.body else 0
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
            phone.scroll, maximum = self.type.paragraph(screen, view.body, text_rect, 16, phone_art.INK, phone.scroll)
            if maximum:
                visible_lines = max(1, text_rect.h // body_line_h)
                track = pygame.Rect(content.right - 5, text_rect.y, 5, text_rect.h)
                self._phone_body_scrollbar = track
                phone_art.scrollbar(screen, track, phone.scroll, visible_lines, visible_lines + maximum)
                if hint_h:
                    if phone.scroll < maximum:
                        body_cue = tr('hud.body_cue_01', value=(phone.scroll+1), value_2=(maximum+1))
                    else:
                        body_cue = tr('hud.body_cue_02', value=(phone.scroll+1), value_2=(maximum+1))
                    cue_rect = pygame.Rect(content.x, text_rect.bottom + 1, content.w, hint_h)
                    self._phone_body_cue_rect = cue_rect
                    t.draw(screen, t.fit(body_cue, content.w, 11), (content.x, text_rect.bottom + 2), 11,
                           phone_art.INK if self._is_hovered(cue_rect) else phone_art.MUTED)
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
                paper_rgb = pygame.Color(phone_art.PAPER)[:3]
                for row in range(peek_clip.h):
                    alpha = round(65 + 175 * (row / max(1, peek_clip.h - 1)))
                    pygame.draw.line(fade, (*paper_rgb, alpha), (0, row), (peek_clip.w - 1, row))
                screen.blit(fade, peek_clip.topleft)
                screen.set_clip(old_clip)

            if options_overflow:
                track_h = max(12, list_limit - 4 - top)
                track = pygame.Rect(content.right - 5, top, 5, track_h)
                self._phone_list_scrollbar = track
                phone_art.scrollbar(screen, track, start, max_visible, len(options))
                badge = pygame.Rect(content.x, content.bottom - 20, content.w, 20)
                self._phone_overflow_badge = badge
                hidden_below_badges = sum(o.badge for o in options[end:])
                below_suffix = tr('hud.below_suffix_01', hidden_below_badges=(hidden_below_badges)) if hidden_below_badges else ""
                if hidden_above and hidden_below:
                    cue = tr('hud.cue_01', hidden_above=(hidden_above), hidden_below=(hidden_below), below_suffix=(below_suffix), value=(phone.index+1), value_2=(len(options)))
                elif hidden_below:
                    cue = tr('hud.cue_02', hidden_below=(hidden_below), below_suffix=(below_suffix), value=(phone.index+1), value_2=(len(options)))
                else:
                    cue = tr('hud.cue_03', hidden_above=(hidden_above), value=(phone.index+1), value_2=(len(options)))
                phone_art.scroll_hint(screen, badge, t, cue, self._is_hovered(badge))

        footer = tr('hud.footer_03')
        if phone.page == "achievements":
            overflow = self._draw_achievements(screen, content)
            footer = tr('hud.footer_04') if overflow else tr('hud.footer_05')
        elif maximum:
            footer = tr('hud.footer_06')
        t.draw(screen, t.fit(footer, inner.w - 32, 12), (inner.x + 16, inner.bottom - 30), 12, phone_art.MUTED)
        self._phone_home_bar = phone_art.draw_home_indicator(
            screen, inner, clickable=nested,
            hovered=self._is_hovered(pygame.Rect(inner.centerx - 58, inner.bottom - 18, 116, 18)),
        )

    def _draw_phone_form(self, screen, inner, content, view):
        """A page of questions, with the mouse areas of its answers."""
        phone, t = self.phone, self.phone_controls
        draw_count(screen, pygame.Rect(inner.x, inner.y + 30, inner.w, 66), t, view.form)
        self._phone_option_hitboxes, _ = draw_form(
            screen, content, t, view, phone.index, self._is_hovered, self._pulse_time)
        self._phone_options_rect = content
        row = view.form.row_at(phone.index) if view.form.rows else None
        footer = (tr('hud.footer_05') if row is None else
                  tr('hud.footer_code') if row.question is not None and row.question.code else
                  tr('hud.footer_form'))
        t.draw(screen, t.fit(footer, inner.w - 32, 12), (inner.x + 16, inner.bottom - 30), 12, phone_art.MUTED)
        self._phone_home_bar = phone_art.draw_home_indicator(
            screen, inner, clickable=True,
            hovered=self._is_hovered(pygame.Rect(inner.centerx - 58, inner.bottom - 18, 116, 18)))

    def _draw_achievements(self, screen, content):
        """Badge wall: grey with just a name until unlocked, then colour with how it was earned.

        Returns whether the wall is taller than the screen and scrolls.
        """
        phone, t, unlocked = self.phone, self.phone_controls, self.progress.achievements
        columns, gap, pad, scroll_step = 3, 4, 6, 24
        cell_w = (content.w - gap * (columns - 1)) // columns
        text_w = cell_w - 4
        name_size = next((size for size in (15, 14, 13, 12)
                          if all(t.font(size).size(display_name(a.name))[0] <= text_w for a in ACHIEVEMENTS)), 11)
        # A name that would run into its neighbours takes a second line.
        names = [t.wrap(a.name, text_w, name_size)[:2] if t.font(name_size).size(display_name(a.name))[0] > cell_w
                 else [a.name] for a in ACHIEVEMENTS]
        details = [t.wrap(a.condition if a.id in unlocked else tr('hud.details_01'), text_w, 11)[:2] for a in ACHIEVEMENTS]
        name_h = t.scaled_size(name_size) + 6
        detail_h = t.scaled_size(11) + 4
        name_heights = [name_h * max(map(len, names[start:start + columns])) for start in range(0, len(names), columns)]
        text_heights = [pad * 2 + 4 + name_heights[start // columns] + detail_h * max(map(len, details[start:start + columns]))
                        for start in range(0, len(details), columns)]
        rows = len(text_heights)
        # Fit every row on screen when possible; once it has to scroll anyway,
        # there is no reason to squeeze the art.
        badge_size = (content.h - gap * (rows - 1) - sum(text_heights)) // rows
        badge_size = min(badge_size if badge_size >= 56 else 80, 88, cell_w - 8)
        row_tops = [sum(text_heights[:row]) + row * (badge_size + gap) for row in range(rows)]
        overflow = max(0, row_tops[-1] + text_heights[-1] + badge_size - content.h)
        self._phone_body_rect = content
        self._phone_body_max = math.ceil(overflow / scroll_step)
        phone.scroll = max(0, min(phone.scroll, self._phone_body_max))
        offset = min(overflow, phone.scroll * scroll_step)

        old_clip = screen.get_clip()
        screen.set_clip(content.clip(old_clip))
        for index, (achievement, lines) in enumerate(zip(ACHIEVEMENTS, details)):
            row, column = divmod(index, columns)
            cell = pygame.Rect(content.x + column * (cell_w + gap), content.y + row_tops[row] - offset,
                               cell_w, text_heights[row] + badge_size)
            if not cell.colliderect(content):
                continue
            has = achievement.id in unlocked
            self._panel(screen, cell, "#ffefc7" if has else "#e2e9ee", "#d8b25a" if has else None, 9)
            screen.blit(badge_image(achievement.id, has, badge_size), (cell.centerx - badge_size // 2, cell.y + pad))
            y = cell.y + pad + badge_size + 4
            for line_index, line in enumerate(names[index]):
                name = t.image(line, name_size, phone_art.INK if has else "#506078")
                screen.blit(name, name.get_rect(midtop=(cell.centerx, y + line_index * name_h)))
            for line_index, line in enumerate(lines):
                detail = t.image(line, 11, "#775630" if has else "#5b7086")
                screen.blit(detail, detail.get_rect(midtop=(cell.centerx, y + name_heights[row] + line_index * detail_h)))
        screen.set_clip(old_clip)
        if overflow:
            track = pygame.Rect(content.right + 5, content.y, 5, content.h)
            self._phone_body_scrollbar = track
            phone_art.scrollbar(screen, track, offset, content.h, content.h + overflow)
        return overflow > 0

    def draw_speech_dialog(self, screen):
        """RPG-style top dialogue box with pixel portrait and advancing arrow."""
        dialog, t = self.dialog, self.type
        width, height = screen.get_size()
        margin_x = max(16, min(32, width // 34))
        box_w = max(320, width - margin_x * 2)
        box_h = min(230, max(168, int(height * 0.30)))
        # Measure the complete speech once per layout so later characters never
        # push previous words across lines or move the portrait and controls.
        pad = 16
        p_size = min(box_h - pad * 2, max(84, min(148, box_w // 5)))
        text_x = margin_x + pad + p_size + 22
        text_w = max(120, margin_x + box_w - text_x - 38)
        for body_size in range(21 if width >= 860 else 15, 9, -1):
            body_h = len(t.wrap(dialog.body, text_w, body_size)) * t.line_height(body_size)
            if body_h + 84 <= height - 32:
                break
        box_h = min(height - 32, max(box_h, body_h + 84))
        rect = pygame.Rect(margin_x, 16, box_w, box_h)
        self._speech_box_rect = rect
        self._speech_cancel_rect = None

        # Retro outer dark outline + warm dark espresso box + golden amber border.
        pygame.draw.rect(screen, "#160c07", rect.inflate(4, 4), border_radius=4)
        pygame.draw.rect(screen, "#361c0c", rect, border_radius=3)
        pygame.draw.rect(screen, "#c8964c", rect, 3, border_radius=3)

        # Left pixel-art portrait inside a crisp square frame.
        p_rect = pygame.Rect(rect.x + pad, rect.y + (rect.h - p_size) // 2, p_size, p_size)
        inner = p_rect.inflate(-6, -6)
        if inner.w > 0 and inner.h > 0:
            scaled = portrait_image(dialog.portrait or "protagonist", inner.size)
            screen.blit(scaled, inner.topleft)
        pygame.draw.rect(screen, "#160c07", p_rect.inflate(2, 2), 2)
        pygame.draw.rect(screen, "#c8964c", p_rect, 2)

        # Right dialogue text area.
        speaker = dialog.speaker or dialog.title
        t.draw(screen, t.fit(speaker, text_w - 110 if dialog.progress_badge else text_w, 16),
               (text_x, rect.y + 16), 16, "#f2cc77")
        if dialog.progress_badge:
            badge_img = t.image(t.fit(dialog.progress_badge, max(60, text_w // 2), 14), 14, "#c7a882")
            screen.blit(badge_img, badge_img.get_rect(topright=(rect.right - 22, rect.y + 18)))

        body_rect = pygame.Rect(text_x, rect.y + 44, text_w, max(48, rect.h - 84))
        t.paragraph(screen, dialog.body, body_rect, body_size, "#faf4e8", reveal=dialog.revealed)

        # Bottom-right animated pixel advance arrow + compact clickable hint.
        bob = round(math.sin(self._pulse_time * 5.0) * 2.5)
        ax, ay = rect.right - 20 + bob, rect.bottom - 22
        pygame.draw.polygon(screen, "#d9c09e", [(ax - 7, ay - 7), (ax - 7, ay + 7), (ax + 4, ay)])
        hint_right = rect.right - 36
        if len(dialog.choices) > 1:
            cancel_img = t.image(tr('hud.cancel_img_01'), 12, "#e8cfa9")
            cancel_w = cancel_img.get_width() + 14
            cancel_rect = pygame.Rect(hint_right - cancel_w, rect.bottom - 33, cancel_w, 22)
            self._speech_cancel_rect = cancel_rect
            c_hover = self._is_hovered(cancel_rect)
            pygame.draw.rect(screen, "#5a3218" if c_hover else "#492712", cancel_rect, border_radius=5)
            pygame.draw.rect(screen, "#d9a95c" if c_hover else "#9e7342", cancel_rect, 1, border_radius=5)
            screen.blit(cancel_img, cancel_img.get_rect(center=cancel_rect.center))
            hint_right = cancel_rect.left - 10
        hint = tr('hud.hint_04') if dialog.typing else tr('hud.hint_05')
        hint_img = t.image(t.fit(hint, max(80, hint_right - text_x), 13), 13, "#b89872")
        screen.blit(hint_img, hint_img.get_rect(midright=(hint_right, rect.bottom - 22)))

    def draw_dialog(self, screen):
        dialog, t = self.dialog, self.type
        width, height = screen.get_size()
        self._shade(screen, (9, 24, 19, 145))
        dialog_w, body_size = min(568, max(320, width - 40)), 19
        opt_h = max(40, t.scaled_size(18) + 18)
        opt_step = opt_h + 9
        rows_h = (len(dialog.fields) + len(dialog.choices)) * opt_step
        # A page with numbers keeps room for the error, so it does not jump.
        error_lines = t.wrap(dialog.error, dialog_w - 60, 16) if dialog.error else []
        error_h = max(len(error_lines), bool(dialog.fields)) * (t.line_height(16) + 4)
        room = max(220, height - 48) - 138 - error_h - rows_h
        if len(t.wrap(dialog.body, dialog_w - 60, body_size)) * t.line_height(body_size) > room:
            # A text too long for the window gets a wider page first and then smaller letters.
            dialog_w = min(760, max(320, width - 40))
            body_size = t.shrink_lines(dialog.body, dialog_w - 60, room, body_size, 11)
        lines, dlg_line_h = t.wrap(dialog.body, dialog_w - 60, body_size), t.line_height(body_size)
        rect = pygame.Rect(0, 0, dialog_w, 138 + len(lines) * dlg_line_h + error_h + rows_h)
        rect.h = min(rect.h, max(220, height - 48))
        rect.center = screen.get_rect().center
        self._panel(screen, rect, PAPER, "#91ad97", 16)
        t.draw(screen, t.fit(dialog.title, rect.w - 56, 23), (rect.x + 28, rect.y + 23), 23, INK)
        body_top = max(74, 23 + t.scaled_size(23) + 18)
        body_h = max(dlg_line_h, rect.h - (body_top + 55) - error_h - rows_h)
        body = pygame.Rect(rect.x + 28, rect.y + body_top, rect.w - 56, body_h)
        t.paragraph(screen, dialog.body, body, body_size, INK)
        top = rect.bottom - 49 - len(dialog.choices) * opt_step
        self._draw_dialog_fields(screen, pygame.Rect(body.x, rect.bottom - 49 - rows_h - error_h, body.w, opt_h), opt_step)
        for index, line in enumerate(error_lines):
            t.draw(screen, line, (body.x, top - error_h + index * (t.line_height(16) + 4)), 16, "#a4382c")
        self._dialog_option_hitboxes = []
        for index, (label, _) in enumerate(dialog.choices):
            option = pygame.Rect(rect.x + 28, top + index * opt_step, rect.w - 56, opt_h)
            self._dialog_option_hitboxes.append((option, index))
            selected = dialog.focus is None and index == dialog.index
            hovered = self._is_hovered(option)
            bg = "#cddfc6" if selected else ("#dce7d6" if hovered else "#e4e8da")
            border = "#91ad97" if (selected or hovered) else None
            self._panel(screen, option, bg, border, 6)
            lbl_img = t.image(t.fit(label, option.w - 28, 18), 18, INK)
            screen.blit(lbl_img, lbl_img.get_rect(midleft=(option.x + 14, option.centery)))
        keys = tr('hud.draw_dialog_02') if dialog.fields else tr('hud.draw_dialog_01')
        t.draw(screen, t.fit(keys, rect.w - 56, 13), (rect.x + 28, rect.bottom - 29), 13, "#657c69")

    def _draw_dialog_fields(self, screen, row, step):
        """Labelled boxes for typed numbers, stacked down from the first row."""
        dialog, t = self.dialog, self.type
        self._dialog_field_hitboxes = []
        labels = [t.image(item.label, 16, INK) for item in dialog.fields]
        label_w = max((label.get_width() for label in labels), default=0) + 14
        for index, (item, label) in enumerate(zip(dialog.fields, labels)):
            self._dialog_field_hitboxes.append((row.copy(), index))
            active = index == dialog.focus
            screen.blit(label, label.get_rect(midleft=row.midleft))
            box = pygame.Rect(row.x + label_w, row.y, row.w - label_w, row.h)
            self._panel(screen, box, "#ffffff", "#2d6a4f" if active else "#c2d0bc", 6)
            text = t.image(item.text, 20, INK)
            where = text.get_rect(midleft=(box.x + 14, box.centery))
            screen.blit(text, where)
            count = t.image(tr('hud.format_01', value=len(item.text), total=item.length), 13, "#657c69")
            screen.blit(count, count.get_rect(midright=(box.right - 12, box.centery)))
            if active and int(self._pulse_time * 2) % 2 == 0:
                pygame.draw.rect(screen, INK, (where.right + 2, box.centery - text.get_height() // 2, 2, text.get_height()))
            row = row.move(0, step)

    def draw_floor_menu(self, screen, scenes):
        layer = self._begin_ui_layer(screen)
        self._draw_floor_menu_ui(layer, scenes)
        self._commit_ui_layer(screen, layer)

    def _draw_floor_menu_ui(self, screen, scenes):
        t = self.type
        width, height = screen.get_size()
        self._shade(screen, (13, 29, 25, 200))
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
            text = t.fit(label+(tr('hud.text_03') if scene == scenes.scene else ""), option.w-28, 18)
            t.draw(screen, text, (option.x+14, option.y+max(4, (option.h-24)//2)), 18, INK)
        t.draw(screen, t.fit(tr('hud.draw_floor_menu_ui_01'), dialog.w-56, 14), (dialog.x+28, dialog.bottom-32), 14, "#657c69")
