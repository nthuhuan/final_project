"""Trace the annotated 1F concourse; its four venues are solid color envelopes."""
from indoor_art import EDGE, FLOOR, quadratic
from library_art import rotate
from library_trace import Trace
 

OFFSET = (20, 25)


def conference_outline():
    """The complete tilted oval, including the concourse inside its yellow mark."""
    segments = (
        ((813, 506), (917, 477), (968, 557)),
        ((968, 557), (1012, 609), (964, 716)),
        ((964, 716), (933, 811), (850, 897)),
        ((850, 897), (760, 988), (653, 994)),
        ((653, 994), (548, 1004), (509, 931)),
        ((509, 931), (480, 877), (516, 795)),
        ((516, 795), (546, 709), (617, 637)),
        ((617, 637), (695, 553), (813, 506)),
    )
    return [point for start, control, end in segments
            for point in quadratic(start, control, end, 20)[:-1]]


def envelope(t, points, identifier, title, color, center, size, english=None):
    """No furniture, internal partitions, openings, or portal objects in a venue."""
    t.a.closed(t.vertices(points), identifier, title, color)
    t.label(title, *center, size, kind='area', color='#35493e')
    if english:
        t.label(english, center[0], center[1] + size + 3,
                min(11, size * .55), kind='area', color='#526159')
    t.blocked(title, *center)
    t.a.inventory['colored_areas'] += 1


def build():
    # Coordinates refer to the user's 1019 x 1019 annotated crop, without stretch.
    t = Trace('learning-center-1f',
              '國立清華大學學習資源中心（旺宏館）｜1樓',
              1060, 1060, OFFSET)
    a = t.a
    a.root.find('{*}desc').text = (
        '依使用者後續標色的一樓平面圖重畫；座標保持標示圖比例，再平移(20,25)。'
        '圖書館、紫荊小舖、路易莎咖啡及國際會議廳均只保留整塊填色外廓與名稱。'
        '黑色塗記區域整塊封閉；四區之間為公共大廳。'
        '色塊為場景邊界，不畫室內家具；互動點留空供使用者手繪。')

    hall = conference_outline()
    # First six curves follow the outside perimeter; last two face the concourse.
    outline = [
        (45, 35), (760, 35), (760, 95), (815, 95), (815, 382),
        (880, 382), (880, 463), (813, 463), *hall[:121],
        (470, 795), (450, 850), (382, 824), (382, 815),
        (6, 815), (6, 738), (34, 738), (34, 549), (45, 549),
    ]
    t.floor(outline, 'learning-center-public-floor')

    library = [
        (45, 35), (760, 35), (760, 145), (674, 145), (674, 363),
        *quadratic((674, 363), (543, 434), (455, 530), 30)[1:],
        (455, 549), (45, 549),
    ]
    envelope(t, library, 'library-envelope', '圖書館', '#becd9e',
             (378, 294), 26, 'Library')
    coffee = [(760, 95), (815, 95), (815, 347),
              (674, 347), (674, 145), (760, 145)]
    envelope(t, coffee, 'louisa-coffee-envelope', '路易莎咖啡', '#ce9d82',
             (744, 236), 16, 'LOUISA COFFEE')

    # All three black marks remain a single closed wing around the gift shop.
    closed_wing = [
        (34, 549), (448, 549), (381, 649), (167, 649),
        (167, 740), (348, 740), (348, 815), (6, 815),
        (6, 738), (34, 738),
    ]
    t.closed(closed_wing, 'southwest-closed-wing', '封閉區')
    for name, point in (
        ('西側行政區', (100, 660)), ('北側展覽區', (300, 590)),
        ('南側設備與辦公區', (230, 780)),
    ):
        t.blocked(name, *point)
    envelope(t, [(167, 649), (342, 649), (342, 740), (167, 740)],
             'gift-shop-envelope', '紫荊小舖', '#c9b7d1',
             (254, 689), 19, 'NTHU Gift Shop')
    envelope(t, hall, 'conference-hall-envelope', '國際會議廳', '#dfc58e',
             (750, 746), 23, 'International Conference Hall')

    # This public stair strip lies outside the colored conference envelope.
    stair_origin, angle = (713, 526), -37
    points = [rotate(p, stair_origin, angle)
              for p in ((-23, -9), (23, -9), (23, 9), (-23, 9))]
    t.polygon('裝飾', points, '#d0d5c9', 'concourse-stair-treads',
              '通往二、三樓的梯段', EDGE, .7)
    for x in range(-19, 23, 4):
        p1, p2 = [rotate(p, stair_origin, angle) for p in ((x, -8), (x, 8))]
        a.line('裝飾', *t.p(*p1), *t.p(*p2), '#8b9b8a', .7)
    t.label('2F／3F', 728, 502, 9)

    # Decorative thresholds do not cut the filled collision envelopes or add portals.
    thresholds = (
        ('圖書館入口', (533, 455), -42, (556, 482), 32),
        ('咖啡入口', (772, 347), 0, (773, 369), 30),
        ('小舖入口', (342, 710), 90, (379, 710), 25),
        ('會議廳入口', (526, 770), -65, (486, 759), 32),
    )
    for name, point, angle, label_at, width in thresholds:
        p1, p2 = [rotate(p, point, angle)
                  for p in ((-width / 2, 0), (width / 2, 0))]
        a.line('裝飾', *t.p(*p1), *t.p(*p2), FLOOR, 3,
               name=name + '門檻示意')
        t.label(name, *label_at, 8)
    t.label('自助還書', 499, 541, 8)
    t.label('學習資源中心', 601, 591, 15, kind='area')
    t.label('大門', 424, 829, 9)

    for name, point in (
        ('大門內側', (429, 815)), ('大廳中央', (548, 622)),
        ('圖書館入口前', (539, 480)), ('還書口前', (479, 549)),
        ('咖啡入口前', (772, 364)), ('咖啡南側大廳', (799, 407)),
        ('東側轉角', (850, 421)), ('東側通道', (788, 488)),
        ('會議廳北側', (748, 516)), ('外側梯段', (713, 526)),
        ('會議廳入口前', (504, 778)), ('小舖入口前', (363, 709)),
        ('西側通道', (402, 679)), ('小舖南側轉角', (369, 767)),
    ):
        t.walk(name, *point)
    for name, point in (
        ('圖書館上側', (600, 80)), ('圖書館斜邊內', (520, 438)),
        ('咖啡北側凹角內', (789, 116)), ('咖啡南側', (772, 335)),
        ('小舖上側', (244, 660)), ('小舖下側', (244, 729)),
        ('會議廳北端', (877, 540)), ('會議廳南端', (620, 961)),
    ):
        t.blocked(name, *point)
    for name, start, direction in (
        ('圖書館色塊', (539, 480), (-.64, -.77)),
        ('咖啡色塊', (750, 374), (0, -1)),
        ('小舖色塊', (369, 709), (-1, 0)),
        ('會議廳色塊', (504, 778), (1, 0)),
    ):
        a.probes.append({'name': name, 'start': list(t.p(*start)),
                         'direction': list(direction), 'max_displacement': 36})
    a.closeups = [
        {'name': 'concourse-and-entrances', 'center': list(t.p(628, 577)),
         'zoom': 2, 'size': [1250, 1100]},
        {'name': 'gift-shop-and-main-entrance', 'center': list(t.p(401, 728)),
         'zoom': 2.4, 'size': [1100, 950]},
    ]
    return a, a.cases(t.p(429, 815))
