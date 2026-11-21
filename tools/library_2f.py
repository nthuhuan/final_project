"""Independent trace of 2F 圖書館平面圖清晰修復-4.png (1376 x 1143)."""
from indoor_art import EDGE, quadratic
from library_art import rotate
from library_media import circle_column, circle_table, island, room, single_desk, tabletop
from library_trace import Trace
 

def footprint():
    curve = quadratic((502, 484), (752, 598), (852, 805), 40)
    return [(329, 43), (375, 43), (375, 28), (477, 28), (477, 43),
            (495, 43), (495, 27), (1343, 25), (1342, 310),
            (1336, 806), (1336, 1108), (911, 1104), (911, 932),
            (901, 932), (852, 805), *list(reversed(curve))[1:], (502, 435), (329, 435)]


def architecture(t):
    t.floor(footprint())
    t.closed([(681, 27), (1343, 25), (1342, 310), (940, 310),
              (940, 169), (874, 169), (874, 230), (811, 230),
              (811, 170), (681, 170)], 'northeast-staff')
    t.blocked('東北公務區', 1130, 170)
    t.closed([(852, 805), (1183, 805), (1183, 943), (1336, 943),
              (1336, 1108), (911, 1104), (911, 932), (901, 932)], 'south-staff')
    t.blocked('南側公務區', 1050, 1010)
    t.block(329, 204, 103, 103, 'west-staff')
    room(t, [(431, 44), (495, 44), (495, 140), (431, 140)],
         'classroom-foyer', {1: [(495, 87, 25)], 2: [(463, 140, 25)]}, color='#e9e5dc')
    t.block(375, 28, 102, 15, 'northwest-upper-service')
    t.toilet_room(329, 44, 50, 96, 'nw-men', '男洗手間', side='bottom')
    t.toilet_room(381, 44, 50, 96, 'nw-women', '女洗手間', side='bottom')
    t.toilet_room(329, 171, 50, 32, 'nw-accessible', '無障礙', side='right')
    t.room(392, 171, 39, 32, 'nw-washroom', '洗手間', side='left', gap=15)
    t.core(811, 169, 874, 310, 940)
    t.south_core(1183, 806, 59, 20, 74, 137)
    for y, xs in ((49, (551, 674)), (178, (425, 551, 674, 803)),
                  (304, (803,)), (430, (425, 930, 1058, 1187, 1318)),
                  (556, (803, 930, 1058, 1187, 1318)),
                  (683, (930, 1058, 1187, 1318))):
        for x in xs:
            t.column(x, y, 10)
    for i, (x, y) in enumerate(((552, 482), (676, 555), (803, 681))):
        circle_column(t, x, y, 'facade-round-column-'+str(i))


def computer_areas(t):
    room(t, [(495, 28), (681, 28), (681, 185), (495, 185)],
         'computer-classroom', {2: [(514, 185, 20), (664, 185, 20)], 3: [(495, 87, 25)]},
         color='#e6dfbf', title='電腦教室', label_at=(588, 114))
    t.rect('牆面', 590, 33, 73, 6, '#9fa88d', 'classroom-front-board', '教室前方設備')
    t.blocked('教室前方設備', 626, 36)
    for row, y in enumerate((99, 144)):
        for col, x in enumerate((540, 617)):
            identifier = f'classroom-computer-bench-{row}-{col}'
            t.reading_table(x, y, identifier, w=56, h=16)
            for slot in range(4):
                for side in (-1, 1):
                    t.rect('裝飾', x-22+slot*13, y+side*4-1.5, 5, 3, '#70867b')
    # This purple border denotes an open zone, not an enclosed room with no door.
    t.polygon('地板', [(449, 200), (656, 200), (656, 407), (449, 407)],
              '#e1d4df', 'computer-commons-zone', '電腦共學區')
    for row, y in enumerate((241, 303, 365)):
        for col, x in enumerate((480, 526, 577, 625)):
            direction = 1 if col < 2 else -1
            for arm, delta in enumerate((-13, 13)):
                tabletop(t, x-direction*9, y+delta,
                         f'commons-{row}-{col}-arm-{arm}', w=27, h=9,
                         angle=(45 if delta < 0 else -45)*direction, computer=True)
            t.chair(x+direction*9, y, f'commons-{row}-{col}-seat', 90)
            t.walk(f'共學桌組{row}-{col}走道', x+direction*19, y)
    t.label('電腦共學區', 552, 302, 11, kind='area')


def discussions(t):
    room(t, [(329, 307), (399, 307), (399, 405), (329, 405)],
         'discussion-west', {1: [(399, 356, 20)], 2: [(366, 405, 19)]},
         title='討論室', label_at=(364, 355))
    for i, y in enumerate((326, 386)):
        t.desk(359, y, 'west-discussion-table-'+str(i), w=27, h=12)
        if i == 0:
            t.a.walk_points[-1]['point'] = list(t.p(383, y))
    room(t, [(671, 170), (810, 170), (810, 312), (752, 312), (752, 255), (671, 255)],
         'discussion-l-shaped', {3: [(752, 281, 20)], 4: [(702, 255, 20)]},
         title='討論室', label_at=(744, 218))
    for i, (x, y, w, h) in enumerate(((701, 201, 26, 18), (778, 201, 20, 24), (782, 278, 20, 23))):
        t.desk(x, y, 'east-discussion-table-'+str(i), w=w, h=h)


