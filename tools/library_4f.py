"""Independent 4F trace from 4F圖書館平面圖修復-3.png; night area stays separate."""
from copy import deepcopy
import math
from indoor_art import EDGE, quadratic, arc
from library_art import rotate
from library_trace import Trace


def footprint():
    west=quadratic((483,444),(766,576),(862,859),36)
    return ([(241,10),(1290,7),(1289,282),(1289,390),(1268,390),(1268,744),(1280,744),
            (1280,1023),(1064,1023),(1064,995),(876,995),(876,866),(862,859)]+list(reversed(west))[1:]+
            [(483,412),(303,412),(303,404),(266,404),(266,223),(241,223)])


def architecture(t):
    t.floor(footprint())
    t.closed([(241,10),(1290,7),(1289,282),(902,282),(902,142),(842,142),
              (842,196),(777,196),(777,190),(460,190),(460,158),(416,158),(416,60),(241,60)],'north-staff')
    t.blocked('北側公務區',1050,100)
    t.block(318,178,100,102,'west-staff')
    t.room(243,60,71,53,'discussion-north','討論室',gap=19,color='#e5dcd0')
    t.desk(278,85,'discussion-table',w=23,h=14)
    t.northwest_toilets(315,60,100,99)
    t.core(777,142,842,282,902)
    t.south_core(1133,746,60,11,65,136)
    t.room(1194,976,86,47,'southeast-small-room',side='top',gap=20,position=1210)
    for y,xs in ((151,(289,409)),(273,(289,531,773,895)),
                 (392,(289,410,773,895,1017,1141,1266)),(512,(773,895,1017,1141,1266)),
                 (631,(895,1017,1141,1266)),(867,(895,1017,1141,1266)),
                 (985,(895,1017,1141,1258))):
        for x in xs:t.column(x,y,10)
    t.label('圖書館 4F',1110,290,10,kind='area')


def shelves(t):
    for i,x in enumerate((454,478,502,526,551,575,599,623,672,696,720)):
        t.shelf(x,204,8,76 if x<650 else 66,'north-stack-'+str(i))
    t.wall(651,192,651,266,'north-short-partition',1.5)
    for col,x in enumerate((884,1015,1145)):
        for row,y in enumerate((317,339,361)):
            t.shelf(x,y,91,7,f'east-upper-stack-{col}-{row}')
    for col,x in enumerate((1015,1145)):
        for row,y in enumerate((389,412,435,458,482,509,533,557,581,605,629,653,677,701,725)):
            sx=x+26 if y==389 and col==0 else x
            t.shelf(sx,y,91-(sx-x),7,f'east-stack-{col}-{row}')
    for i,y in enumerate((771,796,820,844)):
        t.shelf(1015,y,105,7,'south-stack-'+str(i))
    for i,x in enumerate((897,1015)):
        t.shelf(x,866,91,7,'bottom-cross-stack-'+str(i))
    for i,y in enumerate((415,438)):
        t.shelf(888,y,43,6,'center-short-stack-'+str(i))


def west_reading(t):
    for row,y in enumerate((315,359)):
        for x in (311,353,394):t.desk(x,y,f'west-square-{row}-{x}',w=24,h=20)
        for x in (450,621):t.round_pod(x,y,f'west-round-{row}-{x}')
    for x in (506,566):t.reading_table(x,330,'west-long-'+str(x),w=17,h=45)
    for i,y in enumerate(range(294,384,14)):
        t.rect('牆面',273,y-3.5,7,7,'#aa9b7d','west-window-desk-'+str(i),'閱覽桌')
        t.chair(286,y,'west-window-seat-'+str(i),90,w=6,h=7);t.blocked('西側窗邊桌',276,y)
    for i,x in enumerate(range(320,505,24)):
        t.rect('牆面',x-5,398,10,6,'#aa9b7d','southwest-window-desk-'+str(i),'閱覽桌')
        t.chair(x,391,'southwest-window-seat-'+str(i),w=6,h=7);t.blocked('西南窗邊桌',x,401)
    for i,(x,y,angle) in enumerate(((567,437,30),(611,460,33),(653,490,37),(695,523,41),
                                    (735,558,46),(774,593,50),(806,636,55),(830,675,61))):
        t.reading_table(x,y,'curve-reading-'+str(i),w=34,h=19,angle=angle)


