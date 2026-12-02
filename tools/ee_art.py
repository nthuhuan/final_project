"""Editable EE-building plans, with empty interaction layers and engine checks."""
from collections import Counter

from indoor_art import Art, SVG, EDGE, arc
from library_media import (
    INTERACTIVE_ROOM_COLOR, SEALED_ROOM_COLOR, room as polygon_room, sealed_room,
)


def _lerp_color(start_hex, end_hex, t):
    t = max(0.0, min(1.0, t))
    s = tuple(int(start_hex[i:i+2], 16) for i in (1, 3, 5))
    e = tuple(int(end_hex[i:i+2], 16) for i in (1, 3, 5))
    return '#' + ''.join(f'{round(a + (b - a) * t):02x}' for a, b in zip(s, e))


class EEArt(Art):
    def __init__(self, number, width=1180, height=1180):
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
    def __init__(self, number, width=1180, height=1180):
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

    def stairs(self, x, y, w, h, side='bottom', at=None, key='stairs',
               through=True, role=None):
        identifier = self.room(x,y,w,h,'',side,at,gap=24,color='#e2e5dc',key=key,sealed=False)
        # Drop the generic room-center walk point (which falls on the center divider).
        self.a.walk_points.pop()

        if role is None:
            if not through:
                role = 'decorative'
            elif self.number == 1:
                role = 'bottom'
            elif self.number == 8:
                role = 'top'
            else:
                role = 'middle'

        can_up = role in ('bottom', 'middle', 'decorative')
        can_down = role in ('middle', 'top', 'decorative')

        if side == 'top':
            ex, ey, ix, iy, depth, span = x+w/2, y, 0.0, 1.0, float(h), float(w)
        elif side == 'bottom':
            ex, ey, ix, iy, depth, span = x+w/2, y+h, 0.0, -1.0, float(h), float(w)
        elif side == 'left':
            ex, ey, ix, iy, depth, span = x, y+h/2, 1.0, 0.0, float(w), float(h)
        elif side == 'right':
            ex, ey, ix, iy, depth, span = x+w, y+h/2, -1.0, 0.0, float(w), float(h)
        else:
            raise ValueError(f'Unknown stair entry side: {side}')

        # Counter-clockwise going UP: facing into the stairwell, right hand is UP (u < 0),
        # left hand is DOWN (u > 0). side_axis points from UP side toward DOWN side.
        sx, sy = iy, -ix

        def pt(u, d):
            return (round(ex + sx*u + ix*d, 3), round(ey + sy*u + iy*d, 3))

        def box(u1, d1, u2, d2):
            return [pt(u1, d1), pt(u2, d1), pt(u2, d2), pt(u1, d2)]

        wall_inset = 1.0
        div_half = 1.6
        u_outer = span/2 - wall_inset
        if depth < 80:
            entry_depth, turn_depth = 13.0, 13.0
        elif depth <= 105:
            entry_depth, turn_depth = 20.0, 22.0
        else:
            entry_depth, turn_depth = 22.0, 24.0
        flight_start = entry_depth
        flight_end = depth - turn_depth
        flight_len = flight_end - flight_start
        far_edge = depth - wall_inset
        n_steps = max(7, round(flight_len / 5.5))
        step_len = flight_len / n_steps

        def draw_dashed_seam(color, width=0.65):
            dash, gap = 2.4, 1.8
            cursor = flight_end + 1.0
            first = True
            while cursor < far_edge - 0.8:
                seg_end = min(far_edge - 0.8, cursor + dash)
                self.a.line('裝飾', *pt(0.0, cursor), *pt(0.0, seg_end), color, width,
                            identifier+'-turn-seam' if first else None,
                            '轉折換層中線' if first else None)
                first = False
                cursor = seg_end + gap

        # 1. Far turning landing (visual transition across the U-turn).
        if role == 'middle':
            self.a.polygon('裝飾', box(-u_outer, flight_end, 0.0, far_edge),
                           '#eeede3', identifier+'-turn-up', '轉折平台上半側')
            self.a.polygon('裝飾', box(0.0, flight_end, u_outer, far_edge),
                           '#c4cdc1', identifier+'-turn-down', '轉折平台下半側')
            blend = min(3.2, u_outer * 0.22)
            self.a.polygon('裝飾', box(-blend, flight_end, 0.0, far_edge),
                           '#e3e5db', name='轉折過渡漸層上')
            self.a.polygon('裝飾', box(0.0, flight_end, blend, far_edge),
                           '#d1d7cd', name='轉折過渡漸層下')
            draw_dashed_seam('#7d8d82', 0.65)
        elif role == 'bottom':
            self.a.polygon('裝飾', box(-u_outer, flight_end, u_outer, far_edge),
                           '#eeede3', identifier+'-turn-up', '轉折平台上樓過渡')
            draw_dashed_seam('#8a9a8f', 0.6)
        elif role == 'top':
            self.a.polygon('裝飾', box(-u_outer, flight_end, u_outer, far_edge),
                           '#c4cdc1', identifier+'-turn-down', '轉折平台下樓過渡')
            draw_dashed_seam('#718176', 0.6)
        else:
            self.a.polygon('裝飾', box(-u_outer, flight_end, u_outer, far_edge),
                           '#d9ded3', identifier+'-turn', '樓梯轉折平台')

        # Subtle turning arrows on the far landing showing U-turn transition flow.
        if through:
            turn_d = (flight_end + far_edge) / 2
            arrow_span = min(u_outer * 0.55, 11.0)
            if can_up:
                d_up = turn_d - 2.6 if can_down else turn_d
                a0, a1 = pt(-arrow_span, d_up), pt(arrow_span * 0.65, d_up)
                self.a.line('裝飾', *a0, *a1, '#687b6e', 0.65)
                h1 = pt(arrow_span * 0.65 - 2.4, d_up - 1.8)
                h2 = pt(arrow_span * 0.65 - 2.4, d_up + 1.8)
                self.a.line('裝飾', *a1, *h1, '#687b6e', 0.65)
                self.a.line('裝飾', *a1, *h2, '#687b6e', 0.65)
            if can_down:
                d_dn = turn_d + 2.6 if can_up else turn_d
                b0, b1 = pt(arrow_span, d_dn), pt(-arrow_span * 0.65, d_dn)
                self.a.line('裝飾', *b0, *b1, '#586b60', 0.65)
                h1 = pt(-arrow_span * 0.65 + 2.4, d_dn - 1.8)
                h2 = pt(-arrow_span * 0.65 + 2.4, d_dn + 1.8)
                self.a.line('裝飾', *b1, *h1, '#586b60', 0.65)
                self.a.line('裝飾', *b1, *h2, '#586b60', 0.65)

        def draw_flight_arrow(u_mid, color):
            d_a = flight_start + 5.0
            d_b = flight_end - 4.0
            cx, cy = pt(u_mid, d_a)
            self.a.add('裝飾', 'circle', cx=cx, cy=cy, r=1.2,
                       fill='#e2e5dc', stroke=color, stroke_width=0.7)
            self.a.line('裝飾', *pt(u_mid, d_a + 1.2), *pt(u_mid, d_b), color, 0.75)
            tip = pt(u_mid, d_b)
            self.a.line('裝飾', *tip, *pt(u_mid - 2.1, d_b - 2.8), color, 0.8)
            self.a.line('裝飾', *tip, *pt(u_mid + 2.1, d_b - 2.8), color, 0.8)

        # 2. UP flight (u in [-u_outer, -div_half]).
        u_up_mid = -(u_outer + div_half) / 2
        if can_up:
            for i in range(n_steps):
                d0 = flight_start + i * step_len
                d1 = d0 + step_len
                t = (i + 0.5) / n_steps
                fill = _lerp_color('#dce1d5', '#f3f1e7', t) if through else '#d4d9cd'
                self.a.polygon('裝飾', box(-u_outer, d0, -div_half, d1), fill,
                               identifier+f'-up-{i}' if i == 0 else None,
                               '上樓踏階' if i == 0 else None)
                self.a.line('裝飾', *pt(-u_outer, d0), *pt(-div_half, d0), '#829386', 0.65)
                if through:
                    self.a.line('裝飾', *pt(-u_outer + 0.4, d0 + 0.7),
                                *pt(-div_half - 0.4, d0 + 0.7), '#faf9f3', 0.45)
            self.a.line('裝飾', *pt(-u_outer, flight_end), *pt(-div_half, flight_end), '#829386', 0.7)
            if through:
                draw_flight_arrow(u_up_mid, '#5d7064')
                self.text('上', *pt(u_up_mid, entry_depth * 0.55), 4.5)
        else:
            # Top floor (8F): no upper flight; closed with safety guardrail and recessed void.
            self.a.polygon('牆面', box(-u_outer, flight_start, -div_half, flight_end),
                           '#aeb8aa', identifier+'-closed-up', '頂樓護欄封閉區', EDGE, 1.1)
            self.a.line('裝飾', *pt(-u_outer + 1.5, flight_start + 1.5),
                        *pt(-div_half - 1.5, flight_end - 1.5), '#78867b', 0.55)
            self.a.line('裝飾', *pt(-div_half - 1.5, flight_start + 1.5),
                        *pt(-u_outer + 1.5, flight_end - 1.5), '#78867b', 0.55)
            self.a.line('裝飾', *pt(-u_outer + 0.6, flight_start + 1.8),
                        *pt(-div_half - 0.6, flight_start + 1.8), '#4c5c52', 0.9)
            self.a.blocked(identifier+'封閉上樓側', *pt(u_up_mid, (flight_start + flight_end) / 2))

        # 3. DOWN flight (u in [+div_half, +u_outer]).
        u_dn_mid = (u_outer + div_half) / 2
        if can_down:
            for i in range(n_steps):
                d0 = flight_start + i * step_len
                d1 = d0 + step_len
                t = (i + 0.5) / n_steps
                fill = _lerp_color('#d7ddd1', '#b4bfb0', t) if through else '#cfd5c8'
                self.a.polygon('裝飾', box(div_half, d0, u_outer, d1), fill,
                               identifier+f'-down-{i}' if i == 0 else None,
                               '下樓踏階' if i == 0 else None)
                self.a.line('裝飾', *pt(div_half, d0), *pt(u_outer, d0), '#6c7c71', 0.7)
            self.a.line('裝飾', *pt(div_half, flight_end), *pt(u_outer, flight_end), '#6c7c71', 0.7)
            if through:
                # Subtle drop shadow at the top edge of the descending flight.
                self.a.polygon('裝飾', box(div_half, flight_start, u_outer, flight_start + 1.8),
                               '#9aa699', name='下樓入口陰影')
                draw_flight_arrow(u_dn_mid, '#4a5c51')
                self.text('下', *pt(u_dn_mid, entry_depth * 0.55), 4.5)
        else:
            # Ground floor (1F): no basement flight; enclosed under-stair wall and hatching.
            self.a.polygon('牆面', box(div_half, flight_start, u_outer, flight_end),
                           '#cfd4c7', identifier+'-closed-down', '一樓樓梯下方封閉區', EDGE, 1.1)
            hatch_count = max(4, round(flight_len / 11))
            for i in range(1, hatch_count):
                dh = flight_start + i * flight_len / hatch_count
                self.a.line('裝飾', *pt(div_half + 1.2, dh),
                            *pt(u_outer - 1.2, min(flight_end - 1.0, dh + 7.5)), '#9ba69a', 0.5)
            self.a.line('裝飾', *pt(div_half + 0.6, flight_start + 1.8),
                        *pt(u_outer - 0.6, flight_start + 1.8), '#4c5c52', 0.9)
            self.a.blocked(identifier+'封閉下樓側', *pt(u_dn_mid, (flight_start + flight_end) / 2))

        # 4. Center divider / handrail wall separating the two flights.
        self.a.polygon('牆面', box(-div_half, flight_start, div_half, flight_end),
                       EDGE, identifier+'-divider', '樓梯中隔扶手')
        self.a.line('裝飾', *pt(0.0, flight_start + 1.0), *pt(0.0, flight_end - 1.0),
                    '#909d93', 0.7)
        self.a.polygon('裝飾', box(-div_half - 0.3, flight_start - 0.6, div_half + 0.3, flight_start + 1.4),
                       '#6f7d74', name='扶手端柱起點')
        self.a.polygon('裝飾', box(-div_half - 0.3, flight_end - 1.4, div_half + 0.3, flight_end + 0.6),
                       '#6f7d74', name='扶手端柱轉折')
        self.a.blocked(identifier+'中隔', *pt(0.0, (flight_start + flight_end) / 2))

        # 5. Walkable validation points inside the stairwell.
        self.walk(identifier+'入口平台', *pt(0.0, entry_depth * 0.5))
        if can_up:
            self.walk(identifier+'上樓梯段', *pt(u_up_mid, (flight_start + flight_end) / 2))
            self.walk(identifier+'上樓轉折', *pt(u_up_mid, (flight_end + far_edge) / 2))
        if can_down:
            self.walk(identifier+'下樓梯段', *pt(u_dn_mid, (flight_start + flight_end) / 2))
            self.walk(identifier+'下樓轉折', *pt(u_dn_mid, (flight_end + far_edge) / 2))

        # 6. Seamless floor-switch trigger geometry in 互動點 (canonical vertex order).
        if through:
            trigger_pts = box(-u_outer, flight_end, u_outer, far_edge)
            trigger = self.a.add(
                '互動點', 'polygon',
                identifier=f'{self.a.slug}-stair-trigger-{key}',
                name=f'樓梯換層：{key}',
                points=' '.join(f'{px:g},{py:g}' for px, py in trigger_pts),
                fill='#73cbb2', fill_opacity='0.2', stroke='none',
                data_trigger='stair', data_stair_id=key, data_stair_role=role,
            )
            trigger.set('data-flight-length', f'{flight_len:g}')

        self.a.inventory['stairs'] += 1

    def lift(self, x, y, w, h, title='電梯'):
        identifier = self.identifier('shaft')
        self.a.lift(x,y,w,h,identifier)
        self.a.blocked(identifier,x+w/2,y+h/2)
        self.text(title,x+w/2,y+h/2,6)
        self.a.inventory['shafts'] += 1

    def core(self, first='男洗手間', mechanical='802', upper_y=340):
        """The central 3–8F stair/lift core, aligned to 1F/2F's stair/lift shaft."""
        second = '女洗手間' if first == '男洗手間' else '男洗手間'
        self.room(730,upper_y,65,378-upper_y,'機械室','bottom',gap=20,color=SEALED_ROOM_COLOR,key='north-machinery')
        # A short horizontal vestibule gives each WC its own approach.
        self.room(795,378,55,26,first,'left',391,gap=14,color=SEALED_ROOM_COLOR,key='north-wc-a')
        self.room(795,404,55,26,second,'left',417,gap=14,color=SEALED_ROOM_COLOR,key='north-wc-b')
        self.stairs(730,430,120,60,'left',460,key='central-stairs')
        self.walk('主梯廳',785,525)
        self.lift(730,565,34,42)
        self.lift(764,565,34,42)
        self.lift(798,565,52,50,'設備井')
        self.walk('電梯前',775,548)
        self.room(790,615,60,30,first,'left',630,gap=16,color=SEALED_ROOM_COLOR,key='south-wc-a')
        self.room(790,645,60,30,second,'left',660,gap=16,color=SEALED_ROOM_COLOR,key='south-wc-b')
        self.room(730,675,60,80,mechanical+'\n機械室','left',735,gap=20,
                  color=SEALED_ROOM_COLOR,key='south-machinery')
        self.walk('北側洗手間前室',762,420)
        self.walk('南側洗手間前室',760,630)

    def footprint(self, west=415, west_bottom=555, east=920, lower_left=100,
                  lower_right=1010, lower_top=755, lower_hall=875, bottom=1055,
                  notches=((555,610),(540,610),(540,480),(555,480),(555,340)),
                  round_west=True, round_lower_west=True, round_east=True,
                  round_lower_east=True):
        vertices = [(west,55),(east,55),(east,175)]
        vertices.extend(arc(east,200,25,25,-90,90) if round_east else [(east,225)])
        vertices.extend([(east,340),(795,340),(795,378),(850,378),(850,675),(790,675),
                         (790,lower_top),(lower_right,lower_top),(lower_right,lower_hall)])
        vertices.extend(arc(lower_right,lower_hall+25,25,25,-90,90) if round_lower_east
                        else [(lower_right,lower_hall+50)])
        vertices.extend([(lower_right,bottom),(lower_left,bottom),(lower_left,lower_hall+50)])
        if round_lower_west:
            vertices.extend(arc(lower_left,lower_hall+25,25,25,90,270))
        else:
            vertices.append((lower_left,lower_hall))
        vertices.extend([(lower_left,lower_top),(west_bottom,lower_top),*notches,
                         (west,340),(west,225)])
        if round_west:
            vertices.extend(arc(west,200,25,25,90,270))
        vertices.append((west,55))
        self.a.floor(vertices, self.a.slug+'-floor')
        self.a.blocked('左側中庭',320,560)
        self.a.blocked('右側中庭',960,560)
        self.walk('上翼東端平台' if round_east else '上翼東端空間',
                  east+(12 if round_east else -12),200)
        self.walk('下翼西端平台',lower_left+(-12 if round_lower_west else 12),lower_hall+25)
        self.walk('下翼東端平台',lower_right+(12 if round_lower_east else -12),lower_hall+25)

    def finish(self, start=(705,520), west_probe=(705,525,26)):
        self.walk('中央連通走廊上端',705,250)
        self.walk('中央連通走廊中段',705,660)
        self.walk('中央連通走廊下端',705,845)
        self.walk('上翼橫走廊',610,200)
        self.walk('下翼橫走廊',480,900)
        px, py, distance = west_probe
        self.a.probes.append({'name':'西側房間不可直接進入','start':[px,py],
                              'direction':[-1,0],'seconds':2,'max_displacement':distance})
        cases = {'expected_size':[self.a.width,self.a.height], 'radius':1,
                 'no_checkpoints':True, 'walkable_points':self.a.walk_points,
                 'blocked_points':self.a.blocked_points,
                 'route_groups':[{'name':self.a.slug+'全層通路','start':list(start),
                                  'points':self.a.walk_points}],
                 'blocked_probes':self.a.probes,
                 'closeups':[{'name':'上翼','center':[650,200],'zoom':2.2,'size':[1400,850]},
                             {'name':'梯廳','center':[740,525],'zoom':3,'size':[1100,1100]},
                             {'name':'下翼','center':[560,900],'zoom':1.6,'size':[1500,750]}],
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
        for poly in self.a.layers['互動點'].iter(f'{{{SVG}}}polygon'):
            if poly.get('data-trigger') != 'stair':
                continue
            raw_pts = [tuple(map(float, pair.split(','))) for pair in poly.get('points', '').split()]
            rotated_pts = [point(px, py) for px, py in raw_pts]
            poly.set('points', ' '.join(f'{px:g},{py:g}' for px, py in rotated_pts))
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
