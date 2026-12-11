"""Palette and font lookup shared by the HUD, maps and loading screen."""
import functools

import pygame

CJK_FONTS = "microsoftjhenghei,notosanscjk,arialunicode,dejavusans"

INK = "#183c34"
PANEL = "#213f37"
PAPER = "#f3f1e6"
MUTED = "#a9c5b4"
GOLD = "#f2cc77"


@functools.cache
def cjk_font_path():
    """`match_font` scans the system font list; do it once per run."""
    return pygame.font.match_font(CJK_FONTS)
