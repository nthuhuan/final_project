"""Editable Administration Building plans, from the user's November photographs."""
import math

from indoor_art import EDGE, SVG, arc
from library_art import LibraryArt
from library_media import room as polygon_room


class Plan:
    def __init__(self, slug, title, width, height, offset=(0, 0)):
        self.a = LibraryArt(slug, title, width, height)
        self.dx, self.dy = offset
        self.a.root.find(f'{{{SVG}}}desc').text = (
            '依使用者提供的行政大樓平面圖與實拍照片整理，採照片正向、遊戲比例，非實測圖。'
            '房間、樓梯、梯廁與可辨識設施保留；未提供的辦公室家具不補畫。'
            '互動點圖層保持空白，供使用者手工標記；未接入遊戲。')

    def p(self, x, y):
        return x+self.dx, y+self.dy

    def polygon(self, layer, points, fill, identifier=None, name=None, stroke='none', width=1):
        return self.a.polygon(layer, [self.p(x,y) for x,y in points], fill,
                              identifier, name, stroke, width)

    def rect(self, layer, x, y, w, h, fill, identifier=None, name=None, **attrs):
        return self.a.rect(layer, *self.p(x,y), w, h, fill, identifier, name, **attrs)

    def wall(self, x1, y1, x2, y2, identifier=None, width=1.8):
        return self.a.wall(*self.p(x1,y1), *self.p(x2,y2), identifier, width)

    def walk(self, name, x, y):
        return self.a.walk(name, *self.p(x,y))

    def blocked(self, name, x, y):
        return self.a.blocked(name, *self.p(x,y))

    def label(self, text, x, y, size=8, **attrs):
        for n,line in enumerate(text.split('\n')):
            self.a.label(line,*self.p(x,y+(n-(len(text.split('\n'))-1)/2)*(size+3)),size,**attrs)

    def outline(self, vertices, doors=None, identifier='public-floor'):
        self.polygon('地板',vertices,'#e9e5dc',identifier,'建築地板')
        self.a.tiles([self.p(x,y) for x,y in vertices],12)
        for index,(first,last) in enumerate(zip(vertices,vertices[1:]+vertices[:1])):
            dx,dy=last[0]-first[0],last[1]-first[1]
            length=math.hypot(dx,dy);ux,uy=dx/length,dy/length
            previous=first
            for x,y,gap in sorted((doors or {}).get(index,()),key=lambda p:(p[0]-first[0])*ux+(p[1]-first[1])*uy):
                along=(x-first[0])*ux+(y-first[1])*uy
                if not gap/2 <= along <= length-gap/2:
                    raise ValueError((identifier,index,(x,y,gap)))
                start,end=(x-ux*gap/2,y-uy*gap/2),(x+ux*gap/2,y+uy*gap/2)
                self.wall(*previous,*start)
                self.a.door(*self.p(x,y),gap,vertical=not dx,double=gap>=30)
                previous=end
            self.wall(*previous,*last)

    def room(self, vertices, identifier, title, doors, center=None, color='#e8e1d3', size=8):
        polygon_room(self,vertices,identifier,doors,color=color)
        if center is None:
            center=((min(x for x,y in vertices)+max(x for x,y in vertices))/2,
                    (min(y for x,y in vertices)+max(y for x,y in vertices))/2)
        if title:
            self.label(title,*center,size)
        self.walk(identifier+'內部',*center)
        return identifier

    def rectangle(self,x,y,w,h,identifier,title,side,at,gap=24,**attrs):
        edge={'top':0,'right':1,'bottom':2,'left':3}[side]
        point=(at,y if side=='top' else y+h,gap) if side in ('top','bottom') else (
               x if side=='left' else x+w,at,gap)
        return self.room([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],identifier,title,{edge:[point]},**attrs)

    def sealed(self,x,y,w,h,identifier,title=''):
        self.rect('牆面',x,y,w,h,'#bfc8b9',identifier,title,stroke=EDGE,width=1.5)
        if title:self.label(title,x+w/2,y+h/2,6)
        self.blocked(identifier,x+w/2,y+h/2)

    def stairs(self,x,y,w,h,identifier,side='right',at=None,curved=False):
        at=(y+h/2 if side in ('left','right') else x+w/2) if at is None else at
        self.rectangle(x,y,w,h,identifier,'',side,at,gap=26,
                       color='#dfe5db',center=(x+w-9,y+h-9))
        if curved:
            cx,cy=x+w*.30,y+h/2
            self.polygon('裝飾',arc(cx,cy,w*.24,h*.39,90,270),'#cdd5c9',identifier+'-turn',
                         '弧形轉折踏階',EDGE,.7)
            self.a.stairs(*self.p(cx,y+h*.12),w*.60,h*.30,identifier+'-flight-a',False,False)
            self.a.stairs(*self.p(cx,y+h*.58),w*.60,h*.30,identifier+'-flight-b',False,False)
            for angle in range(105,270,25):
                point=arc(cx,cy,w*.24,h*.39,angle,angle,1)[0]
                self.a.line('裝飾',*self.p(cx,cy),*self.p(*point),'#90a18f',.5)
            self.rect('牆面',cx+3,cy-1.5,w*.60-13,3,EDGE,identifier+'-divider','樓梯中隔')
            self.blocked(identifier+'中隔',cx+12,cy)
        else:
            self.a.stairs(*self.p(x+5,y+6),(w-18)/2,h-22,identifier+'-a',True,False)
            self.a.stairs(*self.p(x+(w+8)/2,y+6),(w-18)/2,h-22,identifier+'-b',True,False)
            self.rect('牆面',x+w/2-1.4,y+7,2.8,h-28,EDGE,identifier+'-divider','樓梯中隔')
            self.blocked(identifier+'中隔',x+w/2,y+20)
        self.label('樓梯',x+w/2,y+h-9,6)
        self.a.inventory['stairs']+=1

    def toilet(self,x,y,w,h,identifier,title,side='bottom',at=None):
        at=x+w/2 if at is None else at
        cubicle_y=y+h-22 if side=='top' else y+7
        basin_y=y+28 if side=='top' else y+h-33
        self.rectangle(x,y,w,h,identifier,title,side,at,gap=20,
                       color='#dce7df',center=(x+w/2,y+17 if side=='top' else y+h-17),size=6)
        # Simplified sink and two cubicles, away from the entrance landing.
        for n in range(2):
            self.rect('牆面',x+7+n*(w-14)/2,cubicle_y,(w-22)/2,15,'#c3d0c2',
                      identifier+f'-cubicle-{n}','衛浴隔間',stroke=EDGE,width=.6)
            self.blocked(identifier+f'隔間{n}',x+12+n*(w-14)/2,cubicle_y+5)
        self.rect('牆面',x+7,basin_y,16,5,'#a3b7ad',identifier+'-basin','洗手台')
        self.blocked(identifier+'洗手台',x+14,basin_y+2)
        self.a.inventory['restrooms']+=1

    def payment_machine(self,x,y,width,identifier,location,dual=False):
        self.rect('牆面',x,y,width,44,'#ad8aba',identifier,'自動繳費機',stroke='#755c83',width=.8,
                  data_kind='payment-machine',data_location=location)
        # A raised cabinet front, matching the postal ATM's cream frame / dark
        # display / slots, with the user's pink-lavender housing instead of green.
        self.rect('裝飾',x+.9,y+.9,width-1.8,42.2,'#e8dfd2',identifier+'-frame')
        self.rect('裝飾',x+2,y+7,width-4,34,'#c2a4d3',identifier+'-lavender-panel')
        self.rect('裝飾',x+2,y+2,width-4,4,'#f1e9dc',identifier+'-header')
        self.a.line('裝飾',*self.p(x+4,y+4),*self.p(x+width-4,y+4),'#87698f',.8)
        split=.52 if dual else .13
        sx=x+width*split;sw=width*(.40 if dual else .62)
        self.rect('裝飾',sx,y+11,sw,11,'#344846',identifier+'-screen-frame')
        self.rect('裝飾',sx+1,y+12,sw-2,8.5,'#91b8a7',identifier+'-screen')
        self.a.line('裝飾',*self.p(sx+2,y+15),*self.p(sx+sw-2,y+15),'#d8e9d3',.6)
        self.rect('裝飾',sx,y+24,sw*.6,2,'#776480',identifier+'-keys')
        self.rect('裝飾',sx+sw*.7,y+24,sw*.2,4,'#ead89b',identifier+'-coin-slot')
        self.rect('裝飾',x+width*.15,y+32,width*.65,4,'#4d4353',identifier+'-output-slot')
        if dual:
            self.a.line('裝飾',*self.p(x+width*.48,y+7),*self.p(x+width*.48,y+41),'#e6dfd4',1)
            self.rect('裝飾',x+3,y+21,width*.36,10,'#ece7da',identifier+'-document-frame')
            self.rect('裝飾',x+5,y+23,width*.36-4,6,'#4c4853',identifier+'-document-output')
        self.a.line('裝飾',*self.p(x+2,y+42),*self.p(x+width-2,y+42),'#705b7d',1.3)
        self.blocked(identifier,x+width/2,y+22)
        self.a.inventory['payment_machines']+=1

    def finish(self,start):
        return self.a,{
            'expected_size':[self.a.width,self.a.height],'radius':2,'no_checkpoints':True,
            'walkable_points':self.a.walk_points,'blocked_points':self.a.blocked_points,
            'route_groups':[{'name':self.a.slug+'全圖通路','start':list(self.p(*start)),
                             'points':self.a.walk_points}],
            'blocked_probes':self.a.probes,'inventory':dict(self.a.inventory),
            'closeups':self.a.closeups}


