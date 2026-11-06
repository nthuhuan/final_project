"""Hand-drawn pixel frames for a student in a purple hoodie."""
import pygame

from .campus_art import Prop


PALETTE = {
    "o": "#292739", "h": "#453b50", "H": "#696072",
    "s": "#edb180", "S": "#ffe0ae", "e": "#4d3c48",
    "p": "#7663ac", "P": "#aa90d6", "w": "#e2c7f0",
    "b": "#af744b", "B": "#e5ad69", "n": "#424962", "N": "#66708a",
}

# Right-facing frames are mirrored for left. Each row is one native pixel high.
BODIES = {
    "down": (
        "....ooooo....",
        "...oHHHHho...",
        "..oHHHhhhho..",
        "..oHhhhSSho..",
        "..ohSSSSSho..",
        "..osSeSeSso..",
        "...oSSsSSo...",
        "....ossso....",
        "...opPPppo...",
        "..obwPPwppo..",
        "..oSPPPppSo..",
        "...oPPpppo...",
        "...onnnno....",
    ),
    "up": (
        "....ooooo....",
        "...oHHHHho...",
        "..oHHHhhhho..",
        "..oHhhhhhho..",
        "..oHhhhhhho..",
        "...ohhhhho...",
        "...osshsso...",
        "....oppso....",
        "...opppppo...",
        "..oPBBBBppo..",
        "..oSBbbBpSo..",
        "...oBbbBo....",
        "...onnnno....",
    ),
    "right": (
        "....ooooo....",
        "...oHHHHho...",
        "...oHHhhhho..",
        "...oHhhhSho..",
        "...ohhSSSeo..",
        "...ohsSSSSso.",
        "....oSSSsoo..",
        ".....osso....",
        "...ooPPpo....",
        "..oBBpPppo...",
        "..oBbpPSpso..",
        "...oBpppo....",
        "....onnno....",
    ),
}

FEET = (
    ("...oNonNo....", "...oNo.No....", "...ooo.oo...."),
    ("..oNNo.No....", "..oNo..oo....", "..ooo........"),
    ("...oN.onNo...", "...oo..oNo...", ".......ooo..."),
)


def make_frame(body, feet, rise):
    image = pygame.Surface((13, 20), pygame.SRCALPHA)
    pygame.draw.ellipse(image, (40, 45, 56, 110), (1, 16, 11, 4))
    for y, row in enumerate(body + feet, start=2 - rise):
        for x, pixel in enumerate(row):
            if pixel != ".":
                image.set_at((x, y), PALETTE[pixel])
    return image


class StudentSprite:
    def __init__(self):
        self.frames = {
            direction: [make_frame(body, feet, bool(index)) for index, feet in enumerate(FEET)]
            for direction, body in BODIES.items()
        }
        self.frames["left"] = [pygame.transform.flip(frame, True, False)
                               for frame in self.frames["right"]]

    def place(self, player):
        # Alternate feet with a neutral frame in between.
        step = (1, 0, 2, 0)[int(player.stride / 4) % 4] if player.stride else 0
        image = self.frames[player.facing][step]
        x, y = map(round, player.position)
        return Prop(image, image.get_rect(midbottom=(x, y + 2)), y)
