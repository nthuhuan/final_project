"""Exact 90° clockwise / 180° rotation for layered indoor SVGs and validation cases."""
from copy import deepcopy
import math
import re
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
INKSCAPE_NS = "http://www.inkscape.org/namespaces/inkscape"
SODIPODI_NS = "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
LABEL_ATTR = f"{{{INKSCAPE_NS}}}label"
TCX_ATTR = f"{{{INKSCAPE_NS}}}transform-center-x"
TCY_ATTR = f"{{{INKSCAPE_NS}}}transform-center-y"
CX_ATTR = f"{{{INKSCAPE_NS}}}cx"
CY_ATTR = f"{{{INKSCAPE_NS}}}cy"

NUMBER_RE = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
TOKEN_RE = re.compile(r"[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
GROUP_TF_RE = re.compile(
    r"^\s*translate\(\s*([^,\s)]+)[\s,]+([^,\s)]+)\s*\)"
    r"(?:\s*rotate\(\s*([^)\s]+)\s*\))?"
    r"(?:\s*scale\(\s*([^,\s)]+)(?:[\s,]+([^,\s)]+))?\s*\))?\s*$"
)

ET.register_namespace("", SVG_NS)
ET.register_namespace("inkscape", INKSCAPE_NS)
ET.register_namespace("sodipodi", SODIPODI_NS)


def fmt(value):
    if abs(value) < 1e-9:
        return "0"
    text = f"{round(value, 5):.5f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def rotate_point(x, y, width, height, degrees):
    if degrees == 180:
        return width - x, height - y
    if degrees == 90:
        return height - y, x
    raise ValueError(f"Unsupported rotation degrees: {degrees}")


def rotate_vector(dx, dy, degrees):
    if degrees == 180:
        return -dx, -dy
    if degrees == 90:
        return -dy, dx
    raise ValueError(f"Unsupported rotation degrees: {degrees}")


def _parse_group_transform(transform_str):
    match = GROUP_TF_RE.match(transform_str or "")
    if not match:
        raise ValueError(f"Unsupported group transform: {transform_str!r}")
    tx, ty = float(match.group(1)), float(match.group(2))
    angle = float(match.group(3)) if match.group(3) is not None else 0.0
    sx = float(match.group(4)) if match.group(4) is not None else None
    sy = float(match.group(5)) if match.group(5) is not None else sx
    return tx, ty, angle, sx, sy


def _apply_group_transform(x, y, transform_str):
    if not transform_str:
        return x, y
    tx, ty, angle, sx, sy = _parse_group_transform(transform_str)
    if sx is not None:
        x, y = x * sx, y * sy
    rad = math.radians(angle)
    c, s = math.cos(rad), math.sin(rad)
    return tx + x * c - y * s, ty + x * s + y * c


def _normalize_angle(angle):
    angle = (angle + 180.0) % 360.0 - 180.0
    return 180.0 if abs(angle + 180.0) < 1e-9 else angle


def _rotate_path_d(d, width, height, degrees):
    tokens = TOKEN_RE.findall(d)
    out = []
    i = 0
    cmd = None
    cx, cy = 0.0, 0.0
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
        if cmd in ("M", "L", "T"):
            x, y = float(tokens[i]), float(tokens[i + 1])
            i += 2
            nx, ny = rotate_point(x, y, width, height, degrees)
            out.append(f"{cmd}{fmt(nx)},{fmt(ny)}")
            cx, cy = x, y
            if cmd == "M":
                cmd = "L"
        elif cmd == "H":
            x = float(tokens[i])
            i += 1
            nx, ny = rotate_point(x, cy, width, height, degrees)
            out.append(f"L{fmt(nx)},{fmt(ny)}")
            cx = x
        elif cmd == "V":
            y = float(tokens[i])
            i += 1
            nx, ny = rotate_point(cx, y, width, height, degrees)
            out.append(f"L{fmt(nx)},{fmt(ny)}")
            cy = y
        elif cmd == "Q":
            x1, y1 = float(tokens[i]), float(tokens[i + 1])
            x, y = float(tokens[i + 2]), float(tokens[i + 3])
            i += 4
            nx1, ny1 = rotate_point(x1, y1, width, height, degrees)
            nx, ny = rotate_point(x, y, width, height, degrees)
            out.append(f"Q{fmt(nx1)},{fmt(ny1)} {fmt(nx)},{fmt(ny)}")
            cx, cy = x, y
        elif cmd == "C":
            x1, y1 = float(tokens[i]), float(tokens[i + 1])
            x2, y2 = float(tokens[i + 2]), float(tokens[i + 3])
            x, y = float(tokens[i + 4]), float(tokens[i + 5])
            i += 6
            nx1, ny1 = rotate_point(x1, y1, width, height, degrees)
            nx2, ny2 = rotate_point(x2, y2, width, height, degrees)
            nx, ny = rotate_point(x, y, width, height, degrees)
            out.append(f"C{fmt(nx1)},{fmt(ny1)} {fmt(nx2)},{fmt(ny2)} {fmt(nx)},{fmt(ny)}")
            cx, cy = x, y
        elif cmd == "A":
            rx, ry = float(tokens[i]), float(tokens[i + 1])
            rot = float(tokens[i + 2])
            large, sweep = tokens[i + 3], tokens[i + 4]
            x, y = float(tokens[i + 5]), float(tokens[i + 6])
            i += 7
            nx, ny = rotate_point(x, y, width, height, degrees)
            new_rot = (rot + degrees) % 360.0
            out.append(f"A{fmt(rx)},{fmt(ry)} {fmt(new_rot)} {large} {sweep} {fmt(nx)},{fmt(ny)}")
            cx, cy = x, y
        elif cmd in ("Z", "z"):
            out.append(cmd)
        else:
            raise ValueError(f"Unsupported SVG path command: {cmd!r} in {d!r}")
    return " ".join(out)


def _rotate_element(el, width, height, degrees):
    tag = el.tag.rsplit("}", 1)[-1]
    if tag == "g":
        tf = el.get("transform")
        if tf:
            tx, ty, angle, sx, sy = _parse_group_transform(tf)
            ntx, nty = rotate_point(tx, ty, width, height, degrees)
            nangle = _normalize_angle(angle + degrees)
            parts = [f"translate({fmt(ntx)},{fmt(nty)})", f"rotate({fmt(nangle)})"]
            if sx is not None:
                parts.append(f"scale({fmt(sx)},{fmt(sy)})")
            el.set("transform", " ".join(parts))
        else:
            for child in el:
                _rotate_element(child, width, height, degrees)
        return

    if el.get("transform"):
        raise ValueError(f"Unexpected transform on <{tag}> id={el.get('id')}: {el.get('transform')}")

    if tag in ("polygon", "polyline"):
        nums = [float(n) for n in NUMBER_RE.findall(el.get("points", ""))]
        if len(nums) % 2 != 0:
            raise ValueError(f"Odd coordinate count in {tag} id={el.get('id')}")
        pairs = []
        for idx in range(0, len(nums), 2):
            nx, ny = rotate_point(nums[idx], nums[idx + 1], width, height, degrees)
            pairs.append(f"{fmt(nx)},{fmt(ny)}")
        el.set("points", " ".join(pairs))
    elif tag == "path":
        el.set("d", _rotate_path_d(el.get("d", ""), width, height, degrees))
    elif tag == "rect":
        x = float(el.get("x", "0"))
        y = float(el.get("y", "0"))
        w = float(el.get("width", "0"))
        h = float(el.get("height", "0"))
        if degrees == 180:
            el.set("x", fmt(width - x - w))
            el.set("y", fmt(height - y - h))
        elif degrees == 90:
            el.set("x", fmt(height - y - h))
            el.set("y", fmt(x))
            el.set("width", fmt(h))
            el.set("height", fmt(w))
            rx, ry = el.get("rx"), el.get("ry")
            if rx is not None and ry is not None:
                el.set("rx", ry)
                el.set("ry", rx)
    elif tag == "circle":
        cx = float(el.get("cx", "0"))
        cy = float(el.get("cy", "0"))
        nx, ny = rotate_point(cx, cy, width, height, degrees)
        el.set("cx", fmt(nx))
        el.set("cy", fmt(ny))
        if TCX_ATTR in el.attrib or TCY_ATTR in el.attrib:
            tcx = float(el.get(TCX_ATTR, "0"))
            tcy = float(el.get(TCY_ATTR, "0"))
            ntcx, ntcy = rotate_vector(tcx, tcy, degrees)
            el.set(TCX_ATTR, fmt(ntcx))
            el.set(TCY_ATTR, fmt(ntcy))
    elif tag == "ellipse":
        cx = float(el.get("cx", "0"))
        cy = float(el.get("cy", "0"))
        nx, ny = rotate_point(cx, cy, width, height, degrees)
        el.set("cx", fmt(nx))
        el.set("cy", fmt(ny))
        if degrees == 90:
            rx, ry = el.get("rx"), el.get("ry")
            if rx is not None and ry is not None:
                el.set("rx", ry)
                el.set("ry", rx)
    elif tag == "line":
        x1, y1 = float(el.get("x1", "0")), float(el.get("y1", "0"))
        x2, y2 = float(el.get("x2", "0")), float(el.get("y2", "0"))
        nx1, ny1 = rotate_point(x1, y1, width, height, degrees)
        nx2, ny2 = rotate_point(x2, y2, width, height, degrees)
        el.set("x1", fmt(nx1))
        el.set("y1", fmt(ny1))
        el.set("x2", fmt(nx2))
        el.set("y2", fmt(ny2))
    else:
        raise ValueError(f"Unsupported SVG element <{tag}> id={el.get('id')}")


def _collect_texts(node, transforms=()):
    results = []
    for child in list(node):
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "g":
            tf = child.get("transform")
            next_tfs = (*transforms, tf) if tf else transforms
            results.extend(_collect_texts(child, next_tfs))
        elif tag == "text":
            x = float(child.get("x", "0"))
            y = float(child.get("y", "0"))
            for tf in reversed(transforms):
                x, y = _apply_group_transform(x, y, tf)
            results.append((child, x, y))
        else:
            raise ValueError(f"Unexpected element <{tag}> inside 文字 layer")
    return results


def _rotate_text_layer(layer, width, height, degrees):
    entries = _collect_texts(layer)
    # Group vertically stacked multi-line label pairs (same x, small dy <= 32)
    # so Chinese/English subtitles and 2-line titles remain stacked top-to-bottom.
    used = [False] * len(entries)
    groups = []
    for i, (el, x, y) in enumerate(entries):
        if used[i]:
            continue
        group = [(el, x, y)]
        used[i] = True
        anchor = el.get("text-anchor", "start")
        for j in range(i + 1, len(entries)):
            if used[j]:
                continue
            el2, x2, y2 = entries[j]
            if (el2.get("text-anchor", "start") == anchor
                    and abs(x2 - x) < 1e-3
                    and any(abs(y2 - gy) <= 32.0 for _, _, gy in group)):
                group.append((el2, x2, y2))
                used[j] = True
        group.sort(key=lambda item: item[2])
        groups.append(group)

    new_children = []
    for group in groups:
        if len(group) == 1:
            el, x, y = group[0]
            nx, ny = rotate_point(x, y, width, height, degrees)
            el.set("x", fmt(nx))
            el.set("y", fmt(ny))
            el.attrib.pop("transform", None)
            new_children.append(el)
        else:
            mx = group[0][1]
            my = (group[0][2] + group[-1][2]) / 2.0
            nmx, nmy = rotate_point(mx, my, width, height, degrees)
            for el, _, y in group:
                el.set("x", fmt(nmx))
                el.set("y", fmt(nmy + (y - my)))
                el.attrib.pop("transform", None)
                new_children.append(el)

    for child in list(layer):
        layer.remove(child)
    for child in new_children:
        layer.append(child)


def rotate_svg_root(root, degrees):
    """Rotate a 5-layer indoor SVG root in place by 90 (CW) or 180 degrees."""
    if degrees not in (90, 180):
        raise ValueError(f"Only 90 or 180 degrees supported, got {degrees}")
    vb = [float(v) for v in re.split(r"[\s,]+", root.attrib["viewBox"].strip())]
    if len(vb) != 4 or vb[:2] != [0, 0]:
        raise ValueError(f"Unsupported viewBox: {root.attrib['viewBox']!r}")
    svg_w, svg_h = vb[2], vb[3]
    new_svg_w, new_svg_h = (svg_h, svg_w) if degrees == 90 else (svg_w, svg_h)

    root.set("width", fmt(new_svg_w))
    root.set("height", fmt(new_svg_h))
    root.set("viewBox", f"0 0 {fmt(new_svg_w)} {fmt(new_svg_h)}")

    for rect in root.findall("{*}rect"):
        if rect.get("id") == "canvas-background":
            rect.set("width", fmt(new_svg_w))
            rect.set("height", fmt(new_svg_h))

    for namedview in root.findall(f"{{{SODIPODI_NS}}}namedview"):
        if CX_ATTR in namedview.attrib and CY_ATTR in namedview.attrib:
            ncx, ncy = rotate_point(
                float(namedview.get(CX_ATTR)), float(namedview.get(CY_ATTR)),
                svg_w, svg_h, degrees
            )
            namedview.set(CX_ATTR, fmt(ncx))
            namedview.set(CY_ATTR, fmt(ncy))

    for layer in root.findall("{*}g"):
        label = layer.get(LABEL_ATTR)
        if label not in ("地板", "牆面", "裝飾", "文字", "互動點"):
            continue
        tf = (layer.get("transform") or "").strip()
        if tf == "scale(4)":
            scale = 4.0
        elif not tf:
            scale = 1.0
        else:
            raise ValueError(f"Unexpected layer transform on {label}: {tf!r}")
        width, height = svg_w / scale, svg_h / scale
        if label == "文字":
            _rotate_text_layer(layer, width, height, degrees)
        else:
            for child in list(layer):
                _rotate_element(child, width, height, degrees)

    return round(new_svg_w / 4), round(new_svg_h / 4)


def _rot_pt_list(pt, width, height, degrees):
    nx, ny = rotate_point(pt[0], pt[1], width, height, degrees)
    return [round(nx, 2), round(ny, 2)]


def rotate_validation_cases(cases, degrees):
    """Return a rotated copy of a .validation.json dict matching rotate_svg_root."""
    data = deepcopy(cases)
    width, height = data["expected_size"]
    if degrees == 90:
        data["expected_size"] = [height, width]
    rotated_items = set()
    for key in ("walkable_points", "blocked_points"):
        for item in data.get(key, []):
            if id(item) not in rotated_items:
                item["point"] = _rot_pt_list(item["point"], width, height, degrees)
                rotated_items.add(id(item))
    for group in data.get("route_groups", []):
        group["start"] = _rot_pt_list(group["start"], width, height, degrees)
        for item in group.get("points", []):
            if id(item) not in rotated_items:
                item["point"] = _rot_pt_list(item["point"], width, height, degrees)
                rotated_items.add(id(item))
    for probe in data.get("blocked_probes", []):
        probe["start"] = _rot_pt_list(probe["start"], width, height, degrees)
        dx, dy = rotate_vector(probe["direction"][0], probe["direction"][1], degrees)
        probe["direction"] = [round(dx, 4), round(dy, 4)]
    for pair in data.get("disconnected_pairs", []):
        pair["first"] = _rot_pt_list(pair["first"], width, height, degrees)
        pair["second"] = _rot_pt_list(pair["second"], width, height, degrees)
    for closeup in data.get("closeups", []):
        closeup["center"] = _rot_pt_list(closeup["center"], width, height, degrees)
        if degrees == 90 and "size" in closeup:
            closeup["size"] = [closeup["size"][1], closeup["size"][0]]
    return data
