"""Modern Phone UI renderers for Messenger-style Chat and Gmail-style Email views."""
from .strings import tr, label as display_name
import math
import pygame

from . import phone_art
from .audio import play_click_sfx
from .phone_art import INK, MUTED, draw_home_indicator
from .course import TEACHER
from .profile import PROTAGONIST
from .text_input import TextField, set_ime_input_rect as _set_ime_rect

ROOM_META = {
    "roommates": (tr('phone_modern_ui.room_meta_01'), "室", tr('phone_modern_ui.room_meta_02')),
    "senior": ("直屬學長", "學", tr('phone_modern_ui.room_meta_03')),
    "family": ("家人", "家", tr('phone_modern_ui.room_meta_04')),
    "campus_group": (tr('phone_modern_ui.room_meta_05'), "群", tr('phone_modern_ui.room_meta_06')),
}

SPEAKER_AVATARS = {"室友阿翰": "翰", "室友小凱": "凱", "直屬學長": "學", "家人": "家", "系學會幹部": "系"}


class ModernPhoneController:
    """Manages inline chat input bar, modern chat bubbles, modern email views, and mouse hits."""

    def __init__(self):
        self.chat_field = TextField("", multiline=True, max_length=300)
        self.chat_input_focused = False
        self.chat_room_key = None
        self.chat_scroll_px = 10**7  # large value = pinned to bottom
        self._chat_last_counts = {}
        self._chat_max_scroll = 0
        self._chat_input_rect = None
        self._chat_input_font = None
        self._chat_send_btn = None
        self._chat_stream_rect = None
        self._chat_scrollbar_rect = None
        self._chat_quick_deck_rect = None
        self._option_hitboxes = []  # list[(pygame.Rect, int)] -> option index
        self._back_btn = None
        self._close_btn = None
        self._home_btn = None
        self._home_bar = None
        self._inner_rect = None
        self._email_scroll_px = 0
        self._email_max_scroll = 0
        self._email_body_rect = None
        self._email_scrollbar_rect = None
        self._list_scrollbar_rect = None
        self._list_overflow_badge = None
        self._list_visible_count = 0
        self._list_hidden_above = 0
        self._list_hidden_below = 0
        self._mouse_pos = None
        self._dragging_scroll = None

    def _is_hovered(self, rect):
        return self._mouse_pos is not None and rect is not None and rect.collidepoint(self._mouse_pos)

    def reset_for_page(self, page, key=None):
        if page != "chat_room":
            self.chat_input_focused = False
            self.chat_room_key = None
            self.chat_field.composition = ""
            self.chat_field.clear_selection()
        elif key != self.chat_room_key:
            self.chat_input_focused = False
            self.chat_field.composition = ""
            self.chat_field.clear_selection()
            self.chat_room_key = key
            self.chat_scroll_px = 10**7
        if page not in ("mail_reply", "mail_sent"):
            self._email_scroll_px = 0

    def focus_chat_input(self, room):
        self.chat_room_key = room
        self.chat_input_focused = True

    def blur_chat_input(self):
        self.chat_input_focused = False
        self.chat_field.composition = ""
        self.chat_field.clear_selection()

    def scroll_chat_to_bottom(self):
        self.chat_scroll_px = 10**7

    def handle_wheel(self, page, delta_y, phone=None):
        if not delta_y:
            return False
        if page == "chat_room":
            if (phone is not None and self._chat_quick_deck_rect is not None
                    and self._mouse_pos is not None and self._chat_quick_deck_rect.collidepoint(self._mouse_pos)):
                phone.move(-1 if delta_y > 0 else 1)
                return True
            if self._chat_max_scroll > 0:
                self.chat_scroll_px = max(0, min(self._chat_max_scroll, self.chat_scroll_px - int(delta_y) * 44))
                return True
            return False
        if page in ("mail_reply", "mail_sent") and self._email_max_scroll > 0:
            self._email_scroll_px = max(0, min(self._email_max_scroll, self._email_scroll_px - int(delta_y) * 38))
            return True
        if page in ("chat", "email", "mail_inbox", "mail_outbox") and phone is not None and phone.view().options:
            phone.move(-1 if delta_y > 0 else 1)
            return True
        return False

    def handle_text_input(self, text):
        if not self.chat_input_focused:
            return False
        self.chat_field.insert(text)
        return True

    def handle_text_editing(self, text, start=0, length=0):
        if not self.chat_input_focused:
            return False
        self.chat_field.set_composition(text, start, length)
        return True

    def handle_chat_key(self, key, mod, on_send):
        if not self.chat_input_focused:
            return False
        if self.chat_field.handle_edit_key(key, mod):
            return True
        if key == pygame.K_ESCAPE:
            self.blur_chat_input()
            return True
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.chat_field.composition:
                return True
            if mod & pygame.KMOD_SHIFT:
                self.chat_field.insert("\n")
            else:
                text = self.chat_field.text.strip()
                if text:
                    self.chat_field.clear()
                    self.scroll_chat_to_bottom()
                    on_send(text)
            return True
        return True

    def _scrub_scrollbar(self, kind, pos, phone=None):
        if kind == "chat" and self._chat_scrollbar_rect is not None and self._chat_max_scroll > 0:
            r = self._chat_scrollbar_rect
            ratio = max(0.0, min(1.0, (pos[1] - r.y) / max(1, r.h)))
            self.chat_scroll_px = round(ratio * self._chat_max_scroll)
            return True
        if kind == "email" and self._email_scrollbar_rect is not None and self._email_max_scroll > 0:
            r = self._email_scrollbar_rect
            ratio = max(0.0, min(1.0, (pos[1] - r.y) / max(1, r.h)))
            self._email_scroll_px = round(ratio * self._email_max_scroll)
            return True
        if kind == "list" and phone is not None and self._list_scrollbar_rect is not None and self._list_visible_count > 0:
            total = len(phone.view().options)
            max_off = max(0, total - self._list_visible_count)
            if max_off > 0:
                r = self._list_scrollbar_rect
                ratio = max(0.0, min(1.0, (pos[1] - r.y) / max(1, r.h)))
                phone.scroll_options_to(round(ratio * max_off), self._list_visible_count)
                return True
        return False

    def handle_mouse_down(self, pos, button, mod, phone, on_send_chat):
        self._mouse_pos = pos
        if not phone.opened:
            return False
        if button == 3:
            if self._inner_rect is not None and self._inner_rect.collidepoint(pos) and not self.chat_input_focused:
                phone.back()
                play_click_sfx()
                return True
            return False
        if button != 1:
            return False
        page, key = phone.path[-1]
        if self._close_btn is not None and self._close_btn.collidepoint(pos):
            self.blur_chat_input()
            phone.opened = False
            play_click_sfx()
            return True
        if ((self._home_btn is not None and self._home_btn.collidepoint(pos))
                or (self._home_bar is not None and self._home_bar.collidepoint(pos))):
            self.blur_chat_input()
            phone.go_home()
            play_click_sfx()
            return True
        if self._back_btn is not None and self._back_btn.collidepoint(pos):
            self.blur_chat_input()
            phone.back()
            play_click_sfx()
            return True

        if self._chat_scrollbar_rect is not None and self._chat_scrollbar_rect.inflate(10, 4).collidepoint(pos):
            self._dragging_scroll = "chat"
            return self._scrub_scrollbar("chat", pos, phone)
        if self._email_scrollbar_rect is not None and self._email_scrollbar_rect.inflate(10, 4).collidepoint(pos):
            self._dragging_scroll = "email"
            return self._scrub_scrollbar("email", pos, phone)
        if self._list_scrollbar_rect is not None and self._list_scrollbar_rect.inflate(10, 4).collidepoint(pos):
            self._dragging_scroll = "list"
            return self._scrub_scrollbar("list", pos, phone)
        if self._list_overflow_badge is not None and self._list_overflow_badge.collidepoint(pos):
            if self._list_hidden_above and self._list_hidden_below:
                delta = -1 if pos[0] < self._list_overflow_badge.centerx else 1
            elif self._list_hidden_below:
                delta = 1
            else:
                delta = -1
            phone.scroll_options(delta, self._list_visible_count)
            play_click_sfx()
            return True

        if page == "chat_room" and phone.llm_enabled:
            if self._chat_send_btn is not None and self._chat_send_btn.collidepoint(pos):
                text = self.chat_field.text.strip()
                if text and not phone._room_busy(key):
                    self.chat_field.clear()
                    self.scroll_chat_to_bottom()
                    on_send_chat(key, text)
                    play_click_sfx()
                return True
            if self._chat_input_rect is not None and self._chat_input_rect.inflate(16, 12).collidepoint(pos):
                if not self.chat_input_focused:
                    play_click_sfx()
                self.focus_chat_input(key)
                if self._chat_input_font is not None:
                    self.chat_field.handle_mouse_down(
                        pos, self._chat_input_rect, self._chat_input_font, shift=bool(mod & pygame.KMOD_SHIFT)
                    )
                return True

        for rect, opt_index in self._option_hitboxes:
            if rect.collidepoint(pos):
                self.blur_chat_input()
                phone.indices[phone.path[-1]] = opt_index
                phone.choose()
                play_click_sfx()
                return True

        if self.chat_input_focused:
            self.blur_chat_input()
            return True
        return False

    def handle_mouse_motion(self, pos, phone=None):
        self._mouse_pos = pos
        if self._dragging_scroll is not None:
            return self._scrub_scrollbar(self._dragging_scroll, pos, phone)
        if self.chat_input_focused and self._chat_input_rect is not None and self._chat_input_font is not None:
            return self.chat_field.handle_mouse_motion(pos, self._chat_input_rect, self._chat_input_font)
        return False

    def handle_mouse_up(self, button=1):
        if button == 1:
            self._dragging_scroll = None
            self.chat_field.handle_mouse_up()

    def handles_page(self, page):
        return page in {"chat", "chat_room", "email", "mail_inbox", "mail_outbox", "mail_reply", "mail_sent"}

    def draw(self, screen, inner, phone, progress, type_helper, panel_fn, *, body_type, pulse_time=0.0, cursor_visible=True):
        page, key = phone.path[-1]
        self._inner_rect = inner
        self._option_hitboxes = []
        self._back_btn = None
        self._close_btn = None
        self._home_btn = None
        self._home_bar = None
        self._chat_input_rect = None
        self._chat_send_btn = None
        self._chat_stream_rect = None
        self._chat_scrollbar_rect = None
        self._chat_quick_deck_rect = None
        self._email_body_rect = None
        self._email_scrollbar_rect = None
        self._list_scrollbar_rect = None
        self._list_overflow_badge = None
        self._list_visible_count = 0
        self._list_hidden_above = 0
        self._list_hidden_below = 0

        if page == "chat":
            self._draw_chat_list(screen, inner, phone, progress, type_helper)
        elif page == "chat_room":
            self._draw_chat_room(screen, inner, phone, progress, type_helper, panel_fn, pulse_time, cursor_visible, body_type)
        elif page == "email":
            self._draw_email_home(screen, inner, phone, progress, type_helper, panel_fn)
        elif page in ("mail_inbox", "mail_outbox"):
            self._draw_mail_list(screen, inner, phone, progress, type_helper, panel_fn, is_inbox=(page == "mail_inbox"))
        elif page in ("mail_reply", "mail_sent"):
            self._draw_mail_reader(screen, inner, phone, progress, type_helper, panel_fn, body_type, is_reply=(page == "mail_reply"))

    # ------------------------------------------------------------------
    # Shared Phone Top Bar & Avatar Helpers
    # ------------------------------------------------------------------
    def _draw_status_bar(self, screen, inner, progress, t):
        self._close_btn, self._home_btn = phone_art.status_bar(screen, inner, t, progress, self._is_hovered)

    def _draw_avatar(self, screen, center, size, key):
        art = phone_art.avatar(key, size)
        screen.blit(art, art.get_rect(center=center))

    def _draw_app_header(self, screen, inner, title, subtitle, t, *, avatar=None):
        self._back_btn, bottom = phone_art.app_header(
            screen, inner, t, title, subtitle, self._is_hovered, symbol=avatar)
        return bottom

    # ------------------------------------------------------------------
    # Item 1: Modern Chat List & Chat Room with Bubbles + Inline Input
    # ------------------------------------------------------------------
    def _draw_chat_list(self, screen, inner, phone, progress, t):
        self._draw_status_bar(screen, inner, progress, t)
        subtitle = phone.llm_notice or (tr('phone_modern_ui.subtitle_01') if phone.llm_enabled else tr('phone_modern_ui.subtitle_02'))
        top = self._draw_app_header(screen, inner, tr('phone_modern_ui.top_01'), subtitle, t, avatar="訊")
        rooms = tuple(ROOM_META)
        y = top + 10
        gap = 8
        row_h = min(86, (inner.bottom - 38 - y + gap) // len(rooms) - gap)
        for idx, (option, room_id) in enumerate(zip(phone.view().options, rooms)):
            _, icon_ch, role_sub = ROOM_META[room_id]
            card = pygame.Rect(inner.x + 12, y + idx * (row_h + gap), inner.w - 24, row_h)
            self._option_hitboxes.append((card, idx))
            phone_art.row_background(screen, card, idx == phone.index, self._is_hovered(card))
            side = min(50, row_h - 12)
            self._draw_avatar(screen, (card.x + 36, card.centery), side, icon_ch)
            tx = card.x + 72
            tw = card.right - tx - 14
            busy = phone._room_busy(room_id)
            lines = [(option.label, 16, INK)]
            if row_h >= 75:
                lines.append((role_sub, 11, MUTED))
            lines.append((tr('phone_modern_ui.draw_chat_list_01') if busy else option.detail, 13, "#137572" if busy else MUTED))
            pitch = 22 if row_h >= 75 else 21
            line_y = card.centery - pitch * (len(lines) - 1) // 2
            for label, size, color in lines:
                image = t.image(t.fit(label, tw, size), size, color)
                screen.blit(image, image.get_rect(midleft=(tx, line_y)))
                line_y += pitch

        footer = tr('phone_modern_ui.footer_01')
        t.draw(screen, t.fit(footer, inner.w - 32, 12), (inner.x + 16, inner.bottom - 30), 12, MUTED)
        self._home_bar = draw_home_indicator(
            screen, inner, clickable=True,
            hovered=self._is_hovered(pygame.Rect(inner.centerx - 58, inner.bottom - 18, 116, 18)),
        )

    def _measure_bubble_blocks(self, messages, room, max_bubble_w, t, busy):
        blocks = []
        is_group = room in ("roommates", "campus_group")
        font_body = t.font(14)
        line_h = font_body.get_linesize() + 3
        for speaker, body in messages:
            if speaker == "系統":
                lines = t.wrap(body, max_bubble_w, 12)
                bh = len(lines) * t.line_height(12) + 12
                blocks.append(("system", speaker, lines, bh, 0))
            elif speaker == "我":
                lines = t.wrap(body, max_bubble_w - 22, 14)
                bw = min(max_bubble_w, max([44, *(font_body.size(ln)[0] + 22 for ln in lines)]))
                bh = len(lines) * line_h + 14
                blocks.append(("me", speaker, lines, bh, bw))
            else:
                lines = t.wrap(body, max_bubble_w - 22, 14)
                bw = min(max_bubble_w, max([44, *(font_body.size(ln)[0] + 22 for ln in lines)]))
                name_h = t.line_height(11) if is_group else 0
                bh = len(lines) * line_h + 14 + name_h
                blocks.append(("other", speaker, lines, bh, bw))
        if busy:
            blocks.append(("typing", "", [], 34, 68))
        return blocks

    def _draw_chat_room(self, screen, inner, phone, progress, t, panel_fn, pulse_time, cursor_visible, body_type):
        _, room = phone.path[-1]
        self._draw_status_bar(screen, inner, progress, t)
        title, icon_ch, subtitle = ROOM_META[room]
        busy = phone._room_busy(room)
        top = self._draw_app_header(
            screen, inner, title,
            phone.llm_notice or (tr('phone_modern_ui.top_02') if busy else subtitle),
            t, avatar=icon_ch,
        )

        view = phone.view()
        options = view.options
        llm_mode = phone.llm_enabled
        # When LLM is enabled, the last option is the bottom inline input bar; preceding options are quick-reply chips.
        has_llm_input = bool(llm_mode and options and options[-1].icon in ("聊", "…"))
        input_opt_idx = len(options) - 1 if has_llm_input else None
        quick_start_idx = 0
        quick_options = options[:-1] if has_llm_input else options

        # Reserve bottom area: inline composer (if LLM) + quick reply chips + subtle footer
        footer_h = 30
        composer_h = 0
        if llm_mode:
            # Auto-size inline composer between 1 and 2 lines
            input_font = t.font(14)
            input_w = max(100, inner.w - 98)
            cur_lines = max(1, min(3, len(self.chat_field.wrap_visual_lines(input_font, input_w, self.chat_field.text + self.chat_field.composition))))
            composer_h = 26 + cur_lines * (input_font.get_linesize() + 2)
            composer_h = max(46, min(88, composer_h))

        # Quick replies area
        max_quick_visible = 2 if llm_mode else 4
        quick_item_h = 34 if llm_mode else 44
        quick_offset = 0
        if quick_options and len(quick_options) > max_quick_visible:
            if input_opt_idx is not None and phone.index == input_opt_idx:
                quick_offset = len(quick_options) - max_quick_visible
            else:
                rel_idx = max(0, min(len(quick_options) - 1, phone.index - quick_start_idx))
                if rel_idx >= max_quick_visible:
                    quick_offset = min(len(quick_options) - max_quick_visible, rel_idx - max_quick_visible + 1)
        shown_quicks = quick_options[quick_offset:quick_offset + max_quick_visible]
        quick_h = (len(shown_quicks) * (quick_item_h + 6) + 8) if shown_quicks else 0

        bottom_panel_h = footer_h + composer_h + quick_h + (8 if llm_mode else 4)
        stream_rect = pygame.Rect(inner.x, top, inner.w, max(50, inner.bottom - bottom_panel_h - top))
        self._chat_stream_rect = stream_rect
        pygame.draw.rect(screen, "#e0ebf3", stream_rect)

        # Render chat bubbles inside stream_rect
        messages = progress.english.messages if room == "family" else progress.chats.messages[room]
        sig = (len(messages), bool(busy))
        if self._chat_last_counts.get(room) != sig:
            self._chat_last_counts[room] = sig
            self.scroll_chat_to_bottom()
        max_bubble_w = max(120, int((stream_rect.w - 58) * 0.80))
        blocks = self._measure_bubble_blocks(messages, room, max_bubble_w, body_type, busy)
        gap = 10
        total_h = sum(b[3] for b in blocks) + max(0, len(blocks) - 1) * gap + 24
        self._chat_max_scroll = max(0, total_h - stream_rect.h)
        if self.chat_scroll_px > self._chat_max_scroll:
            self.chat_scroll_px = self._chat_max_scroll
        self.chat_scroll_px = max(0, self.chat_scroll_px)

        old_clip = screen.get_clip()
        screen.set_clip(stream_rect.clip(old_clip))
        cur_y = stream_rect.y + 12 - self.chat_scroll_px
        font_body = body_type.font(14)
        line_h = font_body.get_linesize() + 3
        is_group = room in ("roommates", "campus_group")

        for kind, speaker, lines, bh, bw in blocks:
            if cur_y + bh >= stream_rect.y - 10 and cur_y <= stream_rect.bottom + 10:
                if kind == "system":
                    pill_w = min(stream_rect.w - 28, max(120, max((body_type.font(12).size(ln)[0] for ln in lines), default=80) + 22))
                    pill = pygame.Rect(stream_rect.centerx - pill_w // 2, cur_y, pill_w, bh)
                    panel_fn(screen, pill, "#cadce9", None, 10)
                    for li, ln in enumerate(lines):
                        img = body_type.image(ln, 12, "#334763")
                        screen.blit(img, img.get_rect(midtop=(pill.centerx, pill.y + 6 + li * body_type.line_height(12))))
                elif kind == "me":
                    bubble = pygame.Rect(stream_rect.right - 14 - bw, cur_y, bw, bh)
                    panel_fn(screen, bubble, "#216982", None, 14)
                    for li, ln in enumerate(lines):
                        body_type.draw(screen, ln, (bubble.x + 11, bubble.y + 7 + li * line_h), 14, "#ffffff")
                elif kind == "typing":
                    self._draw_avatar(screen, (stream_rect.x + 22, cur_y + 17), 30, icon_ch)
                    bubble = pygame.Rect(stream_rect.x + 42, cur_y, bw, bh)
                    panel_fn(screen, bubble, "#ffffff", "#c5d5e4", 14)
                    for di in range(3):
                        bob = round(math.sin(pulse_time * 6.0 - di * 0.9) * 3)
                        pygame.draw.circle(screen, "#6d8b7b", (bubble.x + 18 + di * 15, bubble.centery + bob), 3)
                else:
                    av_ch = SPEAKER_AVATARS.get(speaker, icon_ch)
                    self._draw_avatar(screen, (stream_rect.x + 22, cur_y + 16), 30, av_ch)
                    bx = stream_rect.x + 42
                    by = cur_y
                    if is_group:
                        body_type.draw(screen, speaker, (bx + 2, by), 11, "#49647c")
                        by += body_type.line_height(11)
                    b_height = bh - (by - cur_y)
                    bubble = pygame.Rect(bx, by, bw, b_height)
                    panel_fn(screen, bubble, "#ffffff", "#c5d5e4", 14)
                    for li, ln in enumerate(lines):
                        body_type.draw(screen, ln, (bubble.x + 11, bubble.y + 7 + li * line_h), 14, INK)
            cur_y += bh + gap

        screen.set_clip(old_clip)
        if self._chat_max_scroll > 0:
            track = pygame.Rect(stream_rect.right - 6, stream_rect.y + 6, 4, stream_rect.h - 12)
            self._chat_scrollbar_rect = track
            phone_art.scrollbar(screen, track, self.chat_scroll_px, stream_rect.h, total_h)

        # Draw bottom control deck
        deck = pygame.Rect(inner.x, stream_rect.bottom, inner.w, inner.bottom - stream_rect.bottom)
        pygame.draw.rect(screen, phone_art.PAPER, deck)
        pygame.draw.line(screen, "#c6d6e4", (deck.x, deck.y), (deck.right, deck.y), 1)

        y_ptr = deck.y + 6
        if shown_quicks:
            self._chat_quick_deck_rect = pygame.Rect(inner.x, deck.y, inner.w, quick_h)
            for offset_i, opt in enumerate(shown_quicks):
                real_idx = quick_start_idx + quick_offset + offset_i
                selected = (not self.chat_input_focused) and (real_idx == phone.index)
                chip = pygame.Rect(inner.x + 12, y_ptr, inner.w - 24, quick_item_h)
                self._option_hitboxes.append((chip, real_idx))
                hovered = self._is_hovered(chip)
                phone_art.row_background(screen, chip, selected, hovered)
                prefix = "» " if llm_mode else ""
                label_text = t.fit(prefix + opt.label, chip.w - 24, 13 if llm_mode else 15)
                img = t.image(label_text, 13 if llm_mode else 15, INK)
                screen.blit(img, img.get_rect(midleft=(chip.x + 12, chip.centery)))
                y_ptr += quick_item_h + 6

        if llm_mode:
            bar_y = y_ptr + 2
            send_w = 56
            input_box = pygame.Rect(inner.x + 12, bar_y, inner.w - 24 - send_w - 8, composer_h - 6)
            send_btn = pygame.Rect(input_box.right + 8, bar_y + max(0, (input_box.h - 36) // 2), send_w, min(36, input_box.h))
            self._chat_send_btn = send_btn

            is_selected_unfocused = (not self.chat_input_focused) and (input_opt_idx is not None and phone.index == input_opt_idx)
            border_col = "#15746f" if self.chat_input_focused else ("#589c78" if is_selected_unfocused else "#c5d3c8")
            panel_fn(screen, input_box, "#ffffff", border_col, 18)

            inner_input = input_box.inflate(-20, -10)
            input_font = t.font(14)
            self._chat_input_rect = inner_input
            self._chat_input_font = input_font
            placeholder = tr('phone_modern_ui.placeholder_01') if busy else (tr('phone_modern_ui.placeholder_02') if self.chat_input_focused else tr('phone_modern_ui.placeholder_03'))
            caret = self.chat_field.render(
                screen, inner_input, input_font,
                active=self.chat_input_focused,
                text_color=INK,
                placeholder=placeholder,
                cursor_visible=cursor_visible,
            )
            if self.chat_input_focused:
                _set_ime_rect(caret)

            can_send = bool(self.chat_field.text.strip()) and not busy
            send_bg = ("#176343" if self._is_hovered(send_btn) else "#15746f") if can_send else "#738b9e"
            panel_fn(screen, send_btn, send_bg, None, 16)
            s_img = t.image(tr('phone_modern_ui.s_img_01'), 13, "#ffffff")
            screen.blit(s_img, s_img.get_rect(center=send_btn.center))

        if llm_mode and self.chat_input_focused:
            footer = tr('phone_modern_ui.footer_02')
        elif llm_mode:
            footer = tr('phone_modern_ui.footer_03')
        else:
            footer = tr('phone_modern_ui.footer_04')
        t.draw(screen, t.fit(footer, inner.w - 24, 11), (inner.x + 14, inner.bottom - 29), 11, MUTED)
        self._home_bar = draw_home_indicator(
            screen, inner, clickable=True,
            hovered=self._is_hovered(pygame.Rect(inner.centerx - 58, inner.bottom - 18, 116, 18)),
        )

    # ------------------------------------------------------------------
    # Item 2: Realistic Email Home, Inbox/Outbox Lists & Reader
    # ------------------------------------------------------------------
    def _draw_email_home(self, screen, inner, phone, progress, t, panel_fn):
        self._draw_status_bar(screen, inner, progress, t)
        enrollment = progress.enrollment
        unread = sum(not r.read for r in enrollment.replies)
        top = self._draw_app_header(
            screen, inner, tr('phone_modern_ui.email_app_title'),
            tr('phone_modern_ui.top_03', unread=(unread)) if unread else tr('phone_modern_ui.top_04'),
            t, avatar="郵",
        )

        view = phone.view()
        y = top + 12
        # Status summary card: show prerequisite guidance before attending first class
        enrollment_ready = "enrollment" in progress.started
        summary_text = view.body if not enrollment_ready else enrollment.objective()
        show_chips = phone.llm_enabled and enrollment_ready and not enrollment.consent
        summary_lines = t.wrap(summary_text, max(100, inner.w - 48), 13)
        text_h = max(38, len(summary_lines) * t.line_height(13))
        summary = pygame.Rect(inner.x + 12, y, inner.w - 24, text_h + (42 if show_chips else 18))
        panel_fn(screen, summary, "#ffffff", "#cedae3", 12)
        t.paragraph(screen, summary_text, pygame.Rect(summary.x + 12, summary.y + 9, summary.w - 24, text_h + 6), 13, INK)

        if show_chips:
            # Show cumulative 5-field progress chips
            all_items = ("年級", "科系", "學號", "姓名", "理由")
            cx = summary.x + 12
            cy = summary.bottom - 26
            provided = getattr(enrollment, "provided_info", set())
            for item in all_items:
                done = item in provided
                txt = display_name(item)
                w = t.font(11).size(txt)[0] + (20 if done else 14)
                chip = pygame.Rect(cx, cy, w, 19)
                panel_fn(screen, chip, "#d8efe0" if done else "#eef2ea", None, 9)
                if done:
                    pygame.draw.circle(screen, "#1d6b4b", (chip.x + 8, chip.centery), 3)
                    im = t.image(txt, 11, "#1d6b4b")
                    screen.blit(im, im.get_rect(midleft=(chip.x + 14, chip.centery)))
                else:
                    im = t.image(txt, 11, "#5a7364")
                    screen.blit(im, im.get_rect(center=chip.center))
                cx += w + 5

        y = summary.bottom + 12
        options = view.options
        if not options and inner.bottom - y >= 130:
            envelope = phone_art.icon("郵", 82)
            screen.blit(envelope, envelope.get_rect(center=(inner.centerx, (inner.bottom - 34 + y) // 2)))
        row_h = max(56, t.line_height(15) + t.line_height(12) + 9)
        step = row_h + 7
        avail_h = max(row_h, inner.bottom - 34 - y)
        overflow = len(options) * step - 7 > avail_h
        list_indicator_h = 24 if overflow else 0
        max_visible = max(1, (avail_h - list_indicator_h + 7) // step) if options else 0
        start = phone.option_window(len(options), max_visible) if overflow else 0
        end = min(len(options), start + max_visible) if overflow else len(options)
        card_w = inner.w - (34 if overflow else 24)
        for draw_i, idx in enumerate(range(start, end)):
            opt = options[idx]
            card = pygame.Rect(inner.x + 12, y + draw_i * step, card_w, row_h)
            self._option_hitboxes.append((card, idx))
            selected = idx == phone.index
            hovered = self._is_hovered(card)
            phone_art.row_background(screen, card, selected, hovered)
            art = phone_art.icon(opt.icon, 33)
            screen.blit(art, art.get_rect(center=(card.x + 29, card.centery)))
            for label, size, dy, color in ((opt.label, 15, -11, INK), (opt.detail, 12, 11, MUTED)):
                image = t.image(t.fit(label, card.w - 67, size), size, color)
                screen.blit(image, image.get_rect(midleft=(card.x + 55, card.centery + dy)))

        if overflow:
            self._list_visible_count = max_visible
            self._list_hidden_above = start
            self._list_hidden_below = len(options) - end
            track = pygame.Rect(inner.right - 14, y, 5, max(14, inner.bottom - 34 - list_indicator_h - y))
            self._list_scrollbar_rect = track
            phone_art.scrollbar(screen, track, start, max_visible, len(options))
            badge = pygame.Rect(inner.x + 12, inner.bottom - 54, inner.w - 24, 20)
            self._list_overflow_badge = badge
            if self._list_hidden_above and self._list_hidden_below:
                cue = tr('phone_modern_ui.cue_01', _list_hidden_above=(self._list_hidden_above), _list_hidden_below=(self._list_hidden_below), value=(phone.index + 1), value_2=(len(options)))
            elif self._list_hidden_below:
                cue = tr('phone_modern_ui.cue_02', _list_hidden_below=(self._list_hidden_below), value=(phone.index + 1), value_2=(len(options)))
            else:
                cue = tr('phone_modern_ui.cue_03', _list_hidden_above=(self._list_hidden_above), value=(phone.index + 1), value_2=(len(options)))
            phone_art.scroll_hint(screen, badge, t, cue, self._is_hovered(badge), size=11)

        t.draw(screen, t.fit(tr('phone_modern_ui.footer_01'), inner.w - 32, 12), (inner.x + 16, inner.bottom - 30), 12, MUTED)
        self._home_bar = draw_home_indicator(
            screen, inner, clickable=True,
            hovered=self._is_hovered(pygame.Rect(inner.centerx - 58, inner.bottom - 18, 116, 18)),
        )

    def _draw_mail_list(self, screen, inner, phone, progress, t, panel_fn, *, is_inbox):
        self._draw_status_bar(screen, inner, progress, t)
        title = tr('phone_modern_ui.title_01') if is_inbox else tr('phone_modern_ui.title_02')
        top = self._draw_app_header(
            screen, inner, title, TEACHER, t,
            avatar="教" if is_inbox else "我",
        )
        enrollment = progress.enrollment
        view = phone.view()
        if not view.options:
            empty = pygame.Rect(inner.x + 18, top + 28, inner.w - 36, 90)
            panel_fn(screen, empty, "#ffffff", "#dfe6dd", 12)
            t.paragraph(screen, view.body, empty.inflate(-20, -20), 14, MUTED)
        else:
            items = list(reversed(list(enumerate(enrollment.replies if is_inbox else enrollment.sent))))
            y = top + 10
            row_h = 74
            step = row_h + 8
            avail_h = max(row_h, inner.bottom - 34 - y)
            overflow = len(items) * step - 8 > avail_h
            list_indicator_h = 24 if overflow else 0
            max_visible = max(1, (avail_h - list_indicator_h + 8) // step)
            start = phone.option_window(len(items), max_visible) if overflow else 0
            end = min(len(items), start + max_visible) if overflow else len(items)
            card_w = inner.w - (34 if overflow else 24)
            for draw_i, opt_idx in enumerate(range(start, end)):
                real_idx, record = items[opt_idx]
                card = pygame.Rect(inner.x + 12, y + draw_i * step, card_w, row_h)
                self._option_hitboxes.append((card, opt_idx))
                selected = opt_idx == phone.index
                hovered = self._is_hovered(card)
                phone_art.row_background(screen, card, selected, hovered)
                if is_inbox:
                    verdict = getattr(record, "verdict", "") or ("approved" if record.approved else "incomplete")
                    av_col = "#15746f" if verdict == "approved" else ("#b84234" if verdict == "impolite" else "#c4842d")
                    self._draw_avatar(screen, (card.x + 26, card.centery), 36, "教")
                    if not record.read:
                        pygame.draw.circle(screen, "#d14d3a", (card.right - 14, card.y + 16), 5)
                    tx = card.x + 52
                    tw = max(80, card.right - tx - 24)
                    subject_line = (
                        tr('phone_modern_ui.subject_line_01') if verdict == "approved"
                        else tr('phone_modern_ui.subject_line_02') if verdict == "impolite"
                        else tr('phone_modern_ui.subject_line_03')
                    )
                    ts = tr('phone_modern_ui.ts_01', value=(record.time // 1440 + 1), value_2=(record.time % 1440 // 60), value_3=(record.time % 60))
                    t.draw(screen, t.fit(TEACHER, tw - 66, 13), (tx, card.y + 8), 13, INK)
                    ts_img = t.image(ts, 11, MUTED)
                    screen.blit(ts_img, ts_img.get_rect(topright=(card.right - 24, card.y + 9)))
                    t.draw(screen, t.fit(subject_line, tw, 14), (tx, card.y + 27), 14, av_col)
                    snippet = record.body.replace("\n", " ")
                    t.draw(screen, t.fit(snippet, tw, 12), (tx, card.y + 49), 12, MUTED)
                else:
                    self._draw_avatar(screen, (card.x + 26, card.centery), 36, "我")
                    tx = card.x + 52
                    tw = max(80, card.right - tx - 14)
                    ts = tr('phone_modern_ui.ts_01', value=(record.time // 1440 + 1), value_2=(record.time % 1440 // 60), value_3=(record.time % 60))
                    t.draw(screen, t.fit(tr('phone_modern_ui.draw_mail_list_01', TEACHER=(TEACHER)), tw - 66, 13), (tx, card.y + 8), 13, INK)
                    ts_img = t.image(ts, 11, MUTED)
                    screen.blit(ts_img, ts_img.get_rect(topright=(card.right - 12, card.y + 9)))
                    t.draw(screen, t.fit(record.draft.text("subject"), tw, 14), (tx, card.y + 28), 14, "#245443")
                    body_preview = (record.draft.free_body if record.draft.is_freeform else record.draft.text("introduction")).replace("\n", " ")
                    t.draw(screen, t.fit(body_preview, tw, 12), (tx, card.y + 49), 12, MUTED)

            if overflow:
                self._list_visible_count = max_visible
                self._list_hidden_above = start
                self._list_hidden_below = len(items) - end
                track = pygame.Rect(inner.right - 14, y, 5, max(14, inner.bottom - 34 - list_indicator_h - y))
                self._list_scrollbar_rect = track
                phone_art.scrollbar(screen, track, start, max_visible, len(items))
                badge = pygame.Rect(inner.x + 12, inner.bottom - 54, inner.w - 24, 20)
                self._list_overflow_badge = badge
                if self._list_hidden_above and self._list_hidden_below:
                    cue = tr('phone_modern_ui.cue_04', _list_hidden_above=(self._list_hidden_above), _list_hidden_below=(self._list_hidden_below), value=(phone.index + 1), value_2=(len(items)))
                elif self._list_hidden_below:
                    cue = tr('phone_modern_ui.cue_05', _list_hidden_below=(self._list_hidden_below), value=(phone.index + 1), value_2=(len(items)))
                else:
                    cue = tr('phone_modern_ui.cue_06', _list_hidden_above=(self._list_hidden_above), value=(phone.index + 1), value_2=(len(items)))
                phone_art.scroll_hint(screen, badge, t, cue, self._is_hovered(badge), size=11)

        t.draw(screen, t.fit(tr('phone_modern_ui.draw_mail_list_02'), inner.w - 32, 12), (inner.x + 16, inner.bottom - 30), 12, MUTED)
        self._home_bar = draw_home_indicator(
            screen, inner, clickable=True,
            hovered=self._is_hovered(pygame.Rect(inner.centerx - 58, inner.bottom - 18, 116, 18)),
        )

    def _draw_mail_reader(self, screen, inner, phone, progress, t, panel_fn, body_type, *, is_reply):
        _, index = phone.path[-1]
        self._draw_status_bar(screen, inner, progress, t)
        enrollment = progress.enrollment
        view = phone.view()

        if is_reply:
            reply = enrollment.replies[index]
            verdict = getattr(reply, "verdict", "") or ("approved" if reply.approved else "incomplete")
            badge_label, badge_bg, badge_fg = {
                "approved": (tr('phone_modern_ui.badge_label_badge_bg_badge_fg_01'), "#d8efe0", "#1d6b4b"),
                "impolite": (tr('phone_modern_ui.badge_label_badge_bg_badge_fg_02'), "#fbe2de", "#a83226"),
                "incomplete": (tr('phone_modern_ui.badge_label_badge_bg_badge_fg_03'), "#fdf0d5", "#945f12"),
            }.get(verdict, (tr('phone_modern_ui.badge_label_badge_bg_badge_fg_04'), "#e7ece6", INK))
            sender = tr('phone_modern_ui.format_01', TEACHER=(TEACHER))
            recipient = PROTAGONIST.email_sender
            ts = tr('phone_modern_ui.ts_02', value=(reply.time // 1440 + 1), value_2=(reply.time % 1440 // 60), value_3=(reply.time % 60))
            subject = tr('phone_modern_ui.subject_01')
            body_text = reply.body
            top = self._draw_app_header(screen, inner, tr('phone_modern_ui.top_05'), tr('phone_modern_ui.top_06'), t)
        else:
            sent = enrollment.sent[index]
            badge_label, badge_bg, badge_fg = (tr('phone_modern_ui.badge_label_badge_bg_badge_fg_05'), "#e4efe8", "#235c47")
            sender = PROTAGONIST.email_sender
            recipient = tr('phone_modern_ui.format_02', TEACHER=(TEACHER))
            ts = tr('phone_modern_ui.ts_02', value=(sent.time // 1440 + 1), value_2=(sent.time % 1440 // 60), value_3=(sent.time % 60))
            subject = sent.draft.text("subject")
            body_text = sent.draft.free_body.strip() if sent.draft.is_freeform else sent.draft.render()
            top = self._draw_app_header(screen, inner, tr('phone_modern_ui.top_07'), tr('phone_modern_ui.title_02'), t)

        options = view.options
        btn_h = 40
        actions_h = (len(options) * (btn_h + 6) + 10) if options else 0
        card = pygame.Rect(inner.x + 10, top + 8, inner.w - 20, max(140, inner.bottom - 36 - actions_h - (top + 8)))
        panel_fn(screen, card, "#ffffff", "#cedae3", 12)

        # Subject + verdict pill
        bw = t.font(11).size(badge_label)[0] + 16
        badge_rect = pygame.Rect(card.right - 12 - bw, card.y + 10, bw, 22)
        panel_fn(screen, badge_rect, badge_bg, None, 11)
        b_img = t.image(badge_label, 11, badge_fg)
        screen.blit(b_img, b_img.get_rect(center=badge_rect.center))
        t.draw(screen, t.fit(subject, card.w - bw - 32, 16), (card.x + 12, card.y + 10), 16, INK)

        # Sender metadata block
        meta_y = card.y + 38
        t.draw(screen, t.fit(tr('phone_modern_ui.draw_mail_reader_01', sender=(sender)), card.w - 24, 12), (card.x + 12, meta_y), 12, "#355447")
        t.draw(screen, t.fit(tr('phone_modern_ui.draw_mail_reader_02', recipient=(recipient), ts=(ts)), card.w - 24, 11), (card.x + 12, meta_y + 18), 11, MUTED)
        div_y = meta_y + 40
        pygame.draw.line(screen, "#e4ebe3", (card.x + 12, div_y), (card.right - 12, div_y), 1)

        # Scrollable email body
        body_rect = pygame.Rect(card.x + 12, div_y + 10, card.w - 24, max(40, card.bottom - (div_y + 18)))
        self._email_body_rect = body_rect
        lines = body_type.wrap(body_text, body_rect.w - 8, 15)
        line_h = body_type.line_height(15)
        total_h = len(lines) * line_h
        self._email_max_scroll = max(0, total_h - body_rect.h)
        self._email_scroll_px = max(0, min(self._email_max_scroll, self._email_scroll_px))

        old_clip = screen.get_clip()
        screen.set_clip(body_rect.clip(old_clip))
        for li, ln in enumerate(lines):
            ly = body_rect.y + li * line_h - self._email_scroll_px
            if ly + line_h >= body_rect.y and ly <= body_rect.bottom:
                body_type.draw(screen, ln, (body_rect.x, ly), 15, INK)
        screen.set_clip(old_clip)
        if self._email_max_scroll > 0:
            track = pygame.Rect(body_rect.right - 4, body_rect.y, 4, body_rect.h)
            self._email_scrollbar_rect = track
            phone_art.scrollbar(screen, track, self._email_scroll_px, body_rect.h, total_h)

        # Action buttons below card
        if options:
            ay = card.bottom + 8
            for idx, opt in enumerate(options):
                btn = pygame.Rect(inner.x + 12, ay + idx * (btn_h + 6), inner.w - 24, btn_h)
                self._option_hitboxes.append((btn, idx))
                selected = idx == phone.index
                hovered = self._is_hovered(btn)
                phone_art.row_background(screen, btn, selected, hovered)
                img = t.image(t.fit(opt.label, btn.w - 24, 14), 14, INK)
                screen.blit(img, img.get_rect(center=btn.center))

        t.draw(screen, t.fit(tr('phone_modern_ui.draw_mail_reader_03'), inner.w - 32, 12), (inner.x + 16, inner.bottom - 30), 12, MUTED)
        self._home_bar = draw_home_indicator(
            screen, inner, clickable=True,
            hovered=self._is_hovered(pygame.Rect(inner.centerx - 58, inner.bottom - 18, 116, 18)),
        )