def bookcases(t):
    # Positions, angles and lengths follow the repaired fan, not a rectangular grid.
    shelves = ((1024, 389, 56, -60), (1120, 426, 81, -43),
               (972, 477, 96, -60), (1173, 496, 96, -27),
               (1025, 512, 120, -43), (1241, 537, 91, -22),
               (1089, 539, 43, -27), (1017, 576, 73, -28),
               (1074, 600, 108, -21), (1211, 615, 96, -12), (1086, 642, 110, -12))
    for i, (x, y, length, angle) in enumerate(shelves):
        t.rotated_shelf(x, y, length, angle-90, 'fan-stack-'+str(i))
    for i, x in enumerate(range(1003, 1265, 26)):
        top = 681 if i in (0, 4, 5, 7, 8, 10) else 694
        t.shelf(x, top, 7, 762-top, 'south-stack-'+str(i))
    for i, (x, y, length, angle) in enumerate(((703, 529, 51, -47), (735, 565, 54, -47),
        (765, 598, 54, -47), (881, 716, 76, -37), (914, 751, 94, -35))):
        t.rotated_shelf(x, y, length, angle-90, 'facade-stack-'+str(i))


def reading(t):
    for i, (x, y) in enumerate(((982, 367), (960, 400), (1058, 354),
        (1102, 364), (1163, 368), (1219, 375), (1254, 393), (1212, 411),
        (1258, 425), (1240, 467), (1252, 575), (1235, 649), (1271, 649),
        (940, 615), (948, 653))):
        t.round_pod(x, y, 'reading-round-'+str(i), radius=5.5)
    circle_table(t, 641, 495, 22, 'facade-round-reading', seats=7)
    for i, (x, y) in enumerate(((711, 476), (747, 502), (779, 530))):
        single_desk(t, x, y, 'facade-single-'+str(i), angle=35)
    for i, (x, y) in enumerate(((947, 734), (959, 760))):
        single_desk(t, x, y, 'south-facade-single-'+str(i), angle=-31)
    for i, y in enumerate((360, 400, 480, 522, 602, 643, 722, 763)):
        t.desk(1318, y, 'east-window-table-'+str(i), w=20, h=23)
    for i, (x, y, angle) in enumerate(((1080, 407, -44), (1150, 464, -35),
        (1085, 499, -40), (1138, 530, -28), (1177, 583, -18), (1114, 615, -13))):
        for side in (-1, 1):
            px, py = rotate((side*10, 0), (x, y), angle)
            t.chair(px, py, f'fan-aisle-seat-{i}-{side}', angle, w=8, h=8)
    t.arc_bench(800, 686, 49, -120, 25, 'facade-arc-sofa')
    for i, x in enumerate((1025, 1090, 1135)):
        tabletop(t, x, 795, 'south-wall-reading-'+str(i), w=22, h=12)
        for j, (dx, dy) in enumerate(((-16, 0), (16, 0), (0, -13))):
            t.chair(x+dx, 795+dy, f'south-wall-seat-{i}-{j}', w=6, h=6)
        t.walk('南牆閱覽桌走道'+str(i), x, 776)


def central_steps(t):
    main = [(822, 549), (867, 515), (925, 539), (883, 615)]
    t.polygon('裝飾', main, '#d9ded2', 'central-step-platform', '中央階梯平台', EDGE, .7)
    for first, last in (((837, 538), (893, 601)), ((851, 527), (905, 579)),
                        ((868, 516), (916, 559))):
        t.a.line('裝飾', *t.p(*first), *t.p(*last), '#91a08e', .6)
    lower = [(874, 632), (886, 621), (930, 674), (918, 685)]
    t.polygon('裝飾', lower, '#d9ded2', 'central-lower-steps', '中央梯段', EDGE, .7)
    for i in range(1, 7):
        f = i/7
        t.a.line('裝飾', *t.p(874+44*f, 632+53*f), *t.p(886+44*f, 621+53*f), '#91a08e', .6)
    t.walk('中央平台', 869, 559)
    t.walk('中央梯段', 904, 655)


def build():
    t = Trace('library-2f', '國立清華大學圖書館｜2樓', 1120, 1190, (-280, 25))
    architecture(t); computer_areas(t); discussions(t); bookcases(t); reading(t); central_steps(t)
    island(t, 782, 425)
    for name, point in (('西北公共走道', (415, 155)), ('共學區西側', (439, 352)),
        ('共學區東側', (662, 337)), ('中央梯廳前', (904, 329)),
        ('資訊島南側', (787, 487)), ('書架中間通道', (1139, 560)),
        ('東側主通道', (1297, 583)), ('南側橫向通道', (1160, 783)),
        ('東南梯廁入口', (1252, 795))):
        t.walk(name, *point)
    t.a.closeups = [
        {'name':'computer-areas-and-discussions','center':list(t.p(635,234)),'zoom':2.2,'size':[1500,1100]},
        {'name':'fan-stacks-and-reading','center':list(t.p(1107,547)),'zoom':2.1,'size':[1400,1150]},
        {'name':'curved-facade-and-steps','center':list(t.p(790,628)),'zoom':2.3,'size':[1250,1100]},
        {'name':'southeast-core','center':list(t.p(1238,825)),'zoom':3,'size':[1100,900]},
    ]
    t.a.root.find('{*}desc').text = (
        '依2F 圖書館平面圖清晰修復-4.png獨立描繪。保留電腦教室、開放式折角電腦共學桌、'
        '西側與L形討論區、扇形書架、沿弧牆書架與座位、中央階梯平台及兩處梯廁。'
        '公務區整塊封閉，互動點留空；內部家具依可辨識線稿簡化。')
    return t.a, t.a.cases(t.p(904, 329))
