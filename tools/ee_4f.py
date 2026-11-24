"""4F from 20261118_114939.jpg; office suites, equipment and classroom wing."""
from ee_art import Plan


def build():
    t = Plan(4)
    t.footprint(west=105,east=845,west_bottom=455,
                notches=((455,620),(440,620),(440,492),(455,492),(455,360)),
                round_west=False,round_lower_west=False)
    t.room(105,70,130,290,'平台','right',215,gap=28,color='#dde3d3',key='upper-platform',sealed=False)
    t.polyroom([(235,70),(305,70),(305,360),(274,360),(274,310),(235,310)],
               '休息室',{1:[(305,215,28)],5:[(235,215,28)]},
               (270,210),color='#e0e6d8',sealed=False)
    t.room(235,310,39,50,'茶水間','top',255,gap=16)
    t.row([305,356,407],70,120,['436',''],'bottom')
    t.room(407,70,173,120,'438\nAI 創新研究中心\n專案計畫推動辦公室','bottom',550,gap=24)
    t.a.rect('地板',580,70,111,120,'#e0e6d8',name='開放休息室')
    t.text('休息室',635,120,11)
    t.walk('北側開放休息室',635,130)
    t.walk('北側休息室開口',635,195)
    t.row([691,729,767,806,845],70,120,
          ['440\n研究室','441\n研究室','442\n研究室','443\n研究室'],'bottom')
    t.row([305,353,395],240,120,['影印室','研究室'],'top')
    t.stairs(395,240,60,120,'top',415,key='upper-west-stairs')
    t.room(455,240,125,120,'432\n器材室','top',476,gap=24)
    t.row([630,765,805,845],240,120,['446\n會議室','445','444\n研究室'],'top')
    t.room(455,360,125,85,'431\n教室','right',377,gap=22)
    t.room(455,445,125,47,'430','right',476)
    t.room(440,492,140,43,'教室','right',515)
    t.room(440,535,140,85,'','right',600,key='unnumbered-classroom')
    t.polyroom([(455,620),(580,620),(580,800),(455,800)],'419\n教師休息室',
               {1:[(580,777,24)],2:[(480,800,18)]},(518,712))
    t.core(first='女洗手間',mechanical='402')
    t.stairs(85,800,45,140,'bottom',108,key='lower-west-stairs')
    t.row([130,171,222,276,330,385,435],800,140,
          ['412A','412B','413\n影印室','415\n辦公室','416','417\n辦公室'],'bottom')
    t.polyroom([(435,800),(505,800),(505,860),(435,860)],'茶水間',
               {0:[(480,800,18)],1:[(505,830,18)]})
    t.polyroom([(505,800),(580,800),(580,860),(505,860)],'',
               {1:[(580,830,22)],3:[(505,830,18)]},key='tea-vestibule')
    t.room(435,860,115,80,'418\n檔案室','bottom',530,gap=22)
    t.room(550,860,30,80,'','bottom',566,gap=16,key='unnumbered-store')
    t.room(630,800,50,140,'403\n儲藏室','bottom',650)
    t.room(680,800,50,140,'','bottom',704,key='unnumbered-east-a')
    t.room(730,800,180,140,'','bottom',810,gap=24,key='unnumbered-east-b')
    t.row([85,190,470,520,580,750,910],990,130,
          ['411\n討論室','410\n會議室','409','408','407\n電機系辦公室','406\n工作站'],'top')
    return t.finish()
