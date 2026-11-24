"""Editable EE-building plans, with empty interaction layers and engine checks."""
from collections import Counter

from indoor_art import Art, SVG, EDGE, arc
from library_media import (
    INTERACTIVE_ROOM_COLOR, SEALED_ROOM_COLOR, room as polygon_room, sealed_room,
)


class EEArt(Art):
    def __init__(self, number, width=1020, height=1180):
        self.slug = f'ee-{number}f'
        super().__init__(self.slug, width, height)
        self.root.find(f'{{{SVG}}}title').text = f'國立清華大學資訊電機館｜{number}樓'
        self.root.find(f'{{{SVG}}}desc').text = (
            '依使用者提供的資訊電機館樓層逃生圖整理為可編輯遊戲地圖；非實測圖。'
            '方向統一採三至六樓照片；一、二樓相對原照片逆時針旋轉九十度，文字保持正向。'
            '保留房號、房間輪廓、走廊、平台、樓梯及電梯井；未提供的室內家具不增畫。'
            '門寬依遊戲通行比例整理。互動點圖層留空，供使用者標記後另行接線。')
        for i, layer in enumerate(self.layers.values()):
            layer.set('id', f'{self.slug}-layer-{i}')
        self.walk_points, self.blocked_points, self.probes = [], [], []
        self.inventory = Counter()

    def walk(self, name, x, y):
        self.walk_points.append({'name': name, 'point': [round(x, 3), round(y, 3)]})

    def blocked(self, name, x, y):
        self.blocked_points.append({'name': name, 'point': [round(x, 3), round(y, 3)]})


