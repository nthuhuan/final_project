"""Original pixel treatments for the seven named campus landmark areas.

Reference photographs: NTHU Physical Education Office facility galleries and
a visitor's photo sphere of March 2022 (the roller rink is pale washed stone
inlaid with grey curves) and one of October 2020 (the basketball courts: green
inside brick-red margins, lilac keys, grey centre circles). President Mei's tomb lives in mei_tomb_art and
the brick platform between 工程一館 and 科儀中心 in platform_art. The track, the
baseball field and the volleyball and tennis courts are in sports_art.
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for
from .mei_tomb_art import mei_ground, mei_props
from .platform_art import GROUNDS as PLATFORM_GROUNDS, platform_ground
from .ground_art import GROUNDS as NAMED_GROUNDS, named_ground
from .sports_art import FIELDS, field_ground, field_props
from .vegetation_art import make_texture


def _frame(shape):
    """Retain the SVG's rotation, rather than drawing inside its axis box."""
    polygons = [list(poly) for poly in shape.polygons if len(poly) >= 3]
    if not polygons:
        polygons = [list(shape.mask.outline())]
        polygons = [[(x+shape.bounds.x, y+shape.bounds.y) for x, y in polygons[0]]]
    points = [pygame.Vector2(p) for poly in polygons for p in poly]
    edges = [pygame.Vector2(b)-pygame.Vector2(a) for poly in polygons
             for a, b in zip(poly, poly[1:]+poly[:1])]
    valid = [edge for edge in edges if edge.length_squared() > .01]
    along = max(valid, key=lambda edge: edge.length_squared()).normalize() if valid else pygame.Vector2(1, 0)
    if along.x < 0 or (along.x == 0 and along.y < 0):
        along = -along
    across = along.rotate(90)
    us, vs = [p.dot(along) for p in points], [p.dot(across) for p in points]
    left, top, right, bottom = min(us), min(vs), max(us), max(vs)
    origin = pygame.Vector2(shape.bounds.topleft)

    def point(u, v):
        return ((along*(left+(right-left)*u)+across*(top+(bottom-top)*v))-origin)*ART_SCALE

    return point


