"""Shared flush switchback stair visuals, walk-on triggers, and checkpoint preservation."""
import copy
import json
import re
import xml.etree.ElementTree as ET

from indoor_art import EDGE, INK

LABEL_ATTR = f'{{{INK}}}label'
NUMBER_RE = re.compile(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?')
TOKEN_RE = re.compile(r'[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?')


def _fmt(value):
    if abs(value) < 1e-9:
        return '0'
    text = f'{round(value, 5):.5f}'.rstrip('0').rstrip('.')
    return '0' if text == '-0' else text


def _translate_path_d(d, dx, dy):
    tokens = TOKEN_RE.findall(d)
    out = []
    i = 0
    cmd = None
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
        if cmd in ('M', 'L', 'T'):
            x, y = float(tokens[i]) + dx, float(tokens[i + 1]) + dy
            i += 2
            out.append(f'{cmd}{_fmt(x)},{_fmt(y)}')
            if cmd == 'M':
                cmd = 'L'
        elif cmd == 'H':
            x = float(tokens[i]) + dx
            i += 1
            out.append(f'H{_fmt(x)}')
        elif cmd == 'V':
            y = float(tokens[i]) + dy
            i += 1
            out.append(f'V{_fmt(y)}')
        elif cmd == 'Q':
            x1, y1 = float(tokens[i]) + dx, float(tokens[i + 1]) + dy
            x, y = float(tokens[i + 2]) + dx, float(tokens[i + 3]) + dy
            i += 4
            out.append(f'Q{_fmt(x1)},{_fmt(y1)} {_fmt(x)},{_fmt(y)}')
        elif cmd == 'C':
            x1, y1 = float(tokens[i]) + dx, float(tokens[i + 1]) + dy
            x2, y2 = float(tokens[i + 2]) + dx, float(tokens[i + 3]) + dy
            x, y = float(tokens[i + 4]) + dx, float(tokens[i + 5]) + dy
            i += 6
            out.append(f'C{_fmt(x1)},{_fmt(y1)} {_fmt(x2)},{_fmt(y2)} {_fmt(x)},{_fmt(y)}')
        elif cmd == 'A':
            rx, ry, rot, large, sweep = tokens[i:i + 5]
            x, y = float(tokens[i + 5]) + dx, float(tokens[i + 6]) + dy
            i += 7
            out.append(f'A{rx},{ry} {rot} {large} {sweep} {_fmt(x)},{_fmt(y)}')
        elif cmd in ('Z', 'z'):
            out.append(cmd)
        else:
            raise ValueError(f'Unsupported path command {cmd!r} in {d!r}')
    return ' '.join(out)


def _translate_element(el, dx, dy):
    tag = el.tag.rsplit('}', 1)[-1]
    if tag == 'g':
        tf = (el.get('transform') or '').strip()
        if tf:
            m = re.match(r'^translate\(\s*([^,\s)]+)[\s,]+([^,\s)]+)\s*\)(.*)$', tf)
            if m:
                nx, ny = float(m.group(1)) + dx, float(m.group(2)) + dy
                el.set('transform', f'translate({_fmt(nx)},{_fmt(ny)}){m.group(3)}')
            else:
                el.set('transform', f'translate({_fmt(dx)},{_fmt(dy)}) {tf}')
        else:
            for child in el:
                _translate_element(child, dx, dy)
        return
    if tag in ('polygon', 'polyline'):
        nums = [float(n) for n in NUMBER_RE.findall(el.get('points', ''))]
        pairs = [f'{_fmt(nums[k] + dx)},{_fmt(nums[k + 1] + dy)}' for k in range(0, len(nums), 2)]
        el.set('points', ' '.join(pairs))
    elif tag == 'path':
        el.set('d', _translate_path_d(el.get('d', ''), dx, dy))
    elif tag in ('rect', 'text'):
        el.set('x', _fmt(float(el.get('x', '0')) + dx))
        el.set('y', _fmt(float(el.get('y', '0')) + dy))
    elif tag in ('circle', 'ellipse'):
        el.set('cx', _fmt(float(el.get('cx', '0')) + dx))
        el.set('cy', _fmt(float(el.get('cy', '0')) + dy))
    elif tag == 'line':
        el.set('x1', _fmt(float(el.get('x1', '0')) + dx))
        el.set('y1', _fmt(float(el.get('y1', '0')) + dy))
        el.set('x2', _fmt(float(el.get('x2', '0')) + dx))
        el.set('y2', _fmt(float(el.get('y2', '0')) + dy))


def translate_svg_root(root, dx, dy, new_width, new_height):
    """Translate all 5 semantic layers by (dx, dy) world units and resize canvas."""
    svg_w, svg_h = new_width * 4, new_height * 4
    root.set('width', _fmt(svg_w))
    root.set('height', _fmt(svg_h))
    root.set('viewBox', f'0 0 {_fmt(svg_w)} {_fmt(svg_h)}')
    for rect in root.findall('{*}rect'):
        if rect.get('id') == 'canvas-background':
            rect.set('width', _fmt(svg_w))
            rect.set('height', _fmt(svg_h))
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
        return
    for layer in root.findall('{*}g'):
        if layer.get(LABEL_ATTR) not in ('地板', '牆面', '裝飾', '文字', '互動點'):
            continue
        for child in list(layer):
            _translate_element(child, dx, dy)


def translate_validation_cases(cases, dx, dy, new_width, new_height):
    """Translate a validation JSON dict by (dx, dy) world units and update expected_size."""
    data = copy.deepcopy(cases)
    data['expected_size'] = [new_width, new_height]
    seen = set()

    def shift_pt(pt):
        return [round(pt[0] + dx, 2), round(pt[1] + dy, 2)]

    for key in ('walkable_points', 'blocked_points'):
        for item in data.get(key, []):
            if id(item) not in seen:
                item['point'] = shift_pt(item['point'])
                seen.add(id(item))
    for group in data.get('route_groups', []):
        group['start'] = shift_pt(group['start'])
        new_pts = []
        for item in group.get('points', []):
            if isinstance(item, dict):
                if id(item) not in seen:
                    item['point'] = shift_pt(item['point'])
                    seen.add(id(item))
                new_pts.append(item)
            else:
                new_pts.append(shift_pt(item))
        group['points'] = new_pts
    for probe in data.get('blocked_probes', []):
        probe['start'] = shift_pt(probe['start'])
    for closeup in data.get('closeups', []):
        closeup['center'] = shift_pt(closeup['center'])
    return data


def lerp_color(start_hex, end_hex, t):
    t = max(0.0, min(1.0, t))
    s = tuple(int(start_hex[i:i+2], 16) for i in (1, 3, 5))
    e = tuple(int(end_hex[i:i+2], 16) for i in (1, 3, 5))
    return '#' + ''.join(f'{round(a + (b - a) * t):02x}' for a, b in zip(s, e))


def add_stair_trigger(art, key, role, points, flight_length, entry_depth):
    """The walk-on area in 互動點 whose middle seam switches floors."""
    slug = getattr(art, 'slug', f'f{getattr(art, "number", 0)}')
    trigger = art.add(
        '互動點', 'polygon',
        identifier=f'{slug}-stair-trigger-{key}',
        name=f'樓梯換層：{key}',
        points=' '.join(f'{px:g},{py:g}' for px, py in points),
        fill='#73cbb2', fill_opacity='0.2', stroke='none',
        data_trigger='stair', data_stair_id=key, data_stair_role=role,
    )
    trigger.set('data-flight-length', f'{flight_length:g}')
    trigger.set('data-entry-depth', f'{entry_depth:g}')
    return trigger


def draw_switchback_stairs(
    art,
    x,
    y,
    w,
    h,
    *,
    entry_end='bottom',
    key='stairs',
    role='middle',
    through=True,
    identifier=None,
    walk_fn=None,
    blocked_fn=None,
    text_fn=None,
    wall_inset=1.0,
    div_half=1.6,
    entry_depth=None,
    turn_depth=None,
    draw_floor=True,
    floor_color='#e2e5dc',
    up_label='上',
    down_label='下',
    label_size=4.5,
):
    """Draw a flush, counter-clockwise-UP switchback stairwell and its walk-on trigger.

    `entry_end` names the short wall bordering the floor's entry landing:
    'top', 'bottom', 'left', or 'right'. Outer walls/doorway are drawn by the caller
    (allowing either end-entry or side-entry into the entry landing).
    """
    ident = identifier or key
    walk = walk_fn or (lambda name, px, py: None)
    blocked = blocked_fn or (lambda name, px, py: None)

    def place_text(label, px, py, size):
        if text_fn is not None:
            text_fn(label, px, py, size)
        else:
            art.label(label, px, py, size, kind='stair-dir')

    can_up = role in ('bottom', 'middle', 'decorative')
    can_down = role in ('middle', 'top', 'decorative')

    if entry_end == 'top':
        ex, ey, ix, iy, depth, span = x + w / 2, y, 0.0, 1.0, float(h), float(w)
    elif entry_end == 'bottom':
        ex, ey, ix, iy, depth, span = x + w / 2, y + h, 0.0, -1.0, float(h), float(w)
    elif entry_end == 'left':
        ex, ey, ix, iy, depth, span = x, y + h / 2, 1.0, 0.0, float(w), float(h)
    elif entry_end == 'right':
        ex, ey, ix, iy, depth, span = x + w, y + h / 2, -1.0, 0.0, float(w), float(h)
    else:
        raise ValueError(f'Unknown stair entry_end: {entry_end}')

    # Counter-clockwise going UP: facing into stairwell (+into), right hand is UP (u < 0),
    # left hand is DOWN (u > 0). side_axis points from UP side toward DOWN side.
    sx, sy = iy, -ix

    def pt(u, d):
        return (round(ex + sx * u + ix * d, 3), round(ey + sy * u + iy * d, 3))

    def box(u1, d1, u2, d2):
        return [pt(u1, d1), pt(u2, d1), pt(u2, d2), pt(u1, d2)]

    u_outer = span / 2 - wall_inset
    if entry_depth is None:
        if depth < 80:
            entry_depth = 16.0
        elif depth <= 105:
            entry_depth = 20.0
        else:
            entry_depth = 24.0
    if turn_depth is None:
        if depth < 80:
            turn_depth = 18.0
        elif depth <= 105:
            turn_depth = 22.0
        else:
            turn_depth = 24.0

    flight_start = float(entry_depth)
    flight_end = depth - float(turn_depth)
    flight_len = flight_end - flight_start
    if flight_len < 16.0:
        raise ValueError(f'Stairwell {ident} too short ({depth}) for landings ({entry_depth}, {turn_depth})')
    far_edge = depth - wall_inset
    n_steps = max(6, round(flight_len / 5.5))
    step_len = flight_len / n_steps

    if draw_floor:
        art.polygon('地板', box(-u_outer, wall_inset, u_outer, far_edge), floor_color, ident + '-stair-base')

    def draw_dashed_seam(color, width=0.65):
        dash, gap = 2.4, 1.8
        cursor = flight_end + 1.0
        first = True
        while cursor < far_edge - 0.8:
            seg_end = min(far_edge - 0.8, cursor + dash)
            art.line('裝飾', *pt(0.0, cursor), *pt(0.0, seg_end), color, width,
                     ident + '-turn-seam' if first else None,
                     '轉折換層中線' if first else None)
            first = False
            cursor = seg_end + gap

    # 1. Far turning landing.
    if role == 'middle':
        art.polygon('裝飾', box(-u_outer, flight_end, 0.0, far_edge),
                    '#eeede3', ident + '-turn-up', '轉折平台上半側')
        art.polygon('裝飾', box(0.0, flight_end, u_outer, far_edge),
                    '#c4cdc1', ident + '-turn-down', '轉折平台下半側')
        blend = min(3.2, u_outer * 0.22)
        art.polygon('裝飾', box(-blend, flight_end, 0.0, far_edge),
                    '#e3e5db', name='轉折過渡漸層上')
        art.polygon('裝飾', box(0.0, flight_end, blend, far_edge),
                    '#d1d7cd', name='轉折過渡漸層下')
        draw_dashed_seam('#7d8d82', 0.65)
    elif role == 'bottom':
        art.polygon('裝飾', box(-u_outer, flight_end, u_outer, far_edge),
                    '#eeede3', ident + '-turn-up', '轉折平台上樓過渡')
        draw_dashed_seam('#8a9a8f', 0.6)
    elif role == 'top':
        art.polygon('裝飾', box(-u_outer, flight_end, u_outer, far_edge),
                    '#c4cdc1', ident + '-turn-down', '轉折平台下樓過渡')
        draw_dashed_seam('#718176', 0.6)
    else:
        art.polygon('裝飾', box(-u_outer, flight_end, u_outer, far_edge),
                    '#d9ded3', ident + '-turn', '樓梯轉折平台')

    if through:
        turn_d = (flight_end + far_edge) / 2
        arrow_span = min(u_outer * 0.55, 11.0)
        if can_up:
            d_up = turn_d - 2.6 if can_down else turn_d
            a0, a1 = pt(-arrow_span, d_up), pt(arrow_span * 0.65, d_up)
            art.line('裝飾', *a0, *a1, '#687b6e', 0.65)
            art.line('裝飾', *a1, *pt(arrow_span * 0.65 - 2.4, d_up - 1.8), '#687b6e', 0.65)
            art.line('裝飾', *a1, *pt(arrow_span * 0.65 - 2.4, d_up + 1.8), '#687b6e', 0.65)
        if can_down:
            d_dn = turn_d + 2.6 if can_up else turn_d
            b0, b1 = pt(arrow_span, d_dn), pt(-arrow_span * 0.65, d_dn)
            art.line('裝飾', *b0, *b1, '#586b60', 0.65)
            art.line('裝飾', *b1, *pt(-arrow_span * 0.65 + 2.4, d_dn - 1.8), '#586b60', 0.65)
            art.line('裝飾', *b1, *pt(-arrow_span * 0.65 + 2.4, d_dn + 1.8), '#586b60', 0.65)

    def draw_flight_arrow(u_mid, color):
        d_a = flight_start + min(5.0, flight_len * 0.14)
        d_b = flight_end - min(4.0, flight_len * 0.12)
        cx, cy = pt(u_mid, d_a)
        art.add('裝飾', 'circle', cx=cx, cy=cy, r=1.2,
                fill=floor_color, stroke=color, stroke_width=0.7)
        art.line('裝飾', *pt(u_mid, d_a + 1.2), *pt(u_mid, d_b), color, 0.75)
        tip = pt(u_mid, d_b)
        art.line('裝飾', *tip, *pt(u_mid - 2.1, d_b - 2.8), color, 0.8)
        art.line('裝飾', *tip, *pt(u_mid + 2.1, d_b - 2.8), color, 0.8)

    # 2. UP flight (u in [-u_outer, -div_half]).
    u_up_mid = -(u_outer + div_half) / 2
    if can_up:
        for i in range(n_steps):
            d0 = flight_start + i * step_len
            d1 = d0 + step_len
            t = (i + 0.5) / n_steps
            fill = lerp_color('#dce1d5', '#f3f1e7', t) if through else '#d4d9cd'
            art.polygon('裝飾', box(-u_outer, d0, -div_half, d1), fill,
                        ident + f'-up-{i}' if i == 0 else None,
                        '上樓踏階' if i == 0 else None)
            art.line('裝飾', *pt(-u_outer, d0), *pt(-div_half, d0), '#829386', 0.65)
            if through:
                art.line('裝飾', *pt(-u_outer + 0.4, d0 + 0.7),
                         *pt(-div_half - 0.4, d0 + 0.7), '#faf9f3', 0.45)
        art.line('裝飾', *pt(-u_outer, flight_end), *pt(-div_half, flight_end), '#829386', 0.7)
        if through:
            draw_flight_arrow(u_up_mid, '#5d7064')
            if up_label:
                place_text(up_label, *pt(u_up_mid, entry_depth * 0.55), label_size)
    else:
        art.polygon('牆面', box(-u_outer, flight_start, -div_half, flight_end),
                    '#aeb8aa', ident + '-closed-up', '頂樓護欄封閉區', EDGE, 1.1)
        art.line('裝飾', *pt(-u_outer + 1.5, flight_start + 1.5),
                 *pt(-div_half - 1.5, flight_end - 1.5), '#78867b', 0.55)
        art.line('裝飾', *pt(-div_half - 1.5, flight_start + 1.5),
                 *pt(-u_outer + 1.5, flight_end - 1.5), '#78867b', 0.55)
        art.line('裝飾', *pt(-u_outer + 0.6, flight_start + 1.8),
                 *pt(-div_half - 0.6, flight_start + 1.8), '#4c5c52', 0.9)
        blocked(ident + '封閉上樓側', *pt(u_up_mid, (flight_start + flight_end) / 2))

    # 3. DOWN flight (u in [+div_half, +u_outer]).
    u_dn_mid = (u_outer + div_half) / 2
    if can_down:
        for i in range(n_steps):
            d0 = flight_start + i * step_len
            d1 = d0 + step_len
            t = (i + 0.5) / n_steps
            fill = lerp_color('#d7ddd1', '#b4bfb0', t) if through else '#cfd5c8'
            art.polygon('裝飾', box(div_half, d0, u_outer, d1), fill,
                        ident + f'-down-{i}' if i == 0 else None,
                        '下樓踏階' if i == 0 else None)
            art.line('裝飾', *pt(div_half, d0), *pt(u_outer, d0), '#6c7c71', 0.7)
        art.line('裝飾', *pt(div_half, flight_end), *pt(u_outer, flight_end), '#6c7c71', 0.7)
        if through:
            art.polygon('裝飾', box(div_half, flight_start, u_outer, flight_start + 1.8),
                        '#9aa699', name='下樓入口陰影')
            draw_flight_arrow(u_dn_mid, '#4a5c51')
            if down_label:
                place_text(down_label, *pt(u_dn_mid, entry_depth * 0.55), label_size)
    else:
        art.polygon('牆面', box(div_half, flight_start, u_outer, flight_end),
                    '#cfd4c7', ident + '-closed-down', '底層樓梯下方封閉區', EDGE, 1.1)
        hatch_count = max(4, round(flight_len / 11))
        for i in range(1, hatch_count):
            dh = flight_start + i * flight_len / hatch_count
            art.line('裝飾', *pt(div_half + 1.2, dh),
                     *pt(u_outer - 1.2, min(flight_end - 1.0, dh + 7.5)), '#9ba69a', 0.5)
        art.line('裝飾', *pt(div_half + 0.6, flight_start + 1.8),
                 *pt(u_outer - 0.6, flight_start + 1.8), '#4c5c52', 0.9)
        blocked(ident + '封閉下樓側', *pt(u_dn_mid, (flight_start + flight_end) / 2))

    # 4. Center divider / handrail wall.
    art.polygon('牆面', box(-div_half, flight_start, div_half, flight_end),
                EDGE, ident + '-divider', '樓梯中隔扶手')
    art.line('裝飾', *pt(0.0, flight_start + 1.0), *pt(0.0, flight_end - 1.0),
             '#909d93', 0.7)
    art.polygon('裝飾', box(-div_half - 0.3, flight_start - 0.6, div_half + 0.3, flight_start + 1.4),
                '#6f7d74', name='扶手端柱起點')
    art.polygon('裝飾', box(-div_half - 0.3, flight_end - 1.4, div_half + 0.3, flight_end + 0.6),
                '#6f7d74', name='扶手端柱轉折')
    blocked(ident + '中隔', *pt(0.0, (flight_start + flight_end) / 2))

    # 5. Walkable validation points.
    walk(ident + '入口平台', *pt(0.0, entry_depth * 0.5))
    if can_up:
        walk(ident + '上樓梯段', *pt(u_up_mid, (flight_start + flight_end) / 2))
        walk(ident + '上樓轉折', *pt(u_up_mid, (flight_end + far_edge) / 2))
    if can_down:
        walk(ident + '下樓梯段', *pt(u_dn_mid, (flight_start + flight_end) / 2))
        walk(ident + '下樓轉折', *pt(u_dn_mid, (flight_end + far_edge) / 2))

    # 6. Seamless floor-switch trigger polygon in 互動點.
    trigger = None
    if through:
        trigger = add_stair_trigger(art, key, role, box(-u_outer, flight_end, u_outer, far_edge),
                                    flight_len, entry_depth)

    return {
        'entry_depth': entry_depth,
        'turn_depth': turn_depth,
        'flight_length': flight_len,
        'trigger': trigger,
        'entry_center': pt(0.0, entry_depth * 0.5),
    }


def _translate_checkpoint_element(el, dx, dy):
    """Translate an existing Inkscape checkpoint element in world coordinates."""
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
        return
    tag = el.tag.rsplit('}', 1)[-1]
    if tag in ('circle', 'ellipse'):
        el.set('cx', f'{float(el.get("cx", "0")) + dx:g}')
        el.set('cy', f'{float(el.get("cy", "0")) + dy:g}')
    elif tag == 'rect':
        el.set('x', f'{float(el.get("x", "0")) + dx:g}')
        el.set('y', f'{float(el.get("y", "0")) + dy:g}')
    elif tag in ('polygon', 'polyline'):
        nums = [float(n) for n in NUMBER_RE.findall(el.get('points', ''))]
        pairs = [f'{nums[i] + dx:g},{nums[i + 1] + dy:g}' for i in range(0, len(nums), 2)]
        el.set('points', ' '.join(pairs))
    else:
        existing_tf = (el.get('transform') or '').strip()
        prefix = f'translate({dx:g},{dy:g})'
        el.set('transform', f'{prefix} {existing_tf}'.strip())


def preserve_checkpoints(existing_svg, art, cases, existing_validation, shift=(0.0, 0.0), per_label_shift=None):
    """Preserve all non-stair elements in 互動點 from an existing SVG, translating by `shift`."""
    if not existing_svg.exists():
        return 0
    dx, dy = shift
    per_label_shift = per_label_shift or {}
    old_root = ET.parse(existing_svg).getroot()
    preserved = []
    for layer in old_root.findall('{*}g'):
        if layer.get(LABEL_ATTR) != '互動點':
            continue
        layer_scale = 1.0 if (layer.get('transform') or '').strip() == 'scale(4)' else 4.0
        for child in list(layer):
            if child.get('data-trigger') == 'stair':
                continue
            cloned = copy.deepcopy(child)
            label = (cloned.get(LABEL_ATTR) or '').strip()
            ex_dx, ex_dy = per_label_shift.get(label, (0.0, 0.0))
            _translate_checkpoint_element(cloned, (dx + ex_dx) * layer_scale, (dy + ex_dy) * layer_scale)
            preserved.append(cloned)
    if preserved:
        target_layer = art.layers['互動點']
        for child in preserved:
            target_layer.append(child)
        cases['no_checkpoints'] = False
        if existing_validation.exists():
            old_cases = json.loads(existing_validation.read_text(encoding='utf-8'))
            if 'required_checkpoint_names' in old_cases:
                cases['required_checkpoint_names'] = old_cases['required_checkpoint_names']
    return len(preserved)
