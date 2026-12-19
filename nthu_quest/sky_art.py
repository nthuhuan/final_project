"""Supersampled campus jet with a purple and gold livery."""
from functools import lru_cache

import pygame


@lru_cache(maxsize=1)
def _jet_art():
    # Draw in design coordinates. Rotate at 4x resolution before downsampling.
    unit = 4
    image = pygame.Surface((204 * unit, 136 * unit), pygame.SRCALPHA)
    ink, silver, white = "#29374e", "#9bb2c8", "#fffdf4"
    violet, plum, gold = "#8444ae", "#52257d", "#ffcf68"

    def polygon(colour, *points):
        pygame.draw.polygon(image, colour, [(x * unit, y * unit) for x, y in points])

    def oval(colour, x, y, w, h):
        pygame.draw.ellipse(image, colour, (x * unit, y * unit, w * unit, h * unit))

    def engine(x, y):
        # Tapered nacelle with a polished intake rim.
        polygon(ink, (x, y + 4), (x + 12, y), (x + 29, y), (x + 29, y + 18),
                (x + 12, y + 18), (x, y + 13))
        polygon(silver, (x + 4, y + 6), (x + 13, y + 2), (x + 29, y + 2), (x + 29, y + 16),
                (x + 12, y + 16), (x + 4, y + 12))
        polygon(white, (x + 4, y + 6), (x + 13, y + 2), (x + 29, y + 2), (x + 29, y + 8), (x + 4, y + 10))
        polygon(violet, (x + 6, y + 10), (x + 28, y + 9), (x + 28, y + 14), (x + 12, y + 14))
        oval(ink, x + 23, y, 13, 18)
        oval("#dfe9f3", x + 25, y + 2, 9, 14)
        oval(ink, x + 26, y + 4, 7, 11)
        oval(silver, x + 27, y + 8, 3, 3)

    # Far swept wing, winglet and engine.
    polygon(ink, (86, 60), (46, 10), (43, 1), (50, 1), (58, 8), (131, 59))
    polygon(silver, (88, 58), (51, 11), (57, 11), (125, 58))
    polygon("#dce7f0", (100, 57), (55, 11), (60, 13), (124, 58))
    polygon(violet, (49, 10), (46, 3), (49, 3), (57, 10))
    engine(89, 30)

    # Tail and cabin, lit from above.
    polygon(ink, (25, 67), (3, 24), (18, 24), (62, 60))
    polygon(violet, (26, 64), (7, 26), (17, 26), (57, 60))
    polygon(plum, (26, 62), (14, 40), (51, 56))
    polygon(gold, (19, 36), (29, 39), (25, 40), (34, 48), (23, 44), (27, 43))
    polygon(ink, (14, 62), (55, 53), (151, 53), (163, 54), (173, 58),
            (184, 66), (194, 70), (198, 74), (198, 78), (194, 82),
            (184, 85), (162, 87), (74, 87), (47, 82), (14, 69))
    polygon("#b1c5d7", (17, 64), (55, 55), (151, 55), (163, 56), (172, 60),
            (183, 68), (193, 72), (196, 75), (196, 77), (193, 80), (183, 83),
            (161, 85), (75, 85), (48, 80), (17, 68))
    polygon(white, (17, 64), (55, 55), (151, 55), (163, 56), (172, 60),
            (183, 68), (193, 72), (196, 75), (187, 78), (86, 79), (37, 73), (17, 67))
    polygon(plum, (17, 64), (67, 72), (193, 74), (176, 80), (75, 80), (43, 76), (17, 68))
    polygon(violet, (17, 64), (67, 71), (193, 74), (154, 77), (70, 76))
    polygon(gold, (44, 77), (75, 80), (177, 80), (157, 82), (75, 82))

    # Cockpit glazing, cabin windows and horizontal stabilizer.
    polygon(ink, (162, 60), (173, 60), (184, 68), (161, 68))
    polygon("#80cde1", (164, 62), (169, 62), (171, 66), (163, 66))
    polygon("#bce8ed", (172, 62), (174, 62), (180, 66), (174, 66))
    for x in range(59, 153, 10):
        oval(ink, x, 61, 6, 8)
        oval("#91c9de", x + 1, 62, 4, 3)
    polygon(ink, (30, 65), (54, 67), (13, 91), (2, 91))
    polygon("#ccdce9", (31, 67), (47, 68), (13, 89), (8, 89))

    # Near wing with a bright leading edge and a purple upturned tip.
    polygon(ink, (88, 75), (138, 75), (57, 131), (42, 131), (39, 116), (46, 116))
    polygon(silver, (89, 77), (131, 77), (56, 129), (45, 129))
    polygon("#e4edf4", (100, 77), (131, 77), (56, 129), (50, 129))
    polygon(white, (121, 77), (132, 77), (56, 129), (53, 129))
    polygon(violet, (45, 129), (42, 118), (46, 118), (56, 129))
    polygon(ink, (97, 91), (113, 86), (119, 100), (103, 100))
    engine(93, 94)
    return image


@lru_cache(maxsize=12)
def jet_sprite(facing_left, size, angle):
    image = _jet_art()
    if facing_left:
        image = pygame.transform.flip(image, True, False)
    image = pygame.transform.rotate(image, angle)
    image = image.subsurface(image.get_bounding_rect())
    scale = size / max(image.get_size())
    return pygame.transform.smoothscale(image, tuple(round(n * scale) for n in image.get_size()))
