"""R125 from the user's sketch: 24 paired desks facing the right-hand front."""
import xml.etree.ElementTree as ET

from indoor_art import SVG, EDGE
from library_art import LibraryArt

SLUG = 'ee-125'
ROOM_BOUNDS = (100, 225, 250, 340)


def seal_125_overview(root, cases):
    """Keep the authored 1F room envelope; its furniture lives in a detail scene."""
    identifier = 'ee-1f-125-facade'
    if any(e.get('id') == identifier for e in root.iter()):
        raise ValueError('125 室總覽已處理，為保留手動修改而停止。')
    ink = '{http://www.inkscape.org/namespaces/inkscape}'
    walls = next(g for g in root.findall(f'{{{SVG}}}g') if g.get(ink+'label') == '牆面')
    ET.SubElement(walls, f'{{{SVG}}}rect', {
        'id': identifier, ink+'label': '125 教室（由門口進入詳細圖）',
        'x': '100', 'y': '225', 'width': '150', 'height': '115',
        'fill': '#c1c8b2', 'stroke': EDGE, 'stroke-width': '1.6',
        'data-kind': 'classroom-facade',
    })
    root.find(f'{{{SVG}}}title').text = '國立清華大學劉炯朗館（資訊電機館）｜1樓'
    root.find(f'{{{SVG}}}desc').text = (
        '沿用使用者提供的資訊電機館一樓平面圖，方向與既有地圖一致，非實測圖。'
        '125 室保留既有輪廓，內部依使用者手繪圖另存 ee-125.svg；由門口互動點切換。'
        '其餘房間、走廊、樓梯、電梯與使用者互動點均保留原配置。')

    def inside(item):
        point = item['point'] if isinstance(item, dict) else item
        x, y = point
        return 100 <= x <= 250 and 225 <= y <= 340

    cases['walkable_points'][:] = [p for p in cases['walkable_points'] if not inside(p)]
    for group in cases.get('route_groups', []):
        group['points'][:] = [p for p in group['points'] if not inside(p)]
    cases['blocked_points'].append({'name': '125教室總覽填色區', 'point': [175, 282.5]})
    cases['blocked_probes'].append({'name': '125門口以互動進入詳細圖',
        'start': [228, 220], 'direction': [0, 1], 'seconds': 1, 'max_displacement': 3})
    cases['inventory']['separate_classrooms'] = 1


