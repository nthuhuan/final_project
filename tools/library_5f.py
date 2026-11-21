"""Independent 5F trace from 5F圖書館平面圖修復.png (1393 x 1129)."""
import math

from indoor_art import EDGE, quadratic
from library_art import rotate
from library_trace import Trace

 
def footprint():
    curve = quadratic((514, 493), (814, 621), (913, 940), 40)
    return [
        (263, 32), (320, 32), (320, 84), (361, 84), (361, 33),
        (471, 33), (471, 34), (534, 34), (534, 52), (882, 52),
        (882, 25), (1355, 25), (1355, 112), (1370, 112),
        (1370, 205), (1355, 205), (1355, 434), (1367, 434),
        (1367, 828), (1334, 828), (1334, 955), (1356, 955),
        (1356, 1113), (1129, 1113), (1129, 1085), (932, 1085),
        (932, 1074), (922, 1074), (922, 950), (913, 940),
        *list(reversed(curve))[1:],
        (514, 458), (330, 458), (330, 462), (257, 462),
        (257, 256), (268, 256), (268, 189), (263, 189),
        (263, 116), (269, 116), (269, 82), (263, 82),
    ]


def architecture(t):
    t.floor(footprint())
    t.closed([(361, 33), (471, 33), (471, 82), (512, 82),
              (512, 188), (443, 188), (443, 85), (361, 85)],
             'northwest-staff', '西北封閉區')
    t.blocked('西北封閉區', 475, 142)
    t.block(340, 210, 105, 105, 'west-staff')
    t.block(947, 175, 132, 142, 'central-staff')
    t.room(263, 32, 57, 49, 'discussion-north', '討論室',
           side='bottom', gap=18, color='#e5dcd0')
    t.desk(285, 55, 'discussion-north-table', w=16, h=14)
    t.room(264, 116, 57, 73, 'discussion-south', '討論室',
           side='bottom', position=301, gap=17, color='#e5dcd0')
    t.desk(290, 151, 'discussion-south-table', w=20, h=26)
    t.northwest_toilets(338, 85, 105, 104)
    t.core(819, 175, 886, 317, 945)
    t.room(1318, 112, 52, 93, 'east-small-room', side='left', gap=19)
    t.south_core(1200, 816, 62, 14, 58, 139)

    for y, xs in (
        (55, (310, 563, 690, 816, 944, 1072, 1201, 1334)),
        (181, (563, 690, 816, 1201, 1334)),
        (310, (310, 563)),
        (437, (310, 438, 816, 944, 1071, 1200, 1330)),
        (563, (816, 944, 1071, 1200, 1330)),
        (691, (944, 1071, 1200, 1330)),
        (945, (944, 1071)), (1072, (944, 1071, 1197, 1330)),
    ):
        for x in xs:
            t.column(x, y, 10)
    for i, (x, y) in enumerate(((563, 489), (689, 563), (816, 690))):
        cx, cy = t.p(x, y)
        t.a.add('牆面', 'circle', identifier='facade-round-column-' + str(i),
                name='結構柱', cx=cx, cy=cy, r=8.5, fill=EDGE)
        t.a.add('裝飾', 'circle', cx=cx, cy=cy, r=6.8, fill='#b2b6a5')
        t.blocked('弧牆圓柱', x, y)
    t.label('圖書館 5F', 1134, 314, 10, kind='area')


