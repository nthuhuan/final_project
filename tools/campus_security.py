"""Four office workstations from the user's campus-security sketch."""
from indoor_art import EDGE, SVG
from library_art import LibraryArt

SLUG = 'campus-security-1f'


def workstation(a, number, mirror_x=False, lower_row=False):
    """Mirror one L desk and working chair into the sketch's four quadrants."""
    identifier = f'{SLUG}-station-{number}'
    before = {name: len(layer) for name, layer in a.layers.items()}
    a.rect('牆面',84,108,150,4,'#8b9d90',identifier+'-divider','辦公桌低隔板',
           stroke=EDGE,width=.6,data_kind='desk-divider')
    desk = [(86,112),(232,112),(232,180),(212,180),(212,134),(86,134)]
    a.polygon('牆面',desk,'#97876b',identifier+'-desk',f'辦公桌{number}（L形）',EDGE,.8).set('data-kind','office-desk')
    a.polygon('裝飾',[(87.5,113.5),(230.5,113.5),(230.5,178.5),
                     (213.5,178.5),(213.5,132.5),(87.5,132.5)],'#d4bd92',identifier+'-desktop')
    a.line('裝飾',89,131,210,131,'#b49c73',.6)
    a.line('裝飾',214,136,214,177,'#b49c73',.6)

    # Screen, keyboard, telephone, paper tray, pen cup and a charging radio.
    a.rect('裝飾',137,117,32,10,'#52665f',identifier+'-monitor-frame','電腦螢幕')
    a.rect('裝飾',139,118,28,7,'#83a99a',identifier+'-monitor-screen')
    a.line('裝飾',141,120,163,120,'#c8ddd0',.6)
    a.rect('裝飾',149,127,8,2,'#667a70',identifier+'-monitor-stand')
    a.rect('裝飾',136,129,33,4,'#b3bdb0',identifier+'-keyboard','鍵盤')
    for x in range(140,168,5):
        a.line('裝飾',x,130,x,132,'#7c8f82',.45)
    a.rect('裝飾',176,128,4,5,'#b3bdb0',identifier+'-mouse')
    a.rect('裝飾',187,119,16,10,'#7c8b80',identifier+'-telephone','電話')
    a.rect('裝飾',189,120,3,8,'#485f55',identifier+'-handset')
    a.rect('裝飾',194,121,6,3,'#b6c6b5',identifier+'-telephone-display')
    a.rect('裝飾',95,117,17,13,'#a69473',identifier+'-paper-tray','文件盤')
    a.rect('裝飾',97,118,13,10,'#eee7d5',identifier+'-documents')
    for y in (121,124,127):
        a.line('裝飾',99,y,108,y,'#b7b9a3',.45)
    a.rect('裝飾',215,144,13,19,'#a69473',identifier+'-return-tray')
    a.rect('裝飾',217,146,9,14,'#e7dfc9',identifier+'-return-paper')
    a.rect('裝飾',216,169,10,7,'#4c6258',identifier+'-radio','充電中的無線電')
    a.line('裝飾',219,169,219,165,'#3f5149',.8)
    a.rect('裝飾',219,170,4,2,'#a8bba7')
    a.add('裝飾','circle',identifier=identifier+'-pen-cup',cx=121,cy=122,r=3,fill='#82968a')
    a.line('裝飾',120,122,119,117,'#c2a96b',.7)
    a.line('裝飾',122,122,123,117,'#637a89',.7)

    a.add('裝飾','circle',identifier=identifier+'-chair-base',cx=150,cy=163,r=12,
          fill='#9ca89a',stroke='#7c8b7f',stroke_width=.5)
    a.rect('牆面',139,149,22,22,'#7b8d80',identifier+'-chair',f'辦公座椅{number}',
           stroke=EDGE,width=.7,data_kind='office-chair',data_facing='north' if lower_row else 'south')
    a.rect('裝飾',141,151,18,17,'#b5c2ad',identifier+'-chair-cushion')
    a.rect('牆面',137,169,26,5,'#6e8377',identifier+'-chair-back','椅背',stroke=EDGE,width=.5)
    a.rect('裝飾',139,170,22,2,'#9daf9a')

    # The corrected sketch places the upper desks' horizontal runs below
    # their chairs, and the lower desks' runs above their chairs. Returns
    # stay alongside the central vertical aisle in all four quadrants.
    tx,ty = 600 if mirror_x else 0,124 if lower_row else 306
    sx,sy = -1 if mirror_x else 1,1 if lower_row else -1
    for name,layer in a.layers.items():
        parts = list(layer)[before[name]:]
        if not parts:
            continue
        group = a.add(name,'g',identifier=identifier+'-'+str(list(a.layers).index(name)),
                      name=f'辦公桌區{number}',transform=f'translate({tx},{ty}) scale({sx},{sy})')
        for part in parts:
            layer.remove(part)
            group.append(part)

    def point(x,y):
        return tx+x*sx,ty+y*sy

    for name,x,y in [('桌面',150,123),('桌側延伸',222,155),('座椅',150,160)]:
        a.blocked(f'辦公桌區{number}'+name,*point(x,y))
    for name,x,y in [('中央走道側',247,152),('桌前',183,144),('座椅後方',150,191),('桌側內部',188,160)]:
        a.walk(f'辦公桌區{number}'+name,*point(x,y))
    a.label(f'辦公桌{number}',*point(152,198),7)
    a.inventory['office_desks'] += 1
    a.inventory['office_chairs'] += 1
    a.inventory['computers'] += 1
    a.inventory['telephones'] += 1


