"""Shared artwork, hardware and controls for the in-game phone."""
from .strings import tr
from functools import lru_cache
from pathlib import Path

import pygame

from .phone import HOME_ROWS
from .portraits import portrait_image
from .profile import PROTAGONIST

ART = Path(__file__).resolve().parents[1] / "assets" / "phone"
INK = "#223450"
MUTED = "#51657a"
PAPER = "#f1f4f6"
NAVY = "#12213b"
GOLD = "#ffda79"
SCROLL_THUMB = "#7086a0"
SCROLL_HINT = "#dbe8f2"
# The status bar, launcher and quick replies have a fixed height. Scrollable
# articles, conversations and mail use the player's full text scale.
MAX_CONTROL_SCALE = 1.2
APPS = ("任", "訊", "郵", "課", "網", "獎", "資", "鈴", "時", "說", "設", "手機")
PAGE_ICONS = {
    "tasks": "任", "chat": "訊", "email": "郵", "enrollment": "課", "browser": "網",
    "achievements": "獎", "profile": "資", "notifications": "鈴", "wait": "時", "guide": "說",
}
ALIASES = {"收": "郵", "寄": "郵", "讀": "郵", "表": "任", "校": "資", "修": "設"}
CONTACTS = ("室", "學", "家", "群", "翰", "凱")


@lru_cache(maxsize=2)
def _sheet(name):
    return pygame.image.load(str(ART / f"{name}.png"))