def main_1f():
    t=Plan('administration-1f-main','國立清華大學行政大樓｜1樓主棟',560,1700)
    # The lower west L-shaped wall follows the user's red correction. The
    # payment cabinet beside R104 is inside this corrected glazed vestibule.
    outline=[(70,220),(150,220),(150,105),(185,70),(220,105),(460,105),
             (460,1535),(385,1535),(385,1610),(225,1610),(185,1570),(225,1535),
             (190,1535),(190,1390),(70,1390),(70,830),(50,830),(50,770),(70,770)]
    t.outline(outline,{5:[(460,195,30),(460,850,34),(460,1520,20)],16:[(50,800,38)]})
    t.stairs(150,105,75,115,'north-stairs','right',190)
    t.toilet(225,105,117.5,65,'north-women','女洗手間')
    t.toilet(342.5,105,117.5,65,'north-men','男洗手間')
    for x,y,w,h,num,title,at in [(70,220,155,250,'105','註冊組',450),
                                (70,470,155,170,'103','第三會議室',620),
                                (70,640,155,90,'101','',690),
                                (70,1030,155,360,'104','課務組',None)]:
        if num=='104':
            t.rectangle(x,y,w,h,'room-'+num,num+'\n'+title,'bottom',208,gap=26)
        else:t.rectangle(x,y,w,h,'room-'+num,num+('\n'+title if title else ''),'right',at)
    t.rectangle(280,220,180,200,'room-107','107\n推廣教育中心','left',390)
    t.rectangle(280,420,180,310,'room-109','109\n註冊組','left',575)
    t.room([(280,925),(460,925),(460,1510),(350,1510),(280,1450)],
           'room-106','106\n文書組',{4:[(280,1415,26)]},center=(371,1175))
    t.stairs(70,890,155,110,'central-curved-stairs','right',955,curved=True)
    t.rectangle(70,1000,155,30,'stair-utility','','right',1015,gap=16)
    t.a.stairs(*t.p(232,1543),145,54,'south-stair-flight',False)
    t.rect('牆面',241,1568,122,3,EDGE,'south-stair-divider','樓梯中隔')
    t.blocked('南端樓梯中隔',290,1569)
    t.walk('南端樓梯平台',235,1590)
    t.a.inventory['stairs']+=1

    # Exhibit identified by the user's green annotation and Auxiliary Photo 4.
    t.rect('地板',281,731,177,193,'#e1e0d2','exhibition-floor','展區地坪')
    t.rect('牆面',350,793,5,90,'#e9e7dc','exhibition-spine','展區隔屏')
    t.rect('牆面',350,793,77,5,'#e9e7dc','exhibition-panel-north','展區展示牆')
    t.rect('裝飾',366,791,52,3,'#c59157','exhibition-orange-strip')
    t.rect('牆面',403,803,7,46,'#756477','exhibition-display','展區螢幕')
    t.rect('裝飾',404,805,5,42,'#7883a2','exhibition-screen')
    t.rect('牆面',426,808,13,47,'#ca9455','exhibition-kiosk','橘色展示機柱')
    t.rect('裝飾',428,816,9,23,'#596e6a','exhibition-kiosk-screen')
    t.label('展區',393,894,9)
    t.blocked('展區展示牆',352,829)
    t.blocked('展區螢幕',406,824)
    t.blocked('展區展示機柱',432,831)
    t.walk('展區入口',295,835)
    t.walk('展區南側通路',385,913)
    t.walk('展區東側通路',447,872)
    t.a.inventory['exhibition_areas']=1

    t.payment_machine(290,742,48,'payment-109','109旁',dual=True)
    t.payment_machine(196,1402,27,'payment-104','104旁（紅線修正牆內）')
    t.label('自動繳費機',314,803,6)
    t.label('自動繳費機',207,1463,6)
    t.walk('109旁繳費機操作位置',312,796)
    t.walk('104旁繳費機操作位置',246,1426)
    t.blocked('紅線修正西側牆',190,1450)
    t.blocked('紅線修正南側牆',205,1535)
    t.blocked('牆外空白',180,1450)
    for name,x,y in [('北端公共梯廳',265,194),('107與105之間走廊',250,350),
                     ('109外走廊',252,580),('正門內側',82,800),('主入口大廳',247,810),
                     ('中央樓梯前',247,960),('104外走廊',251,1220),
                     ('南端修正前廳',246,1485),('106外走廊',250,1390)]:
        t.walk(name,x,y)
    t.a.probes=[{'name':'104旁機器不能穿越','start':[244,1424],
                  'direction':[-1,0],'seconds':1,'max_displacement':19},
                 {'name':'紅線修正外牆禁止穿越','start':[199,1480],
                  'direction':[-1,0],'seconds':1,'max_displacement':7}]
    t.a.closeups=[{'name':'109繳費機與展區','center':[342,817],'zoom':3.2,'size':[1050,1000]},
                 {'name':'104繳費機及修正外牆','center':[244,1460],'zoom':4,'size':[1000,1000]}]
    return t.finish((247,810))


