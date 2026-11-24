"""5F from 20261118_115004.jpg; open lounge, archive rooms and extended 504."""
from ee_art import Plan


def build():
    t = Plan(5)
    t.footprint(west=190,east=875,west_bottom=450,
                notches=((450,615),(440,615),(440,492),(450,492),(450,360)))
    t.room(190,70,80,290,'平台','right',215,gap=28,color='#dde3d3',key='upper-platform',sealed=False)
    t.row([270,323,375,438,501,575],70,120,
          ['537\n研究室','538','539\n研究室','540','541\n研究室'],'bottom')
    # The lounge opens directly into the corridor; no invented door or front wall.
    t.a.rect('地板',575,70,125,120,'#e0e6d8',name='開放休息室')
    t.text('休息室',637,120,11)
    t.walk('上翼休息室',637,130)
    t.walk('休息室開放入口',637,195)
    t.row([700,744,788,832,875],70,120,
          ['543\n研究室','544\n研究室','545\n研究室','546\n研究室'],'bottom')
    t.row([270,323,370],240,120,['536\n研究室','535\n研究室'],'top')
    t.stairs(370,240,65,120,'top',395,key='upper-west-stairs')
    t.room(435,240,145,60,'534\n儲藏室','top',460,gap=24)
    t.polyroom([(435,300),(580,300),(580,445),(450,445),(450,360),(435,360)],
               '533\n研究室',{1:[(580,371,22)]},(515,389))
    t.room(450,445,130,47,'532\n研究室','right',477)
    t.room(440,492,140,43,'531\n研究室','right',509)
    t.room(440,535,140,43,'530\n研究室','right',553)
    t.room(440,578,140,37,'524B','right',597,gap=16)
    t.room(450,615,130,65,'524','right',644)
    t.room(450,680,130,60,'523','right',724)
    t.room(450,740,130,60,'522\n助理室','right',757)
    t.row([630,750,792,834,875],240,120,
          ['550\n會議室','549\n研究室','548\n研究室','547\n研究室'],'top')
    t.core(mechanical='502')
    t.stairs(85,800,50,140,'bottom',116,key='lower-west-stairs')
    t.row([135,185,235,335,385,435,510,580],800,140,
          ['518A','518B','519A','520A','520B','521\n檔案室','521B\n檔案室'],'bottom')
    t.room(630,800,180,140,'503\n實驗室','bottom',660,gap=24)
    # 504 occupies the eastern end of the corridor, with a side entrance and landing.
    t.polyroom([(810,800),(910,800),(910,990),(810,990)],'504\n實驗室',
               {1:[(910,965,22)],3:[(810,965,24)]},(860,870))
    t.row([85,135,185,235,285,335,385,435,485,535,585,635,770],990,130,
          ['517','516\n研究室','515','514\n研究室','513','512\n研究室','511',
           '510\n研究室','509','508\n研究室','507','506\n實驗室'],'top')
    t.room(770,990,140,130,'505\n實驗室','top',788,gap=24)
    # 504 spans across the east end of the lower hall, isolating the semicircular landing behind it.
    t.a.walk_points[:] = [item for item in t.a.walk_points if item['name'] != '下翼東端平台']
    return t.finish()
