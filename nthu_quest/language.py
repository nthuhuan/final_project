"""The first screen of a new game: which language to play in.

main.py asks here before it imports the game, because many texts are read on
import. The answer goes into the save file, so a saved game never asks again
and deleting that file is all it takes to let the next player choose.
"""
import argparse
import json
import os
from pathlib import Path

import pygame

from . import strings
from .settings import DEFAULT_TEXT_SCALE, DEFAULT_UI_SCALE, load_text_scale, load_ui_scale
from .strings import DEFAULT_LANGUAGE, LANGUAGES, tr
from .ui_common import GOLD, INK, MUTED, PANEL, PAPER, cjk_font_path
from .window import MIN_WINDOW_SIZE, enable_windows_dpi_awareness, initial_window_size

SAVE_PATH = Path(__file__).resolve().parents[1] / "savegame.json"


def saved_language(path=SAVE_PATH):
    """The language of a saved game, or None if there is no game to go on with."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("progress"), dict):
        return None
    code = data.get("language")
    return code if code in LANGUAGES else DEFAULT_LANGUAGE  # Older saves are all Chinese.


def settled(argv):
    """The language that these arguments leave no choice about, or None to ask the player."""
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--language", choices=tuple(LANGUAGES))
    parser.add_argument("--save-file", type=Path)
    parser.add_argument("--new-game", action="store_true")
    parser.add_argument("--overview", action="store_true")
    parser.add_argument("--screenshot")
    args, previews = parser.parse_known_args(argv)
    if args.language:
        return args.language
    # All other options are previews for development, which leave the player's own save alone.
    if previews and args.save_file is None:
        return DEFAULT_LANGUAGE
    if not args.new_game:
        saved = saved_language(args.save_file or SAVE_PATH)
        if saved:
            return saved
    return DEFAULT_LANGUAGE if previews or args.screenshot else None


def _words():
    """What every language says about itself: name, question, invitation and keys."""
    before, words = strings.language(), {}
    for code in LANGUAGES:
        strings.set_language(code)
        words[code] = (tr('language.name'), tr('language.question'), tr('language.invitation'), tr('language.keys'),
                       tr('game.title_01'))
    strings.set_language(before)
    return words


def _scales():
    try:
        return load_ui_scale(), load_text_scale()
    except ValueError:
        return DEFAULT_UI_SCALE, DEFAULT_TEXT_SCALE  # The game itself reports what is wrong with the settings.


class LanguageScreen:
    """Two cards side by side; arrow keys or the mouse choose, Space or a click confirms."""

    def __init__(self, scale=1.0):
        self.words = _words()
        self.codes = tuple(LANGUAGES)
        self.index = 0
        self.scale = scale
        self.cards = []
        self.chosen = None
        self._fonts = {}

    def _font(self, size):
        size = max(10, round(size))
        if size not in self._fonts:
            self._fonts[size] = pygame.font.Font(cjk_font_path(), size)
        return self._fonts[size]

    def _text(self, text, size, color, width):
        """Draw a line as large as wanted, or smaller if it would not fit."""
        while size > 10 and self._font(size).size(text)[0] > width:
            size -= 1
        return self._font(size).render(text, True, color)

    def _card_at(self, position):
        return next((i for i, card in enumerate(self.cards) if card.collidepoint(position)), None)

    def handle(self, event):
        if event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
            if event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_UP, pygame.K_w):
                self.index = max(0, self.index-1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_DOWN, pygame.K_s):
                self.index = min(len(self.codes)-1, self.index+1)
            elif event.key == pygame.K_TAB:
                self.index = (self.index+1) % len(self.codes)
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
                self.chosen = self.codes[self.index]
        elif event.type == pygame.MOUSEMOTION:
            card = self._card_at(event.pos)
            self.index = self.index if card is None else card
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            card = self._card_at(event.pos)
            if card is not None:
                self.index = card
                self.chosen = self.codes[card]

    def draw(self, screen):
        width, height = screen.get_size()
        s = min(self.scale, width/660, height/470)
        screen.fill("#172b28")
        box = pygame.Rect(0, 0, round(620*s), round(420*s))
        box.center = width//2, height//2
        pygame.draw.rect(screen, PANEL, box, border_radius=round(18*s))
        pygame.draw.rect(screen, "#789d86", box, max(1, round(2*s)), border_radius=round(18*s))
        inner = box.inflate(-round(56*s), 0)
        y = box.y+round(28*s)
        tag = self._text(tr('game.tag_01'), 16*s, GOLD, inner.w)
        screen.blit(tag, tag.get_rect(midtop=(box.centerx, y)))
        y += round(30*s)
        for text, size, color, step in (
                (self.words[self.codes[0]][4], 28, PAPER, 42), (self.words[self.codes[-1]][4], 19, MUTED, 38)):
            line = self._text(text, size*s, color, inner.w)
            screen.blit(line, line.get_rect(midtop=(box.centerx, y)))
            y += round(step*s)
        gap = round(20*s)
        card_w, card_h = (inner.w-gap*(len(self.codes)-1))//len(self.codes), round(178*s)
        self.cards = []
        for i, code in enumerate(self.codes):
            name, question, invitation, _, _ = self.words[code]
            card = pygame.Rect(inner.x+i*(card_w+gap), y+round(4*s), card_w, card_h)
            self.cards.append(card)
            now = i == self.index
            pygame.draw.rect(screen, "#0f211d", card.move(0, round(4*s)), border_radius=round(14*s))
            pygame.draw.rect(screen, GOLD if now else "#2d5347", card, border_radius=round(14*s))
            pygame.draw.rect(screen, "#fff3cf" if now else "#5f8572", card, max(1, round((3 if now else 1)*s)),
                             border_radius=round(14*s))
            for text, size, color, at in ((question, 14, "#6b5420" if now else MUTED, .2), (name, 34, INK if now else PAPER, .5),
                                          (invitation, 15, INK if now else MUTED, .82)):
                line = self._text(text, size*s, color, card.w-round(20*s))
                screen.blit(line, line.get_rect(center=(card.centerx, card.y+round(card.h*at))))
        y = box.bottom-round(58*s)
        for code in self.codes:
            line = self._text(self.words[code][3], 13*s, "#7ea08d", inner.w)
            screen.blit(line, line.get_rect(midtop=(box.centerx, y)))
            y += round(21*s)


def ask():
    """Show the screen until a language is chosen. None means the window was closed."""
    if os.environ.get("SDL_VIDEODRIVER") != "dummy":
        enable_windows_dpi_awareness()
        os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
    pygame.display.init()
    pygame.font.init()
    ui_scale, text_scale = _scales()
    size = initial_window_size(ui_scale=ui_scale)
    screen = pygame.display.set_mode(size, pygame.RESIZABLE)
    pygame.key.stop_text_input()  # Or an input method would take the keys.
    page = LanguageScreen(ui_scale*text_scale)
    pygame.display.set_caption(" · ".join(words[4] for words in page.words.values()))
    clock = pygame.time.Clock()
    while page.chosen is None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None
            if event.type == pygame.VIDEORESIZE:
                wanted = tuple(max(least, have) for least, have in zip(MIN_WINDOW_SIZE, event.size))
                if wanted != screen.get_size():
                    screen = pygame.display.set_mode(wanted, pygame.RESIZABLE)
            page.handle(event)
        screen = pygame.display.get_surface()
        page.draw(screen)
        pygame.display.flip()
        clock.tick(30)
    return page.chosen


def choose(argv):
    """Settle the language for a run with these arguments. False if the player closed the window."""
    code = settled(argv) or ask()
    if code is None:
        return False
    strings.set_language(code)
    return True
