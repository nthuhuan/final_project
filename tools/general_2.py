"""One composite 1F: panorama envelope at left and the updated detailed east wing."""
from indoor_art import EDGE, FLOOR, SVG, arc
from library_trace import Trace
from library_media import (
    INTERACTIVE_ROOM_COLOR, SEALED_ROOM_COLOR, room as polygon_room, sealed_room,
)
from stair_art import NUMBER_RE, draw_switchback_stairs


SLUG = 'general-2-1f'
DETAIL_SCALE = .65
DETAIL_ORIGIN = (1437, 87)


def text(t, title, x, y, size=11, kind='facility'):
    lines = title.split('\n')
    for i, line in enumerate(lines):
        t.label(line,x,y+(i-(len(lines)-1)/2)*(size+4),size,kind=kind)


def room(t, vertices, identifier, title, doors, center, color=SEALED_ROOM_COLOR,
         size=11, sealed=True, facade_id=None, label_name=None, data_kind='sealed-room'):
    if sealed:
        sealed_room(t,vertices,identifier,doors,color=color,facade_id=facade_id,
                    label_name=label_name,data_kind=data_kind)
        if title:
            text(t,title,*center,size)
        t.blocked(identifier+'內部',*center)
    else:
        polygon_room(t,vertices,identifier,doors,color=color)
        if title:
            text(t,title,*center,size)
        t.walk(identifier+'室內',*center)


def rectangle(t, x, y, w, h, identifier, title, side, at, gap=32,
              color=SEALED_ROOM_COLOR, size=11, center=None, sealed=True,
              facade_id=None, label_name=None, data_kind='sealed-room'):
    edge = {'top':0,'right':1,'bottom':2,'left':3}[side]
    point = (at,y if side=='top' else y+h,gap) if side in ('top','bottom') else (
        x if side=='left' else x+w,at,gap)
    room(t,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],identifier,title,{edge:[point]},
         center or (x+w/2,y+h/2),color,size,sealed=sealed,facade_id=facade_id,
         label_name=label_name,data_kind=data_kind)


