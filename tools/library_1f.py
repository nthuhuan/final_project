"""Independent 1F trace of 圖書館1F平面圖修復-1.png (1515 × 1038).
 
Coordinates refer directly to the repaired reference; retain the original black
markup as closed space. No upper-floor footprint or interaction points are used.
"""
import math
from indoor_art import EDGE, quadratic
from library_art import LibraryArt


def p(x,y):
    return x-280,y+35


def pts(vertices):
    return [p(x,y) for x,y in vertices]


def rect(a,layer,x,y,w,h,fill,identifier=None,name=None,**kw):
    return a.rect(layer,*p(x,y),w,h,fill,identifier,name,**kw)


def wall(a,start,end,identifier=None,width=2):
    return a.wall(*p(*start),*p(*end),identifier,width)


def blocked(a,name,x,y):
    a.blocked(name,*p(x,y))


def walk(a,name,x,y):
    a.walk(name,*p(x,y))


def label(a,text,x,y,size=7,**kw):
    a.label(text,*p(x,y),size,**kw)


def footprint():
    west=quadratic((782,624),(920,762),(979,902),30)
    return pts([(358,49),(1428,40),(1420,594),(1420,1005),(1265,1005),
                (1265,903),(979,902)]+list(reversed(west))[1:]+
               [(765,610),(765,605),(728,605),(728,592),(725,592),
                (592,519),(592,465),(362,465)])


def architecture(a):
    a.floor(footprint(),'library-public-floor')
    a.sealed_polygon(pts([(358,49),(1428,40),(1420,594),(1268,594),(1268,330),(1003,330),
                          (1003,187),(940,187),(940,242),(869,242),(869,324),(725,324),
                          (725,592),(592,519),(592,465),(362,465)]),
                     'first-floor-closed','原黑色標記封閉區')
    for name,point in [('左側封閉區',(500,300)),('上方封閉區',(1120,150)),('右側封閉區',(1360,450))]:
        blocked(a,name,*point)
    for x,y,angle in ((890,751,54),(906,779,57),(929,811,60),(947,837,63)):
        group=a.add('裝飾','g',name='西側出入口門葉',transform=f'translate({p(x,y)[0]},{p(x,y)[1]}) rotate({angle})')
        a.add('裝飾','path',parent=group,d='M0,0 L-17,0 M-17,0 A17,17 0 0 0 0,17',
              fill='none',stroke='#b8a88b',stroke_width=.8)
    label(a,'圖書館入口',872,719,8,kind='area');walk(a,'入口內側',895,714)
    wall(a,(979,902),(1265,903),'first-floor-corrected-south-wall',2.3)
    walk(a,'底牆內側',1110,887)
    blocked(a,'底牆外側',1110,930);blocked(a,'原錯誤底端入口',1040,990)
    a.probes.append({'name':'底牆不可穿越','start':list(p(1110,884)),
                     'direction':[0,1],'seconds':1,'max_displacement':17})


def room(a,x,y,w,h,identifier,door='left',gap=18,door_at=None):
    if door in ('left','right'):
        side=x if door=='left' else x+w
        other=x+w if door=='left' else x
        position=y+h/2 if door_at is None else door_at
        wall(a,(x,y),(x+w,y));wall(a,(x,y+h),(x+w,y+h));wall(a,(other,y),(other,y+h))
        wall(a,(side,y),(side,position-gap/2));wall(a,(side,position+gap/2),(side,y+h))
        a.door(*p(side,position),gap,vertical=True,flip=door=='right')
        walk(a,identifier+'門前',side+(-9 if door=='left' else 9),position)
        walk(a,identifier+'室內',side+(9 if door=='left' else -9),position)
        a.inventory['rooms']+=1
    else:
        a.room(*p(x,y),w,h,identifier,gap=gap)


