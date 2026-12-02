"""3F from 20261118_114915.jpg; 328 extends across the upper corridor end."""
from ee_art import Plan


def build():
    t = Plan(3)
    t.footprint(west=295,east=990,west_bottom=540,
                notches=((540,605),(530,605),(530,468),(540,468),(540,340)),
                round_west=False,round_lower_west=False,
                round_east=False,round_lower_east=False)
    t.room(295,55,45,285,'','right',200,gap=26,color='#dde3d3',key='upper-west-bay',sealed=False)
    t.room(340,55,115,120,'325','bottom',360,gap=22)
    t.room(455,55,225,120,'326\n個人電腦室','bottom',652,gap=28)
    t.a.rect('地板',680,55,91,120,'#e0e6d8',name='開放休息室')
    t.text('休息室',725,105,11)
    t.walk('上翼休息室',725,115)
    t.walk('休息室開放入口',725,180)
    t.polyroom([(771,55),(990,55),(990,225),(771,225)],'328',
               {2:[(790,225,22),(965,225,18)],3:[(771,200,24)]},(880,135))
    # 323 and 324 share the outline shown in the photo; there is no dividing wall.
    t.polyroom([(340,225),(480,225),(480,340),(340,340)],'',
               {0:[(360,225,20),(461,225,20)]},key='shared-323-324')
    t.text('324',370,273)
    t.text('323',452,273)
    t.stairs(480,225,60,115,'top',510,key='upper-west-stairs')
    t.room(540,225,140,115,'儲藏室','top',562,gap=24)
    t.room(730,225,42,115,'','left',282,key='unnumbered-upper-east-a')
    t.room(772,225,173,115,'工作站','top',790,gap=22)
    t.room(945,225,45,115,'','top',965,gap=18,key='unnumbered-upper-east-b')
    t.room(540,340,140,42,'夢工廠','right',362)
    t.room(540,382,140,42,'3211','right',404)
    t.room(540,424,140,44,'3202','right',444)
    t.room(530,468,150,42,'3201','right',490)
    t.room(530,510,150,40,'','right',530,key='unnumbered-central-room')
    t.room(530,550,150,55,'313C','right',578,gap=22)
    t.room(540,605,140,75,'313B','right',645,gap=22)
    t.room(540,680,140,75,'313A','right',718,gap=24)
    t.core(first='女洗手間',mechanical='302')
    t.stairs(100,755,50,120,'bottom',125,key='lower-west-stairs')
    t.row([150,210,270,530,680],755,120,
          ['309\n研究室','310\n研究室','311','312\n電子庫房'],'bottom')
    t.room(730,755,280,120,'303','bottom',755,gap=24)
    t.row([100,155,210,270,330,600,810,1010],925,130,
          ['308C','308B','308A','307','306\n實驗室','305\n實驗室','304'],'top')
    # 328 extends across the east end of the upper corridor.
    t.a.walk_points[:] = [item for item in t.a.walk_points if item['name'] != '上翼東端空間']
    return t.finish()