def glazing(t, x, y, w, h, identifier, vertical=False):
    """A solid perimeter band with editable window panes, not a thin extra aisle."""
    t.rect('牆面',x,y,w,h,EDGE,identifier,'外牆與窗帶')
    length = h if vertical else w
    for i in range(int(length//50)):
        if vertical:
            t.rect('裝飾',x+4,y+5+i*50,w-8,min(41,h-10-i*50),'#c9d5c8')
        else:
            t.rect('裝飾',x+5+i*50,y+4,min(41,w-10-i*50),h-8,'#c9d5c8')
    t.blocked(identifier+'外牆',x+w/2,y+h/2)


def toilet(t, x, y, w, h, identifier, side='top', accessible=False):
    center = (x+w/2,y+(h-12 if side=='top' else 12))
    # Route checks use the clear front of the cubicle, not the toilet bowl.
    approach = (x+w/2,y+(10 if side=='top' else h-10))
    rectangle(t,x,y,w,h,identifier,'',side,x+w/2,gap=24 if accessible else 20,
              color='#dce7df',center=approach)
    bx, by = (x+22 if accessible else x+w/2), center[1]
    t.a.rect('牆面',*t.p(bx-8,by-10),16,5,'#a9b9ae',name='馬桶水箱',stroke=EDGE,width=.6)
    t.a.add('牆面','ellipse',name='馬桶',cx=t.p(bx,by)[0],cy=t.p(bx,by)[1],
            rx=7,ry=9,fill='#f0efe4',stroke=EDGE,stroke_width=.7)
    t.a.add('裝飾','ellipse',cx=t.p(bx,by)[0],cy=t.p(bx,by)[1],rx=3.5,ry=5,
            fill='#c4d3c8')
    t.blocked(identifier+'馬桶',bx,by)
    if accessible:
        text(t,'無障礙',x+w*.60,y+h*.55,8.5)
    t.a.inventory['toilet_cubicles'] += 1


def central_core(t, tea_title='茶水間', role='bottom'):
    """Shared 1/2F stair, shaft and tea-room geometry in detail coordinates."""
    a = t.a
    room(t,[(535,380),(743,380),(743,545),(535,545)],'detail-central-stairs','',
         {0:[(565,380,40),(715,380,40)]},(640,400),color='#e0e4da',sealed=False)
    draw_switchback_stairs(
        a, *t.p(535, 380), 208, 165,
        entry_end='top',
        key='central-stairs',
        role=role,
        through=True,
        identifier='detail-central-stairs',
        walk_fn=t.walk,
        blocked_fn=t.blocked,
        text_fn=lambda label, px, py, size: t.label(label, px, py, size, kind='stair-dir'),
        wall_inset=1.2,
        div_half=37.0,
        entry_depth=40.0,
        turn_depth=51.0,
        draw_floor=False,
        draw_divider=False,
        label_size=8.5,
    )
    a.lift(*t.p(602,420),74,74,'detail-central-shaft')
    text(t,'井道',639,457,8)
    t.blocked('中央井道',639,457)
    a.inventory['stairs'] += 1
    a.inventory['shafts'] += 1

    room(t,[(610,545),(743,545),(743,620),(610,620)],'detail-tea',tea_title,
         {1:[(743,600,34)]},(679,583),color=SEALED_ROOM_COLOR,size=10)
    room(t,[(535,545),(610,545),(610,620),(535,620)],'detail-side-steps','',
         {},(573,583),color=SEALED_ROOM_COLOR)


def south_core(t, exterior_exit=True, role='bottom'):
    """Shared south stair/restroom positions; the exterior exit flight is 1F only."""
    a = t.a
    rectangle(t,535,905,155,53,'detail-south-store','', 'right',930,gap=24,
              color=SEALED_ROOM_COLOR)
    room(t,[(535,958),(690,958),(690,905),(743,905),(743,1040),(535,1040)],
         'detail-south-stairs','',{3:[(743,930,36)]},(715,990),color='#e0e4da',sealed=False)
    draw_switchback_stairs(
        a, *t.p(535, 958), 208, 82,
        entry_end='right',
        key='south-stairs',
        role=role,
        through=True,
        identifier='detail-south-stairs',
        walk_fn=t.walk,
        blocked_fn=t.blocked,
        text_fn=lambda label, px, py, size: t.label(label, px, py, size, kind='stair-dir'),
        wall_inset=1.2,
        div_half=2.2,
        entry_depth=62.0,
        turn_depth=42.0,
        draw_floor=False,
        label_size=8.0,
    )
    t.walk('南側樓梯入口平台',715,935)
    a.inventory['stairs'] += 1
    if exterior_exit:
        t.wall(743,958,768,958)
        t.wall(812,958,845,958)
        a.door(*t.p(790,958),44,double=True)
        a.stairs(*t.p(752,980),82,60,'detail-exit-flight',True,False)
        text(t,'出口階梯',790,1022,8)
        t.walk('出口階梯內平台',790,970)
        t.walk('出口階梯',790,1010)
        a.inventory['stairs'] += 1
    else:
        t.walk('梯廁前廳下段',790,970)
        t.walk('梯廁前廳南端',790,1010)

    rectangle(t,845,800,185,108,'detail-men','男洗手間','left',820,gap=30,
              color=SEALED_ROOM_COLOR,center=(937,854),size=11)
    rectangle(t,845,908,185,132,'detail-women','女洗手間','left',970,gap=30,
              color=SEALED_ROOM_COLOR,center=(937,974),size=11)
    a.inventory['restrooms'] += 2


def detailed_wing():
    # Coordinates follow a crop of 2.jpg without rotation. Its text is upside
    # down in the photo; authored labels are upright without moving the rooms.
    t = Trace('general-2-detail','第二綜合大樓一樓右側詳圖',1080,1100)
    a = t.a
    glazing(t,20,20,1030,20,'detail-north-windows')
    glazing(t,1030,40,20,1000,'detail-east-windows',True)
    glazing(t,20,1040,1030,20,'detail-south-windows')
    glazing(t,20,40,20,140,'detail-west-north-window',True)
    glazing(t,20,380,20,660,'detail-west-windows',True)

    rectangle(t,40,40,54,140,'detail-unnumbered-northwest','', 'bottom',72,gap=26)
    room(t,[(94,40),(277,40),(277,197),(205,197),(205,180),(94,180)],
         'detail-101','101\n教師研究室',{4:[(185,180,30)]},(185,110))
    rectangle(t,277,40,200,260,'detail-102','102\n校務研究中心','bottom',447,gap=42)
    room(t,[(477,40),(743,40),(743,300),(477,300)],'detail-103','103\n教室',
         {2:[(505,300,42),(720,300,32)]},(610,165),size=13)
    room(t,[(743,40),(1030,40),(1030,275),(800,275),(800,300),(743,300)],
         'detail-104','104\n教室',{4:[(770,300,34)]},(900,145),size=13)
    room(t,[(805,275),(1030,275),(1030,695),(805,695)],'detail-105','105\n教室',
         {3:[(805,325,32),(805,675,32)]},(920,480),size=13)
    rectangle(t,805,695,225,105,'detail-106','106\n認知與心智\n科學中心',
              'left',775,gap=32,size=11)
    rectangle(t,535,800,208,105,'detail-107','107\n語文中心研討室',
              'right',855,gap=34,size=11)
    room(t,[(175,775),(500,775),(500,800),(530,800),(530,1040),(175,1040)],
         'detail-108','108\n教室',{0:[(200,775,32)],2:[(513,800,26)]},
         (350,925),size=14)
    room(t,[(40,695),(175,695),(175,1040),(40,1040)],'detail-109','109\n教師休息室',
         {1:[(175,720,32)]},(105,895))
    room(t,[(40,540),(175,540),(175,695),(40,695)],'detail-unnumbered-west','',
         {},(107,617))
    room(t,[(250,380),(535,380),(535,695),(250,695)],'detail-110',
         '110\n華語中心\n文化教室',{3:[(250,400,34),(250,675,34)]},(395,540),size=12)
    # The little fixed ledge outside 101 is shown in the updated plan.
    t.rect('牆面',120,180,55,17,'#a9b5a4','detail-101-ledge','固定矮台',stroke=EDGE,width=.7)
    t.rect('裝飾',122,182,51,12,'#d8ddca')
    t.blocked('101 門外矮台',145,188)

    # Main entry vestibule: the west side joins the panorama's central lobby.
    t.wall(120,197,120,255)
    t.wall(120,305,120,380)
    a.door(*t.p(120,280),50,vertical=True,double=True)
    t.walk('入口內側',135,280)
    t.walk('大廳接入前室',70,280)
    t.walk('北側轉折前廳',220,265)

    # Open discussion bay, retaining the reference's curved fixture and columns.
    t.rect('地板',40,380,135,160,'#e1e8d7','detail-open-discussion-floor','入口開放討論區')
    t.wall(40,380,48,380)
    t.wall(80,380,175,380)
    a.door(*t.p(64,380),32)
    t.wall(40,540,175,540)
    t.rect('牆面',151,380,24,22,EDGE,'detail-discussion-north-column','柱')
    t.rect('牆面',151,515,24,25,EDGE,'detail-discussion-south-column','柱')
    outer = arc(106,438,57,56,-105,105,28)
    inner = list(reversed(arc(106,438,51,50,-105,105,28)))
    t.polygon('牆面',outer+inner,'#a4ad93','detail-discussion-curve','入口弧形構件',EDGE,.7)
    text(t,'入口開放\n討論區',82,455,9)
    t.walk('入口開放討論區',76,480)
    t.walk('開放討論區右側通道',200,470)
    t.blocked('入口弧形構件',161,438)
    t.blocked('入口北柱',163,390)
    t.blocked('入口南柱',163,528)
    a.inventory['curved_fixtures'] += 1

    central_core(t)
    # The lounge is open to the east and to the horizontal cross-corridor.
    t.wall(535,620,565,620)
    t.wall(565,620,565,695)
    t.wall(743,620,743,740)
    text(t,'交誼區',657,668,12)
    t.walk('交誼區',650,665)
    t.walk('交誼區東側開口',755,667)
    t.walk('交誼區南側開口',650,720)
    a.inventory['open_lounges'] += 1

    south_core(t)

    for name,x,y in [('北側橫走廊',560,340),('東側縱走廊',775,500),
                      ('西側縱走廊',210,550),('中央橫走廊',460,735),
                      ('南側走廊',785,875),('南側梯廁前廳',790,930)]:
        t.walk(name,x,y)
    return t


def adopt_scaled(parent, child, origin=DETAIL_ORIGIN, scale=DETAIL_SCALE):
    for i, layer_name in enumerate(('地板','牆面','裝飾','文字')):
        group = parent.a.add(layer_name,'g',identifier='general-2-east-detail-'+str(i),
                             transform=f'translate({origin[0]:g},{origin[1]:g}) scale({scale:g})')
        group.extend(list(child.a.layers[layer_name]))
    for el in list(child.a.layers['互動點']):
        if el.get('data-trigger') != 'stair':
            continue
        nums = [float(n) for n in NUMBER_RE.findall(el.get('points', ''))]
        pairs = [f'{round(origin[0]+nums[k]*scale,3):g},{round(origin[1]+nums[k+1]*scale,3):g}'
                 for k in range(0, len(nums), 2)]
        el.set('points', ' '.join(pairs))
        for attr in ('data-flight-length', 'data-entry-depth'):
            if attr in el.attrib:
                el.set(attr, f'{round(float(el.attrib[attr])*scale,3):g}')
        parent.a.layers['互動點'].append(el)
    for source, destination in ((child.a.walk_points,parent.a.walk_points),
                                 (child.a.blocked_points,parent.a.blocked_points)):
        for item in source:
            x,y = item['point']
            destination.append({'name':item['name'],
                                'point':[round(origin[0]+x*scale,3),round(origin[1]+y*scale,3)]})
    parent.a.inventory.update(child.a.inventory)


def build():
    t = Trace(SLUG,'國立清華大學第二綜合大樓｜1樓',2250,1070)
    a = t.a
    a.root.find(f'{{{SVG}}}desc').text = (
        '單張合成一樓平面圖：1.jpg 決定藝術中心、後方翼區、入口梯廳與中央大廳；'
        '右側全區以 2.jpg 的 101–110 室、開放討論區、交誼區、茶水間及梯廁更新。'
        '保留兩張照片各自目前的空間方向，沒有旋轉平面；文字另畫為正向。'
        '藝術中心與後方區域為整塊填色封閉輪廓，不增畫內部隔間、家具或獨立場景。'
        '房間與走廊採遊戲比例而非實測圖；互動點圖層留空供使用者標記。')
    outline = [(956,104),(1082,104),(1082,206),(1240,206),(1240,186),(1290,186),
               (1290,206),(1450,206),(1450,100),(2119.5,100),(2119.5,776),
               (1450,776),(1450,390),(1290,390),(1290,410),(1240,410),(1240,390),
               (1082,390),(1082,504),(956,504)]
    t.floor(outline,SLUG+'-public-floor')

    # The complete left silhouette includes the rear wing, security and back core.
    art = [(350,90),(468,90),(468,124),(956,124),(956,470),(710,470),
           (710,932),(350,932)]
    a.closed(t.vertices(art),'general-2-art-center-envelope','藝術中心與後方區域','#becd9e')
    text(t,'藝術中心',650,300,26,kind='area')
    a.inventory['colored_areas'] += 1
    for name,x,y in [('藝術中心本體',650,300),('藝術中心後方',530,700),
                      ('後方最深處',440,880),('藝術中心左側附屬區',380,220)]:
        t.blocked(name,x,y)
    a.line('裝飾',956,284,956,328,FLOOR,3,name='藝術中心門檻示意')
    text(t,'藝術中心入口',1018,340,9)
    t.walk('藝術中心入口前',988,306)
    a.probes.append({'name':'藝術中心填色邊界','start':[988,306],
                     'direction':[-1,0],'seconds':2,'max_displacement':34})
    a.probes.append({'name':'一般教室103不可直接進入',
                     'start':[round(DETAIL_ORIGIN[0]+610*DETAIL_SCALE,3),
                              round(DETAIL_ORIGIN[1]+340*DETAIL_SCALE,3)],
                     'direction':[0,-1],'seconds':1,'max_displacement':30})

    for i,x in enumerate((964,1024)):
        a.lift(x,124,50,50,'general-2-art-lift-'+str(i))
        t.blocked('藝術中心電梯井'+str(i),x+25,149)
    text(t,'電梯',1018,188,8)
    t.walk('入口電梯前',1018,215)
    t.stairs(956,390,126,114,'general-2-entrance-stairs',door='top',at=1018,
             entry_end='top',role='bottom',key='west-stairs',entry_depth=28.0,turn_depth=24.0)
    a.inventory['stairs'] += 1
    a.inventory['shafts'] += 2
    text(t,'大廳',1260,300,18,kind='area')
    for y in (206,390):
        t.wall(1240,y,1245,y)
        t.wall(1285,y,1290,y)
        a.door(1265,y,40,double=True)
    for name,x,y in [('上側大門內',1265,220),('上側門外平台',1265,196),
                      ('下側大門內',1265,376),('下側門外平台',1265,400),
                      ('大廳中央',1260,300),('右側區域接入處',1460,280),
                      ('藝術中心公共梯廳',1030,305)]:
        t.walk(name,x,y)
    t.blocked('藝術中心後方與右翼之間的室外空間',1120,700)
    t.blocked('全景圖上方的室外空間',1260,130)

    adopt_scaled(t,detailed_wing())
    a.closeups = [
        {'name':'右側完整詳圖','center':[1785,440],'zoom':1.5,'size':[1250,1200]},
        {'name':'大廳與開放討論區','center':[1380,315],'zoom':2.4,'size':[1400,950]},
        {'name':'右側梯廳與茶水間','center':[1850,415],'zoom':3.6,'size':[1250,1100]},
        {'name':'右側南端梯廁','center':[1970,705],'zoom':4,'size':[1250,1000]},
    ]
    return a, a.cases((1260,300))
