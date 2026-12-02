"""Modern Phone UI renderers for Messenger-style Chat and Gmail-style Email views."""
import math
import pygame

from .course import TEACHER
from .profile import PROTAGONIST
from .text_input import TextField, set_ime_input_rect as _set_ime_rect

INK = "#183c34"
PANEL = "#213f37"
PAPER = "#f3f1e6"
MUTED = "#647b6b"
GOLD = "#f2cc77"

ROOM_META = {
    "roommates": ("禮齋 103 室友群", "室", "#2f8570", "3 位成員 · 宿舍群組"),
    "senior": ("直屬學長", "學", "#46739c", "校園生活交流"),
    "family": ("家人", "家", "#c47a47", "線上 · 隨時可傳訊"),
    "campus_group": ("系上新生通知群", "群", "#6a629c", "開學週公告"),
}

SPEAKER_AVATARS = {
    "室友阿翰": ("翰", "#2f8570"),
    "室友小凱": ("凱", "#3a7d8c"),
    "直屬學長": ("學", "#46739c"),
    "家人": ("家", "#c47a47"),
    "系學會幹部": ("系", "#6a629c"),
}


def draw_back_arrow_button(screen, rect, *, hovered=False, bg="#e5ece0", border="#b8cab3"):
    """Draw a crisp rounded back-arrow icon button for the top-left of the phone."""
    fill = "#d0e2ca" if hovered else bg
    edge = "#5f8f70" if hovered else border
    pygame.draw.rect(screen, fill, rect, border_radius=10)
    pygame.draw.rect(screen, edge, rect, 2 if hovered else 1, border_radius=10)
    cx, cy = rect.center
    pygame.draw.line(screen, INK, (cx - 5, cy), (cx + 7, cy), 2)
    pygame.draw.lines(screen, INK, False, [(cx + 1, cy - 6), (cx - 6, cy), (cx + 1, cy + 6)], 2)


def draw_close_pill_button(screen, rect, t, *, hovered=False):
    """Draw a compact clickable close button in the phone status bar."""
    fill = "#d0e2ca" if hovered else "#e5ece0"
    edge = "#5f8f70" if hovered else "#c2d0bc"
    pygame.draw.rect(screen, fill, rect, border_radius=9)
    pygame.draw.rect(screen, edge, rect, 1, border_radius=9)
    img = t.image("T 收起", 11, INK)
    screen.blit(img, img.get_rect(center=rect.center))


def draw_home_pill_button(screen, rect, t, *, hovered=False):
    """Draw a compact clickable Home button in the phone status bar when nested."""
    fill = "#d0e2ca" if hovered else "#e5ece0"
    edge = "#5f8f70" if hovered else "#c2d0bc"
    pygame.draw.rect(screen, fill, rect, border_radius=9)
    pygame.draw.rect(screen, edge, rect, 1, border_radius=9)
    img = t.image("首頁", 11, INK)
    screen.blit(img, img.get_rect(center=rect.center))