def study_rooms(t):
    # Only the A/B names are supplied; do not invent individual room numbers.
    edges = (882, 944, 977, 1009, 1041, 1073, 1105,
             1138, 1171, 1203, 1235, 1268, 1301, 1355)
    for i, (left, right) in enumerate(zip(edges, edges[1:])):
        t.study(left, 25, right - left, 59, 'research-a-' + str(i))
        if i == 3:
            # The actual narrow aisle is between the room threshold and seating.
            t.a.walk_points[-2]['point'] = list(t.p((left + right) / 2, 87))
    t.label('研究小間 A 區', 1136, 53, 10)
    t.label('無障礙', 911, 68, 5.5)

    band = [(1188, 958), (1356, 958), (1356, 1113), (1153, 1113),
            (1153, 1055), (1310, 1055), (1310, 1008), (1188, 1008)]
    t.polygon('地板', band, '#dbe7e2', 'research-b-band', '研究小間 B 區')
    edges = (1188, 1230, 1266, 1306, 1356)
    for i, (left, right) in enumerate(zip(edges, edges[1:])):
        t.study(left, 958, right - left, 38, 'research-b-north-' + str(i))
    for i in range(2):
        t.study(1320, 1008 + i * 23.5, 36, 23.5,
                'research-b-east-' + str(i), side='left')
    edges = (1153, 1197, 1233, 1267, 1301, 1356)
    for i, (left, right) in enumerate(zip(edges, edges[1:])):
        identifier = 'research-b-south-' + str(i)
        if i < 4:
            t.study(left, 1067, right - left, 46, identifier, side='top')
        else:
            # The last bay contains the facade column; its doorway sits left of it.
            t.room(left, 1067, right - left, 46, identifier, side='top',
                   position=1314, gap=11, color='#dae6e1')
            t.rect('牆面', 1321, 1098, 14, 8, '#b0a183',
                   name='研究小間桌', stroke=EDGE, width=.5)
            t.rect('裝飾', 1322, 1099, 12, 5, '#d4c39e')
            t.blocked(identifier + '桌', 1328, 1102)
    t.label('研究小間 B 區', 1265, 974, 8)
    t.walk('B區共用走道北段', 1315, 1002)
    t.walk('B區共用走道轉角', 1315, 1045)
    t.walk('B區共用走道南段', 1248, 1061)


def bookcases(t):
    for i, x in enumerate((559, 585, 610, 636, 662, 688, 714, 739)):
        t.shelf(x, 99, 7, 51, 'north-west-stack-' + str(i))
    for i, x in enumerate((485, 510, 535, 560, 585, 610, 636, 662, 688, 714, 739)):
        t.shelf(x, 224, 7, 75 if x == 560 else 89, 'west-stack-' + str(i))
    for i, x in enumerate((1122, 1148, 1174, 1200, 1226, 1252, 1278)):
        t.shelf(x, 98, 7, 51, 'north-east-stack-' + str(i))
        top = 211 if x == 1200 else 174
        t.shelf(x, top, 7, 282 - top, 'middle-east-stack-' + str(i))

    # The seventeenth row is present on 5F; it is not the shorter 6F shelf grid.
    rows = (356, 382, 407, 433, 459, 484, 509, 535, 560,
            583, 608, 633, 658, 687, 712, 738, 764)
    for column, x in enumerate((1065, 1194)):
        for row, y in enumerate(rows):
            shift = 28 if y in (433, 560, 687) else 0
            t.shelf(x + shift, y, 96 - shift, 7,
                    f'east-stack-{column}-{row}')
    for i, y in enumerate((842, 866, 890, 914)):
        t.shelf(1061, y, 104, 7, 'south-stack-' + str(i))
    t.shelf(810, 189, 6, 110, 'lift-side-stack')
    t.a.walk_points[-1]['point'] = list(t.p(800, 244))


def west_reading(t):
    for row, y in enumerate((353, 401)):
        for x in (337, 378, 420):
            t.desk(x, y, f'west-square-{row}-{x}', w=23, h=20)
        for x in (480, 658):
            t.round_pod(x, y, f'west-round-{row}-{x}')
    for x in (539, 601):
        t.reading_table(x, 368, 'west-long-' + str(x), w=18, h=48)
    for i, (x, y) in enumerate(((602, 69), (649, 69), (733, 69), (781, 69),
                                (850, 69), (602, 184), (649, 184), (733, 184))):
        t.desk(x, y, 'north-square-' + str(i), w=24, h=20)
        if i < 5:
            t.a.walk_points[-1]['point'] = list(t.p(x, 92))
    t.rect('牆面', 288, 278, 7, 151, '#a79879',
           'west-window-counter', '閱覽桌', stroke=EDGE, width=.5)
    t.blocked('西側沿窗桌', 291, 350)
    for i, y in enumerate(range(287, 427, 23)):
        t.chair(302, y, 'west-window-chair-' + str(i), 90)
    t.rect('牆面', 330, 449, 207, 7, '#a79879',
           'southwest-window-counter', '閱覽桌', stroke=EDGE, width=.5)
    t.blocked('西南沿窗桌', 430, 452)
    for i, x in enumerate(range(337, 535, 24)):
        t.chair(x, 441, 'southwest-window-chair-' + str(i))
    for i, (x, y, angle) in enumerate((
        (603, 483, 30), (646, 510, 34), (687, 541, 39), (727, 575, 43),
        (767, 612, 48), (804, 653, 53), (839, 697, 58), (869, 748, 62),
    )):
        t.reading_table(x, y, 'facade-reading-' + str(i),
                        w=20, h=43, angle=angle)


