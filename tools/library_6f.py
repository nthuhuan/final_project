"""6F source-coordinate trace from 6樓圖書館平面圖修復-2.png."""
import math
from indoor_art import EDGE, quadratic, arc
from library_trace import Trace


def footprint():
    curve=quadratic((514,464),(818,594),(922,894),36)
    return [(254,18),(468,18),(468,16),(889,16),(889,8),(1373,8),(1373,90),
            (1389,90),(1389,179),(1373,179),(1373,400),(1391,400),(1391,784),
            (1386,784),(1386,1064),(1148,1064),(1148,1036),(941,1037),(941,901),
            (922,894)]+list(reversed(curve))[1:]+[(514,430),(282,430),(282,239),(254,239)]


def architecture(t):
    t.floor(footprint())
    t.closed([(354,18),(468,18),(468,64),(510,64),(510,169),(440,169),(440,68),(354,68)],'nw-staff')
    t.blocked('西北公務區',470,120)
    t.block(334,190,106,103,'west-staff')
    t.block(955,152,141,140,'central-staff')
    for i,(x,y,w,h,side) in enumerate(((254,18,60,47,'bottom'),(254,98,60,65,'right'),(254,163,60,72,'right'))):
        t.room(x,y,w,h,'discussion-'+str(i),'討論室',side=side,gap=18,color='#e5dcd0')
        t.desk(x+w/2,y+h/2,'discussion-table-'+str(i),w=21,h=13)
    t.northwest_toilets(329,69,110,100)
    t.core(818,152,895,292,955)
    t.room(1335,90,54,89,'east-small-room',side='left',gap=19)
    t.south_core(1226,771,60,14,62,136)
    for row,(y,xs) in enumerate(((38,(302,562,692,823,953,1085,1218,1352)),
                                (163,(562,692,823,1219,1352)),(289,(303,562)),
                                (408,(304,433,823,953,1086,1219,1353)),
                                (532,(823,953,1086,1219,1353)),(654,(953,1086,1219,1353)),
                                (900,(953,1086)),(1030,(953,1086)))):
        for x in xs:t.column(x,y,10)
    t.label('圖書館 6F',1125,285,10,kind='area')


def north_rooms(t):
    widths=[60]+[(1373-889-60)/12]*12
    x=889
    for i,w in enumerate(widths):
        t.study(x,8,w,47,'north-study-'+str(603+i))
        x+=w
    t.label('享時小間 603–615',1128,30,9)


def south_rooms(t):
    band=[(1207,912),(1386,912),(1386,1064),(1174,1064),(1174,1006),(1336,1006),(1336,960),(1207,960)]
    t.polygon('地板',band,'#dbe7e2','south-study-band','享時小間616–626')
    # A narrow interior passage connects the L-shaped band to the lower reading hall.
    for i in range(4):t.study(1207+i*44.75,912,44.75,36,'south-study-'+str(616+i))
    for i in range(2):t.study(1348,960+i*23,38,23,'south-study-'+str(620+i),side='left')
    for i in range(5):t.study(1174+i*42.4,1018,42.4,46,'south-study-'+str(622+i),side='top')
    t.label('享時小間 616–626',1278,927,8)
    t.walk('小間共用走道轉角',1341,954);t.walk('小間下方共用走道',1290,1011)


def bookcases(t):
    for i,x in enumerate((558,584,610,636,662,688,714,740)):
        t.shelf(x,80,8,52,'north-west-shelf-'+str(i))
    for i,x in enumerate((480,506,532,558,584,610,636,662,688,714,740)):
        t.shelf(x,201,8,78 if x==558 else 92,'middle-west-shelf-'+str(i))
    for i,x in enumerate((1138,1164,1189,1216,1242,1268,1294)):
        t.shelf(x,80,8,45,'north-east-shelf-'+str(i))
        start=180 if x==1216 else 153
        t.shelf(x,start,8,256-start,'middle-east-shelf-'+str(i))
    for col,x in enumerate((1080,1212)):
        for row,y in enumerate((329,354,381,406,431,455,480,504,528,574,598,624,650,699,724)):
            sx=x+29 if col==0 and y==406 else x
            t.shelf(sx,y,102-(sx-x),7,f'east-stack-{col}-{row}')
    for i,y in enumerate((805,829,852,877)):
        t.shelf(1079,y,112,7,'south-stack-'+str(i))