def cabinet(a,x,y,w,h,identifier):
    a.rect('牆面',x,y,w,h,'#7c8c80',identifier,'文件櫃',stroke=EDGE,width=.8,data_kind='filing-cabinet')
    a.rect('裝飾',x+1.5,y+1.5,w-3,h-3,'#b9c3b0',identifier+'-front')
    for n in range(2):
        left=x+2+n*(w-4)/2
        a.rect('裝飾',left+1,y+4,(w-10)/2,h-8,'#cbd0bc',identifier+f'-door-{n}',stroke='#91a18e',width=.5)
        a.rect('裝飾',left+w/4-4,y+h/2-1,8,2,'#7c8d7d')
        a.rect('裝飾',left+w/4-5,y+5,10,3,'#e4e1ce')
    a.blocked(identifier,x+w/2,y+h/2)
    a.walk(identifier+'前',x+w/2,y+h+9 if y<100 else y-10)
    a.inventory['filing_cabinets'] += 1


def build():
    a = LibraryArt(SLUG,'國立清華大學｜駐警隊',600,430)
    a.root.find(f'{{{SVG}}}desc').text = (
        '依使用者手繪草圖整理：上方單一入口，中央走道兩旁配置四個辦公桌區，方向不旋轉。'
        '依修正草圖，上排橫桌面位於桌區下緣、下排位於上緣，直桌面均靠中央縱向走道。'
        '四張L形桌、辦公椅、電腦、電話，以及文件櫃、印表機、飲水機、公告板等設備為授權補繪，'
        '不是已確認的實際室內陳設；不設等候椅。採遊戲比例，非實測。互動點圖層留空，尚未接入遊戲。')
    outline=[(40,64),(278,64),(278,36),(322,36),(322,64),(560,64),(560,390),(40,390)]
    a.polygon('地板',outline,'#e9e5dc',SLUG+'-floor','駐警隊地板')
    a.tiles(outline,16)
    for name,start,end in [
        ('north-west',(40,64),(278,64)),('north-east',(322,64),(560,64)),
        ('west',(40,64),(40,390)),('east',(560,64),(560,390)),
        ('south',(40,390),(560,390)),('landing-north',(278,36),(322,36)),
        ('landing-west',(278,36),(278,64)),('landing-east',(322,36),(322,64))]:
        a.wall(*start,*end,SLUG+'-wall-'+name)
    a.door(300,64,44)
    a.label('出入口',300,88,8)
    for number,mx,my in [(1,False,False),(2,True,False),(3,False,True),(4,True,True)]:
        workstation(a,number,mx,my)

    cabinet(a,50,70,66,22,SLUG+'-north-filing-cabinet')
    cabinet(a,65,354,92,22,SLUG+'-south-filing-cabinet')
    a.label('文件櫃',111,383,6)
    a.rect('牆面',190,350,68,28,'#93846b',SLUG+'-printer-table','印表機工作台',stroke=EDGE,width=.8)
    a.rect('裝飾',191.5,351.5,65,25,'#cdb995')
    a.rect('裝飾',202,355,31,18,'#809387',SLUG+'-printer','印表機',stroke=EDGE,width=.6,data_kind='printer')
    a.rect('裝飾',205,356,25,8,'#c8d0bc')
    a.rect('裝飾',210,352,17,8,'#efe9d8',SLUG+'-printer-paper')
    a.rect('裝飾',207,367,22,4,'#51695c')
    a.rect('裝飾',237,356,16,15,'#aa9a7a',SLUG+'-paper-stack','影印紙')
    for y in (358,362,366):
        a.line('裝飾',239,y,251,y,'#e6dfca',1)
    a.label('印表機',224,385,6)
    a.blocked('印表機工作台',224,363)
    a.walk('印表機前',224,337)
    a.inventory['printers'] = 1

    a.rect('牆面',525,350,18,28,'#8c9e92',SLUG+'-water-dispenser','飲水機',stroke=EDGE,width=.7,data_kind='water-dispenser')
    a.rect('裝飾',527,352,14,24,'#d1d6c5')
    a.rect('裝飾',529,353,10,9,'#92b1b0')
    a.rect('裝飾',529,365,10,6,'#708c80')
    a.line('裝飾',531,364,531,368,'#ad7767',.8)
    a.line('裝飾',537,364,537,368,'#687e9a',.8)
    a.blocked('飲水機',534,364)
    a.walk('飲水機前',514,363)
    a.inventory['water_dispensers'] = 1

    a.rect('牆面',550,172,6,72,'#947d60',SLUG+'-noticeboard','勤務公告板',stroke=EDGE,width=.5)
    a.rect('裝飾',551,174,4,68,'#bdab83')
    for y in (181,201,221):
        a.rect('裝飾',551,y,3,13,'#ece5cf')
    a.label('勤務公告',536,210,6,anchor='end')
    a.blocked('勤務公告板',553,210)
    a.walk('勤務公告板前',540,210)
    a.inventory['noticeboards'] = 1
    a.add('裝飾','circle',identifier=SLUG+'-clock',name='掛鐘',cx=245,cy=77,r=6,
          fill='#eee7d4',stroke=EDGE,stroke_width=.8)
    a.line('裝飾',245,77,245,73,EDGE,.7)
    a.line('裝飾',245,77,248,78,EDGE,.7)
    a.rect('裝飾',332,69,7,15,'#b87b6d',SLUG+'-extinguisher','滅火器')
    a.rect('裝飾',334,72,3,5,'#e8d8b6')
    a.label('駐警隊',300,364,12,kind='area')
    for name,x,y in [('入口平台',300,49),('入口內',300,105),('中央上段',300,160),
                     ('中央交會處',300,222),('左側橫向通路',80,222),('右側橫向通路',520,222),
                     ('中央下段',300,282),('南側通路',300,341),('文件櫃東側',171,365),
                     ('西側通路',57,260),('東側通路',540,280),('南側右通路',450,340)]:
        a.walk(name,x,y)
    for name,x,y in [('西側外牆',40,220),('東側外牆',560,270),('南側外牆',300,390),
                     ('入口左上牆',260,64),('室外空白',20,222)]:
        a.blocked(name,x,y)
    cases=a.cases((300,105))
    cases['radius']=2
    cases['route_groups'][0]['name']='上方入口到四個桌區及共用設備'
    cases['blocked_probes']=[
        {'name':'左上L桌不可穿越','start':[247,155],'direction':[-1,0],'seconds':1,'max_displacement':13},
        {'name':'右下L桌不可穿越','start':[353,271],'direction':[1,0],'seconds':1,'max_displacement':13},
        {'name':'辦公椅不可穿越','start':[176,145],'direction':[-1,0],'seconds':1,'max_displacement':13},
        {'name':'外牆不可穿越','start':[548,270],'direction':[1,0],'seconds':1,'max_displacement':10}]
    cases['closeups']=[{'name':'四個L形辦公桌區','center':[300,214],'zoom':2.7,'size':[1450,1030]},
                       {'name':'辦公桌設備','center':[157,148],'zoom':5,'size':[1050,780]}]
    return a,cases
