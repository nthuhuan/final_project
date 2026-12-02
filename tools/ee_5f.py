"""5F from 20261118_115004.jpg; open lounge, archive rooms and extended 504."""
from ee_art import Plan


def build():
    t = Plan(5)
    t.footprint(west=275,east=975,west_bottom=540,
                notches=((540,585),(530,585),(530,467),(540,467),(540,340)))
    t.room(275,55,80,285,'平台','right',200,gap=28,color='#dde3d3',key='upper-platform',sealed=False)
    t.row([355,418,480,545,610,675],55,120,
          ['537\n研究室','538','539\n研究室','540','541\n研究室'],'bottom')
    # The lounge opens directly into the corridor; no invented door or front wall.
    t.a.rect('地板',675,55,125,120,'#e0e6d8',name='開放休息室')
    t.text('休息室',737,105,11)
    t.walk('上翼休息室',737,115)
    t.walk('休息室開放入口',737,180)
    t.row([800,844,888,932,975],55,120,
          ['543\n研究室','544\n研究室','545\n研究室','546\n研究室'],'bottom')
    t.row([355,418,480],225,115,['536\n研究室','535\n研究室'],'top')
    t.stairs(480,225,60,115,'top',510,key='upper-west-stairs')
    t.room(540,225,140,55,'534\n儲藏室','top',565,gap=24)
    t.polyroom([(540,280),(680,280),(680,420),(540,420)],
               '533\n研究室',{1:[(680,350,22)]},(610,350))
    t.room(540,420,140,47,'532\n研究室','right',452)
    t.room(530,467,150,41,'531\n研究室','right',486)
    t.room(530,508,150,41,'530\n研究室','right',528)
    t.room(530,549,150,36,'524B','right',567,gap=16)
    t.room(540,585,140,60,'524','right',615)
    t.room(540,645,140,55,'523','right',685)
    t.room(540,700,140,55,'522\n助理室','right',720)
    t.row([730,850,892,934,975],225,115,
          ['550\n會議室','549\n研究室','548\n研究室','547\n研究室'],'top')
    t.core(mechanical='502')
    t.stairs(100,755,50,120,'bottom',125,key='lower-west-stairs')
    t.row([150,210,270,385,445,505,595,680],755,120,
          ['518A','518B','519A','520A','520B','521\n檔案室','521B\n檔案室'],'bottom')
    t.room(730,755,180,120,'503\n實驗室','bottom',760,gap=24)
    # 504 occupies the eastern end of the corridor, with a side entrance and landing.
    t.polyroom([(910,755),(1010,755),(1010,925),(910,925)],'504\n實驗室',
               {1:[(1010,900,22)],3:[(910,900,24)]},(960,820))
    t.row([100,160,220,280,340,400,460,520,580,640,700,760,870],925,130,
          ['517','516\n研究室','515','514\n研究室','513','512\n研究室','511',
           '510\n研究室','509','508\n研究室','507','506\n實驗室'],'top')
    t.room(870,925,140,130,'505\n實驗室','top',888,gap=24)
    # 504 spans across the east end of the lower hall, isolating the semicircular landing behind it.
    t.a.walk_points[:] = [item for item in t.a.walk_points if item['name'] != '下翼東端平台']
    return t.finish()
