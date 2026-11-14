"""Small-pixel campus architecture projected from the authored footprints.

The profiles describe real campus buildings, while the pixels are original
procedural artwork.  Every roof strip retains its supporting ground depth;
large L-shaped buildings therefore do not pop entirely in front of a walker.
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for
from .building_styles import BUILDING_STYLES, UNKNOWN_BUILDING


WALLS = {
    "pale": ("#ddd5b5", "#b7b39c", "#f1e6c8"),
    "gray": ("#b8b7ab", "#8b968f", "#d8d5bf"),
    "sand": ("#ceba93", "#9e947b", "#e8d4ab"),
    "rose": ("#bf9b89", "#90786f", "#e1b8a2"),
    "brick": ("#ad7761", "#805c51", "#ce9b7a"),
    "stone": ("#b3a78f", "#857e72", "#d8c8a7"),
}
ROOFS = {
    "blue": ("#687b94", "#3f526c", "#94a7b6"),
    "slate": ("#727887", "#4c5466", "#9da5ac"),
    "silver": ("#a4b3af", "#727f83", "#d6d8c4"),
    "gray": ("#93988f", "#666f6c", "#bec2ad"),
    "charcoal": ("#586568", "#38494e", "#86918d"),
    "sand": ("#b49a74", "#827359", "#d9c396"),
    "green": ("#7a947a", "#486958", "#a9b58a"),
}
FLOOR_HEIGHT = 7  # Native art pixels; independent of camera zoom.


def _shade(color, amount):
    return tuple(max(0, min(255, round(c * amount))) for c in pygame.Color(color)[:3])


def _rings(shape):
    rings = [[pygame.Vector2((x-shape.bounds.x)*ART_SCALE,
                             (y-shape.bounds.y)*ART_SCALE) for x, y in poly]
             for poly in shape.polygons if len(poly) >= 3]
    if not rings:
        rings = [[pygame.Vector2(x*ART_SCALE, y*ART_SCALE)
                  for x, y in shape.mask.outline()]]
    return [ring for ring in rings if len(ring) >= 3]


def _contains(ring, point):
    x, y = point
    return sum((a.y > y) != (b.y > y) and
               x < a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y)
               for a, b in zip(ring, ring[1:]+ring[:1])) % 2


def _front_edges(rings, height):
    for index, ring in enumerate(rings):
        pairs = list(zip(ring, ring[1:]+ring[:1]))
        area = sum(a.cross(b) for a, b in pairs)
        hole = sum(_contains(other, ring[0]) for j, other in enumerate(rings)
                   if index != j) % 2
        winding = 1 if (area > 0) != bool(hole) else -1
        for a, b in pairs:
            edge = b-a
            if edge.length_squared() < 4:
                continue
            normal = pygame.Vector2(edge.y, -edge.x)*winding
            if normal.dot(pygame.Vector2(2, height)) > 0:
                yield a, b, normal.normalize()


def _native_mask(mask):
    return pygame.mask.from_surface(pygame.transform.scale(
        mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (mask.get_size()[0]*ART_SCALE, mask.get_size()[1]*ART_SCALE)))


def _roof(mask, rings, profile, identifier):
    base, dark, light = ROOFS[profile.roof_color]
    image = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    image.fill(base)
    rng = Random(seed_for(identifier))
    width, height = image.get_size()
    # Small connected pixel clusters, never a smooth noise or gradient filter.
    for _ in range(max(1, width*height//42)):
        x, y = rng.randrange(width), rng.randrange(height)
        pygame.draw.rect(image, rng.choice((dark, light, base)),
                         (x, y, rng.choice((1, 2, 3)), 1))
    edges = [b-a for ring in rings for a, b in zip(ring, ring[1:]+ring[:1])]
    along = max(edges, key=lambda v: v.length_squared()).normalize()
    if along.x < 0:
        along = -along
    across = along.rotate(90)
    points = [p for ring in rings for p in ring]
    us, vs = [p.dot(along) for p in points], [p.dot(across) for p in points]
    left, top, right, bottom = min(us), min(vs), max(us), max(vs)
    w, h = right-left, bottom-top

    def panel(color, u0, v0, u1, v1):
        pygame.draw.polygon(image, color, [along*(left+w*u)+across*(top+h*v)
                            for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])

    treatment = profile.roof
    if treatment in ("ridge", "metal", "barrel"):
        if treatment == "ridge":
            panel(light, 0, 0, 1, .48)
            panel(dark, 0, .51, 1, 1)
        elif treatment == "barrel":
            for i, color in enumerate((dark, base, light, light, base, dark)):
                panel(color, 0, i/6, 1, (i+1)/6)
        for v in range(math.floor(top), math.ceil(bottom), 4):
            pygame.draw.line(image, dark, along*left+across*v,
                             along*right+across*v)
            pygame.draw.line(image, light, along*left+across*(v+1),
                             along*right+across*(v+1))
        if treatment == "ridge":
            pygame.draw.line(image, "#d2d4ba", along*left+across*((top+bottom)/2),
                             along*right+across*((top+bottom)/2), 2)
    else:
        for v in range(math.floor(top), math.ceil(bottom), 12):
            pygame.draw.line(image, dark, along*left+across*v, along*right+across*v)
        if treatment in ("terrace", "garden", "parapet", "mechanical"):
            panel(dark, .12, .17, .88, .83)
            panel(light, .12, .13, .88, .74)
            panel(base, .17, .20, .83, .69)
        if treatment == "garden":
            for lo, hi in ((.22, .46), (.54, .78)):
                panel("#3c6050", lo, .29, hi, .65)
                panel("#829864", lo+.02, .30, hi-.02, .58)
        if treatment == "skylight":
            panel("#384f64", .24, .29, .76, .65)
            panel("#8ca9b1", .26, .30, .74, .58)
            for u in (.35, .46, .57, .68):
                panel("#4e6979", u, .30, u+.018, .61)
        if treatment == "library":
            # Curved front hall and the tall, rectangular rear library wing.
            pygame.draw.ellipse(image, dark, (width*.05, height*.08, width*.57, height*.66))
            pygame.draw.ellipse(image, "#c4c8b7", (width*.07, height*.06, width*.52, height*.58))
            pygame.draw.ellipse(image, "#718d95", (width*.18, height*.19, width*.29, height*.29))
            panel(light, .17, .61, .91, .89)
            panel("#6f8d8e", .20, .65, .88, .82)
        if treatment in ("parapet", "terrace", "mechanical", "flat"):
            count = min(10, max(1, width*height//3200))
            for _ in range(count):
                if width < 15 or height < 13:
                    break
                x, y = rng.randrange(4, width-10), rng.randrange(4, height-9)
                if not mask.get_at((x+4, y+3)):
                    continue
                pygame.draw.rect(image, dark, (x+2, y+3, 8, 6))
                pygame.draw.rect(image, "#c0c5b3", (x, y, 8, 5))
                pygame.draw.line(image, "#7d8d87", (x+1, y+2), (x+6, y+2))
    # Large flat roof panels still need hand-sized pixel clusters after the
    # inset/terrace fills above. Sparse paired pixels keep their broad color
    # masses while avoiding a perfectly uniform vector-looking center.
    for _ in range(max(1, width*height//32)):
        x, y = rng.randrange(width), rng.randrange(height)
        color = image.get_at((x, y))
        color = _shade(color, rng.choice((.92, 1.07)))
        pygame.draw.line(image, color, (x, y), (min(width-1, x+rng.choice((0, 1, 2))), y))
    for offset, color in (((-2, -2), dark), ((1, 1), light)):
        rim = mask.copy()
        rim.erase(mask, offset)
        rim.to_surface(image, setcolor=color, unsetcolor=None)
    image.blit(mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
               (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return image


def _wall(a, b, normal, height, profile, identifier):
    # Image uses roof coordinates; its lower edge lands exactly on the SVG.
    floor = max(1, profile.floors)
    drop = pygame.Vector2(2, height)
    quad = [a-drop, b-drop, b, a]
    box = pygame.Rect(math.floor(min(p.x for p in quad))-1,
                      math.floor(min(p.y for p in quad))-1,
                      math.ceil(max(p.x for p in quad))-math.floor(min(p.x for p in quad))+3,
                      math.ceil(max(p.y for p in quad))-math.floor(min(p.y for p in quad))+3)
    image = pygame.Surface(box.size, pygame.SRCALPHA)
    start = a-drop-pygame.Vector2(box.topleft)
    across = (b-a).normalize()
    length = a.distance_to(b)
    base, dark, light = WALLS[profile.wall]
    if normal.x > .4:
        base, dark, light = (_shade(c, .82) for c in (base, dark, light))
    down = drop/height

    def panel(color, x0, y0, x1, y1):
        pygame.draw.polygon(image, color,
            [start+across*x+down*y for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])

    panel(base, 0, 0, length, height)
    panel(dark, 0, height-3, length, height)
    panel(light, 0, 1, length, 2)
    # Courses and window rhythms keep large traced facades richly readable.
    for f in range(floor):
        top = 4+f*FLOOR_HEIGHT
        panel(light, 0, top+4, length, top+5)
        if profile.wall == "brick":
            for x in range((f % 2)*5, round(length), 10):
                panel(dark, x, top+4, min(x+1, length), top+6)
        if profile.windows == "blank":
            continue
        if profile.windows == "lobby" and f != floor-1:
            continue
        if profile.windows in ("ribbon", "glass", "open", "lobby"):
            panel("#3b5361", 1, top, max(1, length-1), top+3)
            panel("#78949a", 1, top, max(1, length-1), top+1)
            for x in range(5, round(length)-1, 8):
                panel(light, x, top, min(x+1, length), top+3)
        else:
            pitch = 9 if profile.windows in ("frame", "balcony") else 7
            for x in range(3, round(length)-3, pitch):
                end = min(length-2, x+(6 if pitch == 9 else 4))
                panel(dark, x-1, top-1, end+1, top+4)
                panel("#405665", x, top, end, top+3)
                panel("#819ba0", x, top, end, top+1)
                if profile.windows in ("frame", "balcony"):
                    panel(light, x-1, top+3, end+1, top+4)
    # Deterministic two-pixel chips read as stone/brick rather than a gradient.
    rng = Random(seed_for(identifier))
    for _ in range(round(length*height/100)):
        x, y = rng.uniform(1, max(1, length-2)), rng.randrange(max(1, height))
        if y % FLOOR_HEIGHT in (0, 1):
            panel(light if rng.random() < .5 else dark, x, y, min(length, x+2), y+1)
    return image, box


def building_props(shape):
    """Return individually depth-sorted facade panels and thin roof strips."""
    rings = _rings(shape)
    if not rings:
        return []
    profile = BUILDING_STYLES.get(shape.name, UNKNOWN_BUILDING)
    height = 5+FLOOR_HEIGHT*profile.floors
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []
    mask = _native_mask(shape.mask)
    roof = _roof(mask, rings, profile, shape.id)
    # Short edge panels vary their depth with the supporting ground edge.
    for edge_index, (a, b, normal) in enumerate(_front_edges(rings, height)):
        length = a.distance_to(b)
        sections = max(1, math.ceil(length/12))
        for index in range(sections):
            first, last = a.lerp(b, index/sections), a.lerp(b, (index+1)/sections)
            image, rect = _wall(first, last, normal, height, profile,
                                f"{shape.id}-{edge_index}-{index}")
            # The complete raised roof plane is above every facade of this
            # building, including courtyards and projecting wings. Remove that
            # overlap before depth sorting so a nearby panel cannot pierce a
            # more distant roof strip from the same complex footprint.
            visible = pygame.mask.from_surface(image)
            visible.erase(mask, (-2-rect.x, -height-rect.y))
            image.blit(visible.to_surface(setcolor=(255, 255, 255, 255),
                                          unsetcolor=(0, 0, 0, 0)), (0, 0),
                       special_flags=pygame.BLEND_RGBA_MULT)
            rect.move_ip(round(origin.x), round(origin.y))
            depth = shape.bounds.y+(first.y+last.y)/(2*ART_SCALE)
            props.append(Prop(image, rect, depth, "building-wall"))
    # A strip's depth belongs to its unraised footprint row, not its screen Y.
    for y in range(0, roof.get_height(), 3):
        region = pygame.Rect(0, y, roof.get_width(), min(3, roof.get_height()-y))
        strip = roof.subsurface(region).copy()
        if not pygame.mask.from_surface(strip).count():
            continue
        rect = strip.get_rect(topleft=(round(origin.x)-2, round(origin.y)+y-height))
        props.append(Prop(strip, rect, shape.bounds.y+(y+region.height)/ART_SCALE,
                          "building-roof"))
    return props