def _clip(image, shape):
    stencil = pygame.transform.scale(shape.mask.to_surface(
        setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)), image.get_size())
    image.blit(stencil, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return image


def _line(image, p, color, coords, width=1, closed=False):
    points = [p(u, v) for u, v in coords]
    if len(points) > 1:
        pygame.draw.lines(image, color, closed, points, width)


def _box(image, p, color, u0, v0, u1, v1, width=0):
    points = [p(u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    pygame.draw.polygon(image, color, points, width)


def _oval(image, p, color, u0, v0, u1, v1, width=1, start=0, stop=math.tau):
    # Sampled integer pixels intentionally preserve stepped, unfiltered edges.
    count = max(16, round(abs(stop-start)*max(image.get_size())/14))
    points = [p((u0+u1)/2+(u1-u0)/2*math.cos(start+(stop-start)*i/count),
                (v0+v1)/2+(v1-v0)/2*math.sin(start+(stop-start)*i/count))
              for i in range(count+1)]
    if width:
        pygame.draw.lines(image, color, abs(stop-start-math.tau) < .01, points, width)
    else:
        pygame.draw.polygon(image, color, points)


def _capsule(image, p, color, inset_u, inset_v, width=0):
    # The long dimension is u. Preserve a genuine stadium with straight sides.
    a, b = p(0, 0).distance_to(p(1, 0)), p(0, 0).distance_to(p(0, 1))
    radius_u = min(.47, (b/a)/2*(1-2*inset_v)) if a else .25
    first, last = inset_u+radius_u, 1-inset_u-radius_u
    if first > last:
        first = last = .5
    radius_v = .5-inset_v
    points = []
    for center, start in ((last, -math.pi/2), (first, math.pi/2)):
        for i in range(25):
            angle = start+math.pi*i/24
            points.append(p(center+radius_u*math.cos(angle), .5+radius_v*math.sin(angle)))
    pygame.draw.polygon(image, color, points, width)


COURT_GREEN = "#73a07c"
COURT_RED = "#a9625d"
COURT_LILAC = "#b7a3bd"
COURT_CREST = "#aba9b2"
POST_PAD = "#2f57a4"


def _basketball_lines(image, q):
    white = "#e1e4cb"
    _box(image, q, white, .035, .05, .965, .95, 1)
    for low in (.035, .78):
        _box(image, q, COURT_LILAC, low, .32, low+.185, .68)
    _oval(image, q, COURT_CREST, .43, .36, .57, .64, 0)
    for u, v in ((.47, .44), (.49, .56), (.52, .46), (.54, .55)):   # The university's crest.
        _line(image, q, "#e6e5e2", ((u-.012, v), (u+.012, v+.03)))
    _line(image, q, white, ((.5, .05), (.5, .95)))
    for sign in (1, -1):
        x = .035 if sign == 1 else .965
        end = .22 if sign == 1 else .78
        _box(image, q, white, min(x, end), .32, max(x, end), .68, 1)
        center = .22 if sign == 1 else .78
        _oval(image, q, white, center-.07, .32, center+.07, .68,
              start=-math.pi/2 if sign == 1 else math.pi/2,
              stop=math.pi/2 if sign == 1 else math.pi*1.5)
        _oval(image, q, white, x-.28, .10, x+.28, .90,
              start=-math.pi/2 if sign == 1 else math.pi/2,
              stop=math.pi/2 if sign == 1 else math.pi*1.5)
    _oval(image, q, white, .43, .36, .57, .64)


def _wear(image, q, rng):
    """Faded and scuffed patches in the painted green."""
    for _ in range(260):
        u, v = rng.uniform(.05, .94), rng.uniform(.07, .92)
        _line(image, q, rng.choice(("#6a9673", "#7da987", "#82a888")), ((u, v), (u+rng.uniform(.004, .014), v)))


def _rink(image, p, rng):
    """Washed stone: darker panels, then thin grey lines and wide circles."""
    for quad in (((.36, .62), (.60, .44), (.66, .97), (.42, .97)),
                 ((.05, .34), (.17, .10), (.27, .30), (.13, .62)),
                 ((.70, .06), (.84, .06), (.80, .30), (.68, .34))):
        points = [p(u, v) for u, v in quad]
        pygame.draw.polygon(image, "#aeb0ad", points)
        xs, ys = [q.x for q in points], [q.y for q in points]
        for _ in range(round((max(xs)-min(xs))*(max(ys)-min(ys))/16)):
            u, v = rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys))
            if image.get_rect().collidepoint(u, v) and image.get_at((int(u), int(v)))[:3] == (174, 176, 173):
                image.fill(rng.choice(("#c4c5c0", "#989c9b")), (int(u), int(v), 1, 1))
    grey = "#8f9190"
    for u in (.25, .50, .75):
        _line(image, p, "#b2afa6", ((u, 0), (u, 1)))
    _line(image, p, "#b2afa6", ((0, .5), (1, .5)))
    for u, v, r, s in ((.30, .46, .17, .30), (.38, .40, .07, .15), (.70, .56, .19, .36), (.62, .30, .06, .13)):
        _oval(image, p, grey, u-r, v-s, u+r, v+s)
    _oval(image, p, grey, -.10, .55, .62, 1.7, start=math.pi, stop=math.tau)
    _oval(image, p, grey, .44, -.6, 1.12, .42, start=0, stop=math.pi)
    _capsule(image, p, "#8a8880", .006, .015, 3)       # The low kerb below the railing.
    _capsule(image, p, "#dad7cc", .012, .035, 1)


def _basketball_courts(p):
    """Four parallel courts across u; each court runs along source v.

    A court-local point is (length, width). Sharing these mappings between
    markings and equipment keeps the eight hoops at their own short ends.
    """
    margin, gutter = .025, .016
    width = (1-2*margin-3*gutter)/4
    courts = []
    for index in range(4):
        start = margin+index*(width+gutter)

        def court(length, across, start=start):
            return p(start+width*across, .04+.92*length)

        courts.append(court)
    return tuple(courts)


def special_ground(shape):
    """Ground surface in the exact local native-art bounds of the SVG shape."""
    image = pygame.Surface((shape.bounds.width*ART_SCALE,
                            shape.bounds.height*ART_SCALE), pygame.SRCALPHA)
    if not image.get_width() or not image.get_height():
        return image
    p = _frame(shape)
    name = shape.name
    if name == "梅貽琦校長墓園":
        return _clip(mei_ground(shape, p), shape)
    if name in PLATFORM_GROUNDS:
        return _clip(platform_ground(shape), shape)
    if name in NAMED_GROUNDS:
        return _clip(named_ground(shape, make_texture), shape)
    if name in FIELDS:
        return _clip(field_ground(shape, p), shape)
    base = COURT_RED if name == "籃球場" else "#c6c3b9" if name == "溜冰場" else "#b5b4a6"
    image.fill(base)
    rng = Random(seed_for(shape.id))
    for _ in range(image.get_width()*image.get_height()//24):
        x, y = rng.randrange(image.get_width()), rng.randrange(image.get_height())
        color = (rng.choice(("#9d5753", "#b4706a")) if name == "籃球場" else
                 rng.choice(("#dedbd2", "#aeaca5", "#b9b1a4", "#d3cfc4")) if name == "溜冰場" else "#789b67")
        pygame.draw.rect(image, color, (x, y, rng.choice((1, 1, 2)), 1))
    if name == "籃球場":
        for court in _basketball_courts(p):
            _box(image, court, COURT_GREEN, .035, .05, .965, .95)
            _wear(image, court, rng)
            _basketball_lines(image, court)
    elif name == "溜冰場":
        _rink(image, p, rng)
    return _clip(image, shape)


def _object(shape, points, draw, depth, kind):
    xs, ys = [v.x for v in points], [v.y for v in points]
    rect = pygame.Rect(math.floor(min(xs))-3, math.floor(min(ys))-3,
                        math.ceil(max(xs))-math.floor(min(xs))+7,
                        math.ceil(max(ys))-math.floor(min(ys))+7)
    image = pygame.Surface(rect.size, pygame.SRCALPHA)
    draw(image, lambda p: pygame.Vector2(p)-pygame.Vector2(rect.topleft))
    rect.move_ip(shape.bounds.x*ART_SCALE, shape.bounds.y*ART_SCALE)
    return Prop(image, rect, shape.bounds.y+depth/ART_SCALE, kind)


def _net(shape, a, b, height, kind="court-net"):
    result = []
    sections = max(1, math.ceil(a.distance_to(b)/18))
    for index in range(sections):
        left, right = a.lerp(b, index/sections), a.lerp(b, (index+1)/sections)
        up = pygame.Vector2(0, -height)

        def draw(image, local, a=left, b=right):
            aa, bb = local(a), local(b)
            pygame.draw.polygon(image, (46, 65, 55, 85), [aa+up, bb+up, bb, aa])
            for f in (.25, .5, .75):
                pygame.draw.line(image, "#577265", aa+up*f, bb+up*f)
            for i in range(0, max(1, round(aa.distance_to(bb))), 4):
                point = aa.lerp(bb, min(1, i/max(.1, aa.distance_to(bb))))
                pygame.draw.line(image, "#577265", point, point+up)
            pygame.draw.line(image, "#d9d8bd", aa+up, bb+up)
            if index in (0, sections-1):
                point = aa if index == 0 else bb
                pygame.draw.line(image, "#c2c5ac", point+pygame.Vector2(0, 1), point+up-pygame.Vector2(0, 2), 2)

        result.append(_object(shape, [left, right, left+up, right+up], draw,
                              (left.y+right.y)/2, kind))
    return result


def special_props(shape):
    """Raised fixtures; their feet stay in the rotated authored landmark."""
    if not shape.bounds.width or not shape.bounds.height:
        return []
    p = _frame(shape)
    if shape.name == "梅貽琦校長墓園":
        return mei_props(shape, p)
    props = []
    if shape.name == "籃球場":
        for court in _basketball_courts(p):
            for end in (.015, .985):
                root = court(end, .5)
                up = pygame.Vector2(0, -20)
                inward = (court(.5, .5)-root).normalize()
                board = court(.08 if end < .5 else .92, .5)+up
                across = (court(.5, 1)-court(.5, 0)).normalize()
                half_width = min(7, court(.5, 0).distance_to(court(.5, 1))*.18)
                a, b = board-across*half_width, board+across*half_width
                ring = board+inward*3+pygame.Vector2(0, 3)

                def draw(image, local, root=root, a=a, b=b, board=board, ring=ring):
                    r, aa, bb, center, rim = map(local, (root, a, b, board, ring))
                    pygame.draw.line(image, "#5a6b64", r+pygame.Vector2(2, 1), r+up+pygame.Vector2(2, 0), 3)
                    pygame.draw.line(image, "#c9ccc8", r, r+up, 2)
                    pygame.draw.line(image, "#233f78", r+(2, 1), r+up*.5+(2, 0), 2)
                    pygame.draw.line(image, POST_PAD, r, r+up*.5, 3)
                    pygame.draw.line(image, "#e2e3ce", r+up, center, 2)
                    pygame.draw.line(image, "#485f60", aa+pygame.Vector2(0, -6), bb+pygame.Vector2(0, -6), 3)
                    pygame.draw.polygon(image, "#e3e5cf", [aa, bb, bb+pygame.Vector2(0, -6), aa+pygame.Vector2(0, -6)])
                    pygame.draw.line(image, "#84918a", aa, bb)
                    pygame.draw.rect(image, "#86918a", (round(center.x)-2, round(center.y)-5, 4, 3), 1)
                    pygame.draw.ellipse(image, "#a56147", (rim.x-3, rim.y-1, 7, 3), 1)
                    pygame.draw.line(image, "#e0d8bc", (rim.x-2, rim.y+2), (rim.x-1, rim.y+5))
                    pygame.draw.line(image, "#e0d8bc", (rim.x+2, rim.y+2), (rim.x+1, rim.y+5))

                points = [root, root+up, a, b, a+pygame.Vector2(0, -7),
                          b+pygame.Vector2(0, -7), ring+pygame.Vector2(-4, -2),
                          ring+pygame.Vector2(4, 6)]
                props.append(_object(shape, points, draw, root.y, "basketball-hoop"))
    elif shape.name in FIELDS:
        props.extend(field_props(shape, p, _net))
    return props
