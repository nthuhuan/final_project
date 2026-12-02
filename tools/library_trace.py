"""Source-coordinate drawing helpers for repaired library plans; no scene links."""
import math

from indoor_art import EDGE, quadratic, arc
from library_art import LibraryArt, rotate
from stair_art import draw_switchback_stairs


class Trace:
    def __init__(self, slug, title, width, height, offset=(0,0)):
        self.a=LibraryArt(slug,title,width,height)
        self.dx,self.dy=offset

    def p(self,x,y):
        return x+self.dx,y+self.dy

    def vertices(self,vertices):
        return [self.p(x,y) for x,y in vertices]

    def polygon(self,layer,vertices,fill,identifier=None,name=None,stroke='none',width=1):
        return self.a.polygon(layer,self.vertices(vertices),fill,identifier,name,stroke,width)

    def rect(self,layer,x,y,w,h,fill,identifier=None,name=None,**kwargs):
        return self.a.rect(layer,*self.p(x,y),w,h,fill,identifier,name,**kwargs)

    def wall(self,x1,y1,x2,y2,identifier=None,width=1.7):
        return self.a.wall(*self.p(x1,y1),*self.p(x2,y2),identifier,width)

    def label(self,text,x,y,size=7,**kwargs):
        self.a.label(text,*self.p(x,y),size,**kwargs)

    def walk(self,name,x,y):
        self.a.walk(name,*self.p(x,y))

    def blocked(self,name,x,y):
        self.a.blocked(name,*self.p(x,y))

    def floor(self,vertices,identifier='library-public-floor'):
        self.a.floor(self.vertices(vertices),identifier)

    def closed(self,vertices,identifier,name='封閉公務區'):
        self.a.sealed_polygon(self.vertices(vertices),identifier,name)

    def block(self,x,y,w,h,identifier,name='封閉公務區'):
        self.a.block(*self.p(x,y),w,h,identifier,name)

    def column(self,x,y,w=11):
        self.a.column(*self.p(x,y),w);self.blocked('結構柱',x,y)

    def shelf(self,x,y,w,h,identifier):
        self.a.shelf(*self.p(x,y),w,h,identifier)

    def rotated_shelf(self,x,y,length,angle,identifier):
        shape=[rotate(point,(x,y),angle) for point in ((-3.5,-length/2),(3.5,-length/2),(3.5,length/2),(-3.5,length/2))]
        self.polygon('牆面',shape,'#9a896b',identifier,'書架',EDGE,.6)
        for offset in range(-round(length/2)+4,round(length/2),5):
            start=rotate((-2.5,offset),(x,y),angle);end=rotate((2.5,offset),(x,y),angle)
            self.a.line('裝飾',*self.p(*start),*self.p(*end),'#d3ba8c',2)
        self.blocked(identifier,x,y)
        self.walk(identifier+'走道',*rotate((11,0),(x,y),angle))
        self.a.inventory['bookcases']+=1

    def desk(self,x,y,identifier,w=26,h=21,angle=0,kind='square'):
        self.a.desk(*self.p(x,y),identifier,w,h,kind,angle)

    def chair(self,x,y,identifier,angle=0,w=7,h=8):
        groups={name:self.a.add(name,'g',identifier=identifier+'-'+str(i),
                                transform=f'translate({self.p(x,y)[0]:g},{self.p(x,y)[1]:g}) rotate({angle:g})')
                for i,name in enumerate(('牆面','裝飾'))}
        self.a.add('牆面','rect',parent=groups['牆面'],identifier=identifier,name='座椅',
                   x=-w/2,y=-h/2,width=w,height=h,fill='#969d85',stroke=EDGE,stroke_width=.45,rx=.7)
        self.a.add('裝飾','rect',parent=groups['裝飾'],x=-w/2+.6,y=-h/2+.6,width=w-1.2,height=h-1.2,fill='#d6caae')
        self.a.add('裝飾','rect',parent=groups['裝飾'],x=-w/2+.6,y=-h/2+.5,width=w-1.2,height=1.4,fill='#a99d80')
        self.blocked(identifier,x,y);self.a.inventory['individual_chairs']+=1

    def round_pod(self,x,y,identifier,radius=6):
        self.a.add('牆面','circle',identifier=identifier,name='小圓桌',cx=self.p(x,y)[0],cy=self.p(x,y)[1],
                   r=radius,fill='#ac9875',stroke=EDGE,stroke_width=.6)
        self.a.add('裝飾','circle',cx=self.p(x,y)[0],cy=self.p(x,y)[1],r=radius-.7,fill='#d9c49d')
        self.blocked(identifier,x,y);self.a.inventory['round_tables']+=1
        for j,angle in enumerate((-90,30,150)):
            dx,dy=math.cos(math.radians(angle))*14,math.sin(math.radians(angle))*14
            self.chair(x+dx,y+dy,identifier+'-seat-'+str(j),angle+90,w=9,h=9)
        self.walk(identifier+'走道',x-21,y)

    def circular_pod(self,x,y,identifier,aisle='north'):
        self.desk(x,y,identifier,w=20,kind='round')
        if aisle=='east':
            self.a.walk_points[-1]['point']=list(self.p(x+25,y))

    def reading_table(self,x,y,identifier,w=34,h=18,angle=0):
        groups={name:self.a.add(name,'g',identifier=identifier+'-'+str(i),
                                transform=f'translate({self.p(x,y)[0]:g},{self.p(x,y)[1]:g}) rotate({angle:g})')
                for i,name in enumerate(('牆面','裝飾'))}
        self.a.add('牆面','rect',parent=groups['牆面'],identifier=identifier,name='閱覽長桌',
                   x=-w/2,y=-h/2,width=w,height=h,fill='#a08f70',stroke=EDGE,stroke_width=.65)
        self.a.add('裝飾','rect',parent=groups['裝飾'],x=-w/2+.7,y=-h/2+.7,width=w-1.4,height=h-1.4,fill='#d6bd90')
        vertical=h>w;length=h if vertical else w;count=max(2,round(length/11))
        for i in range(count):
            pos=-length/2+5+i*(length-10)/(count-1)
            for side in (-1,1):
                seat=(side*(w/2+4),pos) if vertical else (pos,side*(h/2+4))
                sx,sy=rotate(seat,(x,y),angle)
                self.chair(sx,sy,identifier+f'-seat-{i}-{side}',angle+(90 if vertical else 0),w=5.5,h=6)
        front=rotate((0,-h/2-12),(x,y),angle)
        self.walk(identifier+'走道',*front);self.blocked(identifier,x,y)
        self.a.inventory['reading_tables']+=1

    def room(self,x,y,w,h,identifier,title=None,side='bottom',gap=15,position=None,color=None):
        if color:
            self.rect('地板',x+.5,y+.5,w-1,h-1,color)
        if side in ('left','right'):
            edge=x if side=='left' else x+w;other=x+w if side=='left' else x
            at=y+h/2 if position is None else position
            self.wall(x,y,x+w,y);self.wall(x,y+h,x+w,y+h);self.wall(other,y,other,y+h)
            self.wall(edge,y,edge,at-gap/2);self.wall(edge,at+gap/2,edge,y+h)
            self.a.door(*self.p(edge,at),gap,vertical=True,flip=side=='right')
            self.walk(identifier+'門前',edge+(-5 if side=='left' else 5),at)
            self.walk(identifier+'室內',edge+(5 if side=='left' else -5),at)
        else:
            edge=y if side=='top' else y+h;other=y+h if side=='top' else y
            at=x+w/2 if position is None else position
            self.wall(x,y,x,y+h);self.wall(x+w,y,x+w,y+h);self.wall(x,other,x+w,other)
            self.wall(x,edge,at-gap/2,edge);self.wall(at+gap/2,edge,x+w,edge)
            self.a.door(*self.p(at,edge),gap,flip=side=='top')
            self.walk(identifier+'門前',at,edge+(-5 if side=='top' else 5))
            self.walk(identifier+'室內',at,edge+(5 if side=='top' else -5))
        if title:
            self.label(title,x+w/2,y+9,min(6.2,w/5))
        self.a.inventory['rooms']+=1

    def toilet_room(self,x,y,w,h,identifier,title,side='left'):
        self.room(x,y,w,h,identifier,side=side,gap=15,color='#dfe5db')
        self.label(title,x+w/2,y+h-10,5.5)
        for i in range(max(1,min(3,int((h-12)/18)))):
            ty=y+5+i*18
            tx=x+w-15 if side=='left' else x+4
            self.rect('牆面',tx,ty,11,11,'#cdd5c7',name='廁所隔間',stroke=EDGE,width=.5)
            self.rect('裝飾',tx+3,ty+2,5,6,'#f2efe4',rx=1)
            self.blocked(identifier+'隔間',tx+5,ty+5)

    def northwest_toilets(self,x,y,w,h):
        left=w*.43;corridor=13;right=w-left-corridor
        self.toilet_room(x,y,left,h*.61,'nw-men','男洗手間',side='right')
        self.toilet_room(x,y+h*.61,left,h*.39,'nw-accessible','無障礙',side='right')
        self.toilet_room(x+left+corridor,y,right,h,'nw-women','女洗手間')
        self.walk('西北梯廁入口',x+left+corridor/2,y+h+5)

    def _stair_role(self):
        slug = self.a.slug
        if slug.endswith('-1f'):
            return 'bottom'
        if slug.endswith('-6f'):
            return 'top'
        return 'middle'

    def stairs(self,x,y,w,h,identifier,door='bottom',at=None,entry_end='bottom',
               role=None,key=None,entry_depth=24.0,turn_depth=24.0):
        self.room(x,y,w,h,identifier,side=door,gap=24 if door==entry_end else 22,position=at)
        rx, ry = self.p(x, y)
        draw_switchback_stairs(
            self.a, rx, ry, w, h,
            entry_end=entry_end,
            key=identifier if key is None else key,
            role=self._stair_role() if role is None else role,
            through=True,
            identifier=identifier,
            walk_fn=self.a.walk,
            blocked_fn=self.a.blocked,
            entry_depth=entry_depth,
            turn_depth=turn_depth,
        )

    def core(self,lift_x,top,stair_x,bottom,right,identifier='central'):
        self.block(lift_x,top,stair_x-lift_x,54,identifier+'-service','封閉設備間')
        self.a.lift(*self.p(lift_x+7,top+61),stair_x-lift_x-14,49,identifier+'-lift')
        self.blocked(identifier+'電梯井',(lift_x+stair_x)/2,top+85)
        self.walk(identifier+'電梯前',(lift_x+stair_x)/2,bottom-7)
        self.label('電梯',(lift_x+stair_x)/2,bottom-10,5.5)
        self.stairs(stair_x,top,right-stair_x,bottom-top,identifier+'-stairs',door='bottom',entry_end='bottom')

    def south_core(self,x,y,stair_w,corridor,toilet_w,h):
        # Side-entry doorway opens directly into the south 24-unit entry landing.
        self.stairs(x,y,stair_w,h,'southeast-stairs',door='right',at=y+h-12,entry_end='bottom')
        tx=x+stair_w+corridor
        self.toilet_room(tx,y,toilet_w,h*.53,'southeast-men','男洗手間')
        self.toilet_room(tx,y+h*.53,toilet_w,h*.47,'southeast-women','女洗手間')
        self.walk('東南梯廁共用走道',x+stair_w+corridor/2,y+h*.4)
        self.walk('東南梯廁北入口',x+stair_w+corridor/2,y-6)

    def study(self,x,y,w,h,identifier,side='bottom'):
        self.room(x,y,w,h,identifier,side=side,gap=11,color='#dae6e1')
        if side=='top':
            dx,dy=x+w/2-7,y+h-13
        elif side=='left':
            dx,dy=x+w-18,y+h/2-5
        else:
            dx,dy=x+w/2-7,y+5
        self.rect('牆面',dx,dy,14,8,'#b0a183',name='研究小間桌',stroke=EDGE,width=.5)
        self.rect('裝飾',dx+1,dy+1,12,5,'#d4c39e')
        self.blocked(identifier+'桌',dx+7,dy+4)

    def arc_bench(self,cx,cy,r,start,end,identifier):
        outer=arc(cx,cy,r,r,start,end,24);inner=list(reversed(arc(cx,cy,r-7,r-7,start,end,24)))
        self.polygon('牆面',outer+inner,'#9aa18a',identifier,'弧形沙發',EDGE,.55)
        self.polygon('裝飾',arc(cx,cy,r-1,r-1,start,end,24)+list(reversed(arc(cx,cy,r-6,r-6,start,end,24))),'#d5c8a9')
        for angle in range(round(start)+5,round(end),12):
            rad=math.radians(angle)
            self.wall(cx+math.cos(rad)*(r-6),cy+math.sin(rad)*(r-6),cx+math.cos(rad)*(r-1),cy+math.sin(rad)*(r-1),width=.4)
        mid=math.radians((start+end)/2)
        self.blocked(identifier,cx+math.cos(mid)*(r-3),cy+math.sin(mid)*(r-3))
        self.a.inventory['curved_sofas']+=1

    def adopt(self,child,origin,angle):
        for index,name in enumerate(('地板','牆面','裝飾','文字')):
            group=self.a.add(name,'g',identifier=child.a.slug+'-'+str(index),
                             transform=f'translate({self.p(*origin)[0]:g},{self.p(*origin)[1]:g}) rotate({angle:g})')
            group.extend(list(child.a.layers[name]))
        for collection,target in ((child.a.walk_points,self.a.walk_points),(child.a.blocked_points,self.a.blocked_points)):
            for item in collection:
                source=rotate(item['point'],origin,angle)
                target.append({'name':item['name'],'point':list(self.p(*source))})
        self.a.inventory.update(child.a.inventory)