def upper_core(a):
    a.lift(*p(875,251),55,55,'first-floor-lift')
    blocked(a,'上方電梯井',900,278);walk(a,'上方電梯前',900,315);label(a,'電梯',900,315,5)
    a.room(*p(940,187),63,143,'first-floor-stairs',gap=30)
    for i,x in enumerate((946,976)):
        a.stairs(*p(x,224),19,78,f'first-floor-step-{i}',vertical=True,label=False)
    rect(a,'牆面',967,233,3,59,EDGE,'first-floor-stair-divider','樓梯中隔')
    blocked(a,'上方樓梯中隔',968,265)
    walk(a,'上方樓梯北平台',970,212);walk(a,'上方樓梯南平台',970,315);label(a,'樓梯',970,204,6)


def south_core(a):
    # North entry to a common north–south corridor; stairs at left, toilets at right.
    room(a,1265,859,68,146,'southeast-stairs',door='right',gap=22,door_at=945)
    rect(a,'牆面',1276,862,52,20,'#bcc3b5','south-core-service','梯間設備區',stroke=EDGE,width=.7)
    blocked(a,'梯間設備區',1300,871)
    for i,x in enumerate((1273,1304)):
        a.stairs(*p(x,895),21,91,f'southeast-step-{i}',vertical=True,label=False)
    rect(a,'牆面',1298,914,3,65,EDGE,'southeast-stair-divider','樓梯中隔')
    blocked(a,'南側樓梯中隔',1299,944)
    for name,point in [('南側樓梯北平台',(1295,887)),('南側樓梯南平台',(1295,995)),
                        ('南側樓梯東平台',(1324,945)),('梯廁北入口',(1343,852)),('梯廁共用走道',(1343,931))]:
        walk(a,name,*point)
    label(a,'樓梯',1297,990,5.8)
    for slug,y,h,title in [('men',859,55,'男洗手間'),('accessible',914,33,'無障礙'),('women',947,58,'女洗手間')]:
        rect(a,'地板',1357,y+1,62,h-2,'#dfe5db')
        room(a,1356,y,64,h,'southeast-'+slug,gap=16)
        label(a,title,1386,y+h/2,5)
        for row in range(1 if slug=='accessible' else 2):
            ty=y+7+row*18
            rect(a,'牆面',1400,ty,15,13,'#cdd6ca',name='廁所隔間',stroke=EDGE,width=.6)
            rect(a,'裝飾',1404,ty+3,7,7,'#f2efe4',rx=2);blocked(a,title+'隔間',1407,ty+6)
        rect(a,'牆面',1364,y+5,9,5,'#a2b0a2',name='洗手台',stroke=EDGE,width=.4)
        blocked(a,title+'洗手台',1368,y+7)


def information_island(a):
    segments=[((945,495),(980,495),(1040,460)),((1040,460),(1094,414),(1155,420)),
              ((1155,420),(1210,417),(1250,465)),((1250,465),(1272,489),(1235,494)),
              ((1235,494),(1217,492),(1180,471)),((1180,471),(1123,452),(1080,477)),
              ((1080,477),(1029,540),(945,540)),((945,540),(924,540),(924,520)),
              ((924,520),(924,496),(945,495))]
    outline=[point for s,c,e in segments for point in quadratic(s,c,e,12)]
    a.polygon('牆面',pts(outline),'#b69b6e','first-floor-information','弧形資訊島',EDGE,.9)
    a.polygon('裝飾',pts([(x+(1110-x)*.01,y+(475-y)*.03) for x,y in outline]),'#d6bf8f')
    blocked(a,'弧形資訊島',1120,441);label(a,'資訊島',1112,450,11);a.inventory['information_islands']+=1
    for name,point in [('資訊島西側',(909,518)),('資訊島北側',(1120,405)),
                        ('資訊島東側',(1254,515)),('資訊島與展示區間',(1032,526))]:
        walk(a,name,*point)


