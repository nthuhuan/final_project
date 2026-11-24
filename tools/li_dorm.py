"""Li Dormitory floors in the user's already-rotated reference orientation."""
from collections import defaultdict

from indoor_art import EDGE, FLOOR, SVG
from library_trace import Trace
from library_media import (
    INTERACTIVE_ROOM_COLOR, SEALED_ROOM_COLOR, room as polygon_room, sealed_room,
)


ROOM_COLOR = SEALED_ROOM_COLOR


def label(t, title, x, y, size=9):
    lines = title.split('\n')
    for i,line in enumerate(lines):
        t.label(line,x,y+(i-(len(lines)-1)/2)*(size+4),size)


def compartment(t, vertices, identifier, title, doors, center, color=ROOM_COLOR, size=9,
                sealed=True, facade_id=None, label_name=None, data_kind='sealed-room'):
    if sealed:
        sealed_room(t,vertices,identifier,doors,color=color,facade_id=facade_id,
                    label_name=label_name,data_kind=data_kind)
        if title:
            label(t,title,*center,size)
        t.blocked(identifier+'內部',*center)
    else:
        polygon_room(t,vertices,identifier,doors,color=color)
        if title:
            label(t,title,*center,size)
        t.walk(identifier+'內部',*center)


def rectangle(t, x, y, w, h, identifier, title, side, at, gap=24,
              color=ROOM_COLOR, center=None, size=9, sealed=True,
              facade_id=None, label_name=None, data_kind='sealed-room'):
    index = {'top':0,'right':1,'bottom':2,'left':3}[side]
    door = (at,y if side=='top' else y+h,gap) if side in ('top','bottom') else (
        x if side=='left' else x+w,at,gap)
    compartment(t,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],identifier,title,
                {index:[door]},center or (x+w/2,y+h/2),color,size,
                sealed=sealed,facade_id=facade_id,label_name=label_name,
                data_kind=data_kind)


def floor_union(t, rectangles):
    """Tile rectangle unions and outline only their exposed perimeter edges."""
    a = t.a
    for i,(x,y,w,h) in enumerate(rectangles):
        points = [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
        a.polygon('地板',points,FLOOR,f'{a.slug}-footprint-{i}','建築地板')
        a.tiles(points)
    xs = sorted({v for x,y,w,h in rectangles for v in (x,x+w)})
    ys = sorted({v for x,y,w,h in rectangles for v in (y,y+h)})
    occupied = {(i,j) for i in range(len(xs)-1) for j in range(len(ys)-1)
                if any(x <= (xs[i]+xs[i+1])/2 <= x+w and
                       y <= (ys[j]+ys[j+1])/2 <= y+h for x,y,w,h in rectangles)}
    horizontal,vertical = defaultdict(list),defaultdict(list)
    for i,j in occupied:
        if (i,j-1) not in occupied: horizontal[ys[j]].append((xs[i],xs[i+1]))
        if (i,j+1) not in occupied: horizontal[ys[j+1]].append((xs[i],xs[i+1]))
        if (i-1,j) not in occupied: vertical[xs[i]].append((ys[j],ys[j+1]))
        if (i+1,j) not in occupied: vertical[xs[i+1]].append((ys[j],ys[j+1]))
    for vertical_edge,edges in ((False,horizontal),(True,vertical)):
        for axis,intervals in sorted(edges.items()):
            merged = []
            for first,last in sorted(intervals):
                if merged and first <= merged[-1][1]:
                    merged[-1][1] = max(last,merged[-1][1])
                else:
                    merged.append([first,last])
            for first,last in merged:
                if vertical_edge:
                    t.wall(axis,first,axis,last,width=1.8)
                else:
                    t.wall(first,axis,last,axis,width=1.8)


def threshold(t, x, y, vertical=False, span=50, gap=30):
    if vertical:
        t.wall(x,y-span/2,x,y-gap/2)
        t.wall(x,y+gap/2,x,y+span/2)
    else:
        t.wall(x-span/2,y,x-gap/2,y)
        t.wall(x+gap/2,y,x+span/2,y)
    t.a.door(x,y,gap,vertical=vertical,double=True)


def stairs(t, x, y, w, h, identifier, doors):
    compartment(t,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],identifier,'',doors,
                (x+15,y+h/2),color='#e0e4da',sealed=False)
    fy = y+20
    flight_w = w-60
    t.a.stairs(x+30,fy,flight_w,25,identifier+'-north-flight',False,False)
    t.a.stairs(x+30,y+h-40,flight_w,25,identifier+'-south-flight',False,False)
    t.rect('牆面',x+40,y+h/2-1.5,w-70,3,EDGE,identifier+'-rail','樓梯中隔')
    t.blocked(identifier+'中隔',x+w/2,y+h/2)
    t.walk(identifier+'右側平台',x+w-15,y+h/2)
    label(t,'樓梯',x+w/2,y+9,7)
    t.a.inventory['stairs'] += 1