def _tile(name, index, columns, rows):
    sheet = _sheet(name)
    w, h = sheet.get_width() // columns, sheet.get_height() // rows
    return sheet.subsurface((index % columns * w, index // columns * h, w, h))


@lru_cache(maxsize=96)
def icon(key, size):
    key = ALIASES.get(key, key)
    if key not in APPS:
        return None
    cell = _tile("icons", APPS.index(key), 4, 3)
    art = cell.subsurface(cell.get_bounding_rect(80))
    target = art.get_rect().fit((0, 0, size, size))
    return pygame.transform.smoothscale(art, target.size)


@lru_cache(maxsize=48)
def avatar(key, size):
    if key in ("教", "我"):
        pic = portrait_image("teacher" if key == "教" else "protagonist", (size, size))
    elif key in CONTACTS or key == "系":
        cell = _tile("contacts", CONTACTS.index("群" if key == "系" else key), 3, 2)
        pic = pygame.transform.smoothscale(cell, (size, size))
    else:
        return icon(key, size)
    result = pygame.Surface((size, size), pygame.SRCALPHA)
    result.blit(pic, (0, 0))
    mask = pygame.Surface(result.get_size(), pygame.SRCALPHA)
    pygame.draw.rect(mask, "white", mask.get_rect(), border_radius=size // 3)
    result.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return result


# The shell extends beyond the display. Keep the display in the same place at
# every window size so the hardware never consumes space reserved for controls.
BEZEL_X, BEZEL_Y = 18, 20
HOME = "#193b37"
HEADER = "#285249"
STATUS = "#102c2d"


def phone_rects(size):
    width, height = size
    display = pygame.Rect(0, 0, min(362, max(260, width - 56)), min(612, max(300, height - 56)))
    # The two-pixel rim must line up with both edges on odd-sized windows.
    display.w -= display.w % 2
    display.h -= display.h % 2
    display.bottomright = width - 28, height - 28
    return display.inflate(2 * BEZEL_X, 2 * BEZEL_Y), display


@lru_cache(maxsize=4)
def _shell(size):
    """Draw on a two-pixel grid, with a transparent opening for the live display."""
    width, height = size
    body = pygame.Rect(3, 0, width // 2, height // 2)
    art = pygame.Surface((body.w + 6, body.h + 3), pygame.SRCALPHA)
    edge = "#0d2027"

    def box(rect, color, radius=0):
        pygame.draw.rect(art, color, rect, border_radius=radius)

    box(body.move(2, 3), (5, 19, 25, 110), 16)
    # Enamel volume keys and a brass lock key, recessed behind the rim.
    for x, y, h, light, dark in (
        (0, 42, 19, "#a5dfbd", "#448a79"),
        (0, 65, 19, "#a5dfbd", "#448a79"),
        (body.right - 2, 52, 26, "#ffe69d", "#c37a3e"),
    ):
        box((x, y, 5, h), edge, 2)
        box((x + 1, y + 1, 3, h - 2), dark, 1)
        box((x + 1, y + 2, 2, h - 6), light, 1)
        for dy in (-3, 0, 3):
            box((x + 1, y + h // 2 + dy, 3, 1), dark)

    # A raised mint rim catches the light on the upper left. The darker
    # lower lip gives the phone depth against both paving and grass.
    box(body, edge, 16)
    box(body.inflate(-3, -3), "#31564f", 15)
    box(body.inflate(-4, -6).move(0, -1), "#9bcbb0", 14)
    box(body.inflate(-6, -8).move(0, -1), "#548e7c", 13)
    box(body.inflate(-10, -11), "#35645c", 11)
    box(body.inflate(-12, -14), edge, 10)
    box(body.inflate(-16, -18), "#08161b", 7)
    for x in (body.left + 16, body.right - 35):
        box((x, 2, 19, 1), "#e1f5d3")
        box((x, body.bottom - 4, 19, 1), "#427269")
    for x in (body.left + 2, body.right - 3):
        box((x, 16, 1, 13), "#e1f5d3")
        box((x, body.bottom - 31, 1, 13), "#80ae92")

    # Speaker grille, camera lens and small brass corner fasteners.
    cx = body.centerx
    box((cx - 15, 3, 31, 5), "#76a78b", 2)
    box((cx - 15, 3, 31, 4), edge, 2)
    for x in range(cx - 12, cx + 13, 3):
        box((x, 4, 1, 2), "#3e655e")
    box((cx + 20, 2, 7, 7), "#28534f", 3)
    box((cx + 21, 3, 5, 5), edge, 2)
    box((cx + 22, 4, 3, 3), "#28415c", 1)
    box((cx + 22, 4, 1, 1), "#b8f8fa")
    for x in (body.left + 8, body.right - 9):
        for y in (8, body.bottom - 9):
            box((x - 2, y - 2, 5, 5), "#243f3c", 2)
            box((x - 1, y - 1, 3, 3), "#cb854a", 1)
            box((x - 1, y - 1, 2, 2), "#ffe699", 1)

    # Small inlaid diamond on the chin.
    y = body.bottom - 6
    for x in (cx - 17, cx + 5):
        box((x, y, 13, 1), "#e9bd72")
    pygame.draw.polygon(art, "#ffe299", [(cx, y - 3), (cx + 3, y), (cx, y + 3), (cx - 3, y)])
    box((cx, y, 1, 1), "#926444")
    box(body.inflate(-BEZEL_X, -BEZEL_Y), (0, 0, 0, 0), 6)
    return pygame.transform.scale(art, (width + 12, height + 6))


def draw_case(screen, case):
    screen.blit(_shell(case.size), (case.x - 6, case.y))


def _pill(screen, t, rect, label, hovered):
    pygame.draw.rect(screen, GOLD if hovered else "#355c55", rect, border_radius=10)
    text = t.image(label, 12, NAVY if hovered else "white")
    screen.blit(text, text.get_rect(center=rect.center))


def status_bar(screen, inner, t, progress, hovered, *, home=False):
    screen.fill(STATUS, (inner.x, inner.y, inner.w, 30))
    x, y = inner.x + 17, inner.y + 15
    if home:
        pygame.draw.lines(screen, "white", False, [(x + 5, y - 5), (x, y), (x + 5, y + 5)], 2)
        x += 12
    label = "NTHU" if home else progress.time_label.split()[-1]
    txt = t.image(label, 13, "white")
    screen.blit(txt, txt.get_rect(midleft=(x, y)))
    x += txt.get_width() + 9
    for i in range(4):
        pygame.draw.rect(screen, "#e4fff7", (x + 4 * i, y + 2 - i * 2, 3, 3 + i * 2))
    close = pygame.Rect(inner.right - 65, inner.y + 5, 52, 21)
    _pill(screen, t, close, tr('phone_art.status_bar_01'), hovered(close))
    home_btn = None
    if home:
        cell = pygame.Rect(close.left - 30, y - 5, 21, 11)
        pygame.draw.rect(screen, "white", cell, 1, border_radius=3)
        pygame.draw.rect(screen, "#a8ffdc", cell.inflate(-4, -4), border_radius=1)
        screen.fill("white", (cell.right, y - 2, 2, 5))
    elif close.left - 46 >= inner.centerx + 32:
        home_btn = pygame.Rect(close.left - 44, close.top, 40, 21)
        _pill(screen, t, home_btn, tr('phone_art.status_bar_02'), hovered(home_btn))
    return close, home_btn


def app_header(screen, inner, t, title, subtitle, hovered, *, symbol=None, height=62):
    bar = pygame.Rect(inner.x, inner.y + 30, inner.w, height)
    screen.fill(HEADER, bar)
    screen.fill("#e9b566", (bar.x, bar.bottom - 2, bar.w, 2))
    back = pygame.Rect(bar.x + 12, bar.centery - 17, 34, 34)
    pygame.draw.rect(screen, GOLD if hovered(back) else "#fff7df", back, border_radius=12)
    x, y = back.center
    pygame.draw.lines(screen, NAVY, False, [(x + 3, y - 7), (x - 4, y), (x + 3, y + 7)], 3)
    x = back.right + 10
    if symbol:
        art = avatar(symbol, 34)
        if art:
            screen.blit(art, art.get_rect(center=(x + 17, y)))
            x += 43
    avail = bar.right - x - 14
    name = t.image(t.fit(title, avail, 19), 19, "#ffffff")
    pos = name.get_rect(midleft=(x, y - 10 if subtitle else y))
    screen.blit(name, pos)
    screen.blit(name, pos.move(1, 0))
    if subtitle:
        sub = t.image(t.fit(subtitle, avail, 12), 12, "#ffe8b3")
        screen.blit(sub, sub.get_rect(midleft=(x, pos.bottom + (bar.bottom - pos.bottom) // 2 - 2)))
    return back, bar.bottom


def draw_home_indicator(screen, inner, *, clickable=False, hovered=False):
    bar = pygame.Rect(inner.centerx - 46, inner.bottom - 9, 92, 4)
    pygame.draw.rect(screen, "#248582" if hovered else "#607590", bar, border_radius=2)
    return bar.inflate(24, 12) if clickable else None


def row_background(screen, rect, selected, hovered):
    """A gold focus ring for keys, cool tint for the mouse."""
    bg = "#fff0c9" if selected else ("#e1f3f6" if hovered else "#ffffff")
    line = "#ce862b" if selected else ("#4e9da3" if hovered else "#cedae3")
    pygame.draw.rect(screen, "#d9e0e5", rect.move(0, 2), border_radius=11)
    pygame.draw.rect(screen, bg, rect, border_radius=11)
    pygame.draw.rect(screen, line, rect, 2 if selected else 1, border_radius=11)


def scrollbar(screen, track, offset, visible, total):
    if total <= visible or track.h < 12:
        return
    pygame.draw.rect(screen, "#d3dfe9", track, border_radius=3)
    thumb_h = min(track.h, max(18, round(track.h * visible / total)))
    fraction = min(1, max(0, offset / (total - visible)))
    top = track.y + round((track.h - thumb_h) * fraction)
    pygame.draw.rect(screen, SCROLL_THUMB, (track.x, top, track.w, thumb_h), border_radius=3)


def scroll_hint(screen, rect, t, cue, hovered, size=12):
    pygame.draw.rect(screen, "#c3e6ee" if hovered else SCROLL_HINT, rect, border_radius=7)
    image = t.image(t.fit(cue, rect.w - 14, size), size, INK)
    screen.blit(image, image.get_rect(center=rect.center))


@lru_cache(maxsize=8)
def _clock_text(time, size):
    font = pygame.font.Font(None, size)
    return font.render(time, True, "#fff8d9"), font.render(time, True, "#0d2626")


def _student_card(screen, rect, t, progress):
    pygame.draw.rect(screen, HEADER, rect, border_radius=12)
    pygame.draw.rect(screen, "#638e79", rect, 1, border_radius=12)
    side = min(52, rect.h - 14)
    face = avatar("我", side)
    frame = face.get_rect(midleft=(rect.x + 9, rect.centery))
    pygame.draw.rect(screen, GOLD, frame.inflate(4, 4), border_radius=side // 3 + 2)
    screen.blit(face, frame)
    x = frame.right + 11
    width = rect.right - x - 8
    name = tr('phone_art.format_01', name=(PROTAGONIST.name), department_grade=(PROTAGONIST.department_grade))
    if t.font(15).size(name + "  " + PROTAGONIST.student_id)[0] <= width:
        name += "  " + PROTAGONIST.student_id
    size = t.shrink(name, width, 15, 12)
    title = t.image(t.fit(name, width, size), size, "white")
    screen.blit(title, title.get_rect(midleft=(x, rect.centery - 12)))
    cash = tr('phone_art.cash_01', cash=(progress.cash), transit=(progress.transit))
    amount = t.image(t.fit(cash, width, 13), 13, GOLD)
    screen.blit(amount, amount.get_rect(midleft=(x, rect.centery + 12)))


def _app(screen, t, rect, opt, selected, hover):
    if selected or hover:
        pygame.draw.rect(screen, "#455e49" if selected else "#35635b", rect, border_radius=13)
        pygame.draw.rect(screen, GOLD if selected else "#addec9", rect, 2, border_radius=13)
    text_size = 14
    label = opt.label
    while text_size > 10 and t.font(text_size).size(label)[0] > rect.w - 6:
        text_size -= 1
    label = t.fit(label, rect.w - 4, text_size)
    text = t.image(label, text_size, GOLD if selected else "white")
    label_rect = text.get_rect(midbottom=(rect.centerx, rect.bottom - 4))
    size = max(16, min(55, rect.w - 18, label_rect.y - rect.y - 6))
    glyph = icon(opt.icon, size)
    center = rect.centerx, (rect.top + label_rect.top) // 2 + 1
    screen.blit(glyph, glyph.get_rect(center=center))
    screen.blit(t.image(label, text_size, "#0a132e"), label_rect.move(0, 1))
    screen.blit(text, label_rect)
    if opt.badge:
        count = t.image(str(min(99, opt.badge)), 12, "white")
        bubble = pygame.Rect(0, 0, max(20, count.get_width() + 9), 20)
        bubble.center = (rect.centerx + size // 3, center[1] - size // 3)
        pygame.draw.rect(screen, "#f14c47", bubble, border_radius=10)
        pygame.draw.rect(screen, "#fff5d5", bubble, 1, border_radius=10)
        screen.blit(count, count.get_rect(center=bubble.center))


def home_screen(screen, inner, t, progress, options, selected, hovered):
    """Show all apps at once. The bottom three are always in the utility dock."""
    screen.fill(HOME, inner)
    close, _ = status_bar(screen, inner, t, progress, hovered, home=True)
    back = pygame.Rect(inner.x + 9, inner.y + 3, 78, 25)
    height = inner.h
    compact = height < 500
    card = pygame.Rect(inner.x + 15, inner.y + round(height * (.31 if compact else .338)), inner.w - 30,
                       max(48, round(height * .115)))
    time = progress.time_label.split()[-1]
    clock, shadow = _clock_text(time, min(82, max(42, height // 7)))
    day = tr('phone_art.day_01', value=(progress.minutes // 1440 + 1))
    clock_rect = clock.get_rect(center=(inner.centerx, (inner.y + 30 + card.y) // 2 - 13))
    screen.blit(shadow, clock_rect.move(1, 3))
    screen.blit(clock, clock_rect)
    if height > 380:
        y = clock_rect.bottom + 10
        day_img = t.image(day, 14, GOLD)
        day_rect = day_img.get_rect(center=(inner.centerx, y))
        for x in (day_rect.left - 39, day_rect.right + 9):
            screen.fill("#638e79", (x, y, 30, 2))
        screen.blit(day_img, day_rect)
    if height >= 370:
        _student_card(screen, card, t, progress)

    bottom = inner.bottom - (32 if height >= 370 else 17)
    top = card.bottom + (4 if compact else 8) if height >= 370 else inner.y + 90
    dock_height = (bottom - top) * 31 // 100
    dock = pygame.Rect(inner.x + 15, bottom - dock_height, inner.w - 30, dock_height)
    pygame.draw.rect(screen, HEADER, dock, border_radius=14)
    grid = pygame.Rect(dock.x, top, dock.w, dock.top - top - 7)
    hitboxes = []
    active = selected
    for row, indices in enumerate(HOME_ROWS):
        in_dock = row == len(HOME_ROWS) - 1
        area = dock if in_dock else grid
        row_h = area.h if in_dock else area.h // (len(HOME_ROWS) - 1)
        y = area.y if in_dock else area.y + row * row_h
        for col, i in enumerate(indices):
            cell = pygame.Rect(area.x + area.w * col // len(indices), y, area.w // len(indices), row_h)
            cell.inflate_ip((-8, -6) if in_dock else (-4, -4))
            hitboxes.append((cell, i))
            hover = hovered(cell)
            if hover:
                active = i
            _app(screen, t, cell, options[i], selected == i, hover)
    if height >= 370:
        hint = t.image(t.fit(options[active].detail, inner.w - 32, 12), 12, "#c2ded0")
        screen.blit(hint, hint.get_rect(center=(inner.centerx, inner.bottom - 24)))
    pygame.draw.rect(screen, "#b5cfc2", (inner.centerx - 42, inner.bottom - 8, 84, 3), border_radius=2)
    return back, close, hitboxes
