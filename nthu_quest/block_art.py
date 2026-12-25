"""Shared drawing for buildings made of several blocks with their own heights.

A block building is painted from its nearest piece to its farthest, and every
piece is cut out where a nearer one already stands. The finished props never
overlap, so a faded building does not show one piece through another.

Plan x runs along the front wall and d runs into the building, both in art
pixels from the near-left corner of the traced outline.
"""
import math
from random import Random

import pygame

from .art_types import ART_SCALE, RenderShape, seed_for
from .plan_canvas import PlanCanvas, inset, shade, tone
from .vegetation_art import tree_prop


LAP = 2               # Spare rows of wall that tuck under a roof's edge.
SPARE = 160           # Room around a footprint for the height of its parts.

AC = "#eceae2"
AC_SHADE = "#a9a69d"
AC_FAN = "#4a5053"


def same_outline(rings, outline, tolerance=1.5):
    """Whether the traced footprint is still the one the artwork was made for."""
    return (len(rings) == 1 and len(rings[0]) == len(outline)
            and all(min(p.distance_to(corner) for p in rings[0]) <= tolerance for corner in outline))


def split_shape(shape):
    """One shape for each separate outline; every part keeps the building's id."""
    if len(shape.polygons) == 1:
        return [shape]
    parts = []
    for polygon in shape.polygons:
        xs, ys = [x for x, _ in polygon], [y for _, y in polygon]
        left, top = math.floor(min(xs)), math.floor(min(ys))
        bounds = pygame.Rect(left, top, math.ceil(max(xs))-left+1, math.ceil(max(ys))-top+1)
        image = pygame.Surface(bounds.size, pygame.SRCALPHA)
        corners = [(x-left, y-top) for x, y in polygon]
        pygame.draw.polygon(image, "white", corners)
        pygame.draw.lines(image, "white", True, corners, 3)
        mask = pygame.Mask(bounds.size)
        mask.draw(shape.mask, (shape.bounds.x-left, shape.bounds.y-top))
        parts.append(RenderShape(shape.id, shape.kind, shape.name, bounds,
                                 mask.overlap_mask(pygame.mask.from_surface(image), (0, 0)), (), (polygon,)))
    return parts


def _closest(ring, blocks):
    """The block made for this ring; twin buildings can both be within tolerance."""
    fits = [(sum(min(p.distance_to(corner) for p in ring) for corner in outline), k)
            for k, (outline, _) in enumerate(blocks) if same_outline([ring], outline)]
    return blocks[min(fits)[1]][1] if fits else None


def assemble(shape, blocks):
    """Draw every part of a footprint with the block made for its outline.

    ``blocks`` lists (outline, block class) pairs. The result is [] unless each
    part of the footprint is still one of these outlines. A part is cut out
    where a nearer one hides it, so the pieces never overlap here either.
    """
    drawn, cover = {}, pygame.Mask((shape.bounds.w*ART_SCALE+2*SPARE, shape.bounds.h*ART_SCALE+2*SPARE))
    left, top = shape.bounds.x*ART_SCALE-SPARE, shape.bounds.y*ART_SCALE-SPARE
    parts = split_shape(shape)
    for k in sorted(range(len(parts)), key=lambda k: -parts[k].bounds.bottom):          # The nearest part first.
        part, drawn[k] = parts[k], []
        ring = [(pygame.Vector2(p)-part.bounds.topleft)*ART_SCALE for p in part.polygons[0]]
        block = _closest(ring, blocks)
        if block is None:
            return []
        width, height = part.mask.get_size()
        fresh = cover.copy()
        for prop in block(part, part.mask.scale((width*ART_SCALE, height*ART_SCALE))).build():
            cover.to_surface(prop.image, dest=(left-prop.rect.x, top-prop.rect.y),
                             setcolor=(0, 0, 0, 0), unsetcolor=None)
            piece = pygame.mask.from_surface(prop.image)
            if piece.count():
                fresh.draw(piece, (prop.rect.x-left, prop.rect.y-top))
                drawn[k].append(prop)
        cover = fresh
    return [prop for k in sorted(drawn) for prop in drawn[k]]


