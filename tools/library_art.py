"""Editable library primitives; use the same five layers and collision as existing interiors."""
import math
from collections import Counter

from indoor_art import Art, SVG, EDGE, WALL, FLOOR, arc

 
def rotate(point, origin=(0, 0), angle=0):
    angle = math.radians(angle)
    x, y = point
    return (origin[0]+x*math.cos(angle)-y*math.sin(angle),
            origin[1]+x*math.sin(angle)+y*math.cos(angle))


class LibraryArt(Art):
    def __init__(self, slug, title, width=1280, height=1080):
        super().__init__(slug, width, height)
        self.slug = slug
        self.root.find(f'{{{SVG}}}title').text = title
        self.root.find(f'{{{SVG}}}desc').text = (
            '依使用者提供的學習資源中心與圖書館照片描繪，照片方向不代表地理方位。'
            '黑色塗記範圍畫成實心阻擋；家具依原圖及六樓清楚配置簡化，非實測圖。'
            '互動點圖層留空供使用者手動標記；未連接場景或樓層。')
        for index, layer in enumerate(self.layers.values()):
            layer.set('id', f'{slug}-layer-{index}')
        self.walk_points = []
        self.blocked_points = []
        self.routes = []
        self.probes = []
        self.disconnected = []
        self.inventory = Counter()
        self.closeups = []

    def walk(self, name, x, y):
        point = {'name': name, 'point': [round(x, 2), round(y, 2)]}
        self.walk_points.append(point)
        return point

    def blocked(self, name, x, y):
        self.blocked_points.append({'name': name, 'point': [round(x, 2), round(y, 2)]})

    def block(self, x, y, w, h, identifier, name='封閉區'):
        self.closed([(x,y),(x+w,y),(x+w,y+h),(x,y+h)], identifier, name, '#b2b7a9')
        self.blocked(name, x+w/2, y+h/2)

    def sealed_polygon(self, points, identifier, name='封閉區'):
        self.closed(points, identifier, name, '#b2b7a9')

    def room(self, x, y, w, h, identifier, title=None, door='bottom', gap=17, color=None, opposite=False):
        if color:
            self.rect('地板', x+1, y+1, w-2, h-2, color)
        if door in ('bottom','top'):
            door_y = y+h if door=='bottom' else y
            wall_y = y if door=='bottom' else y+h
            if opposite:
                self.wall(x,wall_y,x+w/2-gap/2,wall_y)
                self.wall(x+w/2+gap/2,wall_y,x+w,wall_y)
                self.door(x+w/2,wall_y,gap,flip=door=='bottom')
            else:
                self.wall(x,wall_y,x+w,wall_y)
            self.wall(x,y,x,y+h); self.wall(x+w,y,x+w,y+h)
            self.wall(x,door_y,x+w/2-gap/2,door_y); self.wall(x+w/2+gap/2,door_y,x+w,door_y)
            self.door(x+w/2,door_y,gap,flip=door=='top')
            approach = (x+w/2,door_y+(8 if door=='bottom' else -8))
        elif door == 'left':
            self.wall(x,y,x+w,y); self.wall(x+w,y,x+w,y+h); self.wall(x,y+h,x+w,y+h)
            self.wall(x,y,x,y+h/2-gap/2); self.wall(x,y+h/2+gap/2,x,y+h)
            self.door(x,y+h/2,gap,vertical=True)
            approach = (x-8,y+h/2)
        else:
            raise ValueError(door)
        if title:
            self.label(title, x+w/2, y+9, min(7, w/5))
        self.walk(identifier+'門前', *approach)
        self.walk(identifier+'室內', x+9 if door=='left' else x+w/2,
                  y+h-9 if door=='bottom' else y+9 if door=='top' else y+h/2)
        self.inventory['rooms'] += 1

    def shelf(self, x, y, w, h, identifier):
        self.rect('牆面',x,y,w,h,'#8e8066',identifier,'雙面書架',EDGE,.7)
        self.rect('裝飾',x+.7,y+.7,w-1.4,h-1.4,'#ccb78b')
        vertical = h>w
        length = h if vertical else w
        for index in range(1, int(length/4)):
            t = index*4
            color = ('#788b82','#ac936e','#9d7770','#b5b28d','#6f8383')[index%5]
            if vertical:
                self.line('裝飾',x+1,y+t,x+w-1,y+t,color,1.5)
            else:
                self.line('裝飾',x+t,y+1,x+t,y+h-1,color,1.5)
        self.blocked(identifier+'書架',x+w/2,y+h/2)
        self.walk(identifier+'走道',x+w+7,y+h/2)
        self.inventory['bookcases'] += 1

    def desk(self, x, y, identifier, w=28, h=20, kind='square', angle=0):
        start = {name: len(layer) for name,layer in self.layers.items()}
        if kind=='round':
            self.round_table(0,0,w/2,w/2,identifier)
            approach = (0, -w/2-13)
        else:
            self.table(-w/2,-h/2,w,h,identifier)
            approach = (0,-h/2-13)
        # Transform groups keep every table and its chairs editable together.
        for name,layer in self.layers.items():
            children = list(layer)[start[name]:]
            if not children:
                continue
            group = self.add(name,'g',identifier=identifier+'-'+str(list(self.layers).index(name)),
                             transform=f'translate({x:g},{y:g}) rotate({angle:g})')
            for child in children:
                layer.remove(child); group.append(child)
        self.blocked(identifier+'桌面',x,y)
        self.walk(identifier+'座位走道',*rotate(approach,(x,y),angle))
        self.inventory[kind+'_tables'] += 1

    def restroom(self, x, y, w, h, identifier, door='bottom'):
        self.room(x,y,w,h,identifier,None,color='#dfe5db',gap=22,door=door)
        self.wall(x+w/2,y,x+w/2,y+h-25)
        for side in (0,1):
            for row in range(3):
                tx,ty=x+5+side*w/2,y+5+row*13
                self.rect('牆面',tx,ty,10,9,'#d4d9d0',name='廁所隔間',stroke=EDGE,width=.65)
                self.rect('裝飾',tx+3,ty+2,4,5,'#f1eee4',rx=1)
                self.blocked(identifier+'隔間',tx+5,ty+4)
            self.rect('牆面',x+7+side*w/2,y+h-26,15,5,'#a3afa3',name='洗手台')
        self.label('洗手間',x+w/2,y+h-18,6)

    def core(self, x, y, identifier, left_block=True, right_block=True):
        if left_block:
            self.block(x,y,58,51,identifier+'-utility','封閉設備間')
        self.lift(x,y+55,58,53,identifier+'-lift')
        self.label('電梯',x+29,y+119,6)
        self.blocked(identifier+'電梯井',x+29,y+80)
        self.walk(identifier+'電梯前',x+29,y+132)
        self.room(x+68,y,62,142,identifier+'-stairs',gap=24)
        self.stairs(x+72,y+4,23,94,identifier+'-steps-up',label=False)
        self.stairs(x+104,y+4,21,94,identifier+'-steps-down',label=False)
        self.rect('牆面',x+97,y+5,4,93,EDGE,name='樓梯中隔')
        self.blocked(identifier+'樓梯中隔',x+99,y+40)
        self.label('樓梯',x+99,y+110,6)
        self.walk(identifier+'樓梯平台',x+99,y+125)
        if right_block:
            self.block(x+140,y,130,142,identifier+'-closed','封閉區')

    def info_island(self, cx, cy, identifier, rx=42, ry=26, angle=35):
        points=[rotate(p,(cx,cy),angle) for p in arc(0,0,rx,ry,0,360,36)]
        self.polygon('牆面',points,'#ab946d',identifier,'資訊島',EDGE,.8)
        inner=[rotate(p,(cx,cy),angle) for p in arc(0,0,rx-2,ry-2,0,360,36)]
        self.polygon('裝飾',inner,'#d1bc8f')
        for index in (-1,0,1):
            px,py=rotate((index*17,-2),(cx,cy),angle)
            self.rect('裝飾',px-4,py-3,8,6,'#70867b',stroke=EDGE,width=.5)
        self.label('資訊島',cx,cy+ry+18,7)
        self.blocked(identifier,cx,cy)
        for index,point in enumerate(((cx-rx-12,cy),(cx+rx+12,cy),(cx,cy-ry-12),(cx,cy+ry+12))):
            self.walk(identifier+str(index),*point)
        self.inventory['information_islands'] += 1

    def cases(self, start, extra_routes=()):
        return {'expected_size':[self.width,self.height], 'radius':1,'no_checkpoints':True,
                'walkable_points':self.walk_points,'blocked_points':self.blocked_points,
                'route_groups':[{'name':self.slug+'公共通路','start':list(start),'points':self.walk_points},
                                *extra_routes],
                'blocked_probes':self.probes,'disconnected_pairs':self.disconnected,
                'closeups':self.closeups,'inventory':dict(self.inventory)}
