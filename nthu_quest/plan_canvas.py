"""Plan-axis drawing and depth slicing for small detached campus buildings.

A renderer works in plan pixels on its traced footprint: x runs along the
front wall, d runs into the building and z rises from the pavement. Finished
artwork is then cut into narrow pieces that sort at their own ground line, so
a walker can pass in front of one wall and behind another.
"""
import pygame

from .art_types import ART_SCALE, Prop


class PlanCanvas:
    def __init__(self, shape, quad, *, headroom, margin=24):
        """``quad`` lists the near-left, near-right, far-right, far-left corners."""
        self.quad = [pygame.Vector2(p) for p in quad]
        self.width = self.quad[0].distance_to(self.quad[1])
        self.length = self.quad[0].distance_to(self.quad[3])
        self.offset = pygame.Vector2(margin, headroom)
        self.ink = pygame.Surface((shape.bounds.w*ART_SCALE+2*margin,
                                   shape.bounds.h*ART_SCALE+headroom+margin), pygame.SRCALPHA)
        self.world = pygame.Vector2(shape.bounds.topleft)*ART_SCALE-self.offset
        self.occluder = ("building", shape.id)
        self.props = []

    def at(self, x, d, z=0):
        near = self.quad[0]+(self.quad[1]-self.quad[0])*(x/self.width)
        far = self.quad[3]+(self.quad[2]-self.quad[3])*(x/self.width)
        return near+(far-near)*(d/self.length)+self.offset-pygame.Vector2(0, z)

    def point(self, x, d, z=0):
        p = self.at(x, d, z)
        return round(p.x), round(p.y)

    def face(self, color, *vertices):
        pygame.draw.polygon(self.ink, color, [self.point(*v) for v in vertices])

    def line(self, color, start, end, width=1):
        pygame.draw.line(self.ink, color, self.point(*start), self.point(*end), width)

    def span(self, start, end):
        """Screen columns covered by a wall between two plan points."""
        return self.point(*end)[0]-self.point(*start)[0]

    def sheet(self, texture, start, end, z):
        """Shear a flat elevation onto a wall; its top row sits at height z."""
        a, b = self.at(*start), self.at(*end)
        left, columns = round(a.x), self.span(start, end)
        for i in range(columns):
            t = (i+.5)/columns
            source = min(texture.get_width()-1, int(t*texture.get_width()))
            self.ink.blit(texture, (left+i, round(a.y+(b.y-a.y)*t-z)),
                          (source, 0, 1, texture.get_height()))

    def erase(self, mask, z):
        """Keep walls out of the raised roof that covers ``mask``."""
        raised = pygame.Mask(self.ink.get_size())
        raised.draw(mask, (round(self.offset.x), round(self.offset.y)-z))
        raised.to_surface(self.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)

    def clip(self, mask, z):
        """Trim roof paint to the raised footprint ``mask``."""
        outside = pygame.Mask(self.ink.get_size())
        outside.draw(mask, (round(self.offset.x), round(self.offset.y)-z))
        outside.invert()
        outside.to_surface(self.ink, setcolor=(0, 0, 0, 0), unsetcolor=None)

    def stamp(self, mask, z, color):
        """Fill a footprint-sized mask at roof height."""
        mask.to_surface(self.ink, dest=(round(self.offset.x), round(self.offset.y)-z),
                        setcolor=pygame.Color(color), unsetcolor=None)

    def _emit(self, rect, foot, kind):
        box = self.ink.subsurface(rect).get_bounding_rect().move(rect.topleft)
        if box:
            place = box.move(round(self.world.x), round(self.world.y))
            self.props.append(Prop(self.ink.subsurface(box).copy(), place,
                                   (self.world.y+foot)/ART_SCALE, kind, self.occluder))

    def flush_wall(self, *path):
        """Cut the ink into columns that stand on the plan polyline ``path``."""
        feet = [self.at(*p) for p in path]
        bounds = self.ink.get_bounding_rect()
        for x in range(bounds.left, bounds.right, 4):
            rect = pygame.Rect(x, bounds.top, min(4, bounds.right-x), bounds.h)
            column = max(feet[0].x, min(feet[-1].x, rect.centerx))
            for a, b in zip(feet, feet[1:]):
                if column <= b.x:
                    break
            t = (column-a.x)/(b.x-a.x) if b.x > a.x else 1
            self._emit(rect, a.y+(b.y-a.y)*max(0, min(1, t)), "building-wall")
        self.ink.fill(0, bounds)

    def flush_roof(self, z):
        """Cut a level roof into rows that sort at their unraised ground row."""
        bounds = self.ink.get_bounding_rect()
        for y in range(bounds.top, bounds.bottom, 3):
            rect = pygame.Rect(bounds.left, y, bounds.w, min(3, bounds.bottom-y))
            box = self.ink.subsurface(rect).get_bounding_rect()
            self._emit(rect, y+box.bottom+z, "building-roof")
        self.ink.fill(0, bounds)

    def flush_object(self, x, d, kind="building-wall"):
        """Emit one small free-standing object rooted at a plan point."""
        bounds = self.ink.get_bounding_rect()
        if bounds:
            self._emit(bounds, self.at(x, d).y, kind)
            self.ink.fill(0, bounds)


def inset(mask, radius):
    """Shrink a footprint evenly from all of its edges."""
    for _ in range(radius):
        inner = mask.copy()
        for step in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            inner = inner.overlap_mask(mask, step)
        mask = inner
    return mask


def rim(mask, outer, inner):
    """The band of ``mask`` between two insets, for parapets and their shade."""
    band = inset(mask, outer)
    band.erase(inset(mask, inner), (0, 0))
    return band


def tone(color, amount):
    return tuple(max(0, min(255, round(c*amount))) for c in pygame.Color(color)[:3])


def shade(surface, amount):
    """Darken a finished elevation that turns away from the light."""
    value = round(255*amount)
    surface.fill((value, value, value, 255), special_flags=pygame.BLEND_RGBA_MULT)
    return surface