def footprints(number):
    north = 125 if number==1 else 210
    south = 805 if number==1 else 860
    shapes = [
        (620,north,60,south-north),
        (680,210,400,100),(680,310,560,50),(680,360,400,100),
        (1140,240,100,70),(1140,360,100,70),
        (1080,270,60,40),(1080,360,60,40),(1240,310,25,50),
        (240,470,380,100),(90,570,530,50),(240,620,380,100),
        (90,500,100,70),(90,620,100,70),
        (190,530,50,40),(190,620,50,40),(65,570,25,50),
        (430,190 if number==1 else 210,190,120 if number==1 else 100),
        (680,620,160,110),(680,730,200,130),
    ]
    if number==1:
        shapes.append((430,70,190,120))
    if number==2:
        shapes.append((430,90,250,120))
    return shapes


def bedrooms(t, number):
    upper_north = [f'{number}{suffix:02}' for suffix in (10,8,6,4,2)]
    upper_south = [f'{number}{suffix:02}' for suffix in (9,7,5,3,1)]
    if number==1:
        upper_south[0] = '100'  # The source photo prints 100, not 109.
    lower_north = [f'{number}{suffix:02}' for suffix in (20,18,16,14,12)]
    lower_south = [f'{number}{suffix:02}' for suffix in (19,17,15,13,11)]
    rows = [(680,210,80,upper_north,'bottom'),(680,360,80,upper_south,'top'),
            (240,470,76,lower_north,'bottom'),(240,620,76,lower_south,'top')]
    for x,y,w,names,side in rows:
        for i,name in enumerate(names):
            extra = ({'color':INTERACTIVE_ROOM_COLOR,'facade_id':'li-dorm-1f-103-facade',
                      'label_name':'103寢室（由門口進入詳細圖）','data_kind':'bedroom-facade'}
                     if name=='103' else {})
            rectangle(t,x+i*w,y,w,100,'bedroom-'+name,name+'\n寢室',side,
                      x+(i+1)*w-18,gap=24,**extra)
            t.a.inventory['bedrooms'] += 1
            if name=='103':
                t.a.inventory['separate_bedrooms'] += 1


def washrooms(t):
    for x,y,w,h,key,title,side,at in (
        (1140,240,100,70,'upper-shower','浴室','bottom',1158),
        (1140,360,100,70,'upper-men','男洗手間','top',1158),
        (90,500,100,70,'lower-men','男洗手間','bottom',172),
        (90,620,100,70,'lower-shower','浴室','top',172),
    ):
        rectangle(t,x,y,w,h,key,title,side,at,gap=26,color=ROOM_COLOR,size=8)
        t.a.inventory['showers' if title=='浴室' else 'restrooms'] += 1
    threshold(t,1240,335,vertical=True)
    threshold(t,90,595,vertical=True)
    for name,x,y in [('上翼浴廁前廳',1190,335),('上翼東側出入口',1252,335),
                      ('下翼浴廁前廳',140,595),('下翼西側出入口',78,595)]:
        t.walk(name,x,y)


