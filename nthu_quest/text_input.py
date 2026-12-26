"""Rich single/multi-line text editor widget with cursor, selection, clipboard, and IME support,
and a plain field for typed numbers."""
from dataclasses import dataclass
import sys

import pygame

DIGIT_KEYS = {getattr(pygame, f"{prefix}{digit}"): str(digit) for prefix in ("K_", "K_KP") for digit in range(10)}


_last_ime_rect = None
_ime_scale = 1.0


def set_ime_scale(scale):
    """Set the active UI-to-window scale factor for IME candidate window anchoring."""
    global _ime_scale
    _ime_scale = max(0.25, float(scale))


def reset_ime_rect_cache():
    global _last_ime_rect
    _last_ime_rect = None


def set_ime_input_rect(caret_rect):
    """Update SDL/Windows IME anchor rect only when it actually moves (avoids candidate flicker)."""
    global _last_ime_rect
    if caret_rect is None:
        return
    s = _ime_scale
    # Give a small vertical pad so Windows places the candidate box neatly below the caret.
    anchor = (
        round(caret_rect.x * s),
        round(caret_rect.y * s),
        max(2, round(caret_rect.w * s)),
        max(18, round((caret_rect.h + 4) * s)),
    )
    if anchor == _last_ime_rect:
        return
    _last_ime_rect = anchor
    try:
        pygame.key.set_text_input_rect(pygame.Rect(*anchor))
    except Exception:
        pass


def read_windows_ime_composition():
    """Query Win32 IMM32 for full untruncated composition text & cursor index.

    Bypasses SDL2's 32-byte (~10 Chinese chars) SDL_TEXTEDITING buffer limit on Windows.
    Returns (text, cursor_pos) or (None, None) when unavailable.
    """
    if sys.platform != "win32":
        return None, None
    try:
        if pygame.display.get_driver() == "dummy":
            return None, None
        wm = pygame.display.get_wm_info()
        hwnd = wm.get("window") if isinstance(wm, dict) else None
        if not hwnd:
            return None, None
        import ctypes
        import ctypes.wintypes as wintypes

        GCS_COMPSTR = 0x0008
        GCS_CURSORPOS = 0x0080
        imm32 = ctypes.windll.imm32
        imm32.ImmGetContext.argtypes = [wintypes.HWND]
        imm32.ImmGetContext.restype = ctypes.c_void_p
        imm32.ImmReleaseContext.argtypes = [wintypes.HWND, ctypes.c_void_p]
        imm32.ImmReleaseContext.restype = wintypes.BOOL
        imm32.ImmGetCompositionStringW.argtypes = [ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
        imm32.ImmGetCompositionStringW.restype = ctypes.c_long

        himc = imm32.ImmGetContext(hwnd)
        if not himc:
            return None, None
        try:
            byte_len = imm32.ImmGetCompositionStringW(himc, GCS_COMPSTR, None, 0)
            if byte_len <= 0:
                return "", 0
            buf = ctypes.create_string_buffer(byte_len)
            got = imm32.ImmGetCompositionStringW(himc, GCS_COMPSTR, buf, byte_len)
            if got <= 0:
                return "", 0
            text = buf.raw[:got].decode("utf-16-le", errors="ignore")
            cursor_pos = imm32.ImmGetCompositionStringW(himc, GCS_CURSORPOS, None, 0)
            if cursor_pos < 0:
                cursor_pos = len(text)
            else:
                cursor_pos = max(0, min(len(text), int(cursor_pos & 0xFFFF)))
            return text, cursor_pos
        finally:
            imm32.ImmReleaseContext(hwnd, himc)
    except Exception:
        return None, None


def read_clipboard_text():
    """Read plain Unicode text from the OS clipboard (Windows ctypes, fallback pygame.scrap)."""
    if sys.platform == "win32":
        try:
            import ctypes
            CF_UNICODETEXT = 13
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32
            user32.OpenClipboard.argtypes = [ctypes.c_void_p]
            user32.OpenClipboard.restype = ctypes.c_int
            user32.GetClipboardData.argtypes = [ctypes.c_uint]
            user32.GetClipboardData.restype = ctypes.c_void_p
            user32.CloseClipboard.argtypes = []
            kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
            kernel32.GlobalLock.restype = ctypes.c_void_p
            kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
            if not user32.OpenClipboard(None):
                return ""
            try:
                handle = user32.GetClipboardData(CF_UNICODETEXT)
                if not handle:
                    return ""
                ptr = kernel32.GlobalLock(handle)
                if not ptr:
                    return ""
                try:
                    return ctypes.wstring_at(ptr)
                finally:
                    kernel32.GlobalUnlock(handle)
            finally:
                user32.CloseClipboard()
        except Exception:
            return ""
    try:
        if hasattr(pygame, "scrap"):
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            raw = pygame.scrap.get(pygame.SCRAP_TEXT)
            if raw:
                return raw.decode("utf-8", errors="ignore").replace("\x00", "")
    except Exception:
        pass
    return ""


def write_clipboard_text(text):
    """Write plain Unicode text to the OS clipboard."""
    value = str(text or "")
    if sys.platform == "win32":
        try:
            import ctypes
            CF_UNICODETEXT = 13
            GMEM_MOVEABLE = 0x0002
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32
            user32.OpenClipboard.argtypes = [ctypes.c_void_p]
            user32.OpenClipboard.restype = ctypes.c_int
            user32.EmptyClipboard.argtypes = []
            user32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
            user32.SetClipboardData.restype = ctypes.c_void_p
            user32.CloseClipboard.argtypes = []
            kernel32.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
            kernel32.GlobalAlloc.restype = ctypes.c_void_p
            kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
            kernel32.GlobalLock.restype = ctypes.c_void_p
            kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
            kernel32.GlobalFree.argtypes = [ctypes.c_void_p]

            encoded = (value + "\x00").encode("utf-16-le")
            hmem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(encoded))
            if not hmem:
                return False
            ptr = kernel32.GlobalLock(hmem)
            if not ptr:
                kernel32.GlobalFree(hmem)
                return False
            ctypes.memmove(ptr, encoded, len(encoded))
            kernel32.GlobalUnlock(hmem)
            if not user32.OpenClipboard(None):
                kernel32.GlobalFree(hmem)
                return False
            try:
                user32.EmptyClipboard()
                if not user32.SetClipboardData(CF_UNICODETEXT, hmem):
                    kernel32.GlobalFree(hmem)
                    return False
                return True
            finally:
                user32.CloseClipboard()
        except Exception:
            return False
    try:
        if hasattr(pygame, "scrap"):
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            pygame.scrap.put(pygame.SCRAP_TEXT, value.encode("utf-8"))
            return True
    except Exception:
        pass
    return False


