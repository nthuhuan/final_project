"""Cached CJK text rendering, measurement and kinsoku-aware wrapping."""
import re

import pygame

from .ui_common import PAPER, cjk_font_path
from .strings import label as display_name


# A word keeps its opening quote or bracket, its apostrophe and amounts like NT$1,000 together.
_WRAP_TOKEN_RE = re.compile(r"[\"(\[]*[A-Za-z0-9]+(?:[._@:/'$-][A-Za-z0-9]+|,\d{3})*|[ \t]+|.")
_NO_LINE_START = set("，。！？、；：」』）】》.,!?;:）…·)]\"")
_NO_LINE_END = set("「『（【《([")


class Type:
    def __init__(self, text_scale=1.0):
        self.name = cjk_font_path()
        self.text_scale = max(0.5, float(text_scale))
        self.fonts = {}
        self.images = {}
        self._layout = {}

    def set_text_scale(self, scale):
        scale = max(0.5, float(scale))
        if abs(scale - self.text_scale) > 1e-4:
            self.text_scale = scale
            self.fonts.clear()
            self.images.clear()
            self._layout.clear()

    def scaled_size(self, size):
        return max(8, round(size * self.text_scale))

    def font(self, size):
        actual = self.scaled_size(size)
        if actual not in self.fonts:
            self.fonts[actual] = pygame.font.Font(self.name, actual)
        return self.fonts[actual]

    def image(self, text, size=18, color=PAPER):
        text = display_name(text)
        actual = self.scaled_size(size)
        key = (str(text), actual, color)
        if key not in self.images:
            if len(self.images) > 1500:
                self.images.clear()
            self.images[key] = self.font(size).render(str(text), True, color)
        return self.images[key]

    def draw(self, screen, text, xy, size=18, color=PAPER):
        screen.blit(self.image(text, size, color), xy)

    def _cached_layout(self, kind, text, width, size, build):
        """Text measurement is pure for a given font size; reuse it across frames."""
        key = (kind, text, width, self.scaled_size(size))
        result = self._layout.get(key)
        if result is None:
            if len(self._layout) > 2000:
                self._layout.clear()
            result = self._layout[key] = build(text, width, size)
        return result

    def fit(self, text, width, size=18):
        return self._cached_layout("fit", display_name(text), width, size, self._fit)

    def wrap(self, text, width, size=18):
        return list(self._cached_layout("wrap", display_name(text), width, size, self._wrap))

    def shrink(self, text, width, size, smallest):
        """The largest size down to `smallest` at which the text fits; `fit` cuts what is still too long."""
        text = display_name(text)
        while size > smallest and self.font(size).size(text)[0] > width:
            size -= 1
        return size

    def shrink_lines(self, text, width, height, size, smallest):
        """The largest size down to `smallest` at which every line of the wrapped text fits the height."""
        while size > smallest and len(self.wrap(text, width, size))*self.line_height(size) > height:
            size -= 1
        return size

    def _fit(self, text, width, size):
        font = self.font(size)
        if font.size(text)[0] <= width:
            return text
        while text and font.size(text+"…")[0] > width:
            text = text[:-1]
        return text+"…"

    def _wrap(self, text, width, size):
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
        return tuple(lines)

    def line_height(self, size):
        return self.scaled_size(size) + max(5, round(7 * self.text_scale))

    def paragraph(self, screen, text, rect, size=18, color=PAPER, scroll=0, *, reveal=None):
        text = display_name(text)
        lines = self.wrap(text, rect.w, size)
        height = self.line_height(size)
        if reveal is not None and reveal < len(text):
            # Wrapping removes spaces and newlines. Match each line back to its
            # original position before hiding characters past the cursor.
            cursor = 0
            for i, line in enumerate(lines):
                start = text.index(line, cursor)
                cursor = start + len(line)
                lines[i] = line[:max(0, reveal - start)]
        visible = max(1, rect.h//height)
        maximum = max(0, len(lines)-visible)
        scroll = min(maximum, max(0, scroll))
        old_clip = screen.get_clip()
        screen.set_clip(rect.clip(old_clip))
        for index, line in enumerate(lines[scroll:scroll+visible]):
            self.draw(screen, line, (rect.x, rect.y+index*height), size, color)
        screen.set_clip(old_clip)
        return scroll, maximum