def auditorium_1f():
    t=Plan('administration-1f-auditorium','國立清華大學行政大樓｜1樓合勤演藝廳棟',980,660,(-570,0))
    envelope=[(650,260),(930,260),(930,300),(1100,300),(1100,340),
              (1180,340),(1180,60),(1450,60),(1450,560),(650,560),
              (650,452),(630,452),(630,408),(650,408)]
    t.outline(envelope,{4:[(1140,340,46)],7:[(1450,520,28)],
                        8:[(1140,560,36)],11:[(630,430,32)]})
    t.room([(650,260),(930,260),(930,420),(790,420),(790,560),(650,560)],
           'room-117','117\n人事室',
           {1:[(930,405,24)],2:[(850,420,24)],5:[(650,430,30)]},center=(780,350))
    t.rectangle(790,420,140,140,'personnel-inner-room','','top',850)
    t.toilet(930,300,85,90,'auditorium-men','男洗手間')
    t.toilet(1015,300,85,90,'auditorium-women','女洗手間')
    t.stairs(930,440,170,120,'auditorium-curved-stairs','right',515,curved=True)
    t.room([(1180,60),(1450,60),(1450,490),(1180,490)],
           'room-114','114\n合勤演藝廳',{2:[(1225,490,60),(1415,490,26)]},center=(1290,285),size=11)
    # The source shows an east stair aisle, but no auditorium furniture plan.
    t.wall(1390,60,1390,320,'auditorium-stair-partition')
    t.a.stairs(*t.p(1395,70),49,100,'auditorium-east-stair',True)
    t.label('樓梯',1419,185,6)
    t.walk('演藝廳東側樓梯',1418,195)
    t.blocked('演藝廳東側梯牆',1390,170)
    t.a.inventory['stairs']+=1
    counter=[(1290,495),(1340,495),(1356,510),(1380,510),
             (1380,550),(1355,550),(1332,530),(1290,530)]
    t.polygon('牆面',counter,'#ae9874','auditorium-curved-counter','演藝廳曲面櫃檯',EDGE,.8)
    t.polygon('裝飾',[(1292,497),(1339,497),(1355,512),(1378,512),
                      (1378,547),(1357,547),(1334,527),(1292,527)],'#d8c49b')
    t.blocked('演藝廳櫃檯',1320,511)
    t.label('櫃檯',1350,523,6)
    t.a.inventory['counters']+=1
    for name,x,y in [('西側入口內',640,430),('人事室東側梯廳',945,414),
                     ('梯廁前廳',1120,420),('北入口內',1140,355),
                     ('南入口內',1140,543),('演藝廳前廳',1250,535),
                     ('東側入口內',1435,520)]:
        t.walk(name,x,y)
    t.blocked('與主棟之間空地',605,430)
    t.a.closeups=[{'name':'人事室與梯廁','center':list(t.p(930,430)),'zoom':2.5,'size':[1050,780]},
                 {'name':'演藝廳入口與櫃檯','center':list(t.p(1305,470)),'zoom':3,'size':[1050,700]}]
    return t.finish((1140,420))


