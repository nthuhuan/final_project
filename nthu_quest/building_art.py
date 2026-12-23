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
from .administration_art import administration_props
from .alumni_gymnasium_art import alumni_gymnasium_props
from .che_art import che_props
from .chemistry_art import chemistry_props
from .cheng_dorm_art import cheng_dorm_props
from .delta_art import delta_props
from .education_art import education_props
from .education_hall_art import education_hall_props
from .electric_shop_art import electric_shop_props
from .engineering_3_art import engineering_3_props
from .fengyun_art import fengyun_props
from .foodcourt_art import foodcourt_props
from .general_23_art import general_props
from .general_4_art import general_4_props
from .gymnasium_art import gymnasium_props
from .hall_of_fame_art import hall_of_fame_props
from .health_center_art import health_center_props
from .hsin_dorm_art import hsin_dorm_props
from .hong_dorm_art import hong_dorm_props
from .hua_dorm_art import hua_dorm_props
from .hui_dorm_art import hui_dorm_props
from .humanities_art import humanities_props
from .li_dorm_art import li_dorm_props
from .liu_art import liu_props
from .macronix_art import macronix_props
from .materials_art import materials_props
from .ming_dorm_art import ming_dorm_props
from .mong_art import mong_props
from .physics_art import physics_props
from .ping_dorm_art import ping_dorm_props
from .qing_dorm_art import qing_dorm_props
from .reading_room_art import reading_room_props
from .ren_dorm_art import ren_dorm_props
from .ru_dorm_art import ru_dorm_props
from .shan_dorm_art import shan_dorm_props
from .shi_dorm_art import shi_dorm_props
from .shuimu_art import shuimu_props
from .swimming_pool_art import swimming_pool_props
from .table_tennis_art import table_tennis_props
from .tsmc_art import tsmc_props
from .wen_dorm_art import wen_dorm_props
from .xin_dorm_art import xin_dorm_props
from .xue_dorm_art import xue_dorm_props
from .ya_dorm_art import ya_dorm_props
from .yi_dorm_art import yi_dorm_props
from .zyxel_hall_art import zyxel_hall_props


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


def _front_edges(rings, height, drift=2):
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
            if normal.dot(pygame.Vector2(drift, height)) > 0:
                yield a, b, normal.normalize()


def _native_mask(mask):
    return pygame.mask.from_surface(pygame.transform.scale(
        mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)),
        (mask.get_size()[0]*ART_SCALE, mask.get_size()[1]*ART_SCALE)))


def _erode(mask, radius):
    """Inset all outer boundaries and courtyard edges by a square clearance."""
    result = mask.copy()
    for _ in range(radius):
        previous = result
        result = previous.copy()
        for offset in ((-1, -1), (0, -1), (1, -1), (-1, 0),
                       (1, 0), (-1, 1), (0, 1), (1, 1)):
            result = result.overlap_mask(previous, offset)
    return result


def _largest_rectangle(mask, minimum=8):
    """Largest usable rectangle, rather than the footprint's bounding box."""
    width, height = mask.get_size()
    heights = [0] * width
    best, best_area = None, 0
    # Read the binary footprint once. Avoid a Python -> Pygame call for every
    # pixel of every rectangle pass during the initial campus render.
    bitmap = pygame.Surface(mask.get_size(), depth=8)
    mask.to_surface(bitmap, setcolor=(255, 255, 255), unsetcolor=(0, 0, 0))
    pixels, pitch = bitmap.get_buffer().raw, bitmap.get_pitch()
    for y in range(height):
        row = pixels[y*pitch:y*pitch+width]
        heights = [value+1 if inside else 0 for value, inside in zip(heights, row)]
        stack = []
        for x in range(width+1):
            level = heights[x] if x < width else 0
            start = x
            while stack and stack[-1][1] > level:
                left, tall = stack.pop()
                wide = x-left
                area = wide*tall
                if min(wide, tall) >= minimum and area > best_area:
                    best, best_area = pygame.Rect(left, y-tall+1, wide, tall), area
                start = left
            if not stack or stack[-1][1] < level:
                stack.append((start, level))
    return best