def chair(a,x,y,identifier,angle=0,w=8,h=9,lounge=False):
    cx,cy=p(x,y)
    groups={layer:a.add(layer,'g',identifier=identifier+'-'+str(i),transform=f'translate({cx:g},{cy:g}) rotate({angle:g})')
            for i,layer in enumerate(('牆面','裝飾'))}
    a.add('牆面','rect',parent=groups['牆面'],identifier=identifier,name='休憩椅' if lounge else '座椅',
          x=-w/2,y=-h/2,width=w,height=h,rx=1.1,fill='#9b9e86',stroke='#6f7d6f',stroke_width=.5)
    a.add('裝飾','rect',parent=groups['裝飾'],x=-w/2+.8,y=-h/2+.8,width=w-1.6,height=h-1.6,rx=.6,fill='#d7ccae')
    a.add('裝飾','rect',parent=groups['裝飾'],x=-w/2+.6,y=-h/2+.5,width=w-1.2,height=1.7,fill='#a89d7e')
    if lounge:
        for dx in (-w/2+.5,w/2-1.4):
            a.add('裝飾','rect',parent=groups['裝飾'],x=dx,y=-h/2+2,width=1.4,height=h-3,fill='#b7ad91')
    blocked(a,identifier,x,y);a.inventory['lounge_chairs' if lounge else 'chairs']+=1


def stool(a,x,y,identifier,radius=3.5):
    cx,cy=p(x,y)
    a.add('牆面','circle',identifier=identifier,name='圓凳',cx=cx,cy=cy,r=radius,fill='#8f9982',stroke=EDGE,stroke_width=.45)
    a.add('裝飾','circle',cx=cx,cy=cy,r=radius-.7,fill='#d7c9a8')
    blocked(a,identifier,x,y);a.inventory['stools']+=1


def small_table(a,x,y,identifier,radius=6):
    cx,cy=p(x,y)
    a.add('牆面','circle',identifier=identifier,name='小圓桌',cx=cx,cy=cy,r=radius,fill='#a89777',stroke=EDGE,stroke_width=.6)
    a.add('裝飾','circle',cx=cx,cy=cy,r=radius-.8,fill='#d8c39b')
    blocked(a,identifier,x,y);a.inventory['small_round_tables']+=1


def west_counter(a):
    front=[(765,376),(792,376)]+quadratic((792,376),(831,381),(816,426),15)[1:]
    front+=quadratic((816,426),(830,495),(795,550),20)[1:]
    back=[(783,545)]+quadratic((783,545),(810,496),(800,429),20)[1:]
    back+=quadratic((800,429),(810,390),(791,390),12)[1:]+[(765,390)]
    a.polygon('牆面',pts(front+back),'#a9916c','first-floor-west-counter','左側弧形服務櫃檯',EDGE,.9)
    a.polygon('裝飾',pts([(x+(800-x)*.07,y+(455-y)*.01) for x,y in front+back]),'#d3bd91')
    for i,(x,y) in enumerate(((774,383),(792,383),(808,425),(810,462),(804,501))):
        rect(a,'裝飾',x-3,y-2,6,4,'#688078',f'west-counter-screen-{i}')
    for i,(x,y) in enumerate(((773,369),(794,369),(776,398),(795,398),(827,416),
                               (826,449),(825,482),(816,514),(801,544))):
        chair(a,x,y,f'west-counter-seat-{i}',w=7,h=8,angle=0 if i<4 else 15)
    for i,(x,y) in enumerate(((800,424),(800,453),(798,484))):
        stool(a,x,y,f'west-counter-stool-{i}')
    for i,(x,y) in enumerate(((760,436),(760,472))):
        a.counter(*p(x,y),11,25,f'west-back-desk-{i}');blocked(a,'櫃檯後桌',x+5,y+12)
    a.counter(*p(729,566),36,33,'first-floor-west-service-desk')
    blocked(a,'左側服務桌',746,581);blocked(a,'左側弧形櫃檯',809,461);label(a,'服務櫃檯',840,454,7)
    for name,point in [('服務櫃檯前',(847,468)),('服務櫃檯後',(780,451)),
                        ('櫃檯南側',(785,567)),('服務桌前',(782,584))]:
        walk(a,name,*point)
    a.inventory['service_counters']+=1


