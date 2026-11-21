"""Independent trace of 3F圖書館平面圖修復照-5.png (1381 x 1139)."""
from indoor_art import EDGE, quadratic
from library_art import rotate
from library_media import bench_pair, circle_column, island, room, single_desk, sofa_ring, tabletop
from library_trace import Trace

 
def facade_curve():
    return quadratic((510, 484), (755, 595), (869, 807), 40)


def footprint():
    return [(251, 28), (680, 26), (1348, 23), (1349, 434), (1363, 434),
            (1367, 820), (1354, 820), (1354, 950), (1355, 1117),
            (927, 1117), (927, 938), (917, 938), (869, 807),
            *list(reversed(facade_curve()))[1:], (510, 462),
            (430, 462), (430, 473), (253, 473)]


def architecture(t):
    t.floor(footprint())
    t.closed([(680, 26), (1348, 23), (1349, 434), (1110, 434),
              (1110, 309), (944, 309), (944, 169), (880, 169),
              (880, 226), (818, 226), (818, 166), (680, 166)], 'northeast-staff')
    t.blocked('東北公務區', 1176, 190)
    t.closed([(869, 807), (1201, 807), (1201, 950), (1354, 950),
              (1355, 1117), (927, 1117), (927, 938), (917, 938)], 'south-staff')
    t.blocked('南側公務區', 1060, 1025)
    t.block(335, 204, 105, 105, 'west-staff')
    t.block(357, 28, 147, 51, 'northwest-staff')
    room(t, [(313, 28), (357, 28), (357, 79), (313, 79)],
         'northwest-foyer', {2: [(323, 79, 18)], 3: [(313, 65, 18)]}, color='#e9e5dc')
    t.northwest_toilets(334, 79, 106, 104)
    room(t, [(440, 79), (504, 79), (504, 183), (440, 183)],
         'north-seating-foyer', {1: [(504, 116, 26)], 2: [(453, 183, 24)]}, color='#e9e5dc')
    for i, (y, h, door_y) in enumerate(((28, 57, 65), (85, 85, 128), (170, 78, 217))):
        t.room(251, y, 61, h, 'discussion-west-'+str(i), '討論室',
               side='right', position=door_y, gap=18, color='#e5dcd0')
        t.desk(277, y+h/2, 'discussion-west-table-'+str(i), w=22, h=14 if i==0 else 20)
    t.core(818, 169, 880, 309, 944)
    t.south_core(1201, 807, 60, 19, 74, 143)
    for y, xs in ((49, (305, 432, 559)), (177, (305, 432, 559, 686, 813)),
                  (302, (305, 559, 686, 813)), (428, (941, 1069)),
                  (555, (817, 943, 1070, 1201, 1328)), (684, (943, 1070, 1201, 1328))):
        for x in xs:
            t.column(x, y, 10)
    for i, (x, y) in enumerate(((561, 482), (815, 684))):
        circle_column(t, x, y, 'facade-round-column-'+str(i))


def northern_rooms(t):
    # The upper room's title is obscured in the photo; preserve its seating and doors.
    room(t, [(504, 45), (648, 45), (648, 182), (504, 182)],
         'north-seating-room', {1: [(648, 64, 18), (648, 163, 18)], 3: [(504, 116, 26)]},
         color='#dcd2de')
    for row in range(10):
        for col in range(6):
            t.chair(545+col*15, 74+row*8.5, f'north-audience-{row}-{col}', w=6, h=6)
    t.walk('北側座席前走道', 573, 62)
    t.walk('北側座席後走道', 573, 169)
    t.walk('北側座席左走道', 529, 118)

    # The little stage opens to the hall. The two rooms at its east are distinct.
    t.polygon('地板', [(469, 181), (556, 181), (556, 309), (469, 309)],
              '#e5dfc2', 'small-stage-zone', '小舞台')
    t.rect('裝飾', 482, 197, 61, 26, '#d1c6a5', 'small-stage-platform', '舞台踏階', stroke=EDGE, width=.7)
    for y in (203, 211, 219):
        t.a.line('裝飾', *t.p(483, y), *t.p(542, y), '#a99e7f', .5)
    t.label('小舞台', 511, 254, 10)
    t.walk('小舞台平台', 511, 213)
    t.room(556, 182, 92, 65, 'hulk-3d-room', side='right', position=214,
           gap=18, color='#e6dfc2')
    t.label('綠巨人', 601, 195, 8); t.label('浩克 3D', 601, 207, 8)
    for i, x in enumerate((581, 619)):
        bench_pair(t, x, 229, 'hulk-viewing-seat-'+str(i), w=23)
    t.room(556, 247, 92, 62, 'presentation-practice', side='right',
           position=279, gap=18, color='#d7e3e0')
    t.rect('牆面', 566, 250, 70, 5, '#91a294', 'presentation-screen', '簡報螢幕')
    t.blocked('簡報螢幕', 600, 252)
    tabletop(t, 625, 268, 'presentation-lectern', w=12, h=9)
    t.desk(588, 289, 'presentation-practice-table', w=23, h=11)
    t.label('簡報練習室', 602, 272, 8)

    t.room(680, 166, 138, 83, 'group-room-north', side='left',
           position=211, gap=22, color='#e5dfc2')
    for row, y in enumerate((195, 216, 235)):
        for col, x in enumerate((713, 735, 756, 777)):
            t.chair(x, y, f'group-north-seat-{row}-{col}', w=8, h=8)
    t.label('團體室', 749, 178, 8)
    for i, (x, w) in enumerate(((680, 70), (750, 68))):
        t.room(x, 249, w, 60, 'purple-sisters-'+str(i),
               side='bottom', gap=18, color='#e5dfc2')
        t.desk(x+w/2, 270, 'purple-sisters-table-'+str(i), w=23, h=13)
    t.label('紫色姊妹花', 749, 295, 8)