def _roof_layout(mask, rings):
    """Find straight wing regions inside a rotated, already inset footprint."""
    edges = [b-a for ring in rings for a, b in zip(ring, ring[1:]+ring[:1])
             if a.distance_squared_to(b) > .01]
    along = max(edges, key=lambda v: v.length_squared()).normalize() if edges else pygame.Vector2(1, 0)
    if along.x < 0 or (along.x == 0 and along.y < 0):
        along = -along
    angle = math.degrees(math.atan2(along.y, along.x))
    safe = _erode(mask, 4)
    stencil = safe.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
    aligned = pygame.mask.from_surface(pygame.transform.rotate(stencil, angle))
    center, aligned_center = pygame.Vector2(mask.get_size())/2, pygame.Vector2(aligned.get_size())/2

    def point(x, y):
        return center+(pygame.Vector2(x, y)-aligned_center).rotate(angle)

    # The partition is a placement guide, not the rendered outline. Search a
    # conservative coarse occupancy grid and validate every actual fixture in
    # native pixels afterwards. This keeps 100+ roofs from doing six full-size
    # Python histogram scans during loading.
    step = 4 if min(aligned.get_size()) >= 40 else 2 if min(aligned.get_size()) >= 20 else 1
    conservative = _erode(aligned, step-1) if step > 1 else aligned
    coarse_size = tuple(max(1, math.ceil(d/step)) for d in aligned.get_size())
    available = pygame.mask.from_surface(pygame.transform.scale(
        conservative.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0)), coarse_size))
    scale_x, scale_y = aligned.get_size()[0]/coarse_size[0], aligned.get_size()[1]/coarse_size[1]
    regions = []
    for _ in range(6):
        region = _largest_rectangle(available, minimum=max(2, math.ceil(8/step)))
        if region is None or region.width*region.height*scale_x*scale_y < 100:
            break
        regions.append(pygame.Rect(round(region.x*scale_x), round(region.y*scale_y),
                                   round(region.width*scale_x), round(region.height*scale_y)))
        available.erase(pygame.Mask(region.size, fill=True), region.topleft)
        if available.count()*scale_x*scale_y < 100:
            break
    return safe, regions, point


def _curved_hall_bounds(rings):
    """Find a run of short traced edges beside a building's straight wing."""
    candidates = []
    for ring in rings:
        lengths = [a.distance_to(b) for a, b in zip(ring, ring[1:]+ring[:1])]
        if not lengths:
            continue
        threshold = max(lengths)*.22
        short = [length <= threshold for length in lengths]
        # A fully rounded contour has no long straight wing to compare with.
        if len(ring) >= 16 and max(lengths) <= min(lengths)*1.8:
            candidates.append(ring)
            continue
        run = []
        for index in range(len(ring)*2):
            if short[index % len(ring)]:
                run.append(ring[index % len(ring)])
                if len(run) > len(ring):
                    run.pop(0)
            else:
                if len(run) >= 6:
                    candidates.append(run+[ring[index % len(ring)]])
                run = []
    if not candidates:
        return None
    curve = max(candidates, key=len)
    xs, ys = [p.x for p in curve], [p.y for p in curve]
    return pygame.Rect(math.floor(min(xs)), math.floor(min(ys)),
                       math.ceil(max(xs)-min(xs)), math.ceil(max(ys)-min(ys)))


