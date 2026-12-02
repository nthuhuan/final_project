"""4F from 20261118_114939.jpg; office suites, equipment and classroom wing."""
from ee_art import Plan


def build():
    t = Plan(4)
    t.footprint(west=190,east=945,west_bottom=540,
                notches=((540,590),(525,590),(525,467),(540,467),(540,340)),
                round_west=False,round_lower_west=False)
    t.room(190,55,130,285,'平台','right',200,gap=28,color='#dde3d3',key='upper-platform',sealed=False)
    t.polyroom([(320,55),(390,55),(390,340),(359,340),(359,290),(320,290)],
               '休息室',{1:[(390,200,28)],5:[(320,200,28)]},
               (355,195),color='#e0e6d8',sealed=False)
    t.room(320,290,39,50,'茶水間','top',340,gap=16)
    t.row([390,445,500],55,120,['436',''],'bottom')
    t.room(500,55,180,120,'438\nAI 創新研究中心\n專案計畫推動辦公室','bottom',650,gap=24)
    t.a.rect('地板',680,55,111,120,'#e0e6d8',name='開放休息室')
    t.text('休息室',735,105,11)
    t.walk('北側開放休息室',735,115)
    t.walk('北側休息室開口',735,180)
    t.row([791,829,867,906,945],55,120,
          ['440\n研究室','441\n研究室','442\n研究室','443\n研究室'],'bottom')
    t.row([390,438,480],225,115,['影印室','研究室'],'top')
    t.stairs(480,225,60,115,'top',510,key='upper-west-stairs')
    t.room(540,225,140,115,'432\n器材室','top',562,gap=24)
    t.row([730,865,905,945],225,115,['446\n會議室','445','444\n研究室'],'top')
    t.room(540,340,140,80,'431\n教室','right',357,gap=22)
    t.room(540,420,140,47,'430','right',448)
    t.room(525,467,155,43,'教室','right',490)
    t.room(525,510,155,80,'','right',570,key='unnumbered-classroom')
    t.polyroom([(540,590),(680,590),(680,755),(540,755)],'419\n教師休息室',
               {1:[(680,732,24)],2:[(565,755,18)]},(610,672))
    t.core(first='女洗手間',mechanical='402')
    t.stairs(100,755,50,120,'bottom',125,key='lower-west-stairs')
    t.row([150,200,260,325,390,455,515],755,120,
          ['412A','412B','413\n影印室','415\n辦公室','416','417\n辦公室'],'bottom')
    t.polyroom([(515,755),(595,755),(595,805),(515,805)],'茶水間',
               {0:[(565,755,18)],1:[(595,780,18)]})
    t.polyroom([(595,755),(680,755),(680,805),(595,805)],'',
               {1:[(680,780,22)],3:[(595,780,18)]},key='tea-vestibule')
    t.room(515,805,130,70,'418\n檔案室','bottom',620,gap=22)
    t.room(645,805,35,70,'','bottom',662,gap=16,key='unnumbered-store')
    t.room(730,755,50,120,'403\n儲藏室','bottom',750)
    t.room(780,755,50,120,'','bottom',804,key='unnumbered-east-a')
    t.room(830,755,180,120,'','bottom',910,gap=24,key='unnumbered-east-b')
    t.row([100,220,550,610,680,850,1010],925,130,
          ['411\n討論室','410\n會議室','409','408','407\n電機系辦公室','406\n工作站'],'top')
    return t.finish()
