"""Trace the six library floors from the supplied photographs (photo directions)."""
from copy import deepcopy
import math

from indoor_art import EDGE, arc, quadratic
from library_art import LibraryArt, rotate
 

def footprint(number=0):
    if number in (2,3):
        bend=(250,565)
        west=[(250,555),(70,555)]
    else:
        bend=(300,485)
        west=[(300,450),(110,450),(110,430),(70,430)]
    return [(70,65),(1190,65),(1190,1020),(775,1020),(775,875)]+list(reversed(
        quadratic(bend,(655,640),(775,875),24)))[1:]+west


def inside(point, polygon):
    x,y=point; result=False
    for (x1,y1),(x2,y2) in zip(polygon,polygon[1:]+polygon[:1]):
        if (y1>y)!=(y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1:
            result=not result
    return result


def columns(a, number):
    # Structural grid follows the photographs; upper floor services meet some columns.
    for row,y in enumerate((85,225,430,635,835,1005)):
        for x in (110,250,390,530,670,810,950,1080,1170):
            if inside((x,y),footprint(number)) and not (row==1 and 650<x<960):
                a.column(x,y,9)
                a.blocked('結構柱',x,y)


def northwest(a, number):
    if number==2:
        a.restroom(100,85,100,115,'northwest-toilets')
        a.room(265,65,205,170,'computer-classroom','電腦教室',gap=24,color='#e4dfca')
        for row in range(4):
            for col in range(5):
                x,y=285+col*36,94+row*30
                a.rect('牆面',x,y,21,9,'#9f9277',name='電腦桌')
                a.rect('裝飾',x+6,y+2,8,4,'#627c75')
                a.blocked('教室電腦桌',x+10,y+4)
        a.block(100,270,100,102,'west-closed','封閉區')
        a.room(100,380,80,105,'discussion-west','討論室',color='#e7dcd0')
        a.desk(140,426,'discussion-west-table',w=38,h=20)
        a.room(220,265,215,220,'computer-commons','電腦共學區',gap=26,color='#e1dfd8')
        for row in range(4):
            for col in range(4):
                a.desk(249+col*48,310+row*43,f'commons-{row}-{col}',w=24,h=14)
        # The discussion room has a south-projecting leg beside the central lift.
        outline=[(450,225),(600,225),(600,385),(560,385),(560,330),(450,330)]
        a.polygon('地板',outline,'#e7dcd0','discussion-east-floor','L形討論室')
        for start,end in zip(outline,outline[1:]+outline[:1]):
            if start==(600,385):
                a.wall(600,385,591,385);a.wall(569,385,560,385)
            else:
                a.wall(*start,*end)
        a.door(580,385,22)
        a.label('討論室',520,238,7)
        a.walk('discussion-east門前',580,394);a.walk('discussion-east室內',580,371)
        a.inventory['rooms']+=1
        a.desk(520,273,'discussion-east-table',w=52,h=22)
        return
    top_y=100 if number==4 else 85
    a.room(80,top_y,61,50 if number==4 else 53,'discussion-nw-top','討論室',gap=17,color='#e7dcd0')
    a.desk(110,top_y+26,'discussion-nw-top-table',w=21,h=12)
    second_y=170 if number==4 else 155
    a.room(80,second_y,61,130,'discussion-nw-bottom','討論室',gap=19,color='#e7dcd0')
    a.desk(110,second_y+45,'discussion-nw-bottom-table',w=22,h=40)
    a.restroom(155,120,108,105,'northwest-toilets')
    a.block(160,260,105,105,'west-closed','封閉區')
    if number==6:
        a.sealed_polygon([(170,65),(290,65),(290,110),(335,110),(335,225),(270,225),
                          (270,110),(170,110)],'northwest-closed','封閉區')
        a.blocked('西北上方封閉區',220,85); a.blocked('西北右側封閉區',310,175)
    elif number==3:
        a.room(325,80,150,155,'language-commons','語言學習區',gap=24,color='#e4dfd9')
        for row in range(3):
            for col in range(3):
                a.desk(352+col*46,120+row*39,f'language-computer-{row}-{col}',w=22,h=13)
        a.room(290,260,170,118,'media-studio','小舞台／簡報練習',gap=22,color='#e6dfca')
        a.rect('牆面',305,275,65,20,'#ae9872',name='小舞台');a.blocked('小舞台',330,282)
        a.room(480,160,155,72,'recording','體驗室',gap=22,color='#e1e6dd')
        a.room(480,260,155,118,'purple-rest','體驗室',gap=22,color='#e7e0dd')
        for x in (510,570,615):
            a.desk(x,305,'media-seating-'+str(x),w=18,kind='round')
        a.label('簡報練習室',390,394,7)
    elif number==4:
        # Filled office wing wraps around the restroom and the upper stair core.
        a.sealed_polygon([(70,65),(1190,65),(1190,365),(820,365),(820,220),(650,220),
                          (650,265),(310,265),(310,225),(270,225),(270,120),
                          (150,120),(150,95),(70,95)],'north-office-closed','封閉辦公區')
        for point in ((500,150),(1080,200),(360,240)):
            a.blocked('上方封閉辦公區',*point)


def north_private_rooms(a, number):
    if number not in (5,6):
        return
    count=10 if number==5 else 13
    left,right=790,1190; width=(right-left)/count
    for i in range(count):
        x=left+i*width
        a.room(x,65,width,55,f'north-study-{i}',
               (f'{603+i}' if number==6 else None),gap=10,color='#dbe6e3')
        a.rect('牆面',x+5,70,width-10,9,'#a69c80',name='研究小間桌')
        a.blocked('研究小間桌',x+width/2,75)
        a.chair(x+width/2,85)
    a.label('研究小間 A 區' if number==5 else '享時小間 603–615',990,135,7)


def general_reading(a, number):
    if number in (5,6):
        for row,y in enumerate((150,240,325)):
            for col,x in enumerate((370,425,480,535)):
                if row==1 and col==0:
                    continue
                a.shelf(x,y,9,50,f'bookcase-{row}-{col}')
        for y in (170,310):
            for x in (985,1055,1130):
                a.desk(x,y,f'north-table-{x}-{y}',w=24,kind='round' if x==985 else 'square')
        for row,y in enumerate((398,460,522)):
            for col,x in enumerate((140,195,250,305,360)):
                if x==140 and y==398:
                    continue
                # Rows below the bend cannot extend outside the west curtain wall.
                if inside((x-20,y+25),footprint(number)) and inside((x+20,y+25),footprint(number)):
                    a.desk(x,y,f'west-table-{row}-{col}',w=28,h=21)
            for col,x in enumerate((440,520)):
                a.desk(x,y,f'west-round-{row}-{col}',w=22,kind='round')
    elif number==2:
        for x,y in ((520,410),(555,465),(550,535),(650,565)):
            a.desk(x,y,f'west-reading-{x}-{y}',w=26,kind='round' if x>600 else 'square')
    elif number==3:
        a.room(80,410,365,64,'multimedia','多人聆賞席',gap=24,color='#e0e6dd')
        for x in range(110,430,47):
            a.desk(x,442,f'multimedia-{x}',w=26,h=15)
        a.room(80,485,150,56,'language-room','語言學習區',gap=20,color='#e9ded7')
        a.desk(150,516,'language-room-table',w=60,h=15)
        for i,(x,y) in enumerate(((300,510),(355,540),(410,580),(480,600))):
            a.desk(x,y,f'audio-pair-{i}',w=37,h=17,angle=30)
        for i,(x,y) in enumerate(((565,640),(645,670),(710,710))):
            a.desk(x,y,f'audio-single-{i}',w=23,h=16,angle=40)
        a.label('雙人／單人聆賞席',540,610,7)
    elif number==4:
        for y in (400,460):
            for x in (150,205,260,315,370):
                if inside((x-20,y+22),footprint(number)):
                    a.desk(x,y,f'west-table-{x}-{y}',w=27,h=20)
    # Every 2–6F photograph has both square and circular reading tables.
    for row,y in enumerate((500,620,755)):
        for col,x in enumerate((745,825,905,985,1065,1145)):
            if number in (2,3) and y==755 and x<825:
                continue
            if number in (2,3) and y==755 and x>1060:
                continue
            a.desk(x,y,f'reading-{row}-{col}',w=25,h=20,
                   kind='round' if col in (1,4) else 'square')
    for i,(x,y,angle) in enumerate(((490,555,28),(555,600,32),(620,650,38),
                                    (685,710,45),(770,790,50))):
        if number==3:
            continue
        a.desk(x,y,f'curve-reading-{i}',w=42,h=15,angle=angle)
    if number in (5,6):
        for row,y in enumerate((825,900)):
            for col,x in enumerate((850,940,1030)):
                if row==1 and col==0:
                    continue
                px,py=(1080,940) if row==1 and col==2 else (x,y)
                a.desk(px,py,f'lower-reading-{row}-{col}',w=24,kind='round' if col==1 else 'square')


def southeast(a, number):
    if number in (2,3):
        a.sealed_polygon([(800,830),(1050,830),(1050,780),(1190,780),(1190,1020),
                          (775,1020),(775,885),(800,885)],'southeast-closed','封閉辦公區')
        a.blocked('東南封閉區',990,940)
        a.restroom(1075,690,110,87,'southeast-toilets',door='left')
    else:
        a.restroom(1080,805,105,85,'southeast-toilets')
        a.room(1010,805,60,85,'southeast-stairs',gap=22)
        a.stairs(1015,811,23,49,'southeast-step-up',label=False)
        a.stairs(1042,811,23,49,'southeast-step-down',label=False)
        if number in (5,6):
            # The L-shaped band is divided into editable small rooms, with doors to the hall.
            for i in range(6):
                x=880+i*51.5
                a.room(x,975,51.5,45,f'south-study-{i}',
                       str(616+i) if number==6 else None,door='top',gap=12,color='#dbe6e3')
                a.rect('牆面',x+28,981,16,8,'#a69c80',name='研究小間桌')
                a.blocked('研究小間桌',x+36,985)
            for i in range(5):
                a.room(1140,890+i*14,50,14,f'east-study-{i}',None,door='left',gap=10,color='#dbe6e3')
                a.rect('牆面',1175,894+i*14,9,7,'#a69c80',name='研究小間桌')
                a.blocked('研究小間桌',1179,897+i*14)
            a.label('研究小間 B 區' if number==5 else '享時小間 616–626',1005,960,7)
            if number==6:
                a.add('牆面','circle',identifier='spiral-center',cx=845,cy=955,r=5,fill=EDGE)
                for i in range(16):
                    t=math.tau*i/16
                    a.line('裝飾',845+math.cos(t)*6,955+math.sin(t)*6,
                           845+math.cos(t)*24,955+math.sin(t)*24,'#8a9989',.8)
                a.add('裝飾','circle',cx=845,cy=955,r=24,fill='none',stroke=EDGE,stroke_width=.8)
                a.walk('旋梯平台',822,955);a.blocked('旋梯中心柱',845,955)
        else:
            # 4F bottom reading room and shelf bands.
            for row,y in enumerate((875,955)):
                for x in (850,925,1000):
                    a.desk(x,y,f'south-reading-{row}-{x}',w=28,h=20,
                           kind='round' if x==925 else 'square')
            for x in (1100,1130,1160):
                a.shelf(x,925,8,60,f'south-shelf-{x}')


def night_reading(a):
    night=LibraryArt('night-reading','夜讀區')
    night.sequence=10000
    night.floor([(0,0),(560,0),(560,150),(470,150),(470,190),(0,190)],'night-floor')
    for identifier,x,y,w,h,title in [('D',0,0,220,78,'夜讀區 D'),('E',240,0,230,78,'夜讀區 E'),
                                     ('C',0,100,145,90,'夜讀區 C'),('B',165,100,140,90,'夜讀區 B'),
                                     ('A',325,100,145,90,'夜讀區 A')]:
        night.room(x,y,w,h,'night-room-'+identifier,title,door='bottom' if y==0 else 'top',gap=20,color='#e1e6d7')
        for i in range(3):
            tx=x+30+i*(w-60)/2
            night.desk(tx,y+39,'night-desk-'+identifier+str(i),w=21,h=14)
    # This outside service core belongs only to the night-reading component.
    night.restroom(480,5,75,62,'night-toilets')
    night.lift(482,105,32,32,'night-lift')
    night.label('電梯',498,145,5)
    night.blocked('夜讀區電梯井',498,121)
    night.walk('夜讀區電梯廳',517,95)
    night.stairs(523,106,30,31,'night-stair',label=False)
    night.walk('夜讀區樓梯平台',537,143)
    night.label('樓梯',538,100,5)
    origin,angle=(220,610),35
    for name in ('地板','牆面','裝飾','文字'):
        group=a.add(name,'g',identifier='night-reading-'+str(list(a.layers).index(name)),
                    transform=f'translate({origin[0]},{origin[1]}) rotate({angle})')
        group.extend(list(night.layers[name]))
    points=[]
    for item in night.walk_points:
        x,y=rotate(item['point'],origin,angle)
        points.append({'name':item['name'],'point':[round(x,2),round(y,2)]})
    for item in night.blocked_points:
        x,y=rotate(item['point'],origin,angle)
        a.blocked(item['name'],x,y)
    a.inventory.update(night.inventory)
    start=rotate((230,89),origin,angle)
    a.disconnected.append({'name':'四樓夜讀區與館內不相連','first':[900,580],'second':list(start)})
    a.closeups.append({'name':'night-reading','center':[355,825],'zoom':2,'size':[1300,900]})
    return {'name':'夜讀區獨立通路','start':list(start),'points':points},points


def first_floor():
    # Corrected 1F has its own trace, independent of the upper-floor template.
    from library_1f import build as build_first_floor
    return build_first_floor()


def build(number):
    if number==1:
        return first_floor()
    if number in (2,3,4,5,6):
        from importlib import import_module
        return import_module(f'library_{number}f').build()
    a=LibraryArt(f'library-{number}f',f'國立清華大學圖書館｜{number}樓')
    a.floor(footprint(number),'library-public-floor')
    northwest(a,number)
    if number in (2,3):
        upper_bottom=225 if number==2 else 200
        a.sealed_polygon([(495,65),(1190,65),(1190,425),(950,425),(950,220),(815,220),
                          (815,upper_bottom),(495,upper_bottom)],'north-office-closed','封閉辦公區')
        a.blocked('東北封閉區',1100,190);a.blocked('上方封閉區',600,120)
        a.core(675,225,'central',left_block=False,right_block=False)
    elif number==4:
        a.core(675,225,'central',left_block=False,right_block=False)
    else:
        a.core(675,225,'central')
    north_private_rooms(a,number)
    general_reading(a,number)
    southeast(a,number)
    a.info_island(650,480,'information',rx=43,ry=25,angle=35)
    columns(a,number)
    # Keep main aisles continuous through the furniture grid.
    for name,point in [('電梯廳前公共走道',(740,395)),('東側主通道',(1173,570)),
                        ('閱讀區中走道',(925,560)),('南側主通道',(975,800))]:
        a.walk(name,*point)
    a.label(f'圖書館 {number}F',1005,405,12,kind='area')
    a.closeups=[{'name':'reading-tables','center':[930,615],'zoom':2.6,'size':[1400,1000]},
                {'name':'north-services','center':[380,260],'zoom':2.2,'size':[1400,1000]}]
    extra=[]
    night_points=[]
    if number==4:
        route,night_points=night_reading(a);extra.append(route)
    cases=a.cases((740,395),extra)
    cases['walkable_points']=deepcopy(a.walk_points)+night_points
    return a,cases
