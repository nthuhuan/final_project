"""3F from 20261118_114915.jpg; 328 extends across the upper corridor end."""
from ee_art import Plan


def build():
    t = Plan(3)
    t.footprint(west=210,east=890,west_bottom=455,
                notches=((455,640),(445,640),(445,493),(455,493),(455,360)),
                round_west=False,round_lower_west=False,
                round_east=False,round_lower_east=False)
    t.room(210,70,45,290,'','right',215,gap=26,color='#dde3d3',key='upper-west-bay',sealed=False)
    t.room(255,70,101,120,'325','bottom',275,gap=22)
    t.room(356,70,224,120,'326\n個人電腦室','bottom',552,gap=28)
    t.a.rect('地板',580,70,91,120,'#e0e6d8',name='開放休息室')
    t.text('休息室',625,120,11)
    t.walk('上翼休息室',625,130)
    t.walk('休息室開放入口',625,195)
    t.polyroom([(671,70),(890,70),(890,240),(671,240)],'328',
               {2:[(690,240,22),(865,240,18)],3:[(671,215,24)]},(780,150))
    # 323 and 324 share the outline shown in the photo; there is no dividing wall.
    t.polyroom([(255,240),(395,240),(395,360),(255,360)],'',
               {0:[(275,240,20),(376,240,20)]},key='shared-323-324')
    t.text('324',285,288)
    t.text('323',367,288)
    t.stairs(395,240,60,120,'top',415,key='upper-west-stairs')
    t.room(455,240,125,120,'儲藏室','top',477,gap=24)
    t.room(630,240,42,120,'','left',300,key='unnumbered-upper-east-a')
    t.room(672,240,173,120,'工作站','top',690,gap=22)
    t.room(845,240,45,120,'','top',865,gap=18,key='unnumbered-upper-east-b')
    t.room(455,360,125,45,'夢工廠','right',385)
    t.room(455,405,125,42,'3211','right',431)
    t.room(455,447,125,46,'3202','right',465)
    t.room(445,493,135,42,'3201','right',515)
    t.room(445,535,135,45,'','right',552,key='unnumbered-central-room')
    t.room(445,580,135,60,'313C','right',610,gap=22)
    t.room(455,640,125,80,'313B','right',687,gap=22)
    t.room(455,720,125,80,'313A','right',759,gap=24)
    t.core(first='女洗手間',mechanical='302')
    t.stairs(85,800,50,140,'bottom',116,key='lower-west-stairs')
    t.row([135,185,235,455,580],800,140,
          ['309\n研究室','310\n研究室','311','312\n電子庫房'],'bottom')
    t.room(630,800,280,140,'303','bottom',655,gap=24)
    t.row([85,135,185,235,285,520,710,910],990,130,
          ['308C','308B','308A','307','306\n實驗室','305\n實驗室','304'],'top')
    # 328 extends across the east end of the upper corridor.
    t.a.walk_points[:] = [item for item in t.a.walk_points if item['name'] != '上翼東端空間']
    return t.finish()
