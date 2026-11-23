"""Li Dorm R103: four mirrored loft-bed units and one longitudinal aisle."""
import copy
import xml.etree.ElementTree as ET
from xml.parsers import expat

from indoor_art import EDGE, SVG
from library_art import LibraryArt

SLUG='li-dorm-103'


def prepare_overview(svg_bytes,cases):
    """Fill the existing 103 envelope while preserving every original SVG byte."""
    ink='http://www.inkscape.org/namespaces/inkscape'
    identifier='li-dorm-1f-103-facade'
    root=ET.fromstring(svg_bytes)
    if any(e.get('id')==identifier for e in root.iter()):
        raise ValueError('一樓103外框已處理，為保留手動修改而停止。')
    floor=next(e for e in root.iter() if e.get('id')=='bedroom-103-floor')
    if floor.get('points')!='920,360 1000,360 1000,460 920,460':
        raise ValueError('103外框與目前製圖範圍不同，請先確認位置。')
    parser=expat.ParserCreate(namespace_separator='}')
    depth=0
    wall_depth=None
    offset=None

    def start(name,attrs):
        nonlocal depth,wall_depth
        depth+=1
        if depth==2 and name.rsplit('}',1)[-1]=='g' and attrs.get(ink+'}label')=='牆面':
            wall_depth=depth

    def end(name):
        nonlocal depth,wall_depth,offset
        if wall_depth==depth and name.rsplit('}',1)[-1]=='g':
            offset=parser.CurrentByteIndex
            wall_depth=None
        depth-=1

    parser.StartElementHandler=start
    parser.EndElementHandler=end
    parser.Parse(svg_bytes,True)
    if offset is None:
        raise ValueError('一樓缺少牆面圖層。')
    fragment=(f'<rect xmlns="{SVG}" xmlns:inkscape="{ink}" id="{identifier}" '
              'inkscape:label="103寢室（由門口進入詳細圖）" x="920" y="360" '
              'width="80" height="100" fill="#c1c8b2" stroke="'+EDGE+'" '
              'stroke-width="1.6" data-kind="bedroom-facade"/>\n').encode('utf-8')
    updated=svg_bytes[:offset]+fragment+svg_bytes[offset:]
    assert updated.replace(fragment,b'',1)==svg_bytes
    cases=copy.deepcopy(cases)

    def inside(item):
        x,y=item['point'] if isinstance(item,dict) else item
        return 920<=x<=1000 and 360<=y<=460

    cases['walkable_points'][:]=[p for p in cases['walkable_points'] if not inside(p)]
    for group in cases['route_groups']:
        group['points'][:]=[p for p in group['points'] if not inside(p)]
    cases['no_checkpoints']=False
    if '103' not in cases['required_checkpoint_names']:
        cases['required_checkpoint_names'].append('103')
    cases['blocked_points'].append({'name':'103寢室總覽填色區','point':[960,410]})
    cases['blocked_probes'].append({'name':'103門口須以互動進房','start':[982,355],
                                   'direction':[0,1],'seconds':1,'max_displacement':4})
    cases['inventory']['separate_bedrooms']=1
    return updated,cases