@dataclass(frozen=True)
class VisualLine:
    start: int
    end: int
    text: str
    ends_with_newline: bool = False


@dataclass
class DigitField:
    """A number of fixed length, read from the keys themselves: an input method
    in Chinese mode would turn the digit row into phonetic symbols."""
    label: str
    length: int
    text: str = ""
    rejected: bool = False  # The next digit replaces a number that turned out to be wrong.

    @property
    def complete(self):
        return len(self.text) == self.length

    def handle_key(self, key):
        if key == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
        elif key == pygame.K_DELETE:
            self.text = ""
        elif key in DIGIT_KEYS and self.rejected:
            self.text = DIGIT_KEYS[key]
        elif key in DIGIT_KEYS and not self.complete:
            self.text += DIGIT_KEYS[key]
        else:
            return
        self.rejected = False


class TextField:
    """Single- or multi-line text buffer supporting cursor, selection, clipboard, mouse, and IME."""

    def __init__(self, text="", *, multiline=False, max_length=800, strip_newlines=True, allow_whitespace=True):
        self.text = str(text or "")
        self.cursor = len(self.text)
        self.anchor = len(self.text)
        self.composition = ""
        self.composition_start = 0
        self.composition_length = 0
        self.multiline = multiline
        self.max_length = max_length
        self.strip_newlines = strip_newlines
        self.allow_whitespace = allow_whitespace
        self.scroll_y = 0
        self.scroll_x = 0
        self.dragging = False
        self._last_rect = None
        self._last_font = None

    @property
    def has_selection(self):
        return self.cursor != self.anchor

    @property
    def selection_range(self):
        return (min(self.cursor, self.anchor), max(self.cursor, self.anchor))

    @property
    def selected_text(self):
        start, end = self.selection_range
        return self.text[start:end]

    def _clamp(self, pos):
        return max(0, min(len(self.text), int(pos)))

    def select_all(self):
        self.anchor = 0
        self.cursor = len(self.text)
        self.composition = ""

    def clear_selection(self):
        self.anchor = self.cursor

    def delete_selection(self):
        if not self.has_selection:
            return False
        start, end = self.selection_range
        self.text = self.text[:start] + self.text[end:]
        self.cursor = self.anchor = start
        return True

    def insert(self, value):
        if not value:
            return
        chunk = str(value).replace("\r\n", "\n").replace("\r", "\n")
        if not self.allow_whitespace:
            chunk = "".join(ch for ch in chunk if not ch.isspace())
        elif not self.multiline and self.strip_newlines:
            chunk = chunk.replace("\n", " ")
        if not chunk:
            return
        self.delete_selection()
        remaining = max(0, self.max_length - len(self.text))
        if remaining <= 0:
            self.composition = ""
            return
        piece = chunk[:remaining]
        self.text = self.text[:self.cursor] + piece + self.text[self.cursor:]
        self.cursor += len(piece)
        self.anchor = self.cursor
        self.composition = ""
        self.composition_start = 0
        self.composition_length = 0

    def backspace(self):
        if self.composition:
            self.composition = self.composition[:-1]
            return
        if self.delete_selection():
            return
        if self.cursor > 0:
            self.text = self.text[:self.cursor - 1] + self.text[self.cursor:]
            self.cursor -= 1
            self.anchor = self.cursor

    def delete_forward(self):
        if self.composition:
            return
        if self.delete_selection():
            return
        if self.cursor < len(self.text):
            self.text = self.text[:self.cursor] + self.text[self.cursor + 1:]
            self.anchor = self.cursor

    def clear(self):
        self.text = ""
        self.cursor = 0
        self.anchor = 0
        self.composition = ""
        self.composition_start = 0
        self.composition_length = 0
        self.scroll_y = 0
        self.scroll_x = 0

    def move_left(self, select=False):
        if not select and self.has_selection:
            self.cursor = self.anchor = self.selection_range[0]
            return
        self.cursor = self._clamp(self.cursor - 1)
        if not select:
            self.anchor = self.cursor

    def move_right(self, select=False):
        if not select and self.has_selection:
            self.cursor = self.anchor = self.selection_range[1]
            return
        self.cursor = self._clamp(self.cursor + 1)
        if not select:
            self.anchor = self.cursor

    def move_home(self, select=False):
        if self.multiline:
            nl = self.text.rfind("\n", 0, self.cursor)
            self.cursor = 0 if nl < 0 else nl + 1
        else:
            self.cursor = 0
        if not select:
            self.anchor = self.cursor

    def move_end(self, select=False):
        if self.multiline:
            nl = self.text.find("\n", self.cursor)
            self.cursor = len(self.text) if nl < 0 else nl
        else:
            self.cursor = len(self.text)
        if not select:
            self.anchor = self.cursor

    def copy(self):
        if not self.has_selection:
            return ""
        selected = self.selected_text
        write_clipboard_text(selected)
        return selected

    def cut(self):
        if not self.has_selection:
            return ""
        selected = self.selected_text
        write_clipboard_text(selected)
        self.delete_selection()
        return selected

    def paste(self):
        pasted = read_clipboard_text()
        if not pasted:
            return False
        if not self.allow_whitespace:
            pasted = pasted.strip()
        self.insert(pasted)
        return True

    def set_composition(self, text, start=0, length=0):
        self.composition = str(text or "")
        if not self.composition:
            self.composition_start = 0
            self.composition_length = 0
        else:
            self.composition_start = max(0, min(len(self.composition), int(start or 0)))
            max_len = len(self.composition) - self.composition_start
            self.composition_length = max(0, min(max_len, int(length or 0)))

    def handle_edit_key(self, key, mod=0):
        """Handle standard editing keys (arrows, selection, Home/End, Backspace/Del, Ctrl+A/C/X/V).

        Returns True if the key was handled.
        """
        if self.composition:
            # While the OS IME is actively composing/selecting candidates, let OS handle navigation/Enter.
            return key in (
                pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_BACKSPACE, pygame.K_ESCAPE,
                pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
            )
        ctrl = bool(mod & pygame.KMOD_CTRL)
        shift = bool(mod & pygame.KMOD_SHIFT)
        if ctrl and key == pygame.K_a:
            self.select_all()
            return True
        if ctrl and key == pygame.K_c:
            self.copy()
            return True
        if ctrl and key == pygame.K_x:
            self.cut()
            return True
        if ctrl and key == pygame.K_v:
            self.paste()
            return True
        if ctrl and key == pygame.K_u:
            self.clear()
            return True
        if key == pygame.K_BACKSPACE:
            if ctrl:
                self.clear()
            else:
                self.backspace()
            return True
        if key == pygame.K_DELETE:
            self.delete_forward()
            return True
        if key == pygame.K_LEFT:
            self.move_left(select=shift)
            return True
        if key == pygame.K_RIGHT:
            self.move_right(select=shift)
            return True
        if key == pygame.K_HOME:
            self.move_home(select=shift)
            return True
        if key == pygame.K_END:
            self.move_end(select=shift)
            return True
        if self.multiline and key in (pygame.K_UP, pygame.K_DOWN):
            delta = -1 if key == pygame.K_UP else 1
            self.move_vertical(delta, select=shift)
            return True
        return False

    def _composed_string_and_bounds(self):
        """Return (display_str, comp_start_idx, comp_end_idx, caret_display_idx)."""
        c_start = self.cursor
        if self.composition:
            display = self.text[:c_start] + self.composition + self.text[c_start:]
            c_end = c_start + len(self.composition)
            caret_idx = c_start + max(0, min(len(self.composition), self.composition_start))
            return display, c_start, c_end, caret_idx
        return self.text, c_start, c_start, c_start

    def _map_text_to_display_idx(self, text_idx):
        if not self.composition:
            return text_idx
        if text_idx <= self.cursor:
            return text_idx
        return text_idx + len(self.composition)

    def wrap_visual_lines(self, font, max_width, text=None):
        """Wrap text into VisualLine records preserving exact indices.

        Chinese breaks between any two characters. A Latin word or a number stays in one piece
        unless it fills a line of its own, and a space at the end of a line may stick out."""
        def in_word(char):
            return char.isascii() and not char.isspace()

        source = self.text if text is None else text
        width = max(24, int(max_width))
        lines = []
        idx = 0
        total = len(source)
        if total == 0:
            return [VisualLine(0, 0, "", False)]
        while idx <= total:
            nl = source.find("\n", idx)
            para_end = total if nl < 0 else nl
            has_nl = nl >= 0
            if para_end == idx:
                lines.append(VisualLine(idx, idx, "", has_nl))
            else:
                line_start = idx
                cur = ""
                for pos in range(idx, para_end):
                    ch = source[pos]
                    if cur and ch != " " and font.size(cur + ch)[0] > width:
                        cut = pos
                        while in_word(ch) and cut > line_start and in_word(source[cut - 1]):
                            cut -= 1
                        if cut == line_start or font.size(source[cut:pos + 1])[0] > width:
                            cut = pos
                        lines.append(VisualLine(line_start, cut, source[line_start:cut], False))
                        line_start = cut
                        cur = source[cut:pos + 1]
                    else:
                        cur += ch
                lines.append(VisualLine(line_start, para_end, cur, has_nl))
            if not has_nl:
                break
            idx = para_end + 1
        return lines

    def move_vertical(self, delta, select=False):
        if not self.multiline or self._last_font is None or self._last_rect is None:
            return
        font = self._last_font
        lines = self.wrap_visual_lines(font, self._last_rect.w, self.text)
        line_idx, col_x = self._caret_line_and_x(lines, self.cursor, font)
        target_line_idx = max(0, min(len(lines) - 1, line_idx + delta))
        if target_line_idx == line_idx:
            return
        target = lines[target_line_idx]
        self.cursor = self._index_on_line(target, col_x, font)
        if not select:
            self.anchor = self.cursor

    def _caret_line_and_x(self, lines, index, font):
        for i, line in enumerate(lines):
            if line.start <= index <= line.end:
                if index == line.end and i + 1 < len(lines) and lines[i + 1].start == index and not line.ends_with_newline:
                    # Prefer staying at end of wrapped line unless at start of next
                    pass
                x = font.size(line.text[:index - line.start])[0]
                return i, x
        last = lines[-1]
        return len(lines) - 1, font.size(last.text)[0]

    def _index_on_line(self, line, target_x, font):
        if target_x <= 0:
            return line.start
        prev_w = 0
        for offset, _ in enumerate(line.text, 1):
            w = font.size(line.text[:offset])[0]
            if target_x < (prev_w + w) / 2:
                return line.start + offset - 1
            prev_w = w
        return line.end

    def index_at_pos(self, pos, rect, font):
        """Return character index closest to screen pixel coordinate pos inside rect."""
        px, py = pos
        if self.multiline:
            lines = self.wrap_visual_lines(font, rect.w, self.text)
            line_h = font.get_linesize() + 4
            row = self.scroll_y + max(0, int((py - rect.y) // line_h))
            row = max(0, min(len(lines) - 1, row))
            return self._index_on_line(lines[row], px - rect.x, font)
        line = VisualLine(0, len(self.text), self.text, False)
        return self._index_on_line(line, px - rect.x + self.scroll_x, font)

    def handle_mouse_down(self, pos, rect, font, shift=False):
        if not rect.collidepoint(pos):
            return False
        self.composition = ""
        idx = self.index_at_pos(pos, rect, font)
        self.cursor = idx
        if not shift:
            self.anchor = idx
        self.dragging = True
        return True

    def handle_mouse_motion(self, pos, rect, font):
        if not self.dragging:
            return False
        self.cursor = self.index_at_pos(pos, rect, font)
        return True

    def handle_mouse_up(self):
        self.dragging = False

    def scroll_wheel(self, delta_y):
        if not self.multiline:
            return
        self.scroll_y = max(0, self.scroll_y - int(delta_y))

    def render(
        self,
        screen,
        rect,
        font,
        *,
        active=False,
        text_color="#183c34",
        placeholder="",
        placeholder_color="#8fa396",
        selection_color="#a9d6c2",
        composition_color="#1d6b52",
        cursor_color="#183c34",
        cursor_visible=True,
    ):
        """Render the text field with selection highlight, IME underline, and caret.

        Returns a pygame.Rect representing the caret position (for pygame.key.set_text_input_rect).
        """
        self._last_rect = rect.copy()
        self._last_font = font
        line_h = font.get_linesize() + 4
        old_clip = screen.get_clip()
        screen.set_clip(rect.clip(old_clip))

        display, comp_start, comp_end, caret_disp = self._composed_string_and_bounds()
        sel_a, sel_b = self.selection_range
        sel_disp_a = self._map_text_to_display_idx(sel_a)
        sel_disp_b = self._map_text_to_display_idx(sel_b)

        caret_rect = pygame.Rect(rect.x, rect.y, 2, line_h)

        if not display and placeholder:
            surf = font.render(placeholder, True, placeholder_color)
            y_pos = rect.y if self.multiline else rect.y + max(0, (rect.h - surf.get_height()) // 2)
            screen.blit(surf, (rect.x, y_pos))
            caret_rect = pygame.Rect(rect.x, y_pos, 2, max(16, font.get_height()))
            if active and cursor_visible:
                pygame.draw.rect(screen, cursor_color, caret_rect)
            screen.set_clip(old_clip)
            return caret_rect

        if self.multiline:
            lines = self.wrap_visual_lines(font, rect.w, display)
            visible_rows = max(1, rect.h // line_h)
            caret_row, caret_x = self._caret_line_and_x(lines, caret_disp, font)
            if active:
                if caret_row < self.scroll_y:
                    self.scroll_y = caret_row
                elif caret_row >= self.scroll_y + visible_rows:
                    self.scroll_y = caret_row - visible_rows + 1
            max_scroll = max(0, len(lines) - visible_rows)
            self.scroll_y = max(0, min(max_scroll, self.scroll_y))

            for vis_i, line in enumerate(lines[self.scroll_y:self.scroll_y + visible_rows]):
                y = rect.y + vis_i * line_h
                # Selection highlight
                if active and sel_disp_a < sel_disp_b:
                    ov_a = max(line.start, sel_disp_a)
                    ov_b = min(line.end, sel_disp_b)
                    if ov_a < ov_b:
                        x0 = rect.x + font.size(line.text[:ov_a - line.start])[0]
                        x1 = rect.x + font.size(line.text[:ov_b - line.start])[0]
                        pygame.draw.rect(screen, selection_color, pygame.Rect(x0, y, max(4, x1 - x0), line_h - 2), border_radius=3)
                # Text
                if line.text:
                    screen.blit(font.render(line.text, True, text_color), (rect.x, y))
                # IME composition highlight & underline (shows active clause while picking candidates)
                if active and comp_start < comp_end:
                    ov_a = max(line.start, comp_start)
                    ov_b = min(line.end, comp_end)
                    if ov_a < ov_b:
                        x0 = rect.x + font.size(line.text[:ov_a - line.start])[0]
                        x1 = rect.x + font.size(line.text[:ov_b - line.start])[0]
                        ul_y = y + font.get_height() + 1
                        pygame.draw.line(screen, composition_color, (x0, ul_y), (x1, ul_y), 2)
                    if self.composition_length > 0:
                        cl_a = max(line.start, comp_start + self.composition_start)
                        cl_b = min(line.end, comp_start + self.composition_start + self.composition_length)
                        if cl_a < cl_b:
                            cx0 = rect.x + font.size(line.text[:cl_a - line.start])[0]
                            cx1 = rect.x + font.size(line.text[:cl_b - line.start])[0]
                            ul_y = y + font.get_height() + 1
                            pygame.draw.line(screen, "#0f4c3a", (cx0, ul_y), (cx1, ul_y), 3)

            caret_y = rect.y + (caret_row - self.scroll_y) * line_h
            caret_rect = pygame.Rect(rect.x + min(caret_x, rect.w - 2), caret_y, 2, max(16, font.get_height()))
            if active and cursor_visible and rect.y <= caret_y < rect.bottom:
                pygame.draw.rect(screen, cursor_color, caret_rect)
        else:
            caret_px = font.size(display[:caret_disp])[0]
            total_w = font.size(display)[0]
            margin = 8
            if caret_px - self.scroll_x > rect.w - margin:
                self.scroll_x = caret_px - (rect.w - margin)
            elif caret_px - self.scroll_x < 0:
                self.scroll_x = max(0, caret_px - margin)
            if total_w <= rect.w - margin:
                self.scroll_x = 0
            else:
                self.scroll_x = max(0, min(self.scroll_x, max(0, total_w - rect.w + margin)))

            y = rect.y + max(0, (rect.h - font.get_height()) // 2)
            # Selection highlight
            if active and sel_disp_a < sel_disp_b:
                x0 = rect.x + font.size(display[:sel_disp_a])[0] - self.scroll_x
                x1 = rect.x + font.size(display[:sel_disp_b])[0] - self.scroll_x
                pygame.draw.rect(screen, selection_color, pygame.Rect(x0, y - 1, max(4, x1 - x0), font.get_height() + 2), border_radius=3)
            # Text
            if display:
                screen.blit(font.render(display, True, text_color), (rect.x - self.scroll_x, y))
            # IME composition underline
            if active and comp_start < comp_end:
                x0 = rect.x + font.size(display[:comp_start])[0] - self.scroll_x
                x1 = rect.x + font.size(display[:comp_end])[0] - self.scroll_x
                ul_y = y + font.get_height() + 1
                pygame.draw.line(screen, composition_color, (x0, ul_y), (x1, ul_y), 2)

            caret_x = rect.x + caret_px - self.scroll_x
            caret_rect = pygame.Rect(caret_x, y, 2, max(16, font.get_height()))
            if active and cursor_visible:
                pygame.draw.rect(screen, cursor_color, caret_rect)

        screen.set_clip(old_clip)
        return caret_rect