def services_1f():
    t=Plan('administration-1f-services','國立清華大學行政大樓｜1樓出納與銀行棟',980,820,(-570,-1240))
    envelope=[(650,1320),(1150,1320),(1150,1380),(1450,1380),(1450,1970),
              (800,1970),(800,1920),(650,1920),(650,1770),(620,1770),
              (620,1490),(650,1490)]
    t.outline(envelope,{3:[(1450,1750,30)],9:[(620,1742,32)]})
    t.rectangle(650,1320,170,240,'room-112','112\n境外生服務組','bottom',685)
    t.rectangle(820,1320,160,240,'room-111','111\n境外生服務組','bottom',950)
    t.rectangle(980,1320,170,330,'room-110','110\n全球學術合作組','bottom',1085,gap=28)
    t.room([(1180,1380),(1390,1380),(1390,1715),(1180,1715)],'room-168','168\n教室',
           {1:[(1390,1685,24)],2:[(1225,1715,34)],3:[(1180,1630,30)]},size=11)
    t.rectangle(800,1770,380,200,'room-108','108\n出納組','right',1870,gap=30)
    t.rectangle(1250,1770,140,150,'room-113','113\n兆豐銀行','top',1280,gap=28)
    t.stairs(730,1620,100,95,'services-central-stairs','bottom',780)
    t.sealed(900,1600,120,45,'services-central-shaft')
    t.a.line('裝飾',*t.p(903,1603),*t.p(1017,1642),EDGE,.7)
    t.a.line('裝飾',*t.p(1017,1603),*t.p(903,1642),EDGE,.7)
    t.rectangle(900,1645,120,70,'services-small-room','','bottom',970,gap=22)
    t.sealed(620,1490,30,45,'services-lift','電梯')
    t.a.line('裝飾',*t.p(623,1493),*t.p(647,1532),EDGE,.7)
    t.a.line('裝飾',*t.p(647,1493),*t.p(623,1532),EDGE,.7)
    t.label('電梯',635,1551,6)
    t.walk('電梯前',635,1570)
    t.a.inventory['lifts']=1
    t.toilet(650,1770,55,70,'services-accessible','無障礙\n洗手間',side='top')
    t.toilet(705,1770,55,70,'services-women','女洗手間',side='top')
    # The lower restroom opens to the shared strip beside the cashier office.
    t.toilet(650,1840,110,80,'services-men','男洗手間',side='right',at=1880)
    t.a.stairs(*t.p(1395,1390),49,120,'services-east-stair-upper',True)
    t.a.stairs(*t.p(1395,1560),49,120,'services-east-stair-lower',True)
    t.walk('168東側樓梯平台',1418,1535)
    t.a.inventory['stairs']+=1
    # The slanted outline is an exterior canopy, not extra walkable indoor space.
    t.polygon('裝飾',[(1128,1304),(1495,1350),(1475,1710),(1450,1710),
                     (1450,1380),(1150,1380)],'none','services-canopy','外側雨遮輪廓',width=1.2,stroke='#8b998a')
    for name,x,y in [('西入口內',640,1742),('北側公共廳',860,1585),
                     ('110門前廳',1110,1690),('中樓梯東側通路',855,1670),
                     ('南側橫廳',1100,1742),('東入口內',1430,1750),
                     ('108西側通路',780,1880),('銀行西側通路',1215,1870),
                     ('銀行南側通路',1320,1940),('銀行東側通路',1420,1870),
                     ('衛浴前廳',733,1755)]:
        t.walk(name,x,y)
    t.blocked('與主棟之間空地',595,1742)
    t.blocked('雨遮下未設室內地板',1470,1460)
    t.a.closeups=[{'name':'出納與銀行入口','center':list(t.p(1180,1770)),'zoom':2.4,'size':[1050,800]},
                 {'name':'公共梯廳與衛浴','center':list(t.p(780,1740)),'zoom':2.8,'size':[1000,850]}]
    return t.finish((1100,1742))