def middle_reading(t):
    for i,(x,y) in enumerate(((821,452),(863,441),(885,476),(840,485),(866,520),
                               (893,571),(894,606),(890,659),(892,724),(944,714),(976,699),
                               (874,776),(892,820))):
        t.round_pod(x,y,'middle-round-'+str(i))
    for i,y in enumerate((392,512,631)):t.circular_pod(955,y,'circle-pod-'+str(i),aisle='east' if i==0 else 'north')
    for i,y in enumerate((457,576)):
        t.chair(955,y-7,'paired-seat-'+str(i)+'-a');t.chair(955,y+7,'paired-seat-'+str(i)+'-b',180)
    t.arc_bench(891,753,93,15,55,'crescent-sofa-north')
    t.arc_bench(891,753,120,35,70,'crescent-sofa-south')
    for i,y in enumerate(range(318,386,14)):
        t.rect('牆面',1272,y-3,7,6,'#aa9b7d','east-window-desk-'+str(i),'閱覽桌')
        t.chair(1261,y,'east-window-chair-'+str(i),-90,w=6,h=7);t.blocked('東北窗邊桌',1275,y)


def lower_reading(t):
    for i,(x,y) in enumerate(((975,907),(910,948),(1182,906),(1251,948),(1095,996))):
        t.round_pod(x,y,'lower-round-'+str(i))
    for x in (1016,1136):t.shelf(x,904,8,55,'lower-vertical-stack-'+str(x))
    t.rotated_shelf(934,929,60,-35,'lower-west-slanted-stack')
    t.rotated_shelf(1216,929,60,35,'lower-east-slanted-stack')
    table=[(1042,923),(1042,950),(1080,950),(1080,923),(1072,923),(1072,943),(1050,943),(1050,923)]
    t.polygon('牆面',table,'#ab9875','lower-u-table','U形閱覽桌',EDGE,.7)
    for i,(x,y) in enumerate(((1043,914),(1065,914),(1085,919),(1088,939),(1072,956),(1048,956))):
        t.chair(x,y,'u-table-seat-'+str(i),w=7,h=8)
    t.blocked('U形桌',1046,938);t.walk('U形桌內側',1061,930)
    t.a.inventory['reading_tables']+=1


def polygon_room(t,vertices,identifier,title,door_edge):
    t.polygon('地板',vertices,'#dfe6d6',identifier+'-floor',title)
    cx=sum(x for x,y in vertices)/len(vertices);cy=sum(y for x,y in vertices)/len(vertices)
    for i,(start,end) in enumerate(zip(vertices,vertices[1:]+vertices[:1])):
        if i!=door_edge:t.wall(*start,*end);continue
        dx,dy=end[0]-start[0],end[1]-start[1];length=math.hypot(dx,dy)
        mx,my=(start[0]+end[0])/2,(start[1]+end[1])/2
        ux,uy=dx/length,dy/length;gap=20
        t.wall(*start,mx-ux*gap/2,my-uy*gap/2);t.wall(mx+ux*gap/2,my+uy*gap/2,*end)
        normal=(-uy,ux)
        if (cx-mx)*normal[0]+(cy-my)*normal[1]<0:normal=(-normal[0],-normal[1])
        t.walk(identifier+'門前',mx-normal[0]*5,my-normal[1]*5)
        t.walk(identifier+'室內',mx+normal[0]*5,my+normal[1]*5)
    t.label(title,cx,cy,8)
    for i,offset in enumerate((-23,23)):
        x,y=rotate((0,offset),(cx,cy),40)
        t.reading_table(x,y,identifier+'-study-'+str(i),w=29,h=13,angle=40)
    t.a.inventory['rooms']+=1


