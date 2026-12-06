"""Original pixel treatments for the seven named campus landmark areas.

Reference photographs: NTHU Physical Education Office facility galleries,
NTHU's Mei Garden landscape guide, and the College of Engineering's 2010
Chengkung Lake gallery (the outdoor roller rink has a cyan hard surface).
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, Prop, seed_for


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


def _court(image, p, box, kind):
    u0, v0, u1, v1 = box
    q = lambda u, v: p(u0+(u1-u0)*u, v0+(v1-v0)*v)
    white = "#e1e4cb"
    _box(image, q, white, .035, .05, .965, .95, 1)
    _line(image, q, white, ((.5, .05), (.5, .95)))
    if kind == "basketball":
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
    elif kind == "tennis":
        for v in (.20, .80):
            _line(image, q, white, ((.035, v), (.965, v)))
        for u in (.26, .74):
            _line(image, q, white, ((u, .20), (u, .80)))
        _line(image, q, white, ((.26, .5), (.74, .5)))
    elif kind == "volleyball":
        for u in (.34, .66):
            _line(image, q, white, ((u, .05), (u, .95)))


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
    base = ("#6e9262" if name in ("操場", "田徑場", "網球場") else
            "#b5b4a2" if name in ("籃球場", "排球場") else
            "#ae785d" if name == "棒球場" else
            "#65b6bb" if name == "溜冰場" else "#b5b4a6")
    image.fill(base)
    rng = Random(seed_for(shape.id))
    for _ in range(image.get_width()*image.get_height()//24):
        x, y = rng.randrange(image.get_width()), rng.randrange(image.get_height())
        color = rng.choice(("#838e77", "#c2c1ad")) if name in ("籃球場", "排球場") else (
            "#669c9e" if name == "溜冰場" else
            "#8a624e" if name == "棒球場" else "#789b67")
        pygame.draw.rect(image, color, (x, y, rng.choice((1, 1, 2)), 1))
    if name in ("操場", "田徑場"):
        _capsule(image, p, "#9d5549", .015, .025)
        _capsule(image, p, "#ad6552", .035, .075)
        for i in range(6):
            _capsule(image, p, "#dfc6aa", .017+i*.014, .03+i*.039, 1)
        _capsule(image, p, "#6f955d", .11, .285)
        for v in (.38, .50, .62):
            _line(image, p, "#82a166", ((.30, v), (.70, v)), 2)
        _box(image, p, "#d4d5b6", .29, .32, .71, .68, 1)
        _line(image, p, "#d4d5b6", ((.5, .32), (.5, .68)))
        _oval(image, p, "#d4d5b6", .455, .43, .545, .57)
        _box(image, p, "#d4d5b6", .29, .40, .35, .60, 1)
        _box(image, p, "#d4d5b6", .65, .40, .71, .60, 1)
        _line(image, p, "#f1ddbc", ((.66, .04), (.66, .25)), 2)
    elif name == "籃球場":
        for court in _basketball_courts(p):
            _box(image, court, "#a4aa9a", 0, 0, 1, 1)
            _court(image, court, (0, 0, 1, 1), "basketball")
    elif name == "排球場":
        for box in ((.03, .025, .97, .455), (.03, .545, .97, .975)):
            _box(image, p, "#c3c3ae", *box)
            _court(image, p, box, "volleyball")
        _box(image, p, "#789262", .01, .47, .99, .53)
    elif name == "網球場":
        for box in ((.035, .035, .965, .475), (.035, .525, .965, .965)):
            _box(image, p, "#4e8567", *box)
            _court(image, p, box, "tennis")
        _box(image, p, "#365a4e", .008, .008, .992, .992, 2)
    elif name == "棒球場":
        _box(image, p, "#6f8d59", 0, 0, 1, 1, 5)
        _line(image, p, "#d9c3a2", ((.91, .06), (.14, .5), (.91, .94)), 1)
        diamond = ((.16, .5), (.37, .29), (.58, .5), (.37, .71), (.16, .5))
        _line(image, p, "#e1cab0", diamond)
        _oval(image, p, "#c29572", .32, .43, .43, .57, 0)
        for u, v in diamond[:-1]:
            _box(image, p, "#e9e1bc", u-.012, v-.016, u+.012, v+.016)
    elif name == "溜冰場":
        _capsule(image, p, "#337f8c", .012, .035, 2)
        _capsule(image, p, "#a3d5c8", .045, .13, 1)
        _line(image, p, "#7ec4c3", ((.20, .55), (.80, .55)))
    elif name == "梅貽琦校長墓園":
        _box(image, p, "#8b9784", 0, 0, 1, 1)
        _box(image, p, "#8e9287", .14, .10, .86, .92)
        _box(image, p, "#c5c5b6", .18, .13, .82, .88)
        for u in (.26, .38, .50, .62, .74):
            _line(image, p, "#a0a69a", ((u, .13), (u, .88)))
        for v in (.25, .37, .49, .61, .73, .85):
            _line(image, p, "#a0a69a", ((.18, v), (.82, v)))
        for v in (.77, .80, .83, .86):
            _box(image, p, "#e0ddc9", .34, v, .66, v+.02)
        _box(image, p, "#d8d8c9", .30, .25, .70, .55)
        _box(image, p, "#f0ebd8", .33, .27, .67, .50)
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
                    pygame.draw.line(image, "#e2e3ce", r, r+up, 2)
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
    elif shape.name in ("網球場", "排球場"):
        for low, high in ((.055, .45), (.55, .945)):
            props.extend(_net(shape, p(.5, low), p(.5, high),
                              8 if shape.name == "網球場" else 15))
    elif shape.name == "棒球場":
        props.extend(_net(shape, p(.055, .31), p(.055, .69), 17, "baseball-backstop"))
    elif shape.name in ("操場", "田徑場"):
        for u in (.285, .715):
            props.extend(_net(shape, p(u, .45), p(u, .55), 8, "football-goal"))
    elif shape.name == "梅貽琦校長墓園":
        a, b = p(.23, .19), p(.77, .19)
        up = pygame.Vector2(0, -25)

        def wall(image, local):
            aa, bb = local(a), local(b)
            pygame.draw.polygon(image, "#9a9e91", [aa, bb, bb+up, aa+up])
            pygame.draw.polygon(image, "#e8e5d5", [aa+pygame.Vector2(0, -2), bb+pygame.Vector2(0, -2), bb+up, aa+up])
            pygame.draw.line(image, "#fcf1d9", aa+up, bb+up, 2)
            # Four small gold calligraphic clusters imply the inscription.
            # At this scale no fabricated readable text is claimed.
            for f in (.32, .44, .56, .68):
                center = aa.lerp(bb, f)+up*.61
                x, y = round(center.x), round(center.y)
                pygame.draw.line(image, "#a58c4a", (x-2, y-2), (x+2, y-2))
                pygame.draw.line(image, "#a58c4a", (x, y-4), (x, y+2))
                pygame.draw.line(image, "#a58c4a", (x-2, y+1), (x+3, y+1))
                image.set_at((max(0, min(image.get_width()-1, x+2)), max(0, min(image.get_height()-1, y))), "#c4ab68")

        # Narrow columns follow the ground line even when the wall is rotated.
        whole = _object(shape, [a, b, a+up, b+up], wall, (a.y+b.y)/2, "memorial-wall")
        wall_occluder = ("special-wall", shape.id)
        for x in range(0, whole.rect.width, 6):
            box = pygame.Rect(x, 0, min(6, whole.rect.width-x), whole.rect.height)
            strip = whole.image.subsurface(box).copy()
            world_x = whole.rect.x+x+box.width/2-shape.bounds.x*ART_SCALE
            fraction = max(0, min(1, (world_x-a.x)/(b.x-a.x))) if abs(b.x-a.x) > .1 else .5
            depth = shape.bounds.y+a.lerp(b, fraction).y/ART_SCALE
            props.append(Prop(strip, box.move(whole.rect.topleft), depth, "memorial-wall", occluder_id=wall_occluder))
        for u in (.12, .88):
            for v in (.35, .53, .71, .88):
                root = p(u, v)
                top = root+pygame.Vector2(0, -31)

                def cypress(image, local, root=root):
                    r = local(root)
                    x, y = round(r.x), round(r.y)
                    pygame.draw.rect(image, "#665944", (x-1, y-9, 3, 10))
                    pygame.draw.polygon(image, "#304f46", [(x, y-32), (x+4, y-26), (x+3, y-24), (x+7, y-13), (x+5, y-6), (x-5, y-5), (x-7, y-12), (x-3, y-25)])
                    pygame.draw.polygon(image, "#517452", [(x, y-30), (x+2, y-23), (x+1, y-20), (x+4, y-12), (x+2, y-8), (x-4, y-8), (x-3, y-20)])
                    for dx, dy in ((0, -25), (-2, -21), (1, -16), (-3, -12), (0, -9)):
                        pygame.draw.line(image, "#8c9d63", (x+dx, y+dy), (x+dx+2, y+dy))

                props.append(_object(shape, [root+pygame.Vector2(-8, 1), top+pygame.Vector2(8, -2)],
                                     cypress, root.y, "memorial-cypress"))
    return props