def _roof_features(mask, rings, profile, identifier, layout=None):
    """Return only complete roof fixtures, each with an inset footprint fit.

    The returned canvases deliberately keep their alpha outlines for regression
    tests: a skylight, planter, shadow or rooftop machine is never merely cut
    off at a concave footprint edge.
    """
    safe, regions, point = layout if layout is not None else _roof_layout(mask, rings)
    features = []
    occupied = pygame.Mask(mask.get_size())
    base, dark, light = ROOFS[profile.roof_color]
    rng = Random(seed_for((identifier, "roof-fixtures")))

    def canvas():
        return pygame.Surface(mask.get_size(), pygame.SRCALPHA)

    def panel(image, color, rect, inset=0, shift=(0, 0)):
        rect = rect.inflate(-inset*2, -inset*2).move(shift)
        if rect.width < 1 or rect.height < 1:
            return
        pygame.draw.polygon(image, color, [point(x, y) for x, y in
            (rect.topleft, (rect.right-1, rect.top),
             (rect.right-1, rect.bottom-1), (rect.left, rect.bottom-1))])

    def add(kind, image):
        ink = pygame.mask.from_surface(image)
        if (ink.count() and safe.overlap_area(ink, (0, 0)) == ink.count()
                and occupied.overlap(ink, (0, 0)) is None):
            features.append((kind, image))
            occupied.draw(ink, (0, 0))
            return True
        return False

    def fit_rect(region, wide, tall, across=0, along=0):
        # Small fixtures follow the wing's own long axis, including transverse
        # arms of an L/U shape after the dominant orientation is resolved.
        vertical = region.height > region.width
        w, h = (tall, wide) if vertical else (wide, tall)
        center = pygame.Vector2(region.center)
        center += pygame.Vector2(across, along) if vertical else pygame.Vector2(along, across)
        return pygame.Rect(round(center.x-w/2), round(center.y-h/2), w, h)

    treatment = profile.roof
    hall_placed = False
    if treatment == "library":
        curve = _curved_hall_bounds(rings)
        if curve is not None:
            # The circular reading hall belongs to the curved source wing,
            # rather than the center of the rectangular library footprint.
            for fraction in (.82, .74, .66, .58):
                image = canvas()
                center = pygame.Vector2(curve.center)
                wide, tall = curve.width*fraction, curve.height*fraction
                for color, factor, delta in ((dark, 1, (1, 2)),
                    ("#c8c9b8", .97, (0, 0)), ("#81959a", .55, (0, 0)),
                    ("#a6b6b1", .34, (0, 0))):
                    middle = center+pygame.Vector2(delta)
                    pygame.draw.polygon(image, color, [
                        middle+pygame.Vector2(wide*factor/2*math.cos(i*math.tau/64),
                                              tall*factor/2*math.sin(i*math.tau/64))
                        for i in range(64)])
                if add("library-hall", image):
                    hall_placed = True
                    break
    for region_index, region in enumerate(regions):
        length, breadth = max(region.size), min(region.size)
        if breadth < 12 or length < 19:
            continue
        if treatment == "library" and region_index == 0 and not hall_placed:
            # Place the characteristic rounded hall within a genuinely usable
            # part of the library footprint, with the rectangular wing beside
            # it. Neither is a clipped stamp over the whole building's box.
            hall = fit_rect(region, min(round(length*.65), 72), min(round(breadth*.72), 50))
            image = canvas()
            center = pygame.Vector2(hall.center)
            def oval(color, width, height, delta=(0, 0)):
                middle = center+pygame.Vector2(delta)
                points = [point(middle.x+width/2*math.cos(i*math.tau/64),
                                middle.y+height/2*math.sin(i*math.tau/64)) for i in range(64)]
                pygame.draw.polygon(image, color, points)
            oval(dark, hall.width, hall.height, (1, 2))
            oval("#c8c9b8", max(4, hall.width-3), max(4, hall.height-4))
            oval("#81959a", max(3, round(hall.width*.51)), max(3, round(hall.height*.44)))
            oval("#a6b6b1", max(2, round(hall.width*.32)), max(2, round(hall.height*.26)))
            hall_placed = add("library-hall", image)
        if treatment == "skylight" or (treatment == "library" and region_index == 0):
            fixture = fit_rect(region, min(42, max(10, round(length*.56))),
                               min(16, max(6, round(breadth*.42))))
            image = canvas()
            panel(image, dark, fixture, shift=(1, 2))
            panel(image, "#b2c0ba", fixture)
            panel(image, "#4d7181", fixture, inset=1)
            panel(image, "#95b1b4", fixture, inset=2)
            vertical = fixture.height > fixture.width
            total = fixture.height if vertical else fixture.width
            for distance in range(6, total-2, 6):
                start = (fixture.left+1, fixture.top+distance) if vertical else (fixture.left+distance, fixture.top+1)
                stop = (fixture.right-2, fixture.top+distance) if vertical else (fixture.left+distance, fixture.bottom-2)
                pygame.draw.line(image, "#5e7a88", point(*start), point(*stop))
            add("skylight", image)
        if treatment == "garden":
            for across in (-max(3, breadth//5), max(3, breadth//5)):
                fixture = fit_rect(region, min(35, max(10, round(length*.56))), 5, across=across)
                image = canvas()
                panel(image, dark, fixture, shift=(1, 2))
                panel(image, "#cec8a6", fixture)
                panel(image, "#46674f", fixture, inset=1)
                panel(image, "#8f9e67", fixture, inset=2)
                add("roof-garden", image)
        if treatment in ("terrace", "parapet", "mechanical", "flat"):
            count = min(3 if treatment == "mechanical" else 2, max(1, length//40))
            for index in range(count):
                distance = (index-(count-1)/2)*min(20, length/(count+1))
                fixture = fit_rect(region, 9, 6, along=distance,
                                   across=rng.choice((-1, 1))*min(3, max(0, breadth//7)))
                image = canvas()
                panel(image, dark, fixture.inflate(2, 1), shift=(1, 2))
                panel(image, "#c8c9b7", fixture)
                panel(image, "#87988f", fixture, inset=1)
                if fixture.width > fixture.height:
                    for x in range(fixture.left+2, fixture.right-1, 2):
                        pygame.draw.line(image, "#5d766f", point(x, fixture.top+2), point(x, fixture.bottom-2))
                else:
                    for y in range(fixture.top+2, fixture.bottom-1, 2):
                        pygame.draw.line(image, "#5d766f", point(fixture.left+2, y), point(fixture.right-2, y))
                add("roof-machine", image)
    return features


def _roof(mask, rings, profile, identifier):
    base, dark, light = ROOFS[profile.roof_color]
    image = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    image.fill(base)
    width, height = image.get_size()
    rng = Random(seed_for(identifier))
    layout = _roof_layout(mask, rings)
    safe, regions, point = layout
    treatment = profile.roof
    # Recesses trace every outer/courtyard boundary, including each wing and
    # concave corner. They cannot turn into a clipped bounding-box rectangle.
    if treatment in ("terrace", "garden", "parapet", "mechanical", "library"):
        _erode(mask, 3).to_surface(image, setcolor=dark, unsetcolor=None)
        _erode(mask, 5).to_surface(image, setcolor=light, unsetcolor=None)
        _erode(mask, 7).to_surface(image, setcolor=base, unsetcolor=None)
    pattern = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
    for region in regions:
        vertical = region.height > region.width
        length, breadth = max(region.size), min(region.size)
        # Wing-local transverse ribs. No long line crosses a courtyard or cuts
        # diagonally through an unrelated wing of a concave building.
        pitch = 4 if treatment in ("ridge", "barrel", "metal") else 11
        start = region.left if vertical else region.top
        stop = region.right if vertical else region.bottom
        for value in range(start+2, stop-2, pitch):
            a = (value, region.top+1) if vertical else (region.left+1, value)
            b = (value, region.bottom-2) if vertical else (region.right-2, value)
            pygame.draw.line(pattern, dark, point(*a), point(*b))
            if treatment in ("ridge", "barrel", "metal"):
                a2, b2 = pygame.Vector2(a), pygame.Vector2(b)
                shift = pygame.Vector2(1, 0) if vertical else pygame.Vector2(0, 1)
                pygame.draw.line(pattern, light, point(*(a2+shift)), point(*(b2+shift)))
        if treatment in ("ridge", "barrel") and breadth >= 12:
            middle = region.centerx if vertical else region.centery
            a = (middle, region.top+1) if vertical else (region.left+1, middle)
            b = (middle, region.bottom-2) if vertical else (region.right-2, middle)
            pygame.draw.line(pattern, "#d4d8be", point(*a), point(*b), 2)
            # Tight neighboring planes supply a pitched roof rather than a
            # large light/dark rectangle pasted over the complete footprint.
            shift = pygame.Vector2(3, 0) if vertical else pygame.Vector2(0, 3)
            pygame.draw.line(pattern, dark, point(*(pygame.Vector2(a)+shift)),
                             point(*(pygame.Vector2(b)+shift)), 2)
    pattern.blit(safe.to_surface(setcolor=(255, 255, 255, 255),
                                unsetcolor=(0, 0, 0, 0)), (0, 0),
                 special_flags=pygame.BLEND_RGBA_MULT)
    image.blit(pattern, (0, 0))
    for _, detail in _roof_features(mask, rings, profile, identifier, layout):
        image.blit(detail, (0, 0))
    # Pixel clusters remain subordinate to the usable roof surfaces and seams.
    for _ in range(max(1, width*height//32)):
        x, y = rng.randrange(width), rng.randrange(height)
        if safe.get_at((x, y)):
            color = _shade(image.get_at((x, y)), rng.choice((.94, 1.05)))
            image.set_at((x, y), color)
            if x+1 < width and safe.get_at((x+1, y)) and rng.random() < .55:
                image.set_at((x+1, y), color)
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
    if shape.name == "台達館":
        props = delta_props(shape, rings)
        if props:
            return props
    if shape.name == "小吃部":
        props = foodcourt_props(shape, rings)
        if props:
            return props
    if shape.name == "體育館":
        props = gymnasium_props(shape, rings)
        if props:
            return props
    if shape.name == "游泳池":
        props = swimming_pool_props(shape, rings)
        if props:
            return props
    if shape.name == "人文社會學院":
        props = humanities_props(shape, rings)
        if props:
            return props
    if shape.name == "劉炯朗館":
        props = liu_props(shape, rings, _native_mask(shape.mask))
        if props:
            return props
    if shape.name == "物理館":
        props = physics_props(shape, rings)
        if props:
            return props
    if shape.name == "風雲樓":
        props = fengyun_props(shape, rings)
        if props:
            return props
    if shape.name == "第一綜合大樓":
        props = administration_props(shape, rings)
        if props:
            return props
    if shape.name == "合勤演藝聽":
        props = zyxel_hall_props(shape, rings)
        if props:
            return props
    profile = BUILDING_STYLES.get(shape.name, UNKNOWN_BUILDING)
    if shape.name in ("第二綜合大樓", "第三綜合大樓"):
        mask = _native_mask(shape.mask)
        return general_props(shape, mask, profile, _roof_layout(mask, rings),
                             _front_edges(rings, 1, drift=0))
    height = 5+FLOOR_HEIGHT*profile.floors
    origin = pygame.Vector2(shape.bounds.topleft)*ART_SCALE
    props = []
    mask = _native_mask(shape.mask)
    if shape.name == "校友體育館":
        props = alumni_gymnasium_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "桌球館":
        props = table_tennis_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "誠齋":
        props = cheng_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name in ("實齋", "實齋交誼廳"):
        props = shi_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "義齋":
        props = yi_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "第四綜合大樓":
        props = general_4_props(shape, mask)
        if props:
            return props
    if shape.name == "學習資源中心":
        props = macronix_props(shape, mask)
        if props:
            return props
    if shape.name == "學齋":
        props = xue_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "新齋":
        props = hsin_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "清齋":
        props = qing_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "鴻齋":
        props = hong_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "化工館":
        props = che_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "化學館":
        props = chemistry_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "華齋":
        props = hua_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "明齋":
        props = ming_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "蒙民偉樓":
        props = mong_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "儒齋":
        props = ru_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "善齋":
        props = shan_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "平齋":
        props = ping_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "文齋":
        props = wen_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "慧齋":
        props = hui_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "雅齋":
        props = ya_dorm_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "台積館：科技管理學院":
        props = tsmc_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "竹師教育學院大樓":
        props = education_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "教育館":
        props = education_hall_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "電工房":
        props = electric_shop_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "學生閱讀活動室":
        props = reading_room_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "材料科技館":
        props = materials_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "工程三館":
        props = engineering_3_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "醫輔大樓":
        props = health_center_props(shape, rings, mask)
        if props:
            return props
    if shape.name == "清華名人堂、餐廳":
        props = hall_of_fame_props(shape, rings, mask)
        if props:
            return props
    roof = _roof(mask, rings, profile, shape.id)
    if shape.name == "仁齋":
        props = ren_dorm_props(shape, rings, mask, roof)
        if props:
            return props
    if shape.name == "水木生活中心":
        props = shuimu_props(shape, mask, roof)
        if props:
            return props
    if shape.name == "信齋":
        props = xin_dorm_props(shape, rings, mask, roof)
        if props:
            return props
    if shape.name == "禮齋":
        props = li_dorm_props(shape, rings, mask, roof)
        if props:
            return props
    occluder = ("building", shape.id)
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
            props.append(Prop(image, rect, depth, "building-wall", occluder_id=occluder))
    # A strip's depth belongs to its unraised footprint row, not its screen Y.
    for y in range(0, roof.get_height(), 3):
        region = pygame.Rect(0, y, roof.get_width(), min(3, roof.get_height()-y))
        strip = roof.subsurface(region).copy()
        if not pygame.mask.from_surface(strip).count():
            continue
        rect = strip.get_rect(topleft=(round(origin.x)-2, round(origin.y)+y-height))
        props.append(Prop(strip, rect, shape.bounds.y+(y+region.height)/ART_SCALE,
                          "building-roof", occluder_id=occluder))
    return props