def bed_unit(a,number,right=False,lower=False):
    identifier=f'{SLUG}-bed-{number}'
    before={name:len(layer) for name,layer in a.layers.items()}
    # Bare upper bed deck. The desk front is shown beside its footprint so
    # both levels can be read in the same plan, as in the user's pencil sketch.
    a.rect('牆面',52,72,198,313,'#976e53',identifier,'上鋪床架',stroke=EDGE,width=.9,
           data_kind='loft-bed',data_bed=number)
    a.rect('裝飾',58,78,186,301,'#bd916c',identifier+'-deck','空床板')
    a.rect('裝飾',62,82,178,293,'#c69d76',identifier+'-deck-inset')
    for y in range(98,375,28):
        a.line('裝飾',64,y,238,y,'#ad825f',.65)
    for x,y,w,h in [(52,72,198,7),(52,378,198,7),(52,72,6,313)]:
        a.rect('裝飾',x,y,w,h,'#a77b5b')
    a.rect('裝飾',237,91,5,271,'#e5e5d7',identifier+'-guardrail','白色床邊護欄',stroke='#8e9c91',width=.5)
    for y in (86,176,272,363):
        a.rect('裝飾',234,y,12,5,'#d7ddd1')
        a.rect('裝飾',236,y,8,1.5,'#6a7e74')
    a.rect('裝飾',242,76,6,16,'#eef0e3')
    a.rect('裝飾',242,365,6,16,'#eef0e3')

    a.rect('牆面',250,72,30,80,'#946e52',identifier+'-wardrobe','衣櫃',stroke=EDGE,width=.8,
           data_kind='wardrobe')
    a.rect('裝飾',252,74,26,76,'#b38964')
    a.line('裝飾',266,76,266,148,'#9c7254',.6)
    a.rect('裝飾',270,105,2,14,'#dce1d3',identifier+'-closet-handle')
    a.rect('牆面',250,152,30,58,'#8e674b',identifier+'-shelf','桌上木書架',stroke=EDGE,width=.7,
           data_kind='study-shelf')
    a.rect('裝飾',253,155,24,52,'#ad805c')
    for y in (171,189):
        a.line('裝飾',253,y,277,y,'#d0a578',2)
    a.line('裝飾',265,155,265,207,'#d0a578',1.5)

    a.rect('牆面',250,210,30,140,'#9d7455',identifier+'-desk','下層書桌',stroke=EDGE,width=.8,
           data_kind='study-desk',data_under_bed=number)
    a.rect('裝飾',252,212,26,136,'#c7956e',identifier+'-desktop')
    a.line('裝飾',276,214,276,346,'#e0b389',1)
    a.add('裝飾','circle',identifier=identifier+'-cable-hole',cx=256,cy=223,r=1.8,fill='#5e6456')
    a.rect('牆面',250,350,30,35,'#b8b9a2',identifier+'-drawers','桌下抽屜櫃',stroke=EDGE,width=.7,
           data_kind='drawer-pedestal')
    for y in (352,363,374):
        a.rect('裝飾',252,y,26,9,'#d5d1b8',stroke='#9da48f',width=.4)
        a.rect('裝飾',262,y+3,8,2,'#9c9f85')

    a.rect('牆面',289,259,20,22,'#718b7c',identifier+'-chair','書桌椅',stroke=EDGE,width=.7,
           data_kind='study-chair',data_facing='right' if right else 'left')
    a.rect('裝飾',291,261,16,18,'#9fb39c')
    a.rect('牆面',308,257,4,26,'#668674',identifier+'-chair-back','椅背',stroke=EDGE,width=.5)
    a.rect('裝飾',309,259,1.5,22,'#91a990')
    for y in (256,282):
        a.line('裝飾',289,y,313,y,'#e0e2d5',1.5)
        a.rect('裝飾',311,y-1,3,2,'#4e6158')

    tx,ty=680 if right else 0,840 if lower else 0
    sx,sy=-1 if right else 1,-1 if lower else 1
    for name,layer in a.layers.items():
        parts=list(layer)[before[name]:]
        if not parts:
            continue
        group=a.add(name,'g',identifier=identifier+'-layer-'+str(list(a.layers).index(name)),
                    name=f'床位{number}床桌櫃組',transform=f'translate({tx},{ty}) scale({sx},{sy})')
        for part in parts:
            layer.remove(part)
            group.append(part)

    def point(x,y):
        return tx+sx*x,ty+sy*y

    for name,x,y in [('上鋪床架',150,220),('衣櫃',265,110),('書架',265,180),
                     ('書桌',265,275),('抽屜櫃',265,367),('椅子',299,270)]:
        a.blocked(f'床位{number}'+name,*point(x,y))
    for name,x,y in [('書桌前',286,240),('椅子後方',321,270),('衣櫃前',291,115)]:
        a.walk(f'床位{number}'+name,*point(x,y))
    a.label(f'床位{number}',*point(145,227),10)
    a.inventory['loft_beds']+=1
    a.inventory['study_desks']+=1
    a.inventory['study_chairs']+=1
    a.inventory['wardrobes']+=1
    a.inventory['drawer_pedestals']+=1


def ladder(a,right=False):
    identifier=SLUG+('-right-ladder' if right else '-left-ladder')
    x=400 if right else 52
    a.rect('牆面',x,385,228,70,'#98795b',identifier,'床位爬梯區',stroke=EDGE,width=.8,
           data_kind='bed-ladder')
    a.rect('裝飾',x+3,388,222,64,'#b38d67')
    for offset in range(14,223,23):
        a.rect('裝飾',x+offset,396,7,48,'#d3af81',identifier+f'-rung-{offset}','木梯踏階')
        a.line('裝飾',x+offset+6,397,x+offset+6,443,'#886b51',1)
    for y in (392,446):
        a.line('裝飾',x+6,y,x+221,y,'#e3e5d8',2)
        a.line('裝飾',x+6,y+2,x+221,y+2,'#86998c',.6)
    a.label('爬梯',x+114,420,8)
    a.blocked('右側爬梯' if right else '左側爬梯',x+114,420)
    a.walk('右側爬梯前' if right else '左側爬梯前',390 if right else 290,420)
    a.inventory['bed_ladders']+=1


