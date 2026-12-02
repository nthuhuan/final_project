"""General Building II 2F: handwritten classrooms and disconnected building wings."""
from indoor_art import SVG
from library_trace import Trace
from general_2 import (
    DETAIL_ORIGIN, DETAIL_SCALE, INTERACTIVE_ROOM_COLOR, adopt_scaled, central_core,
    glazing, rectangle, room, south_core, text,
)


SLUG = 'general-2-2f'


def east_point(x,y):
    return [round(DETAIL_ORIGIN[0]+x*DETAIL_SCALE,3),
            round(DETAIL_ORIGIN[1]+y*DETAIL_SCALE,3)]


def detailed_wing():
    t = Trace('general-2-2f-detail','第二綜合大樓二樓右側詳圖',1080,1100)
    glazing(t,20,20,1030,20,'2f-north-windows')
    glazing(t,1030,40,20,1000,'2f-east-windows',True)
    glazing(t,20,1040,1030,20,'2f-south-windows')
    glazing(t,20,40,20,1000,'2f-west-windows',True)

    # Handwritten perimeter: 206/204/203 north, 207/208/209 west,
    # 202/201 east, and 210/211/212 south. No extra room names were supplied.
    rectangle(t,175,40,255,180,'2f-room-206','206','bottom',315,gap=36,size=15,
              color=INTERACTIVE_ROOM_COLOR,facade_id='general-2-2f-206-facade',
              label_name='206 室（由門口互動辦理英文免修）',
              data_kind='interactive-room-facade')
    rectangle(t,430,40,270,180,'2f-room-204','204','bottom',665,gap=36,size=15)
    rectangle(t,700,40,330,180,'2f-room-203','203','bottom',770,gap=36,size=15)
    rectangle(t,40,40,135,260,'2f-room-207','207','right',270,gap=34,size=15)
    rectangle(t,40,300,135,250,'2f-room-208','208','right',410,gap=34,size=15)
    rectangle(t,40,550,135,250,'2f-room-209','209','right',675,gap=34,size=15)
    rectangle(t,805,220,225,200,'2f-room-202','202','left',315,gap=34,size=15)
    rectangle(t,805,420,225,230,'2f-room-201','201','left',535,gap=34,size=15)
    rectangle(t,40,800,300,240,'2f-room-210','210','top',235,gap=36,size=15)
    rectangle(t,340,800,195,240,'2f-room-211','211','top',430,gap=36,size=15)
    rectangle(t,535,800,208,105,'2f-room-212','212','right',855,gap=34,size=15)

    # The central island retains the 1F core and confirmed room 200 tea room.
    room(t,[(250,380),(535,380),(535,695),(250,695)],'2f-room-205','205',
         {3:[(250,400,34),(250,675,34)]},(395,540),size=15)
    central_core(t,tea_title='200\n茶水間',role='top')
    rectangle(t,535,620,208,75,'2f-room-213','213','right',665,gap=32,size=14)
    south_core(t,exterior_exit=False,role='top')

    for name,x,y in [('北側環形走廊',560,300),('西北轉角',210,250),
                      ('西側環形走廊',210,550),('西南轉角',210,750),
                      ('南側環形走廊',460,750),('東側環形走廊',775,500),
                      ('東南開放前廳',920,715),('右下梯廁通道',785,875),
                      ('右下梯廁前廳',790,930),('中央電梯前平台',640,400)]:
        t.walk(name,x,y)
    return t


def build():
    t = Trace(SLUG,'國立清華大學第二綜合大樓｜2樓',2250,1070)
    a = t.a
    a.root.find(f'{{{SVG}}}desc').text = (
        '依使用者提供的二樓全景與手繪教室分布製作，方向沿用參考圖。'
        '左側電腦教室與後方區域整塊填色；右側房號 201–213 按手繪分布，'
        '200 經使用者確認為茶水間。電梯、樓梯與廁所共用一樓的固定設施座標。'
        '二樓沒有一樓的出口階梯，該位置為無門扇與出口標示的平坦梯廁前廳。'
        '學校圖中間打叉的中空區完全沒有地板、房間或通道；左右兩側互不連通。'
        '房間尺寸及門寬為遊戲比例，非實測圖。互動點圖層留空供使用者標記。')

    # Two independent floor polygons: never bridge the X-marked empty region.
    t.floor([(956,104),(1082,104),(1082,504),(956,504)],'2f-west-public-floor')
    t.floor([(1450,100),(2119.5,100),(2119.5,776),(1450,776)],'2f-east-public-floor')
    left = [(350,124),(956,124),(956,470),(710,470),(710,932),(350,932)]
    a.closed(t.vertices(left),'2f-west-classroom-envelope','左側電腦教室與後方區域','#becd9e')
    text(t,'電腦教室區',650,300,24,kind='area')
    a.inventory['colored_areas'] += 1
    for name,x,y in [('左側教室本體',650,300),('左側後方區域',530,700),
                      ('左側後方末端',440,880),('右側以外的室外區域',1200,700)]:
        t.blocked(name,x,y)

    for i,x in enumerate((964,1024)):
        a.lift(x,124,50,50,'2f-west-lift-'+str(i))
        t.blocked('左側電梯井'+str(i),x+25,149)
    text(t,'電梯',1018,188,8)
    t.walk('左側電梯前',1018,215)
    t.walk('左側獨立梯廳',1030,305)
    t.stairs(956,390,126,114,'2f-west-stairs',door='top',at=1018,
             entry_end='top',role='top',key='west-stairs',entry_depth=28.0,turn_depth=24.0)
    a.inventory['stairs'] += 1
    a.inventory['shafts'] += 2
    left_points = list(a.walk_points)
    adopt_scaled(t,detailed_wing())
    right_points = a.walk_points[len(left_points):]

    # These samples cover the whole former connection, including both ends.
    for x in (1100,1180,1260,1340,1420):
        for y in (230,300,370):
            t.blocked(f'中央中空區{x}-{y}',x,y)
    a.probes.append({'name':'左側梯廳東側外牆','start':[1060,300],
                     'direction':[1,0],'seconds':2,'max_displacement':24})
    a.probes.append({'name':'206門口不可直接進入室中','start':[1641,239],
                     'direction':[0,-1],'seconds':1,'max_displacement':10})
    a.probes.append({'name':'一般教室204不可直接進入','start':east_point(665,245),
                     'direction':[0,-1],'seconds':1,'max_displacement':17})
    left_start = [1030,305]
    right_start = east_point(210,330)
    a.disconnected.append({'name':'左右兩側無通路','first':left_start,'second':right_start})
    a.closeups = [
        {'name':'右側完整二樓','center':[1785,440],'zoom':1.5,'size':[1250,1200]},
        {'name':'中央205與200茶水間','center':east_point(530,535),'zoom':3.3,'size':[1250,1000]},
        {'name':'右下樓梯與廁所','center':[1970,705],'zoom':4,'size':[1250,1000]},
        {'name':'左右隔離的中空區','center':[1260,300],'zoom':2,'size':[1300,800]},
    ]
    cases = a.cases(right_start)
    cases['route_groups'] = [
        {'name':'二樓左側獨立梯廳','start':left_start,'points':left_points},
        {'name':'二樓右側教室與梯廁','start':right_start,'points':right_points},
    ]
    return a,cases
