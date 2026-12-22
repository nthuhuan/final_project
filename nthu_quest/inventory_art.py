"""Pixel art for the backpack and the items carried around campus."""
from functools import lru_cache

import pygame

from . import phone_art
from .strings import tr


EDGE = "#241831"
PAPER = "#fff6df"
GOLD = "#ffcb45"
RUST = "#bb5028"
RED = "#f44950"
BLUE = "#5755a2"
SHORT_LABELS = {
    "ielts_original": tr('inventory_art.original'), "ielts_copy": tr('inventory_art.copy'),
    "english_form": tr('inventory_art.form'), "english_receipt": tr('inventory_art.receipt'),
    "card_payment_receipt": tr('inventory_art.card_receipt'), "repair_receipt": tr('inventory_art.repair_receipt'),
}


@lru_cache(maxsize=6)
def tray(size):
    """Mint enamel rim, dark lining and brass corner studs on a two-pixel grid."""
    w, h = size
    body = pygame.Rect(0, 0, w // 2, h // 2)
    art = pygame.Surface((body.w + 3, body.h + 3), pygame.SRCALPHA)
    for rect, shade, radius in (
        (body.move(3, 3), (5, 19, 25, 110), 12),
        (body, "#0d2027", 12),
        (body.inflate(-2, -2), "#31564f", 11),
        (body.inflate(-4, -5).move(0, -1), "#9bcbb0", 10),
        (body.inflate(-6, -7).move(0, -1), "#548e7c", 9),
        (body.inflate(-9, -10), "#0d2027", 8),
        (body.inflate(-11, -12), phone_art.HOME, 7),
    ):
        pygame.draw.rect(art, shade, rect, border_radius=radius)
    for x in (6, body.w - 10):
        for y in (6, body.h - 10):
            pygame.draw.rect(art, "#102c2d", (x, y, 4, 4), border_radius=1)
            art.fill("#de8a42", (x+1, y+1, 2, 2))
            art.fill("#fff7b2", (x+1, y+1, 2, 1))
    for x in (15, body.w - 42):
        art.fill("#e1f5d3", (x, 2, 27, 1))
    return pygame.transform.scale(art, (w + 6, h + 6))


def _stamp(pic, x, y, fill, shadow):
    for radius, color in ((6, EDGE), (5, shadow), (4, fill)):
        pygame.draw.circle(pic, color, (x, y), radius)
    pygame.draw.lines(pic, PAPER, False, [(x-3, y), (x-1, y+2), (x+2, y-2)], 2)


def _card(pic, item):
    box = pic.fill
    light, middle, dark = {
        "student_card": ("#c5ffff", "#60dfdf", "#2993c6"),
        "bank_card": ("#a5c5ff", "#6976ee", "#403ba4"),
        "transit_card": ("#fff89d", "#ffbe38", "#f27032"),
    }[item]
    pygame.draw.rect(pic, EDGE, (1, 5, 30, 22), border_radius=4)
    pygame.draw.rect(pic, dark, (3, 7, 26, 18), border_radius=2)
    pygame.draw.rect(pic, middle, (3, 7, 26, 15), border_radius=2)
    box(light, (4, 7, 24, 2))
    box(light, (3, 9, 1, 10))
    box("white", (5, 7, 7, 1))
    if item == "student_card":
        box(PAPER, (5, 11, 10, 11))
        box("#392642", (7, 12, 6, 7))
        box("#392642", (6, 14, 8, 4))
        box("#ffb984", (8, 15, 4, 4))
        box("#ffb984", (9, 14, 1, 1))
        box(BLUE, (6, 20, 8, 2))
        box(BLUE, (7, 19, 6, 1))
        for y, w in ((12, 10), (16, 8), (19, 6)):
            box("#324378", (17, y, w, 2))
        pygame.draw.rect(pic, EDGE, (12, 2, 8, 9), border_radius=2)
        box("#6386e7", (14, 3, 4, 6))
        box(PAPER, (15, 4, 2, 2))
    elif item == "bank_card":
        box(EDGE, (3, 10, 26, 4))
        box("#4b355f", (3, 10, 26, 1))
        box(EDGE, (5, 15, 9, 7))
        box(GOLD, (6, 16, 7, 5))
        box("#fffa9e", (6, 16, 4, 2))
        box(RUST, (9, 16, 1, 5))
        box(RUST, (6, 18, 7, 1))
        for x, color in ((21, RED), (25, GOLD)):
            pygame.draw.circle(pic, color, (x, 19), 3)
    else:
        # Bus windows, wheels and a contactless signal.
        box(EDGE, (5, 10, 14, 11))
        box(PAPER, (6, 11, 12, 8))
        box("#287fb1", (7, 12, 10, 4))
        box("#7feaee", (7, 12, 6, 1))
        box(RED, (7, 17, 2, 1))
        box(RED, (15, 17, 2, 1))
        for x in (7, 14):
            box(EDGE, (x, 20, 3, 3))
        for x, h in ((20, 1), (22, 3), (25, 5)):
            pygame.draw.lines(pic, EDGE, False, [(x, 16-h), (x+1, 16), (x, 16+h)])


def _document(pic, item):
    box = pic.fill
    receipt = item.endswith("receipt")
    if item == "ielts_copy":
        pygame.draw.rect(pic, EDGE, (2, 6, 21, 25), border_radius=2)
        box("#a3b6df", (4, 8, 17, 21))
    pygame.draw.rect(pic, EDGE, (6, 2, 21, 27), border_radius=3)
    box("#e1bb94", (8, 4, 17, 23))
    box(PAPER, (8, 4, 16, 21))
    box("white", (8, 4, 16, 2))
    color = {"ielts_original": RED, "ielts_copy": "#65789b", "english_form": BLUE,
             "english_receipt": "#169b8b", "repair_receipt": "#ec8534",
             "card_payment_receipt": "#e24e6a"}[item]
    box(color, (10, 7, 12, 3))
    for y, w in ((12, 11), (15, 8), (18, 12), (21, 7)):
        box("#8e849c", (10, y, w, 1))
    if item == "ielts_original":
        for x in (17, 22):
            box(EDGE, (x, 22, 5, 9))
            box(RED, (x+1, 22, 3, 7))
        _stamp(pic, 22, 20, GOLD, RUST)
    elif item == "ielts_copy":
        box("#8598bb", (16, 18, 7, 6))
        box(PAPER, (17, 19, 5, 4))
    elif item == "english_form":
        pygame.draw.lines(pic, EDGE, False, [(15, 26), (16, 21), (27, 10), (31, 14),
                                             (20, 25), (15, 26)], 2)
        for dx, shade in enumerate(("#fffb99", GOLD, "#ed8130")):
            pygame.draw.line(pic, shade, (17+dx, 22), (27+dx, 12))
    elif receipt:
        for x in range(9, 24, 4):
            box(EDGE, (x, 26, 2, 3))
        if item == "repair_receipt":
            # A spanner on the maintenance slip.
            pygame.draw.line(pic, EDGE, (16, 28), (26, 18), 7)
            pygame.draw.line(pic, "#85a6cc", (16, 28), (26, 18), 3)
            pygame.draw.circle(pic, EDGE, (25, 18), 6)
            pygame.draw.circle(pic, "#b7e3f2", (25, 18), 4)
            pygame.draw.line(pic, EDGE, (25, 18), (30, 13), 3)
        elif item == "card_payment_receipt":
            _coin(pic, 24, 23)
        else:
            _stamp(pic, 24, 23, "#27cda1", "#0b7778")


def _coin(pic, x, y):
    for radius, color in ((7, EDGE), (6, RUST), (5, GOLD), (4, "#f49a28")):
        pygame.draw.circle(pic, color, (x, y), radius)
    pic.fill("#fff799", (x-1, y-3, 2, 6))
    pic.fill("white", (x-4, y-4, 3, 1))


@lru_cache(maxsize=40)
def icon(item, size):
    pic = pygame.Surface((32, 32), pygame.SRCALPHA)
    box = pic.fill
    if item == "bag":
        for rect, shade, radius in (
            ((10, 1, 12, 10), EDGE, 4), ((12, 3, 8, 6), GOLD, 2), ((14, 5, 4, 4), EDGE, 1),
            ((1, 16, 30, 13), EDGE, 4), ((3, 18, 26, 9), "#b64a38", 2),
            ((4, 5, 24, 26), EDGE, 8), ((6, 7, 20, 22), "#ad3b3f", 6),
            ((6, 7, 19, 19), "#f77939", 6), ((8, 8, 15, 5), GOLD, 2),
            ((7, 17, 18, 12), EDGE, 3), ((9, 19, 14, 8), RUST, 2),
            ((9, 19, 14, 6), "#ffaa3e", 2),
        ):
            pygame.draw.rect(pic, shade, rect, border_radius=radius)
        box(EDGE, (9, 20, 14, 1))
        box(PAPER, (19, 20, 2, 4))
        box(PAPER, (13, 10, 6, 4))
        box(RUST, (15, 11, 2, 2))
    elif item in ("student_card", "bank_card", "transit_card"):
        _card(pic, item)
    elif item == "cash":
        for x, y in ((1, 10), (3, 7), (5, 4)):
            pygame.draw.rect(pic, EDGE, (x, y, 26, 17), border_radius=2)
            box("#48b574", (x+2, y+2, 22, 13))
            box("#a8f497", (x+3, y+2, 20, 10))
        pygame.draw.circle(pic, "#199477", (17, 12), 5)
        box("#9ffac3", (16, 9, 2, 6))
        for x in (9, 24):
            box("#199477", (x, 11, 2, 3))
        _coin(pic, 24, 23)
    elif item == "notebook":
        pygame.draw.rect(pic, EDGE, (5, 2, 23, 28), border_radius=3)
        box("#7341b4", (7, 4, 19, 24))
        box("#b175ee", (8, 4, 17, 17))
        box("#eab0ff", (9, 4, 15, 2))
        box(PAPER, (8, 24, 18, 3))
        box(EDGE, (9, 22, 17, 2))
        box(PAPER, (12, 9, 10, 7))
        box(BLUE, (14, 12, 6, 1))
        box(RED, (19, 25, 4, 6))
        for y in range(6, 22, 5):
            box(EDGE, (3, y, 7, 4))
            box("#c8ddfa", (4, y+1, 5, 2))
    else:
        _document(pic, item)
    return pygame.transform.scale(pic, (size, size))