def build():
    a=LibraryArt(SLUG,'國立清華大學禮齋｜103室',680,820)
    a.root.find(f'{{{SVG}}}desc').text=(
        '依使用者提供的103四人房照片與鉛筆圖製作，門口在上方，四組床桌櫃左右及前後對稱。'
        '房內只有中央直向走道；中段橫向兩組為實體爬梯，不能當成通道。'
        '上鋪以空木床板、白色護欄示意，下層桌面投影在靠走道一側，以同時呈現上下床桌，'
        '並保留衣櫃、書架、桌下抽屜櫃與座椅。沒有新增寢具、電腦或私人用品。'
        '沿用鉛筆圖方向，採遊戲比例而非實測。房間只有上方門口一個103互動點。')
    outline=[(50,70),(312,70),(312,36),(368,36),(368,70),(630,70),(630,770),(50,770)]
    a.polygon('地板',outline,'#b8bdb1',SLUG+'-floor','103房間磨石子地坪')
    for x in range(66,630,32):
        a.line('地板',x,71,x,769,'#9fa79b',.5)
    for y in range(98,770,32):
        a.line('地板',51,y,629,y,'#9fa79b',.5)
    # Deterministic, low-contrast terrazzo chips, below all furniture layers.
    for row,y in enumerate(range(80,768,20)):
        for column,x in enumerate(range(58,627,20)):
            dx=(column*7+row*3)%11
            dy=(row*7+column*5)%9
            a.rect('地板',x+dx,y+dy,1.4,.9,('#e0e1d1','#89978a','#ccd1c1')[(row+column)%3])
    for name,first,last in [
        ('north-west',(50,70),(312,70)),('north-east',(368,70),(630,70)),
        ('west',(50,70),(50,770)),('east',(630,70),(630,770)),
        ('south',(50,770),(630,770)),('landing-north',(312,36),(368,36)),
        ('landing-west',(312,36),(312,70)),('landing-east',(368,36),(368,70))]:
        a.wall(*first,*last,SLUG+'-wall-'+name)
    a.door(340,70,56)
    for number,right,lower in [(1,False,False),(2,True,False),(3,False,True),(4,True,True)]:
        bed_unit(a,number,right,lower)
    ladder(a)
    ladder(a,True)
    a.rect('裝飾',308,764,64,5,'#567f7f',SLUG+'-window','窗框')
    for x in (310,341):
        a.rect('裝飾',x,765,28,3,'#adc6bf')
    a.label('103室',340,421,10,kind='area')
    for name,x,y in [('門口平台',340,50),('門內',340,93),('中央走道北段',340,180),
                     ('中央走道上半',340,285),('爬梯之間的直向走道',340,420),
                     ('中央走道下半',340,560),('中央走道南段',340,700),('窗前',340,752)]:
        a.walk(name,x,y)
    for name,x,y in [('西側外牆',50,420),('東側外牆',630,420),('南側外牆',340,770),
                     ('門邊北牆',290,70),('室外空白',20,420)]:
        a.blocked(name,x,y)
    a.add('互動點','circle',SLUG+'-return','103',cx=340,cy=89,r=4,fill='#fcffa9')
    a.inventory['bedrooms']=1
    a.inventory['room_entrances']=1
    cases=a.cases((340,93))
    cases.update(radius=2,no_checkpoints=False,required_checkpoint_names=['103'])
    cases['route_groups'][0]['name']='103門口沿直向走道到四組床桌櫃'
    cases['blocked_probes']=[
        {'name':'左側橫向爬梯不是走道','start':[290,420],'direction':[-1,0],'seconds':1,'max_displacement':9},
        {'name':'右側橫向爬梯不是走道','start':[390,420],'direction':[1,0],'seconds':1,'max_displacement':9},
        {'name':'書桌椅不可穿越','start':[321,270],'direction':[-1,0],'seconds':1,'max_displacement':8}]
    cases['closeups']=[{'name':'上床下桌與衣櫃','center':[211,222],'zoom':2.8,'size':[1100,1050]},
                       {'name':'爬梯與中央直向走道','center':[340,420],'zoom':2.3,'size':[1400,650]}]
    return a,cases