def bridge(t,x1,x2,y,h,identifier):
    points=[(x1,y),(x2,y),(x2,y+h),(x1,y+h)]
    t.polygon('地板',points,'#e9e5dc',identifier,'跨棟連橋')
    t.a.tiles([t.p(x,yy) for x,yy in points],12)
    t.wall(x1,y,x2,y,identifier+'-north-rail')
    t.wall(x1,y+h,x2,y+h,identifier+'-south-rail')
    t.label('連橋',(x1+x2)/2,y+h/2,7)
    for suffix,x in [('西端',x1-8),('中間',(x1+x2)/2),('東端',x2+8)]:
        t.walk(identifier+suffix,x,y+h/2)
    t.blocked(identifier+'護欄',(x1+x2)/2,y)
    t.a.inventory['bridges']+=1


def second_floor_main(t):
    t.dx,t.dy=0,180
    envelope=[(70,220),(150,220),(150,105),(185,70),(220,105),(460,105),
              (460,780),(520,780),(520,1330),(460,1330),(460,1590),
              (385,1590),(385,1610),(225,1610),(185,1570),(225,1535),
              (190,1535),(190,1390),(70,1390),(70,1030),(145,1030),
              (145,780),(145,620),(70,620)]
    t.outline(envelope,{5:[(460,195,44)],9:[(460,1562,44)]},'main-2f-floor')
    t.stairs(150,105,75,115,'main-2f-north-stairs','right',190)
    t.toilet(225,105,117.5,65,'main-2f-women','女洗手間')
    t.toilet(342.5,105,117.5,65,'main-2f-men','男洗手間')
    t.room([(70,220),(225,220),(225,620),(70,620)],'room-203','203\n教務長室',
           {1:[(225,590,24)],2:[(185,620,24)]},center=(147,430))
    t.rectangle(155,220,70,70,'main-2f-office-utility','','bottom',190,gap=20)
    t.room([(145,620),(225,620),(225,780),(145,780)],'room-201','201\n教務長室',
           {0:[(185,620,24)],1:[(225,650,24)]},center=(185,710),size=7)
    t.rectangle(280,220,180,260,'room-205','205\n教學發展中心','left',450)
    t.rectangle(280,480,180,185,'room-207','207\n招生策略中心','left',630)
    t.rectangle(280,665,180,115,'room-209','209\n副教務長室','left',750)
    t.sealed(145,780,80,110,'main-2f-void','中空')
    t.a.line('裝飾',*t.p(148,783),*t.p(222,887),EDGE,.6)
    t.a.line('裝飾',*t.p(222,783),*t.p(148,887),EDGE,.6)
    t.sealed(70,780,60,110,'main-2f-west-sealed')
    t.stairs(145,890,135,110,'main-2f-curved-stairs','right',955,curved=True)
    t.rectangle(145,1000,135,30,'main-2f-stair-utility','','right',1015,gap=16)
    t.rectangle(70,1030,210,360,'room-202-204','202／204\n第一會議室','right',1360)
    t.rectangle(190,1390,90,145,'room-206','206\n副總務長室','right',1480,size=6)
    t.rectangle(335,780,185,250,'room-213','213\n招生策略中心','left',960)
    t.rectangle(335,1030,185,300,'room-212','212\n綜合教務組','left',1280)
    t.rectangle(335,1330,125,70,'main-2f-east-small-room','','left',1370,gap=22)
    t.room([(335,1400),(460,1400),(460,1535),(370,1535),(335,1500)],
           'room-210','210\n精準醫療博士\n學位學程\n智慧生醫博士\n學位學程',
           {4:[(335,1450,24)]},center=(399,1460),size=7.5)
    t.a.stairs(*t.p(232,1543),145,54,'main-2f-south-flight',False)
    t.rect('牆面',241,1568,122,3,EDGE,'main-2f-south-divider','樓梯中隔')
    t.blocked('二樓南梯中隔',290,1569)
    t.walk('二樓南梯平台',235,1590)
    t.a.inventory['stairs']+=1
    for name,x,y in [('二樓北梯廳',250,195),('二樓上段走廊',250,560),
                     ('中空東側通路',250,825),('二樓中央梯廳',305,955),
                     ('第一會議室外走廊',307,1200),('206室外走廊',307,1485),
                     ('下連橋西側廳',410,1562)]:
        t.walk(name,x,y)
    t.dx,t.dy=0,0