def listening_zones(t):
    t.polygon('地板', [(253, 340), (680, 340), (680, 411), (253, 411)],
              '#d3e1c8', 'group-listening-zone', '多人聆賞席')
    for i, (x, y) in enumerate(((291, 380), (362, 373), (431, 385),
                                (500, 373), (571, 383), (642, 384))):
        sofa_ring(t, x, y, 22, 'group-listening-'+str(i))
    t.label('多人聆賞席', 470, 376, 11, kind='area')

    t.polygon('地板', [(253, 415), (430, 415), (430, 473), (253, 473)],
              '#e4d5dd', 'language-learning-zone', '語言學習區')
    for row, y in enumerate((424, 459)):
        for col, x in enumerate((276, 331, 386)):
            single_desk(t, x, y, f'language-computer-{row}-{col}', computer=True, w=20)
    t.label('語言學習區', 338, 445, 9, kind='area')

    segments = (
        ((430, 435), (440, 409), (491, 410)), ((491, 410), (545, 402), (569, 453)),
        ((569, 453), (600, 438), (635, 467)), ((635, 467), (658, 421), (711, 445)),
        ((711, 445), (762, 454), (792, 529)), ((792, 529), (830, 465), (870, 472)),
        ((870, 472), (946, 467), (948, 545)), ((948, 545), (1009, 584), (969, 645)),
        ((969, 645), (1022, 722), (942, 750)), ((942, 750), (948, 795), (878, 807)),
    )
    cloud = [point for start, control, end in segments
             for point in quadratic(start, control, end, 15)[:-1]]
    cloud += [(878, 807), (869, 807), *list(reversed(facade_curve()))[1:], (510, 462), (430, 462)]
    t.polygon('地板', cloud, '#dde6cf', 'individual-listening-zone', '單人聆賞席')
    inner = quadratic((561, 451), (802, 544), (938, 775), 40)
    t.polygon('地板', facade_curve()+list(reversed(inner)), '#cfdebf',
              'paired-listening-zone', '雙人聆賞席')
    for i, x in enumerate((445, 478, 512)):
        bench_pair(t, x, 434, 'straight-listening-pair-'+str(i), w=24)
    for i, (x, y, angle) in enumerate(((600, 475, -56), (628, 493, -54), (655, 512, -51),
        (683, 534, -49), (712, 558, -47), (741, 584, -45), (769, 611, -42),
        (796, 641, -40), (831, 665, -38), (847, 703, -36), (873, 738, -33), (899, 774, -30))):
        bench_pair(t, x, y, 'curved-listening-pair-'+str(i), angle, w=26)
        if i == 9:
            t.a.walk_points[-1]['point'] = list(t.p(*rotate((0, -14), (x, y), angle)))
    for i, (x, y) in enumerate(((675, 463), (710, 491), (747, 520), (873, 487),
        (828, 523), (917, 527), (868, 561), (953, 592), (864, 631),
        (933, 635), (887, 669), (867, 713), (919, 713), (967, 707))):
        t.round_pod(x, y, 'individual-listening-'+str(i), radius=5.5)
    t.label('雙人聆賞席', 711, 552, 10, kind='area')
    t.label('單人聆賞席', 896, 602, 10, kind='area')


