"""1F from 20261118_114738.jpg; broad entrance hall and curved stair alcove."""
from ee_art import Plan
from indoor_art import EDGE, SVG, arc
from library_media import INTERACTIVE_ROOM_COLOR, SEALED_ROOM_COLOR


def threshold(t, x, y, gap=30, vertical=False, span=50):
    """A real opening between an outside landing and the public hall."""
    if vertical:
        t.wall(x,y-span/2,x,y-gap/2)
        t.wall(x,y+gap/2,x,y+span/2)
    else:
        t.wall(x-span/2,y,x-gap/2,y)
        t.wall(x+gap/2,y,x+span/2,y)
    t.a.door(x,y,gap,vertical=vertical,double=True)


def build():
    t = Plan(1,1180,1180)
    outline = [(100,70),(215,70),(215,50),(265,50),(265,70),(385,70),
               (385,510),(580,510),(580,435),(650,435),(650,510),
               (800,510),(800,70),(850,70),(850,20),(965,20),(965,70),
               (1090,70),(1090,1000),(965,1000),(965,1020),(915,1020),(915,1000),
               (800,1000),(800,820),(650,820),(650,840),(580,840),(580,820),
               (385,820),(385,1000),(100,1000),(100,780),(85,780),(85,720),(100,720)]
    t.a.floor(outline,t.a.slug+'-floor')
    t.room(100,70,115,200,'106\n教室','right',250,gap=24)
    t.room(100,270,115,230,'105\n教室','right',292,gap=24)
    t.room(100,500,115,220,'104\n教室','right',520,gap=24)
    t.stairs(265,70,120,50,'left',95,key='lower-west-stairs')
    t.room(265,120,120,150,'107','left',145,gap=22)
    t.room(265,270,120,120,'108','left',370,gap=24)
    t.room(265,390,120,65,'109','left',410,gap=22)
    t.room(265,455,120,55,'110','left',475,gap=22)
    t.room(265,510,120,140,'111\n管理員室','bottom',360,gap=24)
    t.room(100,780,285,220,'103\n電動機械／電力電子\n教學實驗室','top',240,gap=32)
    t.room(800,70,115,150,'125','right',200,gap=24,color=INTERACTIVE_ROOM_COLOR,
           facade_id='ee-1f-125-facade',label_name='125 教室（由門口進入詳細圖）',
           data_kind='classroom-facade')
    t.room(800,220,115,50,'124','right',250)
    t.room(800,270,115,120,'','right',370,key='unnumbered-upper-room')
    t.room(800,390,115,60,'122','right',412)
    t.stairs(800,450,115,60,'right',480,key='upper-west-stairs')
    t.room(800,510,55,140,'','left',627,gap=22,key='unnumbered-foyer-a')
    t.room(855,510,60,140,'','right',532,gap=22,key='unnumbered-foyer-b')
    # 126 and 127 share a single outline in the photograph.
    t.polyroom([(965,70),(1090,70),(1090,270),(965,270)],'',
               {3:[(965,140,24),(965,248,24)]},key='shared-126-127')
    t.text('126',1025,110)
    t.text('127',1025,245)
    t.room(965,270,125,170,'128','left',418,gap=24)
    t.room(965,440,125,210,'129','left',465,gap=24)
    t.polyroom([(965,780),(1090,780),(1090,1000),(965,1000)],'131',
               {3:[(965,805,26),(965,930,26)]})
    t.polyroom([(800,780),(915,780),(915,1000),(800,1000)],'132',
               {1:[(915,805,26),(915,930,26)]})
    t.stairs(850,20,65,50,'right',45,key='upper-exterior-stairs',through=False)
    threshold(t,940,70)
    threshold(t,240,70)
    threshold(t,940,1000)
    threshold(t,100,750,vertical=True,span=60)
    t.room(580,435,70,75,'入口','bottom',615,gap=30,color='#dfe6dc',key='entrance-vestibule',sealed=False)
    threshold(t,615,820,span=70)
    # A separate curved return stair sits in the southwest alcove of the foyer.
    t.room(385,510,135,140,'','bottom',495,gap=26,color='#e0e4da',key='curved-stair-alcove',sealed=False)
    t.a.stairs(425,530,75,28,t.identifier('curved-stair-flight-a'),False,False)
    t.a.stairs(425,578,75,28,t.identifier('curved-stair-flight-b'),False,False)
    cap = arc(425,568,22,38,90,270)
    t.a.polygon('裝飾',cap,'#d0d5c9',t.identifier('curved-stair-turn'),'弧形轉折踏階',EDGE,.8)
    for angle in range(105,270,20):
        end = arc(425,568,22,38,angle,angle,1)[0]
        t.a.line('裝飾',425,568,*end,'#8b9b8a',.6)
    t.a.rect('牆面',435,563,65,3,EDGE,name='弧形樓梯中隔')
    t.a.blocked('弧形樓梯中隔',467,564)
    t.text('樓梯',485,625,6)
    t.walk('弧形樓梯轉折平台',410,625)
    t.a.inventory['stairs'] += 1
    t.room(385,700,125,45,'102\n機械室','right',723,gap=18,color=SEALED_ROOM_COLOR)
    t.room(385,760,65,60,'男洗手間','top',420,gap=18,color=SEALED_ROOM_COLOR)
    t.room(450,760,70,60,'女洗手間','top',485,gap=18,color=SEALED_ROOM_COLOR)
    t.lift(530,700,40,38)
    t.lift(530,738,40,38)
    t.lift(530,776,40,44,'設備井')
    t.stairs(650,700,60,120,'top',680,key='central-stairs')
    t.room(730,700,110,60,'','right',730,gap=20,color=SEALED_ROOM_COLOR,key='unnumbered-mechanical-bay')
    t.room(710,780,35,40,'男洗手間','top',728,gap=16,color=SEALED_ROOM_COLOR)
    t.room(745,780,35,40,'女洗手間','top',762,gap=16,color=SEALED_ROOM_COLOR)
    for name, x, y in [('上翼走廊左端',940,100),('上翼走廊右端',940,970),
                        ('下翼走廊左端',240,100),('下翼走廊中段',240,580),
                        ('下翼前廳',300,745),('寬敞中央大廳',615,600),
                        ('前廳入口',615,490),('東側入口平台',615,831),
                        ('電梯前',610,740),('洗手間前室',520,753),
                        ('上翼外梯入口平台',940,45),('下翼入口平台',240,60),
                        ('上翼右端平台',940,1010),('下翼外側平台',92,750)]:
        t.walk(name,x,y)
    t.a.blocked('兩翼之間的室外區域',600,300)
    t.a.probes.append({'name':'中庭側大廳外牆','start':[550,530],
                        'direction':[0,-1],'seconds':2,'max_displacement':23})
    art,cases = t.finish_rotated((615,600))
    art.root.find(f'{{{SVG}}}title').text = '國立清華大學劉炯朗館（資訊電機館）｜1樓'
    art.root.find(f'{{{SVG}}}desc').text = (
        '沿用使用者提供的資訊電機館一樓平面圖，方向與既有地圖一致，非實測圖。'
        '125 室保留既有輪廓，內部依使用者手繪圖另存 ee-125.svg；由門口互動點切換。'
        '其餘無互動房間統一封閉為米色不可進入；走廊、樓梯、電梯與使用者互動點均保留原配置。')
    cases['blocked_probes'].append({'name': '125門口以互動進入詳細圖',
        'start': [228, 220], 'direction': [0, 1], 'seconds': 1, 'max_displacement': 3})
    cases['blocked_probes'].append({'name': '一般教室不可直接進入',
        'start': [322, 900], 'direction': [0, -1], 'seconds': 1, 'max_displacement': 26})
    cases['inventory']['separate_classrooms'] = 1
    return art,cases