def pair_seating(t, x, y, identifier, angle=0):
    # Two opposing seats at a small table, including the slanted southern pairs.
    cx, cy = t.p(x, y)
    t.a.add('牆面', 'circle', identifier=identifier + '-table', name='小圓桌',
            cx=cx, cy=cy, r=4.5, fill='#ac9875', stroke=EDGE, stroke_width=.5)
    t.a.add('裝飾', 'circle', cx=cx, cy=cy, r=3.7, fill='#d9c49d')
    for i, delta in enumerate((-12, 12)):
        sx, sy = rotate((0, delta), (x, y), angle)
        t.chair(sx, sy, identifier + '-seat-' + str(i), angle, w=9, h=9)
    t.blocked(identifier, x, y)
    t.walk(identifier + '走道', x - 19, y)
    if angle == 76:
        t.a.walk_points[-1]['point'] = list(t.p(x, y - 20))
    t.a.inventory['paired_seating'] += 1


def north_and_middle_seating(t):
    pair_seating(t, 781, 122, 'north-paired-seats')
    for i, (x, y) in enumerate((
        (828, 122), (891, 109), (938, 109), (982, 109), (1028, 109), (1073, 109),
        (869, 145), (915, 145), (960, 145), (1006, 145), (1051, 145),
        (865, 501), (910, 495), (889, 538), (935, 531), (913, 574),
        (944, 623), (944, 665), (944, 721), (942, 789), (994, 783), (1028, 770),
        (923, 851), (943, 892),
    )):
        t.round_pod(x, y, 'reading-round-' + str(i), radius=5.5)
    for i, y in enumerate((437, 563, 692)):
        t.circular_pod(1006, y, 'middle-circle-' + str(i))
    for i, (x, y, angle) in enumerate(((1006, 499, 0), (1006, 627, 0),
                                       (1006, 855, 47), (998, 902, 76))):
        pair_seating(t, x, y, 'middle-paired-' + str(i), angle)
    t.chair(888, 793, 'facade-loose-seat', 35, w=11, h=10)
    for i, y in enumerate((486, 527, 610, 652, 735, 778)):
        t.desk(1337, y, 'east-window-table-' + str(i), w=21, h=24)
    t.rect('牆面', 1346, 211, 7, 214, '#a79879',
           'east-window-counter', '閱覽桌', stroke=EDGE, width=.5)
    t.blocked('東側沿窗桌', 1349, 326)
    for i, y in enumerate(range(221, 423, 23)):
        t.chair(1338, y, 'east-window-chair-' + str(i), -90)


def south_reading(t):
    for i, y in enumerate((988, 1027)):
        t.desk(948, y, 'lower-square-' + str(i), w=22, h=20)
        if i == 1:
            t.a.walk_points[-1]['point'] = list(t.p(974, y))
    t.desk(1099, 988, 'lower-round-north', w=24, kind='round')
    t.desk(1148, 1025, 'lower-round-east', w=23, kind='round')
    t.round_pod(975, 1064, 'lower-three-seats', radius=4)
    for i, x in enumerate((1010, 1021)):
        cx, cy = t.p(x, 989)
        t.a.add('牆面', 'ellipse', identifier='low-table-' + str(i),
                name='矮桌', cx=cx, cy=cy, rx=7, ry=4,
                fill='#c1b493', stroke=EDGE, stroke_width=.5)
    t.blocked('南側矮桌', 1016, 989)
    cx, cy = t.p(1033, 1035)
    t.a.add('裝飾', 'circle', identifier='spiral-treads',
            name='旋梯踏階', cx=cx, cy=cy, r=25,
            fill='#d4dbcc', stroke=EDGE, stroke_width=.7)
    for i in range(20):
        angle = math.tau * i / 20
        t.a.line('裝飾', cx + math.cos(angle) * 5, cy + math.sin(angle) * 5,
                 cx + math.cos(angle) * 24, cy + math.sin(angle) * 24,
                 '#899987', .65)
    t.a.add('牆面', 'circle', identifier='spiral-center',
            name='旋梯中心柱', cx=cx, cy=cy, r=5, fill=EDGE)
    t.blocked('旋梯中心柱', 1033, 1035)
    t.walk('旋梯平台', 1013, 1035)
    t.label('旋梯', 1033, 1069, 6)