def exhibition(a):
    cx,cy=p(1136,596)
    a.add('地板','circle',identifier='first-floor-exhibition',name='圓形展示區地坪',cx=cx,cy=cy,r=106,fill='#e2ddca')
    for radius,color in ((106,'#8e9987'),(102,'#c4bea6')):
        a.add('裝飾','circle',cx=cx,cy=cy,r=radius,fill='none',stroke=color,stroke_width=1)
    for i,segments in enumerate((((1108,496),(1212,487),(1214,553)),
                                  ((1214,553),(1215,622),(1140,581)),((1045,652),(1035,578),(1110,543)))):
        line=pts(quadratic(*segments,24))
        a.path('裝飾','M'+' L'.join(f'{x:g},{y:g}' for x,y in line),stroke='#a6ad98',width=1.2,identifier='exhibition-inner-curve-'+str(i))
    for i,(x,y,angle) in enumerate(((1218,620,15),(1208,642,30),(1194,660,45),(1175,675,65),
                                    (1150,683,80),(1124,684,100),(1100,678,115),(1078,661,135))):
        chair(a,x,y,f'exhibition-seat-{i}',angle=angle,w=12,h=8,lounge=True)
    label(a,'圓形展示區',1127,622,8)
    for name,point in [('展示區西側',(1054,595)),('展示區北側',(1123,512)),('展示區東側',(1221,587)),
                        ('展示區內側',(1134,648)),('展示區南側',(1136,713))]:
        walk(a,name,*point)
    a.inventory['circular_exhibition_areas']+=1


SEAT_BANK=((1217,732),(1206,737),(1237,741),(1196,742),(1225,745),(1185,748),(1215,750),
           (1174,755),(1205,755),(1240,755),(1230,760),(1165,761),(1194,761),(1221,765),
           (1171,766),(1184,768),(1157,770),(1208,771),(1246,772),(1148,776),(1175,776),
           (1198,777),(1234,777),(1223,781),(1166,782),(1190,783),(1139,784),(1212,787),
           (1157,789),(1181,790),(1239,791),(1203,793),(1149,797),(1173,797),(1227,797),
           (1194,800),(1164,804),(1216,805),(1142,806),(1242,808),(1186,810),(1206,812),
           (1156,813),(1231,813),(1176,816),(1198,818),(1221,819),(1170,826),(1212,827),
           (1189,828),(1203,834))


