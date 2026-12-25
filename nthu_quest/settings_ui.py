"""Full-screen Settings modal (volume, sidestep sound, OpenAI API) and Gmail-style Email composer."""
from .strings import tr, label as display_name
import pygame

from .audio import play_click_sfx
from .course import TEACHER
from .profile import PROTAGONIST
from .text_input import TextField, set_ime_input_rect as _set_ime_rect
from .user_settings import DEFAULT_OPENAI_MODEL, clamp_volume_percent

INK = "#183c34"
PANEL = "#213f37"
PAPER = "#f3f1e6"
MUTED = "#5a7364"
GOLD = "#f2cc77"


class SettingsModal:
    """In-game Settings overlay for BGM volume (80% == default 0.2), the sidestep sound and OpenAI API."""

    ITEMS = ("volume", "sidestep", "api_key", "model", "test", "save")

    def __init__(self, user_settings, *, on_volume_change=None, on_save=None, on_test=None):
        self.settings = user_settings
        self._on_volume_change = on_volume_change
        self._on_save = on_save
        self._on_test = on_test
        self.opened = False
        self.index = 0
        self.editing = None  # None | "api_key" | "model"
        self.field = None
        self.status_message = ""
        self.status_ok = True
        self._confirm_clear_key = False
        self._edit_rect = None
        self._edit_font = None
        self._row_rects = []
        self._volume_bar_rect = None

    @property
    def text_input_active(self):
        return self.opened and self.editing is not None

    def open(self):
        self.opened = True
        self.editing = None
        self.field = None
        self.status_message = ""
        self.status_ok = True
        self._confirm_clear_key = False
        if self.settings.llm_status == "failed":
            self.set_test_status(tr('settings_ui.open_01', llm_error=(self.settings.llm_error)), ok=False)

    def close(self, *, save=True):
        self.editing = None
        self.field = None
        self._confirm_clear_key = False
        self.opened = False
        if save and self._on_save is not None:
            self._on_save(self.settings)

    def set_test_status(self, message, ok=True):
        self.status_message = str(message)
        self.status_ok = bool(ok)

    def _begin_edit(self, which):
        self.editing = which
        self._confirm_clear_key = False
        current = self.settings.openai_api_key if which == "api_key" else self.settings.openai_model
        self.field = TextField(current, multiline=False, max_length=256, allow_whitespace=False)
        self.status_message = ""

    def _commit_edit(self):
        previous = self.settings.openai_api_key, self.settings.openai_model
        if self.editing == "api_key":
            self.settings.openai_api_key = self.field.text.strip()
            self.status_message = tr('settings_ui.self_status_message_01')
            self.status_ok = True
        elif self.editing == "model":
            self.settings.openai_model = self.field.text.strip() or DEFAULT_OPENAI_MODEL
            self.status_message = tr('settings_ui.self_status_message_02', openai_model=(self.settings.openai_model))
            self.status_ok = True
        self.editing = None
        self.field = None
        if previous != (self.settings.openai_api_key, self.settings.openai_model):
            self.settings.reset_llm_check()
            if self.settings.llm_configured and self._on_test is not None:
                self._on_test(self.settings)
        if self._on_save is not None:
            self._on_save(self.settings)

    def _adjust_volume(self, delta):
        self.settings.bgm_volume_percent = clamp_volume_percent(self.settings.bgm_volume_percent + delta)
        if self._on_volume_change is not None:
            self._on_volume_change(self.settings.bgm_volume_percent)

    def _set_volume_from_x(self, x):
        if self._volume_bar_rect is None or self._volume_bar_rect.w <= 0:
            return
        ratio = (x - self._volume_bar_rect.x) / self._volume_bar_rect.w
        pct = round(max(0.0, min(1.0, ratio)) * 20) * 5
        self.settings.bgm_volume_percent = clamp_volume_percent(pct)
        if self._on_volume_change is not None:
            self._on_volume_change(self.settings.bgm_volume_percent)

    def _set_sidestep_sound(self, enabled):
        if enabled != self.settings.sidestep_sound:
            self.settings.sidestep_sound = enabled
            if self._on_save is not None:
                self._on_save(self.settings)

    def handle_text_input(self, text):
        if not self.text_input_active or self.field is None:
            return False
        self.field.insert(text)
        return True

    def handle_text_editing(self, text, start=0, length=0):
        if not self.text_input_active or self.field is None:
            return False
        self.field.set_composition(text, start, length)
        return True

    def handle_mouse_down(self, pos, button=1, mod=0):
        if not self.opened or button != 1:
            return False
        if self.editing is not None and self.field is not None and self._edit_rect is not None and self._edit_font is not None:
            if self._edit_rect.collidepoint(pos):
                self.field.handle_mouse_down(pos, self._edit_rect, self._edit_font, shift=bool(mod & pygame.KMOD_SHIFT))
                return True
            self._commit_edit()
        if self._volume_bar_rect is not None and self._volume_bar_rect.inflate(0, 12).collidepoint(pos):
            self.index = 0
            self._set_volume_from_x(pos[0])
            play_click_sfx()
            return True
        for idx, (key_name, rect) in enumerate(self._row_rects):
            if rect.collidepoint(pos):
                self.index = idx
                play_click_sfx()
                if key_name == "sidestep":
                    self._set_sidestep_sound(not self.settings.sidestep_sound)
                elif key_name == "api_key":
                    self._begin_edit("api_key")
                elif key_name == "model":
                    self._begin_edit("model")
                elif key_name == "test":
                    self.handle_key(pygame.K_RETURN)
                elif key_name == "save":
                    self.close(save=True)
                return True
        return True

    def handle_mouse_motion(self, pos):
        if not self.opened:
            return False
        if self.editing is not None and self.field is not None and self._edit_rect is not None and self._edit_font is not None:
            return self.field.handle_mouse_motion(pos, self._edit_rect, self._edit_font)
        return False

    def handle_mouse_up(self, button=1):
        if button == 1 and self.field is not None:
            self.field.handle_mouse_up()

    def handle_key(self, key, mod=0):
        if not self.opened:
            return False
        if self.editing is not None and self.field is not None:
            if self.field.handle_edit_key(key, mod):
                return True
            if key == pygame.K_ESCAPE:
                self.editing = None
                self.field = None
                return True
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._commit_edit()
                return True
            return True

        item = self.ITEMS[self.index]
        if item == "api_key" and key in (pygame.K_DELETE, pygame.K_BACKSPACE):
            if not self.settings.openai_api_key:
                self._confirm_clear_key = False
                self.status_message = tr('settings_ui.self_status_message_03')
                self.status_ok = True
                return True
            if not self._confirm_clear_key:
                self._confirm_clear_key = True
                self.status_message = tr('settings_ui.self_status_message_04')
                self.status_ok = False
                return True
            self._confirm_clear_key = False
            self.settings.openai_api_key = ""
            self.settings.reset_llm_check()
            self.status_message = tr('settings_ui.self_status_message_05')
            self.status_ok = True
            if self._on_save is not None:
                self._on_save(self.settings)
            return True
        if self._confirm_clear_key:
            self._confirm_clear_key = False
            self.status_message = tr('settings_ui.self_status_message_06')
            self.status_ok = True
        if key in (pygame.K_ESCAPE, pygame.K_o):
            self.close(save=True)
            return True
        if key in (pygame.K_w, pygame.K_UP):
            self.index = (self.index - 1) % len(self.ITEMS)
            return True
        if key in (pygame.K_s, pygame.K_DOWN):
            self.index = (self.index + 1) % len(self.ITEMS)
            return True
        if item == "volume" and key in (pygame.K_a, pygame.K_LEFT, pygame.K_d, pygame.K_RIGHT):
            delta = -5 if key in (pygame.K_a, pygame.K_LEFT) else 5
            self._adjust_volume(delta)
            return True
        if item == "sidestep" and key in (pygame.K_a, pygame.K_LEFT, pygame.K_d, pygame.K_RIGHT):
            self._set_sidestep_sound(key in (pygame.K_d, pygame.K_RIGHT))
            return True
        if key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
            if item == "sidestep":
                self._set_sidestep_sound(not self.settings.sidestep_sound)
            elif item == "api_key":
                self._begin_edit("api_key")
            elif item == "model":
                self._begin_edit("model")
            elif item == "test":
                if not self.settings.llm_configured:
                    self.set_test_status(tr('settings_ui.handle_key_01'), False)
                elif self._on_test is not None:
                    self.set_test_status(tr('settings_ui.handle_key_02'), True)
                    self._on_test(self.settings)
            elif item == "save":
                self.close(save=True)
            return True
        return True

    def draw(self, screen, type_helper, panel_fn, *, cursor_visible=True):
        if not self.opened:
            return
        t = type_helper
        width, height = screen.get_size()
        shade = pygame.Surface((width, height), pygame.SRCALPHA)
        shade.fill((9, 24, 19, 180))
        screen.blit(shade, (0, 0))
        rect = pygame.Rect(0, 0, min(700, max(380, width - 48)), min(612, max(380, height - 48)))
        rect.center = screen.get_rect().center
        panel_fn(screen, rect, PAPER, "#91ad97", 18)

        t.draw(screen, t.fit(tr('settings_ui.draw_01'), rect.w - 56, 25), (rect.x + 28, rect.y + 20), 25, INK)
        status = self.settings.llm_status
        mode_text = {
            "offline": tr('settings_ui.mode_text_01'),
            "untested": tr('settings_ui.mode_text_02'),
            "testing": tr('settings_ui.mode_text_03'),
            "failed": tr('settings_ui.mode_text_04'),
            "ready": tr('settings_ui.mode_text_05'),
        }[status]
        color = {"ready": "#2d6a4f", "failed": "#a4382c"}.get(status, MUTED)
        t.draw(screen, t.fit(mode_text, rect.w - 56, 14), (rect.x + 28, rect.y + 54), 14, color)
        pygame.draw.line(screen, "#d4dcce", (rect.x + 28, rect.y + 78), (rect.right - 28, rect.y + 78))

        rows = [
            ("volume", tr('settings_ui.rows_01'), tr('settings_ui.format_01', bgm_volume_percent=(self.settings.bgm_volume_percent))),
            ("sidestep", tr('settings_ui.sidestep_label'),
             tr('settings_ui.sidestep_on') if self.settings.sidestep_sound else tr('settings_ui.sidestep_off')),
            ("api_key", tr('settings_ui.api_key_label'), self.settings.masked_api_key()),
            ("model", tr('settings_ui.rows_02'), self.settings.openai_model),
            ("test", tr('settings_ui.rows_03'), tr('settings_ui.rows_04')),
            ("save", tr('settings_ui.rows_05'), tr('settings_ui.rows_06')),
        ]

        y = rect.y + 92
        avail_h = rect.bottom - 108 - y
        # The switch takes one line, the other rows two. A low window only has room for one line each.
        row_gap, switch_h = 8, 44
        volume_h = row_h = min(66, (avail_h - switch_h) // (len(rows) - 1) - row_gap)
        compact = row_h < 56
        if compact:
            row_gap, volume_h = 6, 50
            row_h = switch_h = min(44, (avail_h - volume_h) // (len(rows) - 1) - row_gap)
        heights = {"volume": volume_h, "sidestep": switch_h}

        self._row_rects = []
        self._edit_rect = None
        self._volume_bar_rect = None

        for idx, (key_name, label, value) in enumerate(rows):
            card = pygame.Rect(rect.x + 28, y, rect.w - 56, heights.get(key_name, row_h))
            y = card.bottom + row_gap
            self._row_rects.append((key_name, card))
            selected = idx == self.index
            is_editing_row = self.editing == key_name
            bg = "#d7e3cf" if (selected or is_editing_row) else "#e9ecdf"
            border = "#2d6a4f" if is_editing_row else ("#9bb38d" if selected else "#d4dcce")
            panel_fn(screen, card, bg, border, 10)
            title = t.image(t.fit(label, card.w - 28, 16), 16, INK)
            one_line = key_name == "sidestep" or (compact and key_name != "volume")
            if one_line:
                screen.blit(title, title.get_rect(midleft=(card.x + 14, card.centery)))
                box = pygame.Rect(card.x + title.get_width() + 28, card.y + 3, card.w - title.get_width() - 38, card.h - 6)
            else:
                screen.blit(title, (card.x + 14, card.y + 8))
                box = pygame.Rect(card.x + 12, card.y + 30, card.w - 24, max(24, card.h - 36))

            if key_name == "volume":
                pct = self.settings.bgm_volume_percent
                val_img = t.image(tr('settings_ui.format_03', pct=(pct)), 15, INK)
                screen.blit(val_img, val_img.get_rect(topright=(card.right - 14, card.y + 9)))
                bar = pygame.Rect(card.x + 14, card.y + 34, card.w - 28, 12)
                self._volume_bar_rect = bar
                pygame.draw.rect(screen, "#c9d4c4", bar, border_radius=6)
                fill_w = round(bar.w * pct / 100)
                if fill_w > 0:
                    pygame.draw.rect(screen, "#2d6a4f", pygame.Rect(bar.x, bar.y, fill_w, bar.h), border_radius=6)
                tick_x = bar.x + round(bar.w * 0.8)
                pygame.draw.line(screen, "#b89643", (tick_x, bar.y - 3), (tick_x, bar.bottom + 3), 2)
                if card.h >= 60:
                    t.draw(screen, tr('settings_ui.draw_02'), (card.x + 14, bar.bottom + 4), 11, MUTED)
            elif key_name == "sidestep":
                on = self.settings.sidestep_sound
                switch = pygame.Rect(0, 0, 44, 24)
                switch.midright = (card.right - 14, card.centery)
                pygame.draw.rect(screen, "#2d6a4f" if on else "#a3b0a2", switch, border_radius=12)
                pygame.draw.circle(screen, "#ffffff", (switch.right - 12 if on else switch.x + 12, switch.centery), 9)
                state = t.image(value, 15, INK if on else MUTED)
                screen.blit(state, state.get_rect(midright=(switch.x - 10, card.centery)))
            elif is_editing_row and self.field is not None:
                panel_fn(screen, box, "#ffffff", "#2d6a4f", 6)
                inner = box.inflate(-10, -4)
                font = t.font(14)
                self._edit_rect = inner
                self._edit_font = font
                caret = self.field.render(screen, inner, font, active=True, text_color="#124e3c", cursor_visible=cursor_visible)
                _set_ime_rect(caret)
            elif one_line:
                text = t.image(t.fit(value, box.w - 4, 14), 14, "#3b5649")
                screen.blit(text, text.get_rect(midright=(card.right - 14, card.centery)))
            else:
                t.draw(screen, t.fit(value, card.w - 28, 14), (card.x + 14, card.y + 34), 14, "#3b5649")

        if self.status_message:
            status_color = "#1f6b4b" if self.status_ok else "#a4382c"
            status_rect = pygame.Rect(rect.x + 28, rect.bottom - 82, rect.w - 56, 44)
            t.paragraph(screen, self.status_message, status_rect, 13, status_color)

        if self.editing is not None:
            footer = tr('settings_ui.footer_01')
        elif self.ITEMS[self.index] == "api_key":
            footer = tr('settings_ui.footer_02')
        elif self.ITEMS[self.index] == "sidestep":
            footer = tr('settings_ui.footer_04')
        else:
            footer = tr('settings_ui.footer_03')
        t.draw(screen, t.fit(footer, rect.w - 56, 13), (rect.x + 28, rect.bottom - 34), 13, MUTED)


class TextComposerModal:
    """Gmail-style Email composer (and fallback chat modal) with full text selection & IME."""

    def __init__(self):
        self.opened = False
        self.mode = None  # "email" | "chat"
        self.title = ""
        self.subtitle = ""
        self.fields = []  # list[(label, TextField)]
        self.active_field = 0
        self.on_submit = None
        self.error_message = ""
        self.provided_info = ()
        self.missing_hint = ()
        self._field_rects = []
        self._field_fonts = []
        self._send_btn = None
        self._cancel_btn = None

    @property
    def text_input_active(self):
        return self.opened

    def open_chat(self, room_title, on_submit):
        self.opened = True
        self.mode = "chat"
        self.title = tr('settings_ui.self_title_01', room_title=(room_title))
        self.subtitle = tr('settings_ui.self_subtitle_01')
        self.fields = [(tr('settings_ui.self_fields_01'), TextField("", multiline=True, max_length=300))]
        self.active_field = 0
        self.on_submit = on_submit
        self.error_message = ""
        self.provided_info = ()
        self.missing_hint = ()

    def open_email(self, on_submit, *, initial_subject=tr('settings_ui.open_email_01'), initial_body="",
                   provided_info=(), missing_hint=()):
        self.opened = True
        self.mode = "email"
        self.title = tr('settings_ui.self_title_02')
        self.subtitle = tr('settings_ui.self_subtitle_02', TEACHER=(TEACHER))
        self.fields = [
            (tr('settings_ui.self_fields_02'), TextField(initial_subject, multiline=False, max_length=100)),
            (tr('settings_ui.self_fields_03'), TextField(initial_body, multiline=True, max_length=1200)),
        ]
        self.active_field = 1 if initial_subject else 0
        self.on_submit = on_submit
        self.error_message = ""
        self.provided_info = tuple(provided_info)
        self.missing_hint = tuple(missing_hint)

    def close(self):
        self.opened = False
        self.mode = None
        self.fields = []
        self.on_submit = None
        self.error_message = ""
        self._field_rects = []
        self._field_fonts = []
        self._send_btn = None
        self._cancel_btn = None

    def _current(self):
        return self.fields[self.active_field][1]

    def _submit(self):
        values = [f.text.strip() for _, f in self.fields]
        if self.mode == "chat":
            if not values[0]:
                self.error_message = tr('settings_ui.self_error_message_01')
                return
            callback = self.on_submit
            self.close()
            if callback is not None:
                callback(values[0])
        elif self.mode == "email":
            if not values[1]:
                self.error_message = tr('settings_ui.self_error_message_02')
                return
            callback = self.on_submit
            self.close()
            if callback is not None:
                callback(values[0], values[1])

    def handle_text_input(self, text):
        if not self.opened or not self.fields:
            return False
        self._current().insert(text)
        self.error_message = ""
        return True

    def handle_text_editing(self, text, start=0, length=0):
        if not self.opened or not self.fields:
            return False
        self._current().set_composition(text, start, length)
        return True

    def handle_mouse_down(self, pos, button=1, mod=0):
        if not self.opened or button != 1:
            return False
        if self._send_btn is not None and self._send_btn.collidepoint(pos):
            self._submit()
            if not self.opened:
                play_click_sfx()
            return True
        if self._cancel_btn is not None and self._cancel_btn.collidepoint(pos):
            self.close()
            play_click_sfx()
            return True
        shift = bool(mod & pygame.KMOD_SHIFT)
        for idx, (rect, font) in enumerate(zip(self._field_rects, self._field_fonts)):
            if rect.inflate(14, 10).collidepoint(pos):
                if idx != self.active_field:
                    self._current().composition = ""
                    self._current().clear_selection()
                    self.active_field = idx
                self.fields[idx][1].handle_mouse_down(pos, rect, font, shift=shift)
                return True
        return True

    def handle_mouse_motion(self, pos):
        if not self.opened or not self.fields:
            return False
        if self.active_field < len(self._field_rects):
            return self._current().handle_mouse_motion(pos, self._field_rects[self.active_field], self._field_fonts[self.active_field])
        return False

    def handle_mouse_up(self, button=1):
        if button == 1 and self.opened and self.fields:
            self._current().handle_mouse_up()

    def handle_wheel(self, delta_y):
        if not self.opened or not self.fields:
            return False
        self._current().scroll_wheel(delta_y * 2)
        return True

    def handle_key(self, key, mod=0):
        if not self.opened or not self.fields:
            return False
        ctrl = bool(mod & pygame.KMOD_CTRL)
        shift = bool(mod & pygame.KMOD_SHIFT)
        field = self._current()

        if field.handle_edit_key(key, mod):
            self.error_message = ""
            return True
        if key == pygame.K_ESCAPE:
            self.close()
            return True
        if key == pygame.K_TAB and len(self.fields) > 1:
            field.composition = ""
            field.clear_selection()
            self.active_field = (self.active_field + 1) % len(self.fields)
            return True
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if field.composition:
                return True
            if self.mode == "chat":
                if shift:
                    field.insert("\n")
                else:
                    self._submit()
            elif self.mode == "email":
                if ctrl:
                    self._submit()
                elif self.active_field == 0 and len(self.fields) > 1:
                    self.active_field = 1
                else:
                    field.insert("\n")
            return True
        return True

    def draw(self, screen, type_helper, panel_fn, *, cursor_visible=True):
        if not self.opened:
            return
        t = type_helper
        width, height = screen.get_size()
        shade = pygame.Surface((width, height), pygame.SRCALPHA)
        shade.fill((9, 24, 19, 175))
        screen.blit(shade, (0, 0))

        if self.mode == "email":
            self._draw_email_composer(screen, t, panel_fn, width, height, cursor_visible)
        else:
            self._draw_chat_composer(screen, t, panel_fn, width, height, cursor_visible)

    def _draw_email_composer(self, screen, t, panel_fn, width, height, cursor_visible):
        rect = pygame.Rect(0, 0, min(760, max(420, width - 48)), min(580, max(380, height - 48)))
        rect.center = screen.get_rect().center
        # Outer white modern Gmail-like window
        panel_fn(screen, rect, "#fbfcf8", "#b9c9bc", 16)

        # Top compose header bar (dark NTHU forest green like Gmail compose header)
        header = pygame.Rect(rect.x, rect.y, rect.w, 48)
        pygame.draw.rect(screen, PANEL, header, border_top_left_radius=16, border_top_right_radius=16)
        t.draw(screen, self.title, (header.x + 20, header.y + 12), 18, "#f3f1e6")

        cancel_btn = pygame.Rect(header.right - 92, header.y + 9, 76, 30)
        self._cancel_btn = cancel_btn
        panel_fn(screen, cancel_btn, "#31544a", "#5f8174", 8)
        c_img = t.image(tr('settings_ui.c_img_01'), 14, "#f3f1e6")
        screen.blit(c_img, c_img.get_rect(center=cancel_btn.center))

        # Recipient row (To:)
        y = header.bottom + 8
        row_x = rect.x + 22
        row_w = rect.w - 44
        t.draw(screen, tr('settings_ui.draw_email_composer_01'), (row_x, y + 7), 14, MUTED)
        pill = pygame.Rect(row_x + 62, y + 2, min(row_w - 64, 340), 28)
        panel_fn(screen, pill, "#e6efe8", "#b8ceb9", 14)
        t.draw(screen, t.fit(tr('settings_ui.format_02', TEACHER=(TEACHER)), pill.w - 20, 13), (pill.x + 12, pill.y + 6), 13, INK)
        y += 38
        pygame.draw.line(screen, "#e2e8df", (row_x, y), (row_x + row_w, y))

        # Subject row
        y += 6
        t.draw(screen, tr('settings_ui.self_fields_02'), (row_x, y + 8), 14, "#1f5a46" if self.active_field == 0 else MUTED)
        subj_box = pygame.Rect(row_x + 62, y + 2, row_w - 62, 32)
        if self.active_field == 0:
            panel_fn(screen, subj_box, "#ffffff", "#2d6a4f", 6)
        subj_inner = subj_box.inflate(-10, -4)
        subj_font = t.font(15)
        subj_caret = self.fields[0][1].render(
            screen, subj_inner, subj_font,
            active=self.active_field == 0,
            text_color=INK,
            placeholder=tr('settings_ui.subj_caret_01'),
            cursor_visible=cursor_visible,
        )
        y = subj_box.bottom + 6
        pygame.draw.line(screen, "#e2e8df", (row_x, y), (row_x + row_w, y))

        # Subtle checklist banner showing cumulative required info (年級、科系、學號、姓名、理由)
        y += 8
        all_items = ("年級", "科系", "學號", "姓名", "理由")
        chip_x = row_x
        t.draw(screen, tr('settings_ui.draw_email_composer_02'), (chip_x, y + 3), 12, MUTED)
        chip_x += 54
        for item in all_items:
            done = item in self.provided_info
            tag_text = tr('settings_ui.tag_text_01', item=(item)) if done else display_name(item)
            tag_w = t.font(12).size(tag_text)[0] + (24 if done else 16)
            chip = pygame.Rect(chip_x, y, tag_w, 22)
            bg = "#d8efe0" if done else ("#fce7df" if item in self.missing_hint else "#eef2ea")
            fg = "#1d6b4b" if done else ("#9c3d28" if item in self.missing_hint else "#4e675a")
            panel_fn(screen, chip, bg, None, 11)
            if done:
                pygame.draw.circle(screen, "#1d6b4b", (chip.x + 10, chip.centery), 3)
                img = t.image(tag_text, 12, fg)
                screen.blit(img, img.get_rect(midleft=(chip.x + 18, chip.centery)))
            else:
                img = t.image(tag_text, 12, fg)
                screen.blit(img, img.get_rect(center=chip.center))
            chip_x += tag_w + 6
        y += 28

        # Protagonist identity reference strip so the player always sees their exact name/ID/department
        id_bar = pygame.Rect(row_x, y, row_w, 26)
        panel_fn(screen, id_bar, "#edf4ec", "#c4d7c4", 8)
        id_text = tr('settings_ui.id_text_01', summary_line=(PROTAGONIST.summary_line), dorm_short=(PROTAGONIST.dorm_short))
        t.draw(screen, t.fit(id_text, id_bar.w - 20, 12), (id_bar.x + 10, id_bar.y + 5), 12, "#245443")
        y = id_bar.bottom + 8

        # Multiline body editor
        footer_h = 68
        body_box = pygame.Rect(row_x, y, row_w, max(120, rect.bottom - footer_h - y))
        panel_fn(screen, body_box, "#ffffff", "#2d6a4f" if self.active_field == 1 else "#d6dfd4", 10)
        body_inner = body_box.inflate(-18, -14)
        body_font = t.font(16)
        placeholder = (
            tr('settings_ui.placeholder_01')
            if not self.provided_info else
            tr('settings_ui.placeholder_02')
        )
        body_caret = self.fields[1][1].render(
            screen, body_inner, body_font,
            active=self.active_field == 1,
            text_color=INK,
            placeholder=t.fit(placeholder, body_inner.w, 16),
            cursor_visible=cursor_visible,
        )

        self._field_rects = [subj_inner, body_inner]
        self._field_fonts = [subj_font, body_font]
        _set_ime_rect(subj_caret if self.active_field == 0 else body_caret)

        # Bottom toolbar (Send button + keyboard hints + error)
        bar_y = rect.bottom - 54
        send_btn = pygame.Rect(row_x, bar_y, 118, 36)
        self._send_btn = send_btn
        panel_fn(screen, send_btn, "#1d6b4b", "#144d36", 18)
        send_img = t.image(tr('settings_ui.send_img_01'), 15, "#ffffff")
        screen.blit(send_img, send_img.get_rect(center=send_btn.center))

        hint_x = send_btn.right + 16
        hint_w = max(80, rect.right - 22 - hint_x)
        if self.error_message:
            t.draw(screen, t.fit(self.error_message, hint_w, 13), (hint_x, bar_y + 2), 13, "#a4382c")
            t.draw(screen, t.fit(tr('settings_ui.draw_email_composer_03'), hint_w, 12), (hint_x, bar_y + 20), 12, MUTED)
        else:
            t.draw(screen, t.fit(tr('settings_ui.draw_email_composer_04'), hint_w, 12), (hint_x, bar_y + 3), 12, "#355447")
            t.draw(screen, t.fit(tr('settings_ui.draw_email_composer_05'), hint_w, 12), (hint_x, bar_y + 21), 12, MUTED)

    def _draw_chat_composer(self, screen, t, panel_fn, width, height, cursor_visible):
        rect = pygame.Rect(0, 0, min(680, max(360, width - 48)), min(340, max(280, height - 48)))
        rect.center = screen.get_rect().center
        panel_fn(screen, rect, PAPER, "#91ad97", 18)
        t.draw(screen, t.fit(self.title, rect.w - 56, 22), (rect.x + 28, rect.y + 20), 22, INK)
        t.draw(screen, t.fit(self.subtitle, rect.w - 56, 13), (rect.x + 28, rect.y + 52), 13, MUTED)
        pygame.draw.line(screen, "#d4dcce", (rect.x + 28, rect.y + 74), (rect.right - 28, rect.y + 74))

        box = pygame.Rect(rect.x + 28, rect.y + 90, rect.w - 56, max(100, rect.bottom - 160 - rect.y))
        panel_fn(screen, box, "#ffffff", "#2d6a4f", 10)
        inner = box.inflate(-16, -12)
        font = t.font(16)
        caret = self.fields[0][1].render(
            screen, inner, font, active=True, text_color=INK,
            placeholder=tr('settings_ui.caret_01'), cursor_visible=cursor_visible,
        )
        self._field_rects = [inner]
        self._field_fonts = [font]
        _set_ime_rect(caret)
        self._send_btn = None
        self._cancel_btn = None
        if self.error_message:
            t.draw(screen, t.fit(self.error_message, rect.w - 56, 14), (rect.x + 28, rect.bottom - 60), 14, "#a4382c")
        t.draw(screen, t.fit(tr('settings_ui.draw_chat_composer_01'), rect.w - 56, 13), (rect.x + 28, rect.bottom - 32), 13, MUTED)
