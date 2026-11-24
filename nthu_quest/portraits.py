"""Crisp 24x24 pixel-art portraits for RPG-style character speech dialogs."""
from functools import lru_cache

import pygame


PORTRAIT_SPECS = {
    "protagonist": {
        "bg": "#c8d5c2", "bg_accent": "#b5c6ae",
        "hair": "#40333d", "hair_light": "#70505a", "hair_style": "bob",
        "skin": "#e8b18d", "skin_light": "#ffdab1", "skin_dark": "#bb7c70",
        "outfit": "#7860a0", "outfit_light": "#a18abd", "outfit_dark": "#50416e",
        "shirt": "#e4d5b1", "glasses": False, "cap": None, "badge": None,
        "strap": "#435b54",
    },
    "teacher": {
        "bg": "#d8cfbe", "bg_accent": "#c6baa5",
        "hair": "#363338", "hair_light": "#6e6973", "hair_style": "neat",
        "skin": "#e6b08c", "skin_light": "#fbd6ae", "skin_dark": "#b87a6e",
        "outfit": "#56635a", "outfit_light": "#7a8a7f", "outfit_dark": "#3a453e",
        "shirt": "#f0ead8", "glasses": True, "cap": None, "badge": None,
        "strap": None,
    },
    "clerk": {
        "bg": "#dce0cb", "bg_accent": "#c8cfb6",
        "hair": "#4e362c", "hair_light": "#7a5848", "hair_style": "bob",
        "skin": "#ebb692", "skin_light": "#ffdfb8", "skin_dark": "#be8174",
        "outfit": "#4b7a62", "outfit_light": "#6fa187", "outfit_dark": "#325744",
        "shirt": "#f3ebd7", "glasses": False, "cap": None, "badge": "#f2cc77",
        "strap": None,
    },
    "dorm_staff": {
        "bg": "#cdd8dc", "bg_accent": "#b9c8ce",
        "hair": "#2f2c33", "hair_light": "#55505c", "hair_style": "short",
        "skin": "#e5af8a", "skin_light": "#fad4ac", "skin_dark": "#b5796c",
        "outfit": "#4a6b82", "outfit_light": "#6d91ab", "outfit_dark": "#31495c",
        "shirt": "#edf0f2", "glasses": False, "cap": None, "badge": "#e6c36e",
        "strap": None,
    },
    "office_staff": {
        "bg": "#dcd0d2", "bg_accent": "#c9b9bc",
        "hair": "#3b2c35", "hair_light": "#664e5c", "hair_style": "bun",
        "skin": "#e9b38f", "skin_light": "#ffdcb4", "skin_dark": "#bc7e71",
        "outfit": "#6e4e63", "outfit_light": "#946f87", "outfit_dark": "#4d3445",
        "shirt": "#f4efe6", "glasses": True, "cap": None, "badge": None,
        "strap": None,
    },
    "security_staff": {
        "bg": "#cbd2dc", "bg_accent": "#b6c0ce",
        "hair": "#2c2b30", "hair_light": "#504e57", "hair_style": "short",
        "skin": "#e2aa85", "skin_light": "#f7cfa6", "skin_dark": "#b07366",
        "outfit": "#2f435c", "outfit_light": "#4d6787", "outfit_dark": "#1d2c3f",
        "shirt": "#e9edf2", "glasses": False, "cap": "#2f435c", "badge": "#f2cc77",
        "strap": None,
    },
}

INK = "#292b37"


@lru_cache(maxsize=16)
def portrait_image(role):
    """Build a 24x24 pixel-art bust portrait for the given speaker role."""
    spec = PORTRAIT_SPECS.get(role, PORTRAIT_SPECS["protagonist"])
    surf = pygame.Surface((24, 24), pygame.SRCALPHA)

    def px(color, rect):
        pygame.draw.rect(surf, color, rect)

    # Subtle textured background
    surf.fill(spec["bg"])
    px(spec["bg_accent"], (0, 18, 24, 6))
    px(spec["bg_accent"], (0, 0, 24, 2))

    # Optional hair bun behind head
    if spec["hair_style"] == "bun":
        px(INK, (16, 4, 5, 5))
        px(spec["hair"], (17, 5, 3, 3))
        px(spec["hair_light"], (17, 5, 2, 1))

    # Shoulders & outfit
    px(INK, (3, 17, 18, 7))
    px(spec["outfit"], (4, 18, 16, 6))
    px(spec["outfit_light"], (5, 18, 5, 3))
    px(spec["outfit_dark"], (15, 19, 5, 5))
    # Shirt V-neck / collar
    px(INK, (9, 17, 6, 4))
    px(spec["shirt"], (10, 17, 4, 5))
    if spec["strap"]:
        px(spec["strap"], (6, 18, 2, 6))
        px(spec["strap"], (16, 18, 2, 6))
    if spec["badge"]:
        px(spec["badge"], (15, 20, 3, 2))

    # Neck
    px(INK, (9, 14, 6, 4))
    px(spec["skin_dark"], (10, 15, 4, 2))
    px(spec["skin"], (10, 16, 4, 2))

    # Head silhouette & hair base
    px(INK, (5, 3, 14, 12))
    px(INK, (6, 2, 12, 2))
    px(INK, (7, 14, 10, 2))
    px(spec["hair"], (6, 3, 12, 7))
    px(spec["hair_light"], (7, 3, 6, 2))
    px(spec["hair_light"], (6, 5, 2, 2))
    if spec["hair_style"] == "bob":
        px(INK, (5, 9, 2, 6))
        px(INK, (17, 9, 2, 6))
        px(spec["hair"], (6, 9, 2, 5))
        px(spec["hair"], (16, 9, 2, 5))

    # Face
    px(spec["skin"], (7, 7, 10, 8))
    px(spec["skin_light"], (8, 7, 8, 5))
    px(spec["skin_dark"], (8, 14, 8, 1))
    # Ears
    px(spec["skin"], (6, 10, 1, 2))
    px(spec["skin"], (17, 10, 1, 2))

    # Bangs
    px(spec["hair"], (7, 6, 4, 2))
    px(spec["hair"], (12, 6, 5, 2))
    px(spec["hair"], (10, 6, 2, 1))

    # Eyes
    px(INK, (8, 10, 2, 2))
    px(INK, (14, 10, 2, 2))
    px("#ffffff", (8, 10, 1, 1))
    px("#ffffff", (14, 10, 1, 1))
    # Subtle warm cheeks
    px("#e69583", (7, 12, 1, 1))
    px("#e69583", (16, 12, 1, 1))
    # Friendly mouth
    px(spec["skin_dark"], (10, 13, 4, 1))

    # Optional glasses
    if spec["glasses"]:
        frame = "#3d332c"
        px(frame, (7, 9, 4, 1))
        px(frame, (7, 12, 4, 1))
        px(frame, (7, 9, 1, 4))
        px(frame, (10, 9, 1, 4))
        px(frame, (11, 10, 2, 1))
        px(frame, (13, 9, 4, 1))
        px(frame, (13, 12, 4, 1))
        px(frame, (13, 9, 1, 4))
        px(frame, (16, 9, 1, 4))

    # Optional security cap
    if spec["cap"]:
        px(INK, (5, 2, 14, 5))
        px(spec["cap"], (6, 3, 12, 3))
        px(spec["outfit_light"], (7, 3, 10, 1))
        px("#f2cc77", (11, 4, 2, 1))
        px(INK, (4, 6, 16, 2))
        px(spec["outfit_dark"], (5, 6, 14, 1))

    return surf