def night_reading(t):
    begin=len(t.a.walk_points)
    outline=[rotate(point,(408,876),49) for point in arc(0,0,365,207,0,360,100)]
    t.floor(outline,'night-reading-floor')
    for name,vertices,edge in [('D',[(385,626),(497,708),(407,799),(328,723)],3),
                                ('E',[(504,714),(609,817),(501,886),(415,806)],3),
                                ('C',[(262,711),(395,806),(312,894),(204,796)],3),
                                ('B',[(402,817),(456,870),(380,958),(319,900)],2),
                                ('A',[(464,878),(519,944),(467,1053),(386,966)],1)]:
        polygon_room(t,vertices,'night-room-'+name,'夜讀區 '+name,edge)
    services=Trace('night-services','',160,110)
    services.toilet_room(0,0,45,70,'night-women','女洗手間',side='right')
    services.toilet_room(58,0,47,43,'night-men','男洗手間')
    services.toilet_room(58,43,47,27,'night-accessible','無障礙')
    t.adopt(services,(524,881),-35)
    lift=Trace('night-lift','',90,90)
    lift.a.lift(0,0,50,38,'night-elevator-shaft');lift.blocked('夜讀區電梯井',25,18)
    lift.label('電梯',25,49,6);lift.walk('夜讀區電梯前',25,47)
    t.adopt(lift,(618,950),-25)
    for i,(origin,angle,w) in enumerate((((390,612),35,100),((489,692),43,100),
                                         ((577,790),53,84),((179,812),53,83),
                                         ((236,953),43,110),((329,1045),35,110),((421,1100),25,70))):
        stairs=Trace('night-perimeter-'+str(i),'',150,50)
        stairs.a.stairs(0,0,w,15,'night-treads-'+str(i),vertical=False,label=False)
        t.adopt(stairs,origin,angle)
    t.walk('夜讀區共用大廳',585,966)
    t.walk('夜讀區北側平台',379,616)
    # The plan shows the bridge outline, but the user explicitly says it is impassable.
    for i,vertices in enumerate(([(684,922),(873,874)],[(696,956),(874,922)])):
        native=t.vertices(vertices)
        t.a.path('裝飾','M'+' L'.join(f'{x:g},{y:g}' for x,y in native),stroke='#9aa392',width=1,identifier='closed-bridge-rail-'+str(i))
    t.blocked('夜讀區與館內間不可跨越',788,925)
    points=deepcopy(t.a.walk_points[begin:]);del t.a.walk_points[begin:]
    return {'name':'夜讀區獨立通路','start':list(t.p(585,966)),'points':points},points


def build():
    t=Trace('library-4f','國立清華大學圖書館｜4樓',1420,1400,(-42,178))
    architecture(t);shelves(t);west_reading(t);middle_reading(t);lower_reading(t)
    t.a.info_island(*t.p(752,390),'information',rx=64,ry=39,angle=40)
    for name,point in [('梯廳前走道',(864,299)),('書架中間主走道',(1125,600)),
                        ('東側書架外走道',(1251,590)),('閱覽區主通道',(987,600)),
                        ('下方閱覽大廳',(1090,960))]:t.walk(name,*point)
    route,night_points=night_reading(t)
    t.a.disconnected.append({'name':'夜讀區與圖書館不可連通','first':list(t.p(987,600)),'second':list(t.p(585,966))})
    t.a.closeups=[{'name':'north-reading','center':list(t.p(590,288)),'zoom':2,'size':[1500,1000]},
                  {'name':'bookcases-and-seating','center':list(t.p(1040,550)),'zoom':1.8,'size':[1500,1200]},
                  {'name':'night-reading','center':list(t.p(409,871)),'zoom':1.5,'size':[1400,1100]},
                  {'name':'south-core-and-reading','center':list(t.p(1108,899)),'zoom':2.5,'size':[1500,1100]}]
    t.a.root.find('{*}desc').text='依4F圖書館平面圖修復-3.png獨立描繪書架、桌椅、梯廁及橢圓夜讀區；夜讀區與館內不連通，互動點留空。'
    cases=t.a.cases(t.p(864,299),[route]);cases['walkable_points']=deepcopy(t.a.walk_points)+night_points
    return t.a,cases