def facade(t):
    # Exterior rails/braces are decorative; the blank outside is not a walkway.
    rails = quadratic((351, 537), (718, 615), (842, 1036), 44)
    path = 'M' + ' L'.join(f'{x:g},{y:g}' for x, y in t.vertices(rails))
    t.a.path('裝飾', path, stroke=EDGE, width=.65,
             identifier='exterior-facade-rail', name='外牆構件')
    for i, (x, y, angle) in enumerate(((513, 608, 34), (551, 632, 36),
        (587, 659, 38), (622, 689, 41), (657, 719, 44), (689, 751, 46),
        (722, 786, 50), (751, 824, 54), (778, 865, 58))):
        points = [rotate(p, (x, y), angle)
                  for p in ((-5, -24), (5, -24), (5, 24), (-5, 24))]
        t.polygon('裝飾', points, 'none', 'facade-brace-' + str(i), '外牆構件', EDGE, .6)
    for i, (x1, y1, x2, y2) in enumerate(((373, 540, 431, 457),
        (393, 545, 438, 462), (832, 982, 922, 952), (830, 973, 922, 944))):
        t.a.line('裝飾', *t.p(x1, y1), *t.p(x2, y2), EDGE, .7,
                 identifier='exterior-rail-' + str(i), name='外側欄線')


def build():
    t = Trace('library-5f', '國立清華大學圖書館｜5樓', 1200, 1180, (-220, 30))
    architecture(t)
    study_rooms(t)
    bookcases(t)
    west_reading(t)
    north_and_middle_seating(t)
    south_reading(t)
    facade(t)
    t.a.info_island(*t.p(794, 432), 'information', rx=68, ry=42, angle=43)
    label = t.a.layers['文字'][-1]
    label.set('x', str(t.p(794, 432)[0])); label.set('y', str(t.p(794, 432)[1]))
    label.set('font-size', '12')
    for name, point in (
        ('西北討論室前廳', (310, 101)), ('北側主通道', (782, 166)),
        ('上方梯廳前', (914, 335)), ('資訊島東側', (883, 421)),
        ('閱覽區主通道', (1037, 610)), ('書架中央走道', (1177, 622)),
        ('東側書架外走道', (1310, 618)), ('書架下方橫向走道', (1165, 803)),
        ('南側小間入口前', (1170, 1029)), ('南側閱覽區', (1106, 1032)),
    ):
        t.walk(name, *point)
    t.a.closeups = [
        {'name': 'north-services-and-research-a', 'center': list(t.p(810, 266)),
         'zoom': 1.6, 'size': [1900, 900]},
        {'name': 'west-and-facade-reading', 'center': list(t.p(625, 495)),
         'zoom': 2, 'size': [1500, 1200]},
        {'name': 'east-bookcases-and-seating', 'center': list(t.p(1110, 593)),
         'zoom': 2.2, 'size': [1400, 1150]},
        {'name': 'south-core-research-b-and-spiral', 'center': list(t.p(1133, 972)),
         'zoom': 2.6, 'size': [1450, 1100]},
    ]
    t.a.root.find('{*}desc').text = (
        '依5F圖書館平面圖修復.png獨立描繪五樓，不沿用其他樓層配置。'
        '保留兩處討論室、研究小間A/B區、密集書架、沿窗與弧牆閱覽桌、'
        '對坐休憩席及南端旋梯；原黑色公務區維持封閉。'
        '小間內桌面及共用通道按遊戲尺度簡化，不編造房號；互動點留空。')
    return t.a, t.a.cases(t.p(914, 335))