def west_reading(t):
    for row,y in enumerate((330,376)):
        for x in (328,372,416):t.desk(x,y,f'west-square-{row}-{x}',w=24,h=20)
        for x in (480,659):t.round_pod(x,y,f'west-round-{row}-{x}')
    for x in (539,605):t.reading_table(x,346,'west-long-'+str(x),w=17,h=45)
    for i,(x,y) in enumerate(((601,48),(650,48),(736,48),(785,48),(856,48),(601,165),(649,165),(736,165))):
        t.desk(x,y,'north-square-'+str(i),w=24,h=20)
    for row,y in enumerate((96,123)):
        for col,x in enumerate((833,884,934,984,1035,1085)):
            t.round_pod(x+(25 if row else 0),y,f'north-round-{row}-{col}')
    for i,y in enumerate(range(246,413,24)):
        t.rect('牆面',286,y-4,8,8,'#a79879','west-window-desk-'+str(i),'閱覽桌')
        t.chair(300,y,'west-window-seat-'+str(i),90)
        t.blocked('西側窗邊桌',290,y)
    for i,x in enumerate(range(328,532,24)):
        t.rect('牆面',x-5,416,10,7,'#a79879','southwest-window-desk-'+str(i),'閱覽桌')
        t.chair(x,409,'southwest-window-seat-'+str(i))
        t.blocked('西南窗邊桌',x,420)
    for i,(x,y,angle) in enumerate(((602,455,32),(645,481,35),(688,512,38),(731,545,42),
                                    (774,580,46),(814,618,50),(852,656,55),(881,698,60))):
        t.reading_table(x,y,'curve-reading-'+str(i),w=34,h=19,angle=angle)


def middle_reading(t):
    for i,(x,y) in enumerate(((875,474),(923,467),(902,508),(943,501),(924,540),
                               (952,592),(953,628),(953,680),(952,755),(1008,741),(1045,718),
                               (931,804),(954,851))):
        t.round_pod(x,y,'central-round-'+str(i))
    for i,y in enumerate((408,532,654)):t.circular_pod(1020,y,'circle-pod-'+str(i))
    for i,y in enumerate((465,589)):
        t.chair(1020,y-8,'pair-seat-'+str(i)+'-a');t.chair(1020,y+8,'pair-seat-'+str(i)+'-b',180)
    for i,y in enumerate((449,491,575,617,686,731)):
        t.desk(1361,y,'east-window-table-'+str(i),w=21,h=24)
    for i,y in enumerate(range(196,386,24)):
        t.rect('牆面',1365,y-4,7,8,'#a79879','east-window-desk-'+str(i),'閱覽桌')
        t.chair(1357,y,'east-window-chair-'+str(i),-90);t.blocked('東側窗邊桌',1368,y)
    t.arc_bench(952,782,94,15,55,'crescent-sofa-north')
    t.arc_bench(952,782,119,35,70,'crescent-sofa-south')


def lower_reading(t):
    for i,y in enumerate((942,982)):
        t.desk(960,y,'lower-square-'+str(i),w=23,h=20)
        if i==1:t.a.walk_points[-1]['point']=list(t.p(986,y))
    t.round_pod(1116,944,'lower-round')
    t.circular_pod(1169,978,'lower-circle')
    for i,(x,y) in enumerate(((989,1004),(1111,1024))):t.chair(x,y,'lower-loose-seat-'+str(i),30)
    cx,cy=t.p(1050,988)
    t.a.add('裝飾','circle',cx=cx,cy=cy,r=27,fill='#d4dbcc',stroke=EDGE,stroke_width=.7)
    for i in range(18):
        angle=math.tau*i/18
        t.a.line('裝飾',cx+math.cos(angle)*6,cy+math.sin(angle)*6,cx+math.cos(angle)*26,cy+math.sin(angle)*26,'#899987',.7)
    t.a.add('牆面','circle',identifier='spiral-center',name='旋梯中心柱',cx=cx,cy=cy,r=5.5,fill=EDGE)
    t.blocked('旋梯中心柱',1050,988);t.walk('旋梯平台',1028,988);t.label('旋梯',1050,1022,6)


def build():
    t=Trace('library-6f','國立清華大學圖書館｜6樓',1420,1400,(-95,168))
    architecture(t);north_rooms(t);south_rooms(t);bookcases(t);west_reading(t);middle_reading(t);lower_reading(t)
    t.a.info_island(*t.p(800,404),'information',rx=65,ry=40,angle=42)
    for name,point in [('北側公共走道',(785,143)),('上方梯廳前',(920,310)),('東側書架外走道',(1332,560)),
                        ('書架中間主走道',(1198,600)),('閱覽區主通道',(1053,560)),
                        ('南側閱覽區',(1010,918)),('下方小間入口',(1195,976))]:t.walk(name,*point)
    t.a.closeups=[{'name':'north-reading','center':list(t.p(805,205)),'zoom':1.7,'size':[1700,1000]},
                  {'name':'bookcases-and-seating','center':list(t.p(1095,570)),'zoom':2,'size':[1500,1200]},
                  {'name':'south-core-and-rooms','center':list(t.p(1150,931)),'zoom':2.7,'size':[1500,1100]}]
    t.a.root.find('{*}desc').text='依6樓圖書館平面圖修復-2.png獨立描繪書架、閱覽桌椅、梯廁與小間；原黑色公務區維持封閉。互動點留空。'
    return t.a,t.a.cases(t.p(920,310))