def draw_home_indicator(screen, inner, *, clickable=False, hovered=False):
    """Draw the bottom home indicator bar and return its clickable hitbox when nested."""
    bar = pygame.Rect(inner.centerx - 44, inner.bottom - 9, 88, 4 if (clickable and hovered) else 3)
    color = "#3c8a65" if (clickable and hovered) else ("#7c9482" if clickable else "#9aa999")
    pygame.draw.rect(screen, color, bar, border_radius=2)
    return pygame.Rect(inner.centerx - 58, inner.bottom - 18, 116, 18) if clickable else None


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
                return True
            return False
        if button != 1:
            return False
        page, key = phone.path[-1]
        if self._close_btn is not None and self._close_btn.collidepoint(pos):
            self.blur_chat_input()
            phone.opened = False
            return True
        if ((self._home_btn is not None and self._home_btn.collidepoint(pos))
                or (self._home_bar is not None and self._home_bar.collidepoint(pos))):
            self.blur_chat_input()
            phone.go_home()
            return True
        if self._back_btn is not None and self._back_btn.collidepoint(pos):
            self.blur_chat_input()
            phone.back()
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
            return True

        if page == "chat_room" and phone.llm_enabled:
            if self._chat_send_btn is not None and self._chat_send_btn.collidepoint(pos):
                text = self.chat_field.text.strip()
                if text and not phone._room_busy(key):
                    self.chat_field.clear()
                    self.scroll_chat_to_bottom()
                    on_send_chat(key, text)
                return True
            if self._chat_input_rect is not None and self._chat_input_rect.inflate(16, 12).collidepoint(pos):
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

    def draw(self, screen, inner, phone, progress, type_helper, panel_fn, *, pulse_time=0.0, cursor_visible=True):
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
            self._draw_chat_list(screen, inner, phone, progress, type_helper, panel_fn)
        elif page == "chat_room":
            self._draw_chat_room(screen, inner, phone, progress, type_helper, panel_fn, pulse_time, cursor_visible)
        elif page == "email":
            self._draw_email_home(screen, inner, phone, progress, type_helper, panel_fn)
        elif page in ("mail_inbox", "mail_outbox"):
            self._draw_mail_list(screen, inner, phone, progress, type_helper, panel_fn, is_inbox=(page == "mail_inbox"))
        elif page in ("mail_reply", "mail_sent"):
            self._draw_mail_reader(screen, inner, phone, progress, type_helper, panel_fn, is_reply=(page == "mail_reply"))

    # ------------------------------------------------------------------
    # Shared Phone Top Bar & Avatar Helpers
    # ------------------------------------------------------------------
    def _draw_status_bar(self, screen, inner, progress, t, *, can_go_home=True):
        t.draw(screen, f"{progress.minutes % 1440 // 60:02}:{progress.minutes % 60:02}", (inner.x + 16, inner.y + 10), 13, INK)
        pygame.draw.rect(screen, "#122c28", (inner.centerx - 38, inner.y + 6, 76, 13), border_radius=7)
        close_btn = pygame.Rect(inner.right - 64, inner.y + 7, 52, 20)
        self._close_btn = close_btn
        draw_close_pill_button(screen, close_btn, t, hovered=self._is_hovered(close_btn))
        if can_go_home and close_btn.left - 46 >= inner.centerx + 40:
            home_btn = pygame.Rect(close_btn.left - 44, inner.y + 7, 40, 20)
            self._home_btn = home_btn
            draw_home_pill_button(screen, home_btn, t, hovered=self._is_hovered(home_btn))

    def _draw_avatar(self, screen, center, radius, char, bg_color, t, font_size=16):
        pygame.draw.circle(screen, bg_color, center, radius)
        img = t.image(char, font_size, "#ffffff")
        screen.blit(img, img.get_rect(center=center))

    def _draw_app_header(self, screen, inner, title, subtitle, t, *, avatar=None, accent=PANEL):
        bar = pygame.Rect(inner.x, inner.y + 28, inner.w, 54)
        pygame.draw.rect(screen, "#ffffff", bar)
        pygame.draw.line(screen, "#dde5dc", (bar.x, bar.bottom), (bar.right, bar.bottom), 1)
        back = pygame.Rect(bar.x + 10, bar.y + 10, 34, 34)
        self._back_btn = back
        draw_back_arrow_button(screen, back, hovered=self._is_hovered(back), bg="#eef3ec", border="#cbd8c9")

        x = back.right + 8
        if avatar is not None:
            ch, color = avatar
            self._draw_avatar(screen, (x + 16, bar.centery), 16, ch, color, t, 14)
            x += 40
        avail_w = max(80, bar.right - x - 14)
        t.draw(screen, t.fit(title, avail_w, 17), (x, bar.y + 7), 17, INK)
        if subtitle:
            t.draw(screen, t.fit(subtitle, avail_w, 12), (x, bar.y + 30), 12, accent)
        return bar.bottom

    def _draw_scrollbar(self, screen, track, offset, visible, total):
        if total <= visible or track.h < 14:
            return
        pygame.draw.rect(screen, "#d9e1d3", track, border_radius=3)
        thumb_h = max(18, round(track.h * visible / total))
        span = max(0, track.h - thumb_h)
        max_off = max(1, total - visible)
        thumb_y = track.y + round(span * max(0, min(offset, max_off)) / max_off)
        pygame.draw.rect(screen, "#7a9782", pygame.Rect(track.x, thumb_y, track.w, thumb_h), border_radius=3)

    # ------------------------------------------------------------------
    # Item 1: Modern Chat List & Chat Room with Bubbles + Inline Input
    # ------------------------------------------------------------------
    def _draw_chat_list(self, screen, inner, phone, progress, t, panel_fn):
        self._draw_status_bar(screen, inner, progress, t)
        top = self._draw_app_header(
            screen, inner, "訊息", "AI 自由對話已啟用" if phone.llm_enabled else "校園聯絡人", t,
            accent="#1f7a54" if phone.llm_enabled else MUTED,
        )
        view = phone.view()
        rooms = ("roommates", "senior", "family", "campus_group")
        y = top + 10
        row_h = 74
        for idx, (option, room_id) in enumerate(zip(view.options, rooms)):
            _, icon_ch, color, role_sub = ROOM_META[room_id]
            card = pygame.Rect(inner.x + 12, y + idx * (row_h + 8), inner.w - 24, row_h)
            self._option_hitboxes.append((card, idx))
            selected = idx == phone.index
            hovered = self._is_hovered(card)
            bg = "#d4ead9" if selected else ("#f6f8f4" if hovered else "#ffffff")
            border = "#3c8a65" if selected else ("#cdd8cc" if hovered else "#e1e8df")
            panel_fn(screen, card, bg, border, 14)
            self._draw_avatar(screen, (card.x + 30, card.centery), 21, icon_ch, color, t, 17)
            tx = card.x + 62
            tw = max(80, card.right - tx - 14)
            t.draw(screen, t.fit(option.label, tw - 48, 16), (tx, card.y + 10), 16, INK)
            if phone._room_busy(room_id):
                badge = t.image("輸入中…", 11, "#1f7a54")
                screen.blit(badge, badge.get_rect(topright=(card.right - 12, card.y + 12)))
            else:
                t.draw(screen, t.fit(role_sub, tw, 11), (tx, card.y + 31), 11, "#7b9183")
            t.draw(screen, t.fit(option.detail, tw, 13), (tx, card.y + 49), 13, "#415e50")

        footer = "W/S 或點擊選擇 · 空白/Enter 確認 · A/Esc 返回"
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
                bh = len(lines) * 17 + 12
                blocks.append(("system", speaker, lines, bh, 0))
            elif speaker == "我":
                lines = t.wrap(body, max_bubble_w - 22, 14)
                bw = min(max_bubble_w, max([44, *(font_body.size(ln)[0] + 22 for ln in lines)]))
                bh = len(lines) * line_h + 14
                blocks.append(("me", speaker, lines, bh, bw))
            else:
                lines = t.wrap(body, max_bubble_w - 22, 14)
                bw = min(max_bubble_w, max([44, *(font_body.size(ln)[0] + 22 for ln in lines)]))
                name_h = 16 if is_group else 0
                bh = len(lines) * line_h + 14 + name_h
                blocks.append(("other", speaker, lines, bh, bw))
        if busy:
            blocks.append(("typing", "", [], 34, 68))
        return blocks

    def _draw_chat_room(self, screen, inner, phone, progress, t, panel_fn, pulse_time, cursor_visible):
        _, room = phone.path[-1]
        self._draw_status_bar(screen, inner, progress, t)
        title, icon_ch, color, subtitle = ROOM_META.get(room, (room, "訊", PANEL, ""))
        busy = phone._room_busy(room)
        top = self._draw_app_header(
            screen, inner, title,
            "對方正在輸入中…" if busy else subtitle,
            t, avatar=(icon_ch, color),
            accent="#1f7a54" if busy else MUTED,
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
        stream_rect = pygame.Rect(inner.x, top, inner.w, max(120, inner.bottom - bottom_panel_h - top))
        self._chat_stream_rect = stream_rect
        pygame.draw.rect(screen, "#eaf0ea", stream_rect)

        # Render chat bubbles inside stream_rect
        messages = progress.english.messages if room == "family" else progress.chats.messages[room]
        sig = (len(messages), bool(busy))
        if self._chat_last_counts.get(room) != sig:
            self._chat_last_counts[room] = sig
            self.scroll_chat_to_bottom()
        max_bubble_w = max(120, int((stream_rect.w - 58) * 0.80))
        blocks = self._measure_bubble_blocks(messages, room, max_bubble_w, t, busy)
        gap = 10
        total_h = sum(b[3] for b in blocks) + max(0, len(blocks) - 1) * gap + 24
        self._chat_max_scroll = max(0, total_h - stream_rect.h)
        if self.chat_scroll_px > self._chat_max_scroll:
            self.chat_scroll_px = self._chat_max_scroll
        self.chat_scroll_px = max(0, self.chat_scroll_px)

        old_clip = screen.get_clip()
        screen.set_clip(stream_rect.clip(old_clip))
        cur_y = stream_rect.y + 12 - self.chat_scroll_px
        font_body = t.font(14)
        line_h = font_body.get_linesize() + 3
        is_group = room in ("roommates", "campus_group")

        for kind, speaker, lines, bh, bw in blocks:
            if cur_y + bh >= stream_rect.y - 10 and cur_y <= stream_rect.bottom + 10:
                if kind == "system":
                    pill_w = min(stream_rect.w - 28, max(120, max((t.font(12).size(ln)[0] for ln in lines), default=80) + 22))
                    pill = pygame.Rect(stream_rect.centerx - pill_w // 2, cur_y, pill_w, bh)
                    panel_fn(screen, pill, "#d7e1d7", None, 10)
                    for li, ln in enumerate(lines):
                        img = t.image(ln, 12, "#466053")
                        screen.blit(img, img.get_rect(midtop=(pill.centerx, pill.y + 6 + li * 17)))
                elif kind == "me":
                    bubble = pygame.Rect(stream_rect.right - 14 - bw, cur_y, bw, bh)
                    panel_fn(screen, bubble, "#247353", None, 14)
                    for li, ln in enumerate(lines):
                        t.draw(screen, ln, (bubble.x + 11, bubble.y + 7 + li * line_h), 14, "#ffffff")
                elif kind == "typing":
                    av_ch, av_col = (icon_ch, color)
                    self._draw_avatar(screen, (stream_rect.x + 22, cur_y + 17), 13, av_ch, av_col, t, 11)
                    bubble = pygame.Rect(stream_rect.x + 42, cur_y, bw, bh)
                    panel_fn(screen, bubble, "#ffffff", "#d5dfd6", 14)
                    for di in range(3):
                        bob = round(math.sin(pulse_time * 6.0 - di * 0.9) * 3)
                        pygame.draw.circle(screen, "#6d8b7b", (bubble.x + 18 + di * 15, bubble.centery + bob), 3)
                else:
                    av_ch, av_col = SPEAKER_AVATARS.get(speaker, (icon_ch, color))
                    self._draw_avatar(screen, (stream_rect.x + 22, cur_y + 16), 13, av_ch, av_col, t, 11)
                    bx = stream_rect.x + 42
                    by = cur_y
                    if is_group:
                        t.draw(screen, speaker, (bx + 2, by), 11, "#557161")
                        by += 16
                    b_height = bh - (16 if is_group else 0)
                    bubble = pygame.Rect(bx, by, bw, b_height)
                    panel_fn(screen, bubble, "#ffffff", "#d5dfd6", 14)
                    for li, ln in enumerate(lines):
                        t.draw(screen, ln, (bubble.x + 11, bubble.y + 7 + li * line_h), 14, INK)
            cur_y += bh + gap

        screen.set_clip(old_clip)
        if self._chat_max_scroll > 0:
            track = pygame.Rect(stream_rect.right - 6, stream_rect.y + 6, 4, stream_rect.h - 12)
            self._chat_scrollbar_rect = track
            self._draw_scrollbar(screen, track, self.chat_scroll_px, stream_rect.h, total_h)

        # Draw bottom control deck
        deck = pygame.Rect(inner.x, stream_rect.bottom, inner.w, inner.bottom - stream_rect.bottom)
        pygame.draw.rect(screen, "#f7f9f5", deck)
        pygame.draw.line(screen, "#d9e3da", (deck.x, deck.y), (deck.right, deck.y), 1)

        y_ptr = deck.y + 6
        if shown_quicks:
            self._chat_quick_deck_rect = pygame.Rect(inner.x, deck.y, inner.w, quick_h)
            for offset_i, opt in enumerate(shown_quicks):
                real_idx = quick_start_idx + quick_offset + offset_i
                selected = (not self.chat_input_focused) and (real_idx == phone.index)
                chip = pygame.Rect(inner.x + 12, y_ptr, inner.w - 24, quick_item_h)
                self._option_hitboxes.append((chip, real_idx))
                hovered = self._is_hovered(chip)
                bg = "#cfe5d5" if selected else ("#f5f7f3" if hovered else "#eef3ec")
                border = "#3c8a65" if selected else ("#ccd7ce" if hovered else "#d8e2d8")
                panel_fn(screen, chip, bg, border, 16 if llm_mode else 10)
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
            border_col = "#1f7a54" if self.chat_input_focused else ("#589c78" if is_selected_unfocused else "#c5d3c8")
            panel_fn(screen, input_box, "#ffffff", border_col, 18)

            inner_input = input_box.inflate(-20, -10)
            input_font = t.font(14)
            self._chat_input_rect = inner_input
            self._chat_input_font = input_font
            placeholder = "等待對方回覆…" if busy else ("輸入訊息… (Enter 送出)" if self.chat_input_focused else "點此或按空白鍵輸入訊息…")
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
            send_bg = ("#176343" if self._is_hovered(send_btn) else "#1f7a54") if can_send else "#b7c9be"
            panel_fn(screen, send_btn, send_bg, None, 16)
            s_img = t.image("送出", 13, "#ffffff")
            screen.blit(s_img, s_img.get_rect(center=send_btn.center))

        if llm_mode and self.chat_input_focused:
            footer = "Enter 送出 · Shift+Enter 換行 · Esc 離開輸入"
        elif llm_mode:
            footer = "空白/Enter 確認 · W/S 選快捷 · A/Esc 返回"
        else:
            footer = "滾輪捲動 · W/S 選擇 · 空白/Enter 送出 · A/Esc 返回"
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
            screen, inner, "NTHU Mail",
            f"{unread} 封未讀回信" if unread else "中文課加簽往來信箱",
            t, avatar=("郵", "#c85a44"), accent="#c85a44" if unread else MUTED,
        )

        view = phone.view()
        y = top + 12
        # Status summary card: show prerequisite guidance before attending first class
        enrollment_ready = "enrollment" in progress.started
        summary_text = view.body if not enrollment_ready else enrollment.objective()
        show_chips = phone.llm_enabled and enrollment_ready and not enrollment.consent
        summary_lines = t.wrap(summary_text, max(100, inner.w - 48), 13)
        text_h = max(38, len(summary_lines) * 20)
        summary = pygame.Rect(inner.x + 12, y, inner.w - 24, text_h + (42 if show_chips else 18))
        panel_fn(screen, summary, "#ffffff", "#dde5dc", 12)
        t.paragraph(screen, summary_text, pygame.Rect(summary.x + 12, summary.y + 9, summary.w - 24, text_h + 6), 13, INK)

        if show_chips:
            # Show cumulative 5-field progress chips
            all_items = ("年級", "科系", "學號", "姓名", "理由")
            cx = summary.x + 12
            cy = summary.bottom - 26
            provided = getattr(enrollment, "provided_info", set())
            for item in all_items:
                done = item in provided
                txt = item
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
        row_h = 52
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
            is_compose = opt.icon in ("寫", "郵") and "撰寫" in opt.label
            if is_compose:
                bg = "#1f6f4e" if (selected or hovered) else "#2a805c"
                border = "#144d36" if (selected or hovered) else None
                panel_fn(screen, card, bg, border, 12)
                t.draw(screen, t.fit("＋ " + opt.label, card.w - 24, 15), (card.x + 14, card.y + 8), 15, "#ffffff")
                t.draw(screen, t.fit(opt.detail, card.w - 24, 11), (card.x + 14, card.y + 30), 11, "#d9f0e4")
            else:
                bg = "#d4ead9" if selected else ("#f6f8f4" if hovered else "#ffffff")
                border = "#3c8a65" if selected else ("#cdd8cc" if hovered else "#dfe6dd")
                panel_fn(screen, card, bg, border, 12)
                t.draw(screen, t.fit(opt.label, card.w - 24, 15), (card.x + 14, card.y + 8), 15, INK)
                t.draw(screen, t.fit(opt.detail, card.w - 24, 12), (card.x + 14, card.y + 30), 12, MUTED)

        if overflow:
            self._list_visible_count = max_visible
            self._list_hidden_above = start
            self._list_hidden_below = len(options) - end
            track = pygame.Rect(inner.right - 14, y, 5, max(14, inner.bottom - 34 - list_indicator_h - y))
            self._list_scrollbar_rect = track
            self._draw_scrollbar(screen, track, start, max_visible, len(options))
            badge = pygame.Rect(inner.x + 12, inner.bottom - 54, inner.w - 24, 20)
            self._list_overflow_badge = badge
            b_bg = "#d2e2ca" if self._is_hovered(badge) else "#dfe8d8"
            panel_fn(screen, badge, b_bg, "#b2c7a7", 6)
            if self._list_hidden_above and self._list_hidden_below:
                cue = f"▲ 上方 {self._list_hidden_above} 項 · ▼ 下方還有 {self._list_hidden_below} 項 ({phone.index + 1}/{len(options)})"
            elif self._list_hidden_below:
                cue = f"▼ 下方還有 {self._list_hidden_below} 項 · 滾輪 / 點擊往下 ({phone.index + 1}/{len(options)})"
            else:
                cue = f"▲ 上方還有 {self._list_hidden_above} 項 · 滾輪 / 點擊往上 ({phone.index + 1}/{len(options)})"
            cue_img = t.image(t.fit(cue, badge.w - 14, 11), 11, "#294d3f")
            screen.blit(cue_img, cue_img.get_rect(center=badge.center))

        t.draw(screen, t.fit("W/S 或點擊選擇 · 空白/Enter 確認 · A/Esc 返回", inner.w - 32, 12), (inner.x + 16, inner.bottom - 30), 12, MUTED)
        self._home_bar = draw_home_indicator(
            screen, inner, clickable=True,
            hovered=self._is_hovered(pygame.Rect(inner.centerx - 58, inner.bottom - 18, 116, 18)),
        )

    def _draw_mail_list(self, screen, inner, phone, progress, t, panel_fn, *, is_inbox):
        self._draw_status_bar(screen, inner, progress, t)
        title = "收件匣 · 教授回覆" if is_inbox else "寄件備份"
        top = self._draw_app_header(
            screen, inner, title, TEACHER, t,
            avatar=("收" if is_inbox else "寄", "#c85a44" if is_inbox else "#3d7a64"),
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
                bg = "#d4ead9" if selected else ("#f6f8f4" if hovered else "#ffffff")
                border = "#3c8a65" if selected else ("#cdd8cc" if hovered else "#e1e8df")
                panel_fn(screen, card, bg, border, 12)
                if is_inbox:
                    verdict = getattr(record, "verdict", "") or ("approved" if record.approved else "incomplete")
                    av_col = "#1f7a54" if verdict == "approved" else ("#b84234" if verdict == "impolite" else "#c4842d")
                    self._draw_avatar(screen, (card.x + 26, card.centery), 17, "教", av_col, t, 14)
                    if not record.read:
                        pygame.draw.circle(screen, "#d14d3a", (card.right - 14, card.y + 16), 5)
                    tx = card.x + 52
                    tw = max(80, card.right - tx - 24)
                    subject_line = (
                        "Re: 中文課加簽 — 同意加簽" if verdict == "approved"
                        else "Re: 中文課加簽" if verdict == "impolite"
                        else "Re: 中文課加簽 — 請補充資訊"
                    )
                    ts = f"第{record.time // 1440 + 1}天 {record.time % 1440 // 60:02}:{record.time % 60:02}"
                    t.draw(screen, t.fit(TEACHER, tw - 66, 13), (tx, card.y + 8), 13, INK)
                    ts_img = t.image(ts, 11, MUTED)
                    screen.blit(ts_img, ts_img.get_rect(topright=(card.right - 24, card.y + 9)))
                    t.draw(screen, t.fit(subject_line, tw, 14), (tx, card.y + 27), 14, av_col)
                    snippet = record.body.replace("\n", " ")
                    t.draw(screen, t.fit(snippet, tw, 12), (tx, card.y + 49), 12, MUTED)
                else:
                    self._draw_avatar(screen, (card.x + 26, card.centery), 17, "我", "#2f7a5c", t, 14)
                    tx = card.x + 52
                    tw = max(80, card.right - tx - 14)
                    ts = f"第{record.time // 1440 + 1}天 {record.time % 1440 // 60:02}:{record.time % 60:02}"
                    t.draw(screen, t.fit(f"寄給：{TEACHER}", tw - 66, 13), (tx, card.y + 8), 13, INK)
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
                self._draw_scrollbar(screen, track, start, max_visible, len(items))
                badge = pygame.Rect(inner.x + 12, inner.bottom - 54, inner.w - 24, 20)
                self._list_overflow_badge = badge
                b_bg = "#d2e2ca" if self._is_hovered(badge) else "#dfe8d8"
                panel_fn(screen, badge, b_bg, "#b2c7a7", 6)
                if self._list_hidden_above and self._list_hidden_below:
                    cue = f"▲ 上方 {self._list_hidden_above} 封 · ▼ 下方還有 {self._list_hidden_below} 封 ({phone.index + 1}/{len(items)})"
                elif self._list_hidden_below:
                    cue = f"▼ 下方還有 {self._list_hidden_below} 封 · 滾輪 / 點擊往下 ({phone.index + 1}/{len(items)})"
                else:
                    cue = f"▲ 上方還有 {self._list_hidden_above} 封 · 滾輪 / 點擊往上 ({phone.index + 1}/{len(items)})"
                cue_img = t.image(t.fit(cue, badge.w - 14, 11), 11, "#294d3f")
                screen.blit(cue_img, cue_img.get_rect(center=badge.center))

        t.draw(screen, t.fit("W/S 或點擊閱讀 · 空白/Enter 確認 · A/Esc 返回", inner.w - 32, 12), (inner.x + 16, inner.bottom - 30), 12, MUTED)
        self._home_bar = draw_home_indicator(
            screen, inner, clickable=True,
            hovered=self._is_hovered(pygame.Rect(inner.centerx - 58, inner.bottom - 18, 116, 18)),
        )

    def _draw_mail_reader(self, screen, inner, phone, progress, t, panel_fn, *, is_reply):
        _, index = phone.path[-1]
        self._draw_status_bar(screen, inner, progress, t)
        enrollment = progress.enrollment
        view = phone.view()

        if is_reply:
            reply = enrollment.replies[index]
            verdict = getattr(reply, "verdict", "") or ("approved" if reply.approved else "incomplete")
            badge_label, badge_bg, badge_fg = {
                "approved": ("已同意加簽", "#d8efe0", "#1d6b4b"),
                "impolite": ("態度遭拒", "#fbe2de", "#a83226"),
                "incomplete": ("需補充資訊", "#fdf0d5", "#945f12"),
            }.get(verdict, ("回信", "#e7ece6", INK))
            sender = f"{TEACHER} <chinese@nthu.edu.tw>"
            recipient = PROTAGONIST.email_sender
            ts = f"第 {reply.time // 1440 + 1} 天 {reply.time % 1440 // 60:02}:{reply.time % 60:02}"
            subject = "Re: 中文課加簽申請"
            body_text = reply.body
            top = self._draw_app_header(screen, inner, "閱讀郵件", "收件匣", t)
        else:
            sent = enrollment.sent[index]
            badge_label, badge_bg, badge_fg = ("已寄出", "#e4efe8", "#235c47")
            sender = PROTAGONIST.email_sender
            recipient = f"{TEACHER} <chinese@nthu.edu.tw>"
            ts = f"第 {sent.time // 1440 + 1} 天 {sent.time % 1440 // 60:02}:{sent.time % 60:02}"
            subject = sent.draft.text("subject")
            body_text = sent.draft.free_body.strip() if sent.draft.is_freeform else sent.draft.render()
            top = self._draw_app_header(screen, inner, "已寄出的郵件", "寄件備份", t)

        options = view.options
        btn_h = 40
        actions_h = (len(options) * (btn_h + 6) + 10) if options else 0
        card = pygame.Rect(inner.x + 10, top + 8, inner.w - 20, max(140, inner.bottom - 36 - actions_h - (top + 8)))
        panel_fn(screen, card, "#ffffff", "#dde5dc", 12)

        # Subject + verdict pill
        bw = t.font(11).size(badge_label)[0] + 16
        badge_rect = pygame.Rect(card.right - 12 - bw, card.y + 10, bw, 22)
        panel_fn(screen, badge_rect, badge_bg, None, 11)
        b_img = t.image(badge_label, 11, badge_fg)
        screen.blit(b_img, b_img.get_rect(center=badge_rect.center))
        t.draw(screen, t.fit(subject, card.w - bw - 32, 16), (card.x + 12, card.y + 10), 16, INK)

        # Sender metadata block
        meta_y = card.y + 38
        t.draw(screen, t.fit(f"寄件者：{sender}", card.w - 24, 12), (card.x + 12, meta_y), 12, "#355447")
        t.draw(screen, t.fit(f"收件者：{recipient}  ·  {ts}", card.w - 24, 11), (card.x + 12, meta_y + 18), 11, MUTED)
        div_y = meta_y + 40
        pygame.draw.line(screen, "#e4ebe3", (card.x + 12, div_y), (card.right - 12, div_y), 1)

        # Scrollable email body
        body_rect = pygame.Rect(card.x + 12, div_y + 10, card.w - 24, max(40, card.bottom - (div_y + 18)))
        self._email_body_rect = body_rect
        lines = t.wrap(body_text, body_rect.w - 8, 15)
        line_h = 22
        total_h = len(lines) * line_h
        self._email_max_scroll = max(0, total_h - body_rect.h)
        self._email_scroll_px = max(0, min(self._email_max_scroll, self._email_scroll_px))

        old_clip = screen.get_clip()
        screen.set_clip(body_rect.clip(old_clip))
        for li, ln in enumerate(lines):
            ly = body_rect.y + li * line_h - self._email_scroll_px
            if ly + line_h >= body_rect.y and ly <= body_rect.bottom:
                t.draw(screen, ln, (body_rect.x, ly), 15, INK)
        screen.set_clip(old_clip)
        if self._email_max_scroll > 0:
            track = pygame.Rect(body_rect.right - 4, body_rect.y, 4, body_rect.h)
            self._email_scrollbar_rect = track
            self._draw_scrollbar(screen, track, self._email_scroll_px, body_rect.h, total_h)

        # Action buttons below card
        if options:
            ay = card.bottom + 8
            for idx, opt in enumerate(options):
                btn = pygame.Rect(inner.x + 12, ay + idx * (btn_h + 6), inner.w - 24, btn_h)
                self._option_hitboxes.append((btn, idx))
                selected = idx == phone.index
                hovered = self._is_hovered(btn)
                bg = "#cfe5d5" if selected else ("#f3f5ec" if hovered else "#e9ecdf")
                border = "#3c8a65" if selected else ("#ccd7ce" if hovered else "#d8e2d8")
                panel_fn(screen, btn, bg, border, 10)
                img = t.image(t.fit(opt.label, btn.w - 24, 14), 14, INK)
                screen.blit(img, img.get_rect(center=btn.center))

        t.draw(screen, t.fit("滾輪捲文 · 空白/Enter 確認 · A/Esc 返回", inner.w - 32, 12), (inner.x + 16, inner.bottom - 30), 12, MUTED)
        self._home_bar = draw_home_indicator(
            screen, inner, clickable=True,
            hovered=self._is_hovered(pygame.Rect(inner.centerx - 58, inner.bottom - 18, 116, 18)),
        )