class Plan:
    def __init__(self, number, width=1020, height=1180):
        self.number = number
        self.a = EEArt(number, width, height)
        self.serial = 0
        self.text_blocks = []

    def p(self, x, y):
        return x, y

    def polygon(self, *args, **kwargs):
        return self.a.polygon(*args, **kwargs)

    def wall(self, *args, **kwargs):
        return self.a.wall(*args, **kwargs)

    def walk(self, *args):
        self.a.walk(*args)

    def label(self, *args, **kwargs):
        self.a.label(*args, **kwargs)

    def identifier(self, name):
        self.serial += 1
        return f'{self.a.slug}-{self.serial:03}-{name}'

    def text(self, title, x, y, size=8):
        lines = title.split('\n')
        elements = []
        for i, line in enumerate(lines):
            self.label(line, x, y+(i-(len(lines)-1)/2)*(size+3), size)
            elements.append(self.a.layers['文字'][-1])
        self.text_blocks.append((elements,x,y,size))

    def polyroom(self, vertices, title, doors, label_at=None, color=SEALED_ROOM_COLOR,
                 key='room', sealed=True, facade_id=None, label_name=None,
                 data_kind='sealed-room'):
        identifier = self.identifier(key)
        if sealed:
            sealed_room(self, vertices, identifier, doors, color=color,
                        facade_id=facade_id, label_name=label_name,
                        data_kind=data_kind)
        else:
            polygon_room(self, vertices, identifier, doors, color=color)
        if label_at is None:
            label_at = ((min(x for x, y in vertices)+max(x for x, y in vertices))/2,
                        (min(y for x, y in vertices)+max(y for x, y in vertices))/2)
        if title:
            self.text(title, *label_at)
        if sealed:
            self.a.blocked(identifier+'內部', *label_at)
        else:
            self.walk(identifier+'內部', *label_at)
        return identifier

    def room(self, x, y, w, h, title, side='bottom', at=None, gap=18,
             color=SEALED_ROOM_COLOR, key='room', sealed=True, facade_id=None,
             label_name=None, data_kind='sealed-room'):
        if side in ('top', 'bottom'):
            at = x+w/2 if at is None else at
            doors = {0 if side == 'top' else 2: [(at, y if side == 'top' else y+h, gap)]}
        else:
            at = y+h/2 if at is None else at
            doors = {3 if side == 'left' else 1: [(x if side == 'left' else x+w, at, gap)]}
        return self.polyroom([(x,y),(x+w,y),(x+w,y+h),(x,y+h)], title, doors,
                             color=color, key=key, sealed=sealed, facade_id=facade_id,
                             label_name=label_name, data_kind=data_kind)

    def row(self, edges, y, h, names, side, inset=12):
        if len(edges) != len(names)+1:
            raise ValueError('Room boundaries and names disagree')
        for i, name in enumerate(names):
            x, right = edges[i:i+2]
            # The diagrams place many doors next to alternating partitions.
            at = x+inset if i % 2 == 0 else right-inset
            self.room(x,y,right-x,h,name,side,at)

    def stairs(self, x, y, w, h, side='bottom', at=None, key='stairs'):
        identifier = self.room(x,y,w,h,'',side,at,gap=24,color='#e0e4da',key=key,sealed=False)
        horizontal = w > h*1.4
        if horizontal:
            self.a.stairs(x+22,y+5,w-29,(h-15)/2,identifier+'-a',False,False)
            self.a.stairs(x+22,y+(h+5)/2,w-29,(h-15)/2,identifier+'-b',False,False)
            self.a.rect('牆面',x+30,y+h/2-1.2,w-45,2.4,EDGE,name='樓梯中隔')
            self.a.blocked(identifier+'中隔',x+w/2,y+h/2)
            self.walk(identifier+'轉折平台',x+12,y+h/2)
            self.text('樓梯',x+12,y+h/2,5)
        else:
            fh = h-36
            self.a.stairs(x+5,y+18,(w-15)/2,fh,identifier+'-a',True,False)
            self.a.stairs(x+(w+5)/2,y+18,(w-15)/2,fh,identifier+'-b',True,False)
            self.a.rect('牆面',x+w/2-1.2,y+24,2.4,max(5,h-49),EDGE,name='樓梯中隔')
            self.a.blocked(identifier+'中隔',x+w/2,y+h/2)
            self.walk(identifier+'端平台',x+w/2,y+h-8)
            self.text('樓梯',x+w/2,y+9,5.5)
        # The room-center point is on the rail; replace it with a platform.
        self.a.walk_points[-2]['point'] = [x+12,y+h/2] if horizontal else [x+w/2,y+9]
        self.a.inventory['stairs'] += 1

    def lift(self, x, y, w, h, title='電梯'):
        identifier = self.identifier('shaft')
        self.a.lift(x,y,w,h,identifier)
        self.a.blocked(identifier,x+w/2,y+h/2)
        self.text(title,x+w/2,y+h/2,6)
        self.a.inventory['shafts'] += 1

    def core(self, first='男洗手間', mechanical='802', upper_y=360):
        """The central 3–8F stair/lift core, independently positioned from the wings."""
        second = '女洗手間' if first == '男洗手間' else '男洗手間'
        self.room(630,upper_y,55,418-upper_y,'機械室','bottom',gap=20,color=SEALED_ROOM_COLOR,key='north-machinery')
        # A short horizontal vestibule gives each WC its own approach.
        self.room(685,418,45,26,first,'left',431,gap=14,color=SEALED_ROOM_COLOR,key='north-wc-a')
        self.room(685,444,45,26,second,'left',457,gap=14,color=SEALED_ROOM_COLOR,key='north-wc-b')
        self.stairs(630,470,100,60,'left',512,key='central-stairs')
        self.walk('主梯廳',680,562)
        self.lift(630,600,28,42)
        self.lift(658,600,28,42)
        self.lift(686,600,44,50,'設備井')
        self.walk('電梯前',670,583)
        self.room(680,650,50,30,first,'left',665,gap=16,color=SEALED_ROOM_COLOR,key='south-wc-a')
        self.room(680,680,50,30,second,'left',695,gap=16,color=SEALED_ROOM_COLOR,key='south-wc-b')
        self.room(630,710,50,90,mechanical+'\n機械室','left',780,gap=20,
                  color=SEALED_ROOM_COLOR,key='south-machinery')
        self.walk('北側洗手間前室',655,460)
        self.walk('南側洗手間前室',655,660)

    def footprint(self, west=330, west_bottom=470, east=820, lower_left=85,
                  lower_right=910, lower_top=800, lower_hall=940, bottom=1120,
                  notches=((470,645),(455,645),(455,510),(470,510),(470,360)),
                  round_west=True, round_lower_west=True, round_east=True,
                  round_lower_east=True):
        vertices = [(west,70),(east,70),(east,190)]
        vertices.extend(arc(east,215,25,25,-90,90) if round_east else [(east,240)])
        vertices.extend([(east,360),(685,360),(685,418),(730,418),(730,710),(680,710),
                         (680,lower_top),(lower_right,lower_top),(lower_right,lower_hall)])
        vertices.extend(arc(lower_right,lower_hall+25,25,25,-90,90) if round_lower_east
                        else [(lower_right,lower_hall+50)])
        vertices.extend([(lower_right,bottom),(lower_left,bottom),(lower_left,lower_hall+50)])
        if round_lower_west:
            vertices.extend(arc(lower_left,lower_hall+25,25,25,90,270))
        else:
            vertices.append((lower_left,lower_hall))
        vertices.extend([(lower_left,lower_top),(west_bottom,lower_top),*notches,
                         (west,360),(west,240)])
        if round_west:
            vertices.extend(arc(west,215,25,25,90,270))
        vertices.append((west,70))
        self.a.floor(vertices, self.a.slug+'-floor')
        self.a.blocked('左側中庭',280,600)
        self.a.blocked('右側中庭',850,600)
        self.walk('上翼東端平台' if round_east else '上翼東端空間',
                  east+(12 if round_east else -12),215)
        self.walk('下翼西端平台',lower_left+(-12 if round_lower_west else 12),lower_hall+25)
        self.walk('下翼東端平台',lower_right+(12 if round_lower_east else -12),lower_hall+25)

    def finish(self, start=(605,560), west_probe=(605,565,26)):
        self.walk('中央連通走廊上端',605,265)
        self.walk('中央連通走廊中段',605,700)
        self.walk('中央連通走廊下端',605,910)
        self.walk('上翼橫走廊',520,215)
        self.walk('下翼橫走廊',400,965)
        px, py, distance = west_probe
        self.a.probes.append({'name':'西側房間不可直接進入','start':[px,py],
                              'direction':[-1,0],'seconds':2,'max_displacement':distance})
        cases = {'expected_size':[self.a.width,self.a.height], 'radius':1,
                 'no_checkpoints':True, 'walkable_points':self.a.walk_points,
                 'blocked_points':self.a.blocked_points,
                 'route_groups':[{'name':self.a.slug+'全層通路','start':list(start),
                                  'points':self.a.walk_points}],
                 'blocked_probes':self.a.probes,
                 'closeups':[{'name':'上翼','center':[560,215],'zoom':2.2,'size':[1400,850]},
                             {'name':'梯廳','center':[595,575],'zoom':3,'size':[1100,1100]},
                             {'name':'下翼','center':[500,965],'zoom':1.6,'size':[1500,750]}],
                 'inventory':dict(self.a.inventory)}
        return self.a, cases

    def finish_rotated(self, start, source_width=1120, offset=(30,20)):
        """Rotate original 1/2F geometry CCW; keep all labels upright and cases aligned."""
        dx, dy = offset

        def point(x, y):
            return [round(y+dx,3), round(source_width-x+dy,3)]

        self.a.root.set('data-reference-rotation','-90')
        for layer_name in ('地板','牆面','裝飾'):
            layer = self.a.layers[layer_name]
            children = list(layer)
            group = self.a.add(layer_name,'g',identifier=self.a.slug+'-orientation-'+layer_name,
                               transform=f'translate({dx:g},{source_width+dy:g}) rotate(-90)')
            for child in children:
                layer.remove(child)
                group.append(child)
        for label in self.a.layers['文字'].iter(f'{{{SVG}}}text'):
            x, y = point(float(label.get('x')),float(label.get('y')))
            label.set('x',str(x)); label.set('y',str(y))
        # A multi-line label rotates around its center, then its lines are laid out
        # vertically again. Rotating individual baselines would overlap the text.
        for elements, x, y, size in self.text_blocks:
            x, y = point(x,y)
            for i, label in enumerate(elements):
                label.set('x',str(x))
                label.set('y',str(y+(i-(len(elements)-1)/2)*(size+3)))
        for collection in (self.a.walk_points,self.a.blocked_points):
            for item in collection:
                item['point'] = point(*item['point'])
        for probe in self.a.probes:
            probe['start'] = point(*probe['start'])
            x, y = probe['direction']
            probe['direction'] = [y,-x]
        cases = {'expected_size':[self.a.width,self.a.height],'radius':1,'no_checkpoints':True,
                 'walkable_points':self.a.walk_points,'blocked_points':self.a.blocked_points,
                 'route_groups':[{'name':self.a.slug+'旋轉後全層通路','start':point(*start),
                                  'points':self.a.walk_points}],
                 'blocked_probes':self.a.probes,
                 'closeups':[{'name':'上翼','center':[550,200],'zoom':1.5,'size':[1500,750]},
                             {'name':'主梯廳','center':[790,500],'zoom':2.5,'size':[1150,1050]},
                             {'name':'下翼','center':[550,900],'zoom':1.5,'size':[1500,750]}],
                 'inventory':dict(self.a.inventory)}
        return self.a, cases