def second_floor_northeast(t):
    envelope=[(650,150),(1100,150),(1100,280),(1180,280),(1180,60),
              (1450,60),(1450,650),(1280,650),(1280,560),(650,560)]
    t.outline(envelope,{9:[(650,375,44)]},'northeast-2f-floor')
    for x,num,title,at in [(650,'230','教學發展中心',720),
                           (800,'231','人事室',875),(950,'232','文書組檔案室',1070)]:
        t.rectangle(x,150,150,200,'room-'+num,num+'\n'+title,'bottom',at,size=7)
    t.toilet(1100,280,40,70,'northeast-2f-men','男洗手間')
    t.toilet(1140,280,40,70,'northeast-2f-women','女洗手間')
    t.room([(1180,60),(1390,60),(1390,395),(1280,395),(1280,440),(1180,440)],
           'room-233-234','233／234\n教學發展中心',
           {2:[],4:[(1220,440,44)],1:[(1390,360,26)]},center=(1285,240),size=10)
    t.rectangle(1280,490,170,160,'room-235','235\n性別平等教育\n委員會','top',1350,gap=30,size=7)
    t.rectangle(650,420,300,140,'northeast-2f-public-room','','top',700,gap=36,center=(735,480))
    t.a.stairs(800,508,140,38,'northeast-2f-west-flight',False)
    t.rect('牆面',810,525,120,3,EDGE,'northeast-2f-west-flight-divider')
    t.blocked('二樓東北側直梯中隔',850,526)
    t.a.inventory['stairs']+=1
    t.stairs(950,440,150,120,'northeast-2f-curved-stairs','right',515,curved=True)
    t.a.stairs(1395,70,49,100,'northeast-2f-east-upper-flight',True)
    t.a.stairs(1395,440,49,45,'northeast-2f-east-lower-flight',True)
    t.a.inventory['stairs']+=1
    for name,x,y in [('二樓東北棟西廳',675,385),('人事室前廊',875,380),
                     ('二樓東北梯廁廳',1120,410),('233室前廳',1220,465),
                     ('二樓東北棟中廳',1140,530),('東北棟東側梯廊',1420,410),
                     ('東北棟上梯平台',1420,195)]:
        t.walk(name,x,y)


def second_floor_southeast(t):
    envelope=[(650,1320),(1150,1320),(1150,1380),(1450,1380),(1450,1970),
              (800,1970),(800,1920),(650,1920),(650,1770),(620,1770),
              (620,1490),(650,1490)]
    t.outline(envelope,{9:[(620,1742,44)]},'southeast-2f-floor')
    t.rectangle(650,1320,170,240,'room-222','222\n事務組','bottom',685)
    t.rectangle(820,1320,160,240,'room-221','221\n事務組','bottom',950)
    t.rectangle(980,1320,170,330,'room-220','220\n第二會議室\n校園安全暨災害\n防救中心',
                'bottom',1010,gap=26,size=7)
    t.room([(1180,1380),(1390,1380),(1390,1650),(1180,1650)],'room-219','219\n採購組',
           {1:[(1390,1625,24)],3:[(1180,1600,30)]})
    t.rectangle(1230,1650,160,120,'room-218','218\n第一議價室','left',1735,gap=28)
    t.rectangle(1040,1650,110,65,'room-223','223\n哺乳室','bottom',1105,gap=24,size=7)
    t.rectangle(800,1770,260,200,'room-215','215\n保管組','top',830,gap=28)
    t.rectangle(1060,1770,120,200,'room-216','216\n環安中心','top',1090,gap=26)
    t.rectangle(1180,1770,210,200,'room-217','217\n環安中心','top',1210,gap=28)
    t.stairs(730,1620,100,95,'southeast-2f-center-stairs','bottom',780)
    t.sealed(900,1600,80,45,'southeast-2f-shaft')
    t.a.line('裝飾',903,1603,977,1642,EDGE,.7)
    t.a.line('裝飾',977,1603,903,1642,EDGE,.7)
    t.stairs(900,1645,80,70,'southeast-2f-small-stairs','bottom',950)
    t.sealed(620,1490,30,45,'southeast-2f-lift','電梯')
    t.a.line('裝飾',623,1493,647,1532,EDGE,.7)
    t.a.line('裝飾',647,1493,623,1532,EDGE,.7)
    t.walk('二樓電梯前',635,1570)
    t.a.inventory['lifts']+=1
    t.toilet(650,1770,55,150,'southeast-2f-men','男洗手間',side='top')
    t.toilet(705,1770,55,150,'southeast-2f-women','女洗手間',side='top')
    t.a.stairs(1395,1390,49,120,'southeast-2f-east-upper-flight',True)
    t.a.stairs(1395,1560,49,100,'southeast-2f-east-lower-flight',True)
    t.a.inventory['stairs']+=1
    for name,x,y in [('二樓東南棟西廳',640,1742),('事務組前廳',860,1585),
                     ('二樓東南棟中廳',855,1680),('220室門前廳',1110,1690),
                     ('二樓東南棟橫廊',1100,1742),('218室門前廊',1215,1735),
                     ('215室西側通路',780,1880),('217室東側通路',1420,1870),
                     ('東南棟東側梯平台',1420,1535)]:
        t.walk(name,x,y)