def facing_edges(ring):
    """The outline's edges that face the viewer, each from left to right, nearest first."""
    turn = sum(a.cross(b) for a, b in zip(ring, ring[1:]+ring[:1]))
    edges = [(b, a) if turn > 0 else (a, b) for a, b in zip(ring, ring[1:]+ring[:1])]
    edges = [(a, b) for a, b in edges if b.x-a.x > .5]

    def covers(near, far):
        left, right = max(near[0].x, far[0].x), min(near[1].x, far[1].x)
        middle = (left+right)/2
        level = lambda e: e[0].y+(e[1].y-e[0].y)*(middle-e[0].x)/(e[1].x-e[0].x)
        return right-left > .5 and level(near) > level(far)

    ordered = []
    while edges:
        nearest = max((e for e in edges if not any(covers(other, e) for other in edges)),
                      key=lambda e: (max(e[0].y, e[1].y), e[0].x))
        ordered.append(nearest)
        edges.remove(nearest)
    return ordered


def tiles(width, height, rng, colors, chips=26):
    """Long thin wall tiles: soft courses with a few odd ones among them."""
    base, row, light, joint = colors
    wall = pygame.Surface((width, height), pygame.SRCALPHA)
    wall.fill(base)
    for y in range(1, height, 2):
        wall.fill(row, (0, y, width, 1))
    for _ in range(width*height//chips):
        wall.fill(light if rng.random() < .6 else joint,
                  (rng.randrange(width), rng.randrange(height), rng.randint(1, 2), 1))
    return wall


def air_conditioner(wall, x, y, rows=2):
    """An outdoor unit on an elevation, four columns wide."""
    wall.fill(AC, (x, y, 4, rows))
    wall.fill(AC_SHADE, (x+3, y, 1, rows))
    wall.fill(AC_FAN, (x+1, y+rows//2, 1, 1))


class BlockBuilding:
    def __init__(self, shape, mask, left, right, depth, headroom):
        self.mask = mask
        self.rng = Random(seed_for((shape.id, type(self).__name__)))
        self.corner, right = pygame.Vector2(left), pygame.Vector2(right)
        self.width = self.corner.distance_to(right)
        self.along = (right-self.corner).normalize()
        self.inward = self.along.rotate(-90)
        far = self.inward*depth
        self.canvas = PlanCanvas(shape, (self.corner, right, right+far, self.corner+far), headroom=headroom)
        self.cover = pygame.Mask(self.canvas.ink.get_size())

    # -- Plan

    def plan(self, point):
        offset = pygame.Vector2(point)-self.corner
        return offset.dot(self.along), offset.dot(self.inward)

    def zone(self, *corners):
        """The part of the footprint inside a polygon of plan stations."""
        image = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", [self.corner+self.along*x+self.inward*d for x, d in corners])
        return self.mask.overlap_mask(pygame.mask.from_surface(image), (0, 0))

    def share(self, **zones):
        """Give every footprint pixel to one roof; the last name takes the rest."""
        rest, parts = self.mask.copy(), {}
        *named, last = zones.items()
        for name, corners in named:
            part = self.zone(*corners).overlap_mask(rest, (0, 0))
            rest.erase(part, (0, 0))
            parts[name] = part
        parts[last[0]] = rest
        return parts

    # -- Finished pieces

    def emit(self, flush, *path):
        """Hide whatever nearer pieces cover, then cut the rest into props."""
        ink = self.canvas.ink
        fresh = pygame.mask.from_surface(ink)
        self.cover.to_surface(ink, setcolor=(0, 0, 0, 0), unsetcolor=None)
        self.cover.draw(fresh, (0, 0))
        flush(*path)

    def stand(self, a, b, texture, height, light=1.0, base=0):
        """``texture(width, rng)`` draws the wall from a to b in screen columns."""
        c = self.canvas
        width = max(1, c.span(a, b))               # A wall seen edge-on still closes the gap.
        face = texture(width, self.rng)
        tall = height-base
        # A steep wall drops more than a row from column to column: repeat its
        # first rows below the roof and its last one at the foot, then trim both.
        fall = abs(c.at(*b).y-c.at(*a).y)/width
        lap, foot = LAP+math.ceil(fall), math.ceil(fall)+2 if fall > 1 else 0
        wall = pygame.Surface((width, tall+lap+foot), pygame.SRCALPHA)
        for y in range(lap):
            wall.blit(face, (0, y), (0, 0, width, 1))
        for y in range(foot):
            wall.blit(face, (0, lap+tall+y), (0, tall-1, width, 1))
        wall.blit(face, (0, lap))
        c.sheet(shade(wall, light) if light != 1 else wall, a, b, height+lap)
        self._trim(height, base)
        self.emit(c.flush_wall, a, b)

    def _trim(self, height, base):
        """Drop spare rows that stick out beyond the roof or below the foot."""
        c = self.canvas
        left, top = round(c.offset.x), round(c.offset.y)-height
        allowed = pygame.Mask(c.ink.get_size())
        for k in range(-1, height-base+1):
            allowed.draw(self.mask, (left, top+k))
        allowed.invert()
        allowed.to_surface(c.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)

    def solid(self, heights):
        """Every canvas pixel above ground that roofs of these heights block."""
        c, body = self.canvas, pygame.Mask(self.canvas.ink.get_size())
        left, top = round(c.offset.x), round(c.offset.y)
        for roof, height in heights:
            for z in range(1, height+1):
                body.draw(roof, (left, top-z))
        return body

    def seal(self, heights, color):
        """Close the odd column where a wall is seen exactly edge-on."""
        c, gaps = self.canvas, self.solid(heights)
        gaps.erase(self.cover, (0, 0))
        for gap in gaps.connected_components():
            gap.to_surface(c.ink, setcolor=pygame.Color(color), unsetcolor=None)
            box = gap.get_bounding_rects()[0]
            self.emit(lambda: c._emit(box, box.bottom, "building-wall"))
            c.ink.fill(0, box)

    # -- Roofs

    def deck(self, roof, z, color, flecks, share=20):
        self.canvas.stamp(roof, z, color)
        self.scatter(roof, z, flecks, share)

    def scatter(self, roof, z, flecks, share):
        c, rng = self.canvas, self.rng
        rects = roof.get_bounding_rects()
        box = rects[0].unionall(rects[1:])
        left, top = round(c.offset.x), round(c.offset.y)-z
        for _ in range(roof.count()//share):
            x, y = rng.randrange(box.left, box.right), rng.randrange(box.top, box.bottom)
            if roof.get_at((x, y)):
                c.ink.fill(rng.choice(flecks), (left+x, top+y, rng.randint(1, 4), 1))

    def roofline(self, roof, z, rim, inner, *higher, width=2):
        """A level parapet, except where the roof meets a ``higher`` part."""
        c = self.canvas
        c.clip(roof, z)
        whole = roof.copy()
        for part in higher:
            whole.draw(part, (0, 0))
        core = inset(whole, width)
        face = core.overlap_mask(roof, (0, 0))
        face.erase(core, (0, 2))
        edge = roof.copy()
        edge.erase(core, (0, 0))
        c.stamp(face, z, inner)
        c.stamp(edge, z, rim)

    def blotch(self, x, d, z, size, colors, count):
        """A soft stain, kept to the roof by the clip that follows."""
        c, rng = self.canvas, self.rng
        for _ in range(count):
            c.ink.fill(rng.choice(colors), (*c.point(rng.gauss(x, size), rng.gauss(d, size), z), rng.randint(2, 5), 1))

    def pitch(self, low, high, color, ribs=None, step=4, flecks=(), share=30):
        """One sloping roof face from its eaves to its ridge, ribbed up the slope.

        ``low`` and ``high`` are matching pairs of (x, d, z) stations.
        """
        c, rng = self.canvas, self.rng
        size = c.ink.get_size()
        outline = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.polygon(outline, "white", [c.point(*p) for p in (*low, *reversed(high))])
        face = pygame.mask.from_surface(outline)
        paint = pygame.Surface(size, pygame.SRCALPHA)
        paint.fill(color)
        box = face.get_bounding_rects()[0]
        for _ in range(face.count()//share if flecks else 0):
            paint.fill(rng.choice(flecks), (rng.randrange(box.left, box.right), rng.randrange(box.top, box.bottom),
                                            rng.randint(1, 3), 1))
        if ribs:
            (a, b), (e, f) = ([pygame.Vector3(p) for p in edge] for edge in (low, high))
            count = max(1, round(a.distance_to(b)/step))
            for k in range(1, count):
                pygame.draw.line(paint, ribs, c.point(*a.lerp(b, k/count)), c.point(*e.lerp(f, k/count)))
        c.ink.blit(face.to_surface(setsurface=paint, unsetcolor=(0, 0, 0, 0)), (0, 0))

    def gable(self, x0, x1, d0, d1, eave, rise, color, ribs, ridge, across=False, **grain):
        """Two sloping faces under a level ridge, which runs along x or, ``across``, along d."""
        top = eave+rise
        if across:
            mid = (x0+x1)/2
            crest = (mid, d0, top), (mid, d1, top)
            faces = ((((x0, d0, eave), (x0, d1, eave)), 1.03), (((x1, d0, eave), (x1, d1, eave)), .9))
        else:
            mid = (d0+d1)/2
            crest = (x0, mid, top), (x1, mid, top)
            faces = ((((x0, d1, eave), (x1, d1, eave)), .92), (((x0, d0, eave), (x1, d0, eave)), 1.0))
        for low, light in faces:
            self.pitch(low, crest, tone(color, light), tone(ribs, light), **grain)
        self.canvas.line(ridge, *crest)

    # -- Solids

    def slab(self, color, x0, x1, d0, d1, z):
        self.canvas.face(color, (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))

    def box(self, x0, x1, d0, d1, z, up, top, front, shadow=None):
        """A level box seen from its front; the left side shows if it leans in."""
        c = self.canvas
        if shadow:
            self.slab(shadow, x0+1, x1+2, d0+1, d1+1, z)
        c.face(tone(front, 1.08), (x0, d1, z), (x0, d0, z), (x0, d0, z+up), (x0, d1, z+up))
        c.face(front, (x0, d0, z), (x1, d0, z), (x1, d0, z+up), (x0, d0, z+up))
        self.slab(top, x0, x1, d0, d1, z+up)

    def unit(self, x, d, z, width=6):
        """A pair of outdoor units standing on a roof."""
        self.box(x, x+width, d, d+3, z, 4, AC, AC_SHADE)
        for k in range(1, width-1, 3):
            u, v = self.canvas.point(x+k+.5, d, z+2)
            self.canvas.ink.fill(AC_FAN, (u, v, 2, 1))

    def tree(self, x, d, z, size, seed, kind="樹木"):
        """A small tree on a roof or in a bed, without its soft ground shadow."""
        c = self.canvas
        tree = tree_prop(0, 0, kind, seed_for(seed), size)
        pygame.mask.from_surface(tree.image, 250).to_surface(
            c.ink, setsurface=tree.image, unsetcolor=None, dest=tree.rect.move(c.point(x, d, z)))

    def shrub(self, x, d, size, z, colors):
        """A clipped bush: a dark skirt, a lit crown and a few bright leaves."""
        ink, rng = self.canvas.ink, self.rng
        u, v = self.canvas.point(x, d, z)
        tall = max(3, size*3//4)
        pygame.draw.ellipse(ink, colors[2], (u-size//2, v-tall, size, tall+1))
        pygame.draw.ellipse(ink, colors[0], (u-size//2, v-tall, size-1, tall-1))
        for _ in range(size*tall//6):
            a, b = rng.gauss(-.5, size/5), rng.gauss(-tall*.6, tall/6)
            if abs(a) < size/2-1 and -tall < b < -1:
                ink.fill(rng.choice((colors[1], colors[1], colors[3])), (round(u+a), round(v+b), 1, 1))