def furniture(a):
    for i,(x,y) in enumerate(SEAT_BANK):
        chair(a,x,y,f'angled-bank-seat-{i}',angle=-35,w=7,h=8)
    for i,(x,y) in enumerate(((1063,740),(1095,742),(1039,752),(1121,755),(1065,764),(1098,770),
                               (1040,773),(1066,786),(1110,786),(1040,800),(1086,800),(1067,812),
                               (1112,812),(1095,829),(1062,833),(1120,843),(1045,855),(1073,855),(1099,858))):
        chair(a,x,y,f'loose-lounge-seat-{i}',angle=(-30,20,45,-15)[i%4],w=9,h=10,lounge=True)
    for i,(center,seats) in enumerate((((1018,779),((1011,760),(1031,768),(1009,789))),
                                      ((1016,830),((1004,812),(1028,832),(1009,839))))):
        small_table(a,*center,f'west-pod-table-{i}',radius=7)
        for j,(x,y) in enumerate(seats):
            chair(a,x,y,f'west-pod-{i}-seat-{j}',angle=math.degrees(math.atan2(y-center[1],x-center[0]))+90,w=12,h=12,lounge=True)
    for i,(x,y) in enumerate(((1317,780),(1368,780),(1317,815),(1368,815))):
        small_table(a,x,y,f'east-pod-table-{i}',radius=4)
        for j,angle in enumerate((-90,30,150)):
            dx,dy=math.cos(math.radians(angle))*12,math.sin(math.radians(angle))*12
            chair(a,x+dx,y+dy,f'east-pod-{i}-seat-{j}',angle=angle+90,w=9,h=10,lounge=True)
    small_table(a,1344,744,'east-small-table')
    for row,y in enumerate((610,634,670,710)):
        for pair,x in enumerate((1330,1377)):
            small_table(a,x,y,f'east-facing-table-{row}-{pair}',radius=5)
            for side in (-1,1):
                sx=x+side*12
                rect(a,'牆面',sx-4.5,y-10,9,20,'#999d88',f'east-sofa-{row}-{pair}-{side}','雙人沙發',stroke=EDGE,width=.5,rx=1)
                rect(a,'裝飾',sx-3.7,y-9.2,7.4,18.4,'#d3c8ab',rx=.6)
                rect(a,'裝飾',sx+(2.5 if side==1 else -4),y-9,1.5,18,'#a99f83')
                rect(a,'裝飾',sx-3.5,y-.6,7,1.2,'#aaa184')
                blocked(a,'雙人沙發',sx,y);a.inventory['sofas']+=1
    for i,(x,y) in enumerate(((955,823),(961,838),(968,853),(976,867),(984,881),(1001,890),
                               (1018,891),(1034,891),(1050,891),(1066,891),(1082,891),(1098,891),(1114,891))):
        stool(a,x,y,f'edge-stool-{i}')
    for i,x in enumerate((1135,1171)):
        rect(a,'牆面',x,893,34,7,'#9ca188',f'south-bench-{i}','沿牆長椅',stroke=EDGE,width=.6)
        rect(a,'裝飾',x+1,894,32,4,'#d4c8a9');blocked(a,'沿牆長椅',x+17,896);a.inventory['benches']+=1
    rect(a,'牆面',810,626,24,11,'#a39b83','west-small-display','入口旁矮台',stroke=EDGE,width=.7)
    rect(a,'裝飾',812,628,20,7,'#d4c8ad');blocked(a,'入口旁矮台',822,631)
    for name,point in [('斜排椅陣北側',(1170,717)),('斜排椅陣東側',(1264,793)),
                        ('斜排椅陣南側',(1195,855)),('斜排椅陣西側',(1123,799)),
                        ('休憩座位西側',(989,794)),('休憩座位中走道',(1052,790)),
                        ('東側沙發走道',(1293,656)),('東側沙發南側',(1378,728)),
                        ('東側圓桌組間',(1341,799)),('沿牆圓凳前',(1060,879))]:
        walk(a,name,*point)


def columns(a):
    for i,(x,y) in enumerate(((864,460),(999,460),(864,596),(998,596),(1136,596),
                               (1273,596),(1412,596),(998,731),(1136,731),(1273,731),
                               (1412,733),(998,864),(1136,864),(1273,866),(1410,865),
                               (1273,998),(1410,998))):
        a.column(*p(x,y),11);blocked(a,'結構柱'+str(i),x,y)


def build():
    a=LibraryArt('library-1f','國立清華大學圖書館｜1樓')
    a.root.find('{*}desc').text=(
        '依使用者提供的圖書館1F平面圖修復-1.png逐區描繪，沿用原黑色標記封閉範圍。'
        '一樓為獨立輪廓，大廳底牆收在原圖y=902，只有右下梯廁向下突出。'
        '保留服務櫃檯、資訊島、圓形展示區與桌椅；互動點留空供使用者標記。')
    architecture(a);upper_core(a);south_core(a);information_island(a)
    west_counter(a);exhibition(a);furniture(a);columns(a)
    for name,point in [('大廳公共通道',(961,620)),('展示區與座位間',(1090,711)),
                        ('東南通道',(1301,837)),('南側通道',(1227,887))]:
        walk(a,name,*point)
    a.closeups=[{'name':'west-counter-and-upper-core','center':list(p(874,409)),'zoom':2.1,'size':[1300,1100]},
                {'name':'display-and-seats','center':list(p(1150,675)),'zoom':2,'size':[1500,1200]},
                {'name':'south-wall-and-core','center':list(p(1210,905)),'zoom':3,'size':[1400,1000]},
                {'name':'public-floor','center':list(p(1080,610)),'zoom':1.6,'size':[1500,1500]}]
    return a,a.cases(p(895,714))