def service_counter(t):
    t.a.counter(*t.p(1021, 325), 86, 8, 'upper-service-counter')
    t.blocked('上方服務檯', 1063, 329)
    shape = [(1008, 383), (1020, 383), (1020, 453), (1064, 453), (1064, 466), (1008, 466)]
    t.polygon('牆面', shape, '#9da38a', 'l-shaped-service-counter', '櫃檯', EDGE, .7)
    t.blocked('L形服務檯', 1014, 425); t.blocked('L形服務檯轉角', 1040, 459)
    for i, (x, y) in enumerate(((1057, 342), (1077, 342), (1097, 342), (1027, 409), (1048, 447))):
        cx, cy = t.p(x, y)
        t.a.add('牆面', 'circle', identifier='counter-stool-'+str(i), name='座椅',
                cx=cx, cy=cy, r=4, fill='#969d85', stroke=EDGE, stroke_width=.5)
        t.a.add('裝飾', 'circle', cx=cx, cy=cy, r=3.2, fill='#d6caae')
        t.blocked('服務檯圓凳', x, y)
    t.walk('服務檯前', 1044, 381)


def bookcases_and_reading(t):
    rows = (495, 521, 550, 582, 613, 644, 677, 710, 741)
    for col, x in enumerate((1106, 1188)):
        for row, y in enumerate(rows):
            shift = 28 if col == 1 and y in (550, 677) else 0
            t.shelf(x+shift, y, (56 if col == 0 else 111)-shift, 10,
                    f'east-stack-{col}-{row}')
    for i, x in enumerate((992, 1026)):
        t.shelf(x, 527, 8, 56, 'west-reading-stack-'+str(i))
    t.shelf(1000, 500, 27, 7, 'short-reading-stack')
    sofa_ring(t, 1011, 640, 27, 'central-ring-fixture', start=0, end=360, table=False)
    for i, y in enumerate((596, 649)):
        sofa_ring(t, 1338, y, 20, 'east-ring-fixture-'+str(i), table=False)
        t.a.walk_points[-1]['point'] = list(t.p(1356, y))
    for i, y in enumerate((477, 506, 536, 714, 744, 774)):
        for j, dx in enumerate((-5, 5)):
            x1, y1 = rotate((dx, 0), (1335, y), 30)
            t.chair(x1, y1, f'east-window-seats-{i}-{j}', 30, w=7, h=7)
        t.walk('沿窗聆賞座位走道'+str(i), 1316, y)
    for group, (cx, cy, angles, radius) in enumerate((
        (1012, 807, (-128, -110, -93, -76, -58), 44),
        (1128, 815, (-116, -98, -80, -62), 38),
    )):
        for i, angle in enumerate(angles):
            for j, distance in enumerate((radius, radius+10)):
                x, y = rotate((distance, 0), (cx, cy), angle)
                t.chair(x, y, f'south-arc-seats-{group}-{i}-{j}', angle+90, w=7, h=7)
    t.walk('南側聆賞席前通道', 1081, 771)


def build():
    t = Trace('library-3f', '國立清華大學圖書館｜3樓', 1220, 1190, (-190, 25))
    architecture(t); northern_rooms(t); listening_zones(t); service_counter(t); bookcases_and_reading(t)
    island(t, 793, 424)
    for name, point in (('西北討論區前廳', (322, 267)), ('北側公共走道', (453, 326)),
        ('舞台前', (526, 324)), ('團體室前', (749, 328)), ('中央梯廳前', (910, 333)),
        ('資訊島東側', (880, 418)), ('聆賞區與書架間', (1054, 598)),
        ('東側書架通道', (1310, 620)), ('南側橫向通道', (1180, 786)),
        ('東南梯廁入口', (1270, 796))):
        t.walk(name, *point)
    t.a.closeups = [
        {'name':'north-rooms-stage-and-language','center':list(t.p(557,238)),'zoom':2.1,'size':[1500,1100]},
        {'name':'group-and-paired-listening','center':list(t.p(588,495)),'zoom':2.3,'size':[1500,1100]},
        {'name':'individual-listening-and-bookcases','center':list(t.p(1050,621)),'zoom':2.2,'size':[1550,1150]},
        {'name':'service-counter-and-core','center':list(t.p(968,341)),'zoom':2.8,'size':[1250,1050]},
    ]
    t.a.root.find('{*}desc').text = (
        '依3F圖書館平面圖修復照-5.png獨立描繪；保留上方座席室、多處討論室、小舞台、'
        '綠巨人浩克3D、簡報練習室、紫色姊妹花團體室、語言學習區、六組多人環形聆賞席、'
        '沿弧牆雙人席與雲形單人區、服務檯及右側書架。綠色分區保持開放，公務區實心封閉。'
        '未辨識的房名不補造，家具依可見線稿簡化；互動點留空。')
    return t.a, t.a.cases(t.p(910, 333))