def build():
    a = LibraryArt(SLUG, '國立清華大學劉炯朗館｜125 教室', 736, 520)
    a.root.find(f'{{{SVG}}}desc').text = (
        '依使用者手繪的 125 室配置製作，方向不另旋轉，採遊戲比例而非實測。'
        '三組雙人桌橫列、每組八張，共二十四張桌與四十八張朝右的椅子；'
        '右側為黑板及投影幕，右下為講桌，右上為單一教室入口。')
    a.root.set('data-classroom', '125')
    outline = [(48,48),(600,48),(600,24),(640,24),(640,48),
               (688,48),(688,472),(48,472)]
    a.polygon('地板', outline, '#e9e5dc', SLUG+'-floor', '125教室地板')
    a.tiles(outline, 16)
    # Keep only the door gap open; the outline's upper landing is not another room.
    a.wall(48,48,600,48,SLUG+'-north-wall-a')
    a.wall(640,48,688,48,SLUG+'-north-wall-b')
    a.wall(48,48,48,472,SLUG+'-west-wall')
    a.wall(688,48,688,472,SLUG+'-east-wall')
    a.wall(48,472,688,472,SLUG+'-south-wall')
    a.wall(600,24,640,24,SLUG+'-landing-north')
    a.wall(600,24,600,48,SLUG+'-landing-west')
    a.wall(640,24,640,48,SLUG+'-landing-east')
    a.door(620,48,40)
    a.label('125 教室', 350, 81, 16)

    for row, cy in enumerate((148, 260, 372), 1):
        for column in range(1, 9):
            cx = 124+(column-1)*60
            identifier = f'{SLUG}-r{column:02}-g{row:02}'
            name = f'第{column}排第{row}組雙人課桌'
            a.rect('牆面',cx-8,cy-26,16,52,'#9e9175',identifier+'-desk',
                          name,stroke='#7b816d',width=.8,
                          data_kind='double-desk',data_seats=2,data_facing='right')
            a.rect('裝飾',cx-7,cy-25,14,50,'#d6bc8e',identifier+'-desk-top')
            a.line('裝飾',cx-6,cy,cx+6,cy,'#b29570',.7,identifier+'-desk-middle')
            a.blocked(name,cx,cy)
            a.inventory['double_desks'] += 1
            for seat, offset in enumerate((-14,14),1):
                x,y = cx-22,cy+offset
                chair_id = identifier+f'-chair-{seat}'
                a.rect('牆面',x-6,y-8,12,16,'#7e8b80',chair_id,
                       name+f'座椅{seat}（朝右）',stroke=EDGE,width=.7,
                       data_kind='student-chair',data_facing='right')
                a.rect('裝飾',x-4.8,y-6.8,9.6,13.6,'#d8c6a3',chair_id+'-seat')
                a.rect('裝飾',x-6,y-8,2,16,'#63786c',chair_id+'-back')
                a.blocked(chair_id,x,y)
                a.walk(chair_id+'後方走道',cx-40,y)
                a.inventory['student_chairs'] += 1

    a.rect('牆面',675,151,11,104,'#827455',SLUG+'-chalkboard',
           '黑板',stroke=EDGE,width=.8,data_kind='chalkboard')
    a.rect('裝飾',677,154,7,98,'#325c4a',SLUG+'-chalkboard-surface')
    a.line('裝飾',674,254,687,254,'#b4aa83',1.5,SLUG+'-chalk-tray')
    a.label('黑板',660,201,7,anchor='end')
    a.blocked('黑板',680,200)
    a.inventory['chalkboards'] = 1

    a.rect('牆面',675,274,11,86,'#7d887f',SLUG+'-projection-screen',
           '投影幕',stroke=EDGE,width=.8,data_kind='projection-screen')
    a.rect('裝飾',677,278,7,77,'#f4f1e8',SLUG+'-projection-sheet')
    a.line('裝飾',674,275,687,275,'#aab6ab',2,SLUG+'-screen-roller')
    a.line('裝飾',675,357,686,357,'#d5d8cf',1.5,SLUG+'-screen-bottom')
    a.label('投影幕',660,317,7,anchor='end')
    a.blocked('投影幕',680,317)
    a.inventory['projector_screens'] = 1

    a.rect('牆面',622,412,42,34,'#8c8066',SLUG+'-lectern',
           '講桌',stroke=EDGE,width=1,data_kind='lectern')
    a.rect('裝飾',624,414,38,30,'#c9b58b',SLUG+'-lectern-top')
    a.line('裝飾',625,419,661,419,'#aa946d',1,SLUG+'-lectern-edge')
    a.label('講桌',643,458,8)
    a.blocked('講桌',643,428)
    a.inventory['lecterns'] = 1
    a.inventory['classrooms'] = 1

    a.add('互動點','ellipse',SLUG+'-return','劉炯朗館125',
          cx=620,cy=67,rx=4,ry=4,fill='#d45347')
    for name,x,y in [('門內',620,82),('入口平台',620,35),('後排通路',76,260),
                     ('黑板前',630,201),('投影幕前',630,317),('講桌前',610,428),
                     ('上側通路',350,105),('下側通路',350,430)]:
        a.walk(name,x,y)
    for name,x,y in [('左側牆',48,260),('右側牆',688,260),('下側牆',350,472),
                     ('門旁上牆',570,48),('室外空白',20,260)]:
        a.blocked(name,x,y)
    cases = {'expected_size':[a.width,a.height],'radius':2,'no_checkpoints':False,
             'required_checkpoint_names':['劉炯朗館125'],
             'walkable_points':a.walk_points,'blocked_points':a.blocked_points,
             'route_groups':[{'name':'125教室門口至每個座位及教學區',
                              'start':[620,82],'points':a.walk_points}],
             'blocked_probes':[{'name':'雙人桌不能穿越','start':[145,148],
                                'direction':[-1,0],'seconds':1,'max_displacement':11},
                               {'name':'右側外牆不可穿越','start':[670,100],
                                'direction':[1,0],'seconds':1,'max_displacement':16}],
             'inventory':dict(a.inventory),
             'closeups':[{'name':'雙人桌椅','center':[278,260],'zoom':3,'size':[1250,950]},
                         {'name':'黑板投影幕與講桌','center':[628,295],'zoom':2.6,'size':[750,1050]}]}
    return a,cases