def second_floor():
    t=Plan('administration-2f','國立清華大學行政大樓｜2樓',1540,2040)
    second_floor_main(t)
    second_floor_northeast(t)
    second_floor_southeast(t)
    bridge(t,460,650,350,50,'upper-bridge')
    bridge(t,460,620,1715,55,'lower-bridge')
    t.blocked('上連橋下方空白',555,425)
    t.blocked('下連橋上方空白',550,1690)
    t.blocked('兩座東側棟之間空白',1100,950)
    t.a.closeups=[{'name':'上連橋與東北棟','center':[920,365],'zoom':1.35,'size':[1500,900]},
                 {'name':'中空區旁通路','center':[300,1065],'zoom':2.5,'size':[1050,1100]},
                 {'name':'下連橋與東南棟','center':[900,1640],'zoom':1.35,'size':[1500,1050]}]
    return t.finish((250,375))


def third_floor_main(t):
    t.dx,t.dy=0,180
    envelope=[(70,220),(150,220),(150,105),(185,70),(220,105),(460,105),
              (460,1590),(385,1590),(385,1610),(225,1610),(185,1570),
              (225,1535),(190,1535),(190,1390),(145,1390),(145,590),(70,590)]
    t.outline(envelope,{5:[(460,195,24),(460,1562,44)]},'main-3f-floor')
    t.stairs(150,105,75,115,'main-3f-north-stairs','right',190)
    t.toilet(225,105,117.5,65,'main-3f-women','女洗手間')
    t.toilet(342.5,105,117.5,65,'main-3f-men','男洗手間')
    for x,y,w,h,num,title,at,size in [
        (70,220,155,145,'307','簡任秘書辦公室',340,7),
        (70,365,155,225,'305','學務長室',560,8),
        (145,590,80,155,'303','學生事務處',620,6),
        (145,745,80,145,'301','副研發長室',860,6),
        (145,1030,135,80,'302','簡任秘書辦公室',1090,6)]:
        t.rectangle(x,y,w,h,'room-'+num,num+'\n'+title,'right',at,size=size)
    t.room([(145,1110),(280,1110),(280,1390),(145,1390)],'room-304','304\n計畫管理組',
           {1:[(280,1170,24),(280,1360,24)]},size=7)
    t.rectangle(190,1390,90,145,'main-3f-south-small-room','','right',1480)
    t.room([(280,220),(460,220),(460,365),(280,365)],'room-311','311\n副學務長室',
           {0:[(310,220,24)],2:[(370,365,22)]})
    t.room([(335,365),(460,365),(460,475),(335,475)],'room-311-1','311-1\n職涯發展組',
           {0:[(370,365,22)],3:[(335,450,22)]},size=7)
    t.rectangle(280,475,180,85,'main-3f-east-small-room','','left',520)
    t.rectangle(280,560,180,205,'room-313','313\n職涯發展組','left',590)
    t.rectangle(335,765,125,125,'room-315','315\n綜合企畫組','left',790,size=7)
    t.rectangle(335,890,125,440,'room-310','310\n研究發展處\n綜合企畫組','left',1300,size=7)
    t.room([(335,1330),(460,1330),(460,1535),(370,1535),(335,1500)],
           'room-308','308\n研發長室',{4:[(335,1400,24)]},center=(399,1430),size=7)
    t.stairs(145,890,135,110,'main-3f-curved-stairs','right',955,curved=True)
    t.rectangle(145,1000,135,30,'main-3f-stair-utility','','right',1015,gap=16)
    t.a.stairs(*t.p(232,1543),145,54,'main-3f-south-flight',False)
    t.rect('牆面',241,1568,122,3,EDGE,'main-3f-south-divider','樓梯中隔')
    t.blocked('三樓南梯中隔',290,1569)
    t.walk('三樓南梯平台',235,1590)
    t.a.inventory['stairs']+=1
    for name,x,y in [('三樓北端梯廳',250,195),('三樓上段走廊',250,560),
                     ('311-1前廊',305,430),('315室外走廊',305,815),
                     ('三樓中央梯廳',305,955),('304室外走廊',305,1200),
                     ('308室外走廊',305,1460),('三樓連橋西側廳',410,1562)]:
        t.walk(name,x,y)
    t.dx,t.dy=0,0


