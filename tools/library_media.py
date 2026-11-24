"""Editable media-floor furniture and polygon rooms; coordinates stay in each photo."""
import math

from indoor_art import EDGE, arc
from library_art import rotate


SEALED_ROOM_COLOR = '#e8e1d3'
INTERACTIVE_ROOM_COLOR = '#c1c8b2'


def sealed_room(t, vertices, identifier, doors=None, color=SEALED_ROOM_COLOR,
                title=None, label_at=None, facade_id=None, label_name=None,
                data_kind='sealed-room'):
    """Draw a non-enterable room envelope on 牆面 while retaining door swings."""
    t.polygon('地板', vertices, color, identifier + '-floor')
    facade = t.polygon('牆面', vertices, color, facade_id or (identifier + '-facade'),
                       label_name, EDGE, 1.6)
    if data_kind:
        facade.set('data-kind', data_kind)
    for index, (start, end) in enumerate(zip(vertices, vertices[1:] + vertices[:1])):
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        openings = sorted((doors or {}).get(index, ()),
                          key=lambda p: (p[0]-start[0])*ux+(p[1]-start[1])*uy)
        for x, y, gap in openings:
            along = (x-start[0])*ux+(y-start[1])*uy
            across = (x-start[0])*uy-(y-start[1])*ux
            if abs(across) > .01 or not gap/2 <= along <= length-gap/2:
                raise ValueError(f'{identifier}: doorway must lie within edge {index}')
            t.a.door(*t.p(x, y), gap, vertical=not dx,
                     flip=(dx > 0 if dx else dy > 0))
    if title:
        t.label(title, *label_at, 9)
    t.a.inventory['rooms'] += 1


def room(t, vertices, identifier, doors, color='#e5dcd0', title=None, label_at=None):
    """Trace a room's visible outline and any number of axis-aligned doorways."""
    t.polygon('地板', vertices, color, identifier + '-floor')
    for index, (start, end) in enumerate(zip(vertices, vertices[1:] + vertices[:1])):
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        openings = sorted(doors.get(index, ()), key=lambda p: (p[0]-start[0])*ux+(p[1]-start[1])*uy)
        previous = start
        for door_index, (x, y, gap) in enumerate(openings):
            along = (x-start[0])*ux+(y-start[1])*uy
            across = (x-start[0])*uy-(y-start[1])*ux
            if abs(across) > .01 or not gap/2 <= along <= length-gap/2:
                raise ValueError(f'{identifier}: doorway must lie within edge {index}')
            first, last = (x-ux*gap/2, y-uy*gap/2), (x+ux*gap/2, y+uy*gap/2)
            t.wall(*previous, *first)
            t.a.door(*t.p(x, y), gap, vertical=not dx,
                     flip=(dx > 0 if dx else dy > 0))
            nx, ny = uy, -ux
            t.walk(f'{identifier}門前{index}-{door_index}', x+nx*5, y+ny*5)
            t.walk(f'{identifier}室內{index}-{door_index}', x-nx*5, y-ny*5)
            previous = last
        t.wall(*previous, *end)
    if title:
        t.label(title, *label_at, 9)
    t.a.inventory['rooms'] += 1


def circle_column(t, x, y, identifier, radius=8):
    cx, cy = t.p(x, y)
    t.a.add('牆面', 'circle', identifier=identifier, name='結構柱',
            cx=cx, cy=cy, r=radius, fill=EDGE)
    t.a.add('裝飾', 'circle', cx=cx, cy=cy, r=radius-1.5, fill='#b2b6a5')
    t.blocked(identifier, x, y)


def tabletop(t, x, y, identifier, w=20, h=12, angle=0, computer=False):
    for layer, inset, fill in (('牆面', 0, '#a08f70'), ('裝飾', .7, '#d6bd90')):
        points = [rotate(p, (x, y), angle) for p in
                  ((-w/2+inset, -h/2+inset), (w/2-inset, -h/2+inset),
                   (w/2-inset, h/2-inset), (-w/2+inset, h/2-inset))]
        t.polygon(layer, points, fill, identifier if not inset else None,
                  '電腦桌' if computer else '閱覽桌', EDGE if not inset else 'none', .5)
    if computer:
        points = [rotate(p, (x, y), angle) for p in ((-3, -2), (3, -2), (3, 1), (-3, 1))]
        t.polygon('裝飾', points, '#70867b')
    t.blocked(identifier, x, y)


def single_desk(t, x, y, identifier, angle=0, computer=False, w=13):
    tabletop(t, x, y, identifier, w, 8, angle, computer)
    sx, sy = rotate((0, 10), (x, y), angle)
    t.chair(sx, sy, identifier+'-seat', angle, w=7, h=7)
    t.walk(identifier+'走道', *rotate((w/2+8, 10), (x, y), angle))
    t.a.inventory['single_desks'] += 1


def circle_table(t, x, y, radius, identifier, seats=4):
    cx, cy = t.p(x, y)
    t.a.add('牆面', 'circle', identifier=identifier, name='小圓桌',
            cx=cx, cy=cy, r=radius, fill='#ac9875', stroke=EDGE, stroke_width=.6)
    t.a.add('裝飾', 'circle', cx=cx, cy=cy, r=radius-.7, fill='#d9c49d')
    for i in range(seats):
        angle = -90 + i*360/seats
        sx, sy = rotate((radius+8, 0), (x, y), angle)
        t.chair(sx, sy, identifier+'-seat-'+str(i), angle+90, w=8, h=8)
    t.blocked(identifier, x, y)
    t.walk(identifier+'走道', x-radius-20, y)
    t.a.inventory['round_tables'] += 1


def sofa_ring(t, x, y, radius, identifier, start=40, end=325, table=True):
    t.arc_bench(x, y, radius, start, end, identifier)
    if table:
        cx, cy = t.p(x, y)
        t.a.add('牆面', 'circle', identifier=identifier+'-table', name='小圓桌',
                cx=cx, cy=cy, r=5.5, fill='#ac9875', stroke=EDGE, stroke_width=.5)
        t.a.add('裝飾', 'circle', cx=cx, cy=cy, r=4.8, fill='#d9c49d')
        t.blocked(identifier+'桌', x, y)
    t.walk(identifier+'入口', x+radius+5, y)


def bench_pair(t, x, y, identifier, angle=0, w=25):
    points = [rotate(p, (x, y), angle) for p in ((-w/2, -5.5), (w/2, -5.5), (w/2, 5.5), (-w/2, 5.5))]
    t.polygon('牆面', points, '#969d85', identifier, '雙人聆賞座椅', EDGE, .55)
    inner = [rotate(p, (x, y), angle) for p in ((-w/2+1, -4.5), (w/2-1, -4.5), (w/2-1, 4.5), (-w/2+1, 4.5))]
    t.polygon('裝飾', inner, '#d6caae')
    for points in (((0, -5), (0, 5)), ((-w/2+1, -3.5), (w/2-1, -3.5))):
        p1, p2 = [rotate(p, (x, y), angle) for p in points]
        t.a.line('裝飾', *t.p(*p1), *t.p(*p2), '#a99d80', .9)
    t.blocked(identifier, x, y)
    t.walk(identifier+'走道', *rotate((0, 13), (x, y), angle))
    t.a.inventory['listening_pairs'] += 1


def island(t, x, y, rx=68, ry=42):
    t.a.info_island(*t.p(x, y), 'information', rx=rx, ry=ry, angle=40)
    label = t.a.layers['文字'][-1]
    label.set('x', str(t.p(x, y)[0])); label.set('y', str(t.p(x, y)[1]))
    label.set('font-size', '12')
