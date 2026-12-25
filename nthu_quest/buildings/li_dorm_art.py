"""Li Dormitory, from the Housing Office exterior and entrance photographs.

https://sthousing.site.nthu.edu.tw/p/404-1254-13683.php?Lang=zh-tw
"""
from random import Random

import pygame

from ..art_types import ART_SCALE, Prop, seed_for
from ..flat_roof_art import FlatRoof, WHITE as MEMBRANE


STOREY = 14
HEIGHT = STOREY * 4 + 4
WHITE = "#f6f4df"
INK = "#27333e"
STEEL = "#656f76"


def _window(wall, x, y, width, rng, *, ac=False, ground=False):
    """Aluminium transoms, drawn curtains and a box condenser on brackets."""
    wall.fill("#848685", (x-1, y-1, width+2, 10))
    wall.fill(WHITE, (x, y, width, 9))
    wall.fill("#344552", (x+1, y+1, width-2, 7))
    for left, right in ((x+1, x+width//2), (x+width//2+1, x+width-1)):
        if rng.randrange(5):
            curtain = rng.choice(("#85a699", "#a3bbab") if ground else
                                 ("#819da9", "#9bafb4", "#718895", "#b4b3a3"))
            wall.fill(curtain, (left, y+1, right-left, 6))
            wall.fill("#d5e0d7", (left, y+1, 1, 5))
        else:
            wall.fill("#678896", (left, y+1, right-left, 2))
    wall.fill("#dce3d9", (x, y+4, width, 1))
    wall.fill(WHITE, (x+width//2, y, 1, 9))
    if ac:
        cx = x+width//2-2
        wall.fill("#73787b", (cx+1, y+8, 6, 5))
        wall.fill("#daddd0", (cx, y+7, 6, 5))
        wall.fill(WHITE, (cx, y+7, 6, 1))
        wall.fill("#4b5962", (cx+1, y+8, 3, 3))
        wall.fill("#93a09e", (cx+2, y+9, 1, 1))
        wall.fill(STEEL, (cx+1, y+12, 1, 1))


def _facade(edge, width, rng):
    wall = pygame.Surface((width, HEIGHT))
    side = edge in (5, 7, 11, 15, 17)
    tile, seam, glint = (("#a3a7a9", "#92999e", "#c3c6c2") if side else
                         ("#c5c6bf", "#b0b3af", "#eae9da"))
    wall.fill(tile)
    for _ in range(width*2):
        wall.fill(rng.choice((seam, glint)), (rng.randrange(width), rng.randrange(HEIGHT), 2, 1))
    wall.fill(glint, (0, 0, width, 3))
    wall.fill(seam, (width-1, 0, 1, HEIGHT))
    wall.fill(STEEL, (0, HEIGHT-2, width, 2))

    if edge == 16:
        # The three perforated brick panels sit immediately over the doorway.
        for floor in range(3):
            top = 3+floor*STOREY
            wall.fill("#804937", (1, top, width-2, 11))
            for y in range(0, 11, 2):
                for x in range(1+(y//2)%2, width-1, 2):
                    wall.set_at((x, top+y), "#3b2728")
                    if y < 10:
                        wall.set_at((x, top+y+1), "#b37350")
        wall.fill(INK, (0, HEIGHT-15, width, 15))
        for x in (1, width//2+1):
            wall.fill("#476573", (x, HEIGHT-11, 3, 10))
            wall.fill("#a0c1c1", (x, HEIGHT-10, 1, 6))
            wall.fill(WHITE, (x+1, HEIGHT-8, 2, 2))
    elif edge in (14, 24, 12, 26, 18, 6):
        # Five rooms on each long elevation. The service centre has two
        # wider glazed bays and a small enamel sign above the ground floor.
        bays = 5 if edge in (14, 24) else 2
        for i in range(bays):
            left, right = round(i*width/bays), round((i+1)*width/bays)
            wall.fill(seam, (left, 3, 1, HEIGHT-5))
            for f in range(4):
                _window(wall, left+2, 5+f*STOREY, right-left-3, rng,
                        ac=edge in (14, 24), ground=f == 3)
        if edge == 18:
            wall.fill("#766140", (2, HEIGHT-19, 13, 6))
            wall.fill("#f5dc92", (2, HEIGHT-19, 12, 5))
            for y in (HEIGHT-18, HEIGHT-16):
                for x in (3, 6, 9, 11):
                    wall.fill("#624e3c", (x, y, 2, 1))
    elif edge in (5, 7, 11):
        # Recessed stair windows break up the shaded end walls.
        for y in range(7, HEIGHT-5, STOREY):
            wall.fill(glint, (width//2-3, y, 6, 8))
            wall.fill("#506270", (width//2-2, y+1, 4, 6))
            wall.fill("#869ca5", (width//2-2, y+2, 4, 2))
    return wall


# 齋 禮, read right to left as on the projecting entrance lintel.
_SIGN = (
    "000010000 010001010",
    "111111111 000011111",
    "010101010 111010101",
    "101010101 001011111",
    "010111010 010000000",
    "011111110 111011111",
    "010010010 010010001",
    "011010110 010011111",
    "100010010 010001010",
    "000000000 010011111",
)


def _porch():
    """Local origin (14, 30) is the centre of the existing threshold."""
    image = pygame.Surface((34, 44), pygame.SRCALPHA)
    # Offset the canopy from the wall and keep the tiny lettering legible.
    for x in range(23):
        top = 8-round((x-11)*.30)
        image.fill(STEEL, (x+3, top, 1, 14))
        image.fill("#dfdfd4", (x+3, top, 1, 13))
        image.fill(WHITE, (x+3, top, 1, 2))
        if 2 <= x <= 20:
            for y, row in enumerate(_SIGN):
                if row[x-2] == "1":
                    image.set_at((x+3, top+2+y), INK)

    def point(x, d, z=0):
        return round(14+x*.83+d*.56), round(30-x*.56+d*.83-z)

    def line(color, p, q):
        pygame.draw.line(image, color, point(*p), point(*q))

    # Short flight of steps, adjacent ramp and stainless handrails.
    pygame.draw.polygon(image, "#aaa697", [point(-10, 0), point(5, 0),
                                          point(5, 10), point(-10, 10)])
    for d in range(0, 6, 2):
        line(STEEL, (-5, d+1), (5, d+1))
        line("#ece5ce", (-5, d), (5, d))
    for x in (-10, -5, 5):
        for d in (0, 5, 10):
            line(STEEL, (x, d), (x, d, 5))
        line(INK, (x, 0, 4), (x, 10, 4))
        line(WHITE, (x, 0, 5), (x, 10, 5))
    for x, y in ((26, 29), (30, 27)):
        image.fill("#785445", (x, y, 3, 3))
        image.fill("#c3835b", (x, y, 3, 1))
        image.fill("#426744", (x-1, y-3, 4, 3))
        image.fill("#96ad55", (x, y-4, 2, 2))
    return image


def _roof(mask, ring, rng):
    """Two plain concrete wings, small tanks and a white plant room uphill."""
    corner = min(ring, key=lambda p: p.x)
    deck = FlatRoof(mask.get_size(), corner, (72, -46), rng)
    deck.kerb((32, 0), (32, 44))
    deck.vents(34, 110, -4, 5)
    deck.block(28, 2, 9, 12, 4)
    deck.block(28, 32, 9, 9, 4)
    deck.tank(22, 24, 5)
    for u, w in ((70, 4), (103, 4)):                 # Drains between the falls of the deck.
        deck.panel("#5f5e5a", u, 13, w, 9)
    deck.vents(136, 202, -54, 5)
    deck.block(131, -48, 12, 9, 4, MEMBRANE)
    deck.block(146, -50, 20, 11, 5, MEMBRANE)
    deck.tank(196, -40, 5)
    return deck.finish(mask)


def li_dorm_props(shape, rings, mask):
    """Align each elevation to the traced wings, independent of SVG winding."""
    if len(rings) != 1 or len(rings[0]) != 28:
        return []
    ring = rings[0]
    start = min(range(len(ring)), key=lambda i: ring[i].y)
    ring = ring[start:]+ring[:start]
    if ring[1].x > ring[0].x:
        ring = ring[:1]+ring[:0:-1]
    if not (68 < ring[15].x-ring[14].x < 73 and 8 < ring[17].x-ring[16].x < 11):
        return []
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    rng = Random(seed_for(shape.id))
    props = []

    def emit(image, x, y, depth, kind="building-wall"):
        rect = image.get_rect(topleft=(origin.x+x, origin.y+y))
        props.append(Prop(image, rect, (origin.y+depth)/ART_SCALE, kind, ("building", shape.id)))

    # Shear complete window rows one column at a time, then give each
    # narrow strip the depth of the ground directly beneath it.
    for edge, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
        width = round(b.x)-round(a.x)
        if width <= 0:
            continue
        wall = _facade(edge, width, rng)
        for left in range(0, width, 4):
            cols = range(left, min(left+4, width))
            feet = [round(a.y+(b.y-a.y)*x/width) for x in cols]
            top = min(feet)-HEIGHT-3
            strip = pygame.Surface((len(cols), max(feet)-top), pygame.SRCALPHA)
            for x, foot in enumerate(feet):
                y = foot-top-HEIGHT
                strip.fill(WHITE, (x, y-3, 1, 3))
                strip.blit(wall, (x, y), (left+x, 0, 1, HEIGHT))
            emit(strip, round(a.x)+left, top, feet[len(feet)//2])

    roof = _roof(mask, ring, rng)
    for y in range(0, roof.get_height(), 3):
        row = roof.subsurface((0, y, roof.get_width(), min(3, roof.get_height()-y)))
        box = row.get_bounding_rect()
        if box:
            emit(row.subsurface(box).copy(), box.x, y-HEIGHT+box.y, y+box.bottom, "building-roof")

    door = (ring[16]+ring[17])/2
    emit(_porch(), round(door.x)-14, round(door.y)-30, ring[18].y+1)
    return props