def third_floor_southeast(t):
    envelope=[(650,1320),(1150,1320),(1150,1560),(1450,1560),(1450,1970),
              (800,1970),(800,1920),(650,1920),(650,1770),(620,1770),
              (620,1490),(650,1490)]
    t.outline(envelope,{9:[(620,1742,44)]},'southeast-3f-floor')
    t.rectangle(650,1320,170,240,'room-320','320\n校園規劃室','bottom',685)
    # The room-name legend for 319 is covered in the photograph: number only.
    t.rectangle(820,1320,160,170,'room-319','319','bottom',885)
    t.rectangle(980,1320,170,120,'southeast-3f-north-small-room','','bottom',1060)
    t.room([(980,1440),(1150,1440),(1150,1650),(980,1650)],'room-318',
           '318\n總務處\n總務長室',{0:[(1060,1440,24)],2:[(1085,1650,34)]},size=8)
    t.room([(1180,1560),(1450,1560),(1450,1970),(1180,1970),
            (1180,1770),(1150,1770),(1150,1715),(1180,1715)],
           'room-317','317\n主計室',{5:[(1150,1742,32)],7:[(1180,1685,24)]},
           center=(1310,1810),size=10)
    t.rectangle(1000,1770,180,200,'room-316','316\n主計室主任室','top',1030,gap=28)
    t.rectangle(800,1770,200,200,'southeast-3f-south-small-room','','top',830,gap=28)
    t.sealed(730,1640,150,75,'southeast-3f-central-shaft')
    t.a.line('裝飾',733,1643,877,1712,EDGE,.7)
    t.a.line('裝飾',877,1643,733,1712,EDGE,.7)
    t.sealed(900,1560,80,85,'southeast-3f-upper-void')
    t.a.line('裝飾',903,1563,977,1642,EDGE,.7)
    t.a.line('裝飾',977,1563,903,1642,EDGE,.7)
    # Only this physical 3F stair bay is drawn; no 4F floor or portal is added.
    t.stairs(900,1645,145,70,'southeast-3f-stairs','right',1685)
    t.sealed(620,1490,30,45,'southeast-3f-lift','電梯')
    t.a.line('裝飾',623,1493,647,1532,EDGE,.7)
    t.a.line('裝飾',647,1493,623,1532,EDGE,.7)
    t.walk('三樓電梯前',635,1570)
    t.a.inventory['lifts']+=1
    t.toilet(650,1770,55,150,'southeast-3f-men','男洗手間',side='top')
    t.toilet(705,1770,55,150,'southeast-3f-women','女洗手間',side='top')
    roof=[(1150,1300),(1480,1345),(1450,1560),(1150,1560)]
    t.polygon('牆面',roof,'#bdc5b7','southeast-3f-roof','斜線屋頂區',EDGE,1)
    for n in range(1,34):
        fraction=n/34
        t.a.line('裝飾',1150+330*fraction,1300+45*fraction,
                 1150+300*fraction,1560,'#93a08c',.7)
    t.label('屋頂',1310,1430,8)
    t.blocked('三樓斜線屋頂不可通行',1300,1430)
    t.a.inventory['closed_roofs']=1
    for name,x,y in [('三樓東南棟西廳',640,1742),('320室前廳',850,1580),
                     ('319室前廳',850,1535),('三樓梯廳西側通路',890,1630),
                     ('318室前廳',1090,1670),('三樓梯廳橫廊',1100,1742),
                     ('三樓衛浴前廳',730,1755),('三樓南側小室西廊',780,1870)]:
        t.walk(name,x,y)


def third_floor():
    t=Plan('administration-3f','國立清華大學行政大樓｜3樓',1540,2040)
    third_floor_main(t)
    third_floor_southeast(t)
    bridge(t,460,620,1715,55,'lower-bridge')
    t.blocked('三樓沒有上方連橋',555,375)
    t.blocked('四樓插圖不屬於三樓地坪',1100,365)
    t.blocked('三樓棟間空地',900,950)
    t.a.closeups=[{'name':'主棟上段學務空間','center':[270,650],'zoom':1.8,'size':[950,1100]},
                 {'name':'唯一連橋與主計室棟','center':[920,1650],'zoom':1.3,'size':[1500,1100]},
                 {'name':'屋頂邊界與三樓梯廳','center':[1120,1540],'zoom':2,'size':[1200,1000]}]
    return t.finish((250,375))


BUILDERS={'administration-1f-main':main_1f,
          'administration-1f-auditorium':auditorium_1f,
          'administration-1f-services':services_1f,
          'administration-2f':second_floor,
          'administration-3f':third_floor}