def build(number):
    if number not in (1,2,3):
        raise ValueError('禮齋只有這次提供的 1–3 樓')
    slug = f'li-dorm-{number}f'
    t = Trace(slug,f'國立清華大學禮齋｜{number}樓',1340,930)
    a = t.a
    a.root.find(f'{{{SVG}}}desc').text = (
        '依使用者提供的禮齋一至三樓照片描繪，保持照片已旋轉的空間方向，文字正向。'
        '兩段錯位的寢室翼以中央走廊相連；寢室房號、浴室、男洗手間、樓梯及公共區域按圖保留。'
        '二、三樓共用相近配置，二樓另有曬衣區；不補畫原圖沒有的床、桌椅與衛浴隔間。'
        '尺度、通路及門寬採遊戲比例，非實測圖。互動點圖層留空供使用者標記。')
    if number==1:
        a.root.find(f'{{{SVG}}}desc').text += (
            '一樓 2區辦公室依使用者確認，保留外廓並畫出面向中央走廊的服務櫃檯；'
            '辦公室入口未確認，因此沒有補造門或內部通路。一樓原圖房號 100 照圖保留。')
    floor_union(t,footprints(number))
    bedrooms(t,number)
    washrooms(t)
    if number==1:
        stairs(t,430,190,190,120,'upper-west-stairs',{1:[(620,260,30)]})
        rectangle(t,430,70,190,120,'unnumbered-north-room','',
                  'bottom',595,gap=28)
        threshold(t,650,150,span=60,gap=40)
        threshold(t,650,780,span=60,gap=40)
        t.walk('北側大門內',650,165)
        t.walk('北側門外平台',650,135)
        t.walk('南側門外平台',650,795)
    else:
        stairs(t,430,210,190,100,'upper-west-stairs',{1:[(620,260,30)]})
    stairs(t,680,620,160,110,'lower-east-stairs',{3:[(680,650,30)]})
    if number==1:
        a.closed([(680,730),(880,730),(880,860),(680,860)],
                 'area-two-office','2區辦公室','#c7cdbb')
        label(t,'2區辦公室',780,795,13)
        a.counter(676,742,16,34,'area-two-service-counter')
        label(t,'櫃檯',647,748,7)
        t.walk('2區辦公室櫃檯前',655,759)
        t.blocked('2區辦公室內部',780,795)
        t.blocked('2區辦公室服務櫃檯',684,759)
        a.probes.append({'name':'辦公室櫃檯','start':[655,759],
                         'direction':[1,0],'seconds':2,'max_displacement':23})
        a.inventory['offices'] += 1
        a.inventory['service_counters'] += 1
    else:
        rectangle(t,680,730,200,130,'common-lounge','交誼廳','left',790,
                  gap=32,color=ROOM_COLOR,size=13)
        a.inventory['common_lounges'] += 1
    if number==2:
        rectangle(t,430,90,250,120,'drying-area','曬衣區','bottom',650,
                  gap=34,color=ROOM_COLOR,size=15)
        a.inventory['drying_areas'] += 1

    for name,x,y in [('上段樓梯前',650,260),('上翼走廊交會處',650,335),
                      ('上翼橫走廊',900,335),('中央連通走廊',650,475),
                      ('下翼走廊交會處',650,595),('下翼橫走廊',430,595),
                      ('下段樓梯前',650,650),
                      ('辦公室側走廊' if number==1 else '交誼廳門前',650,750 if number==1 else 790),
                      ('中央走廊南端',650,795 if number==1 else 840)]:
        t.walk(name,x,y)
    for name,x,y in [('上翼與左上梯廳間的室外',430,400),
                      ('下翼與右下梯廳間的室外',900,540),
                      ('兩翼以外的空白',100,200)]:
        t.blocked(name,x,y)
    if number==3:
        t.blocked('三樓沒有二樓曬衣區',535,140)
    a.probes.extend([
        {'name':'一般寢室不可直接進入','start':[742,320],'direction':[0,-1],
         'seconds':1,'max_displacement':10},
        {'name':'中央走廊外牆','start':[650,475],'direction':[1,0],
         'seconds':2,'max_displacement':32},
    ])
    if number==1:
        a.probes.append({'name':'103門口須以互動進房','start':[982,355],
                         'direction':[0,1],'seconds':1,'max_displacement':4})
    a.closeups = [
        {'name':'上翼寢室與浴廁','center':[940,335],'zoom':2,'size':[1500,800]},
        {'name':'下翼寢室與浴廁','center':[370,595],'zoom':2,'size':[1500,800]},
        {'name':('左上樓梯與未編號空間' if number==1 else
                 '左上樓梯與曬衣區' if number==2 else '左上樓梯'),
         'center':[555,200],'zoom':3,'size':[1050,850]},
        {'name':'右下樓梯與辦公室櫃檯' if number==1 else '右下樓梯與交誼廳',
         'center':[750,750],'zoom':3,'size':[1050,950]},
    ]
    return a,a.cases((650,475))
