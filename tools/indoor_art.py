"""Small standard-library authoring helpers for editable indoor SVG assets."""
import math
from pathlib import Path
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
INK = "http://www.inkscape.org/namespaces/inkscape"
LAYERS = ("地板", "牆面", "裝飾", "文字", "互動點")
FLOOR, EDGE, WALL = "#e9e5dc", "#627067", "#d8dacf"


def quadratic(start, control, end, steps=16):
    """Sample a curve; explicit polygons keep drawing and collision identical."""
    return [((1-t)**2*start[0]+2*(1-t)*t*control[0]+t*t*end[0],
             (1-t)**2*start[1]+2*(1-t)*t*control[1]+t*t*end[1])
            for t in (i/steps for i in range(steps+1))]


def arc(cx, cy, rx, ry, start, end, steps=20):
    return [(cx+rx*math.cos(math.radians(start+(end-start)*i/steps)),
             cy+ry*math.sin(math.radians(start+(end-start)*i/steps)))
            for i in range(steps+1)]


class Art:
    def __init__(self, floor, width=1150, height=900, *, slug=None, title=None):
        ET.register_namespace("", SVG)
        ET.register_namespace("inkscape", INK)
        self.width, self.height, self.number = width, height, floor
        prefix = slug or f"fengyun-{floor}f"
        self.root = ET.Element(f"{{{SVG}}}svg", width=str(width*4), height=str(height*4),
                               viewBox=f"0 0 {width*4} {height*4}")
        ET.SubElement(self.root, f"{{{SVG}}}title").text = title or f"國立清華大學風雲樓｜{floor}樓"
        ET.SubElement(self.root, f"{{{SVG}}}desc").text = (
            "依使用者提供的風雲樓平面圖與紅黑紫藍標註製作；照片方向不代表地理方位。"
            "紅線決定公共可走區域，廚房、櫃檯、家具及非開放區為阻擋。採遊戲比例，非測量圖。"
            "攤位名稱及互動點留空。家具與設備採簡化示意。")
        ET.SubElement(self.root, f"{{{SVG}}}rect", id="canvas-background", x="0", y="0",
                      width=str(width*4), height=str(height*4), fill="#253d35")
        self.layers = {name: ET.SubElement(self.root, f"{{{SVG}}}g", {
            "id": f"{prefix}-layer-{i}", f"{{{INK}}}groupmode": "layer",
            f"{{{INK}}}label": name, "transform": "scale(4)"})
            for i, name in enumerate(LAYERS)}
        self.sequence = 0

    def add(self, layer, tag, identifier=None, name=None, parent=None, **attrs):
        self.sequence += 1
        attrs = {key.replace("_", "-"): f"{value:g}" if isinstance(value, (float, int))
                 else str(value) for key, value in attrs.items()}
        attrs["id"] = identifier or f"f{self.number}-detail-{self.sequence:04}"
        if name:
            attrs[f"{{{INK}}}label"] = name
        return ET.SubElement(parent if parent is not None else self.layers[layer], f"{{{SVG}}}{tag}", attrs)

    def rect(self, layer, x, y, w, h, fill, identifier=None, name=None, stroke="none", width=.7, **attrs):
        return self.add(layer, "rect", identifier, name, x=x, y=y, width=w, height=h,
                        fill=fill, stroke=stroke, stroke_width=width, **attrs)

    def path(self, layer, d, fill="none", stroke=EDGE, width=1.6, identifier=None, name=None):
        return self.add(layer, "path", identifier, name, d=d, fill=fill,
                        stroke=stroke, stroke_width=width, stroke_linejoin="round")

    def polygon(self, layer, points, fill, identifier=None, name=None, stroke="none", width=1.6):
        return self.add(layer, "polygon", identifier, name,
                        points=" ".join(f"{x:g},{y:g}" for x, y in points), fill=fill,
                        stroke=stroke, stroke_width=width, stroke_linejoin="round")

    def line(self, layer, x1, y1, x2, y2, color=EDGE, width=.7, identifier=None, name=None):
        return self.path(layer, f"M{x1:g},{y1:g} L{x2:g},{y2:g}", stroke=color,
                         width=width, identifier=identifier, name=name)

    def wall(self, x1, y1, x2, y2, identifier=None, width=2):
        return self.line("牆面", x1, y1, x2, y2, EDGE, width, identifier)

    def label(self, text, x, y, size=8, color="#526159", kind="facility", anchor="middle"):
        self.add("文字", "text", x=x, y=y, font_size=size, fill=color,
                 font_family="Microsoft JhengHei,Noto Sans CJK TC,sans-serif",
                 text_anchor=anchor, dominant_baseline="middle", data_kind=kind).text = text

    def floor(self, points, identifier="floor-public", tiled=True):
        self.polygon("地板", points, FLOOR, identifier, "公共地板")
        if tiled:
            self.tiles(points)
        # All footprint edges are physical, including the inside corners of red outlines.
        self.polygon("牆面", points, "none", identifier+"-boundary", "外牆", EDGE, 1.8)

    def tiles(self, points, spacing=10):
        """Clip grout to a polygon using scanline intersections (no SVG clipPath)."""
        for transpose in (False, True):
            polygon = [(y, x) for x, y in points] if transpose else points
            first = math.ceil(min(y for x, y in polygon)/spacing)*spacing
            last = math.floor(max(y for x, y in polygon)/spacing)*spacing
            for coordinate in range(first, last+1, spacing):
                cuts = []
                for (x1, y1), (x2, y2) in zip(polygon, polygon[1:]+polygon[:1]):
                    if (y1 <= coordinate < y2) or (y2 <= coordinate < y1):
                        cuts.append(x1+(coordinate-y1)*(x2-x1)/(y2-y1))
                cuts.sort()
                for start, end in zip(cuts[::2], cuts[1::2]):
                    if end-start > 1:
                        if transpose:
                            self.line("地板", coordinate, start+.5, coordinate, end-.5, "#d8d5ca", .32)
                        else:
                            self.line("地板", start+.5, coordinate, end-.5, coordinate, "#d8d5ca", .32)

    def closed(self, points, identifier, name=None, fill=WALL):
        # Include the closed wing in overall framing, then remove it from walkability.
        self.polygon("地板", points, FLOOR, identifier+"-base")
        self.polygon("牆面", points, fill, identifier, name, EDGE, 1.8)

    def column(self, x, y, w=10, h=None):
        h = w if h is None else h
        self.rect("牆面", x-w/2, y-h/2, w, h, EDGE, name="結構柱")
        self.rect("裝飾", x-w/2+1, y-h/2+1, w-2, h-2, "#b2b6a5")

    def chair(self, x, y, vertical=False):
        w, h = (5, 7) if vertical else (7, 5)
        self.rect("牆面", x-w/2, y-h/2, w, h, "#8d8e78", name="座椅", stroke="#777f6e", width=.5)
        self.rect("裝飾", x-w/2+.6, y-h/2+.6, w-1.2, h-1.2, "#ded4b9")

    def table(self, x, y, w, h, identifier, chairs=True):
        vertical = h > w
        self.rect("牆面", x, y, w, h, "#9e9175", identifier, "長桌", "#7b816d", .8)
        self.rect("裝飾", x+.8, y+.8, w-1.6, h-1.6, "#d6bc8e")
        if vertical:
            self.line("裝飾", x+w/2, y+2, x+w/2, y+h-2, "#b99f77", .45)
        else:
            self.line("裝飾", x+2, y+h/2, x+w-2, y+h/2, "#b99f77", .45)
        if chairs:
            length = h if vertical else w
            count = max(2, round(length/20))
            for i in range(count):
                position = 6+i*(length-12)/(count-1)
                for side in (-1, 1):
                    if vertical:
                        self.chair(x+w/2+side*(w/2+4), y+position, True)
                    else:
                        self.chair(x+position, y+h/2+side*(h/2+4))

    def round_table(self, cx, cy, rx, ry, identifier):
        self.add("牆面", "ellipse", identifier, "圓角餐桌", cx=cx, cy=cy, rx=rx, ry=ry,
                 fill="#9e9175", stroke="#7b816d", stroke_width=.8)
        self.add("裝飾", "ellipse", cx=cx, cy=cy, rx=rx-.9, ry=ry-.9, fill="#d6bc8e")
        self.chair(cx-rx-4, cy, True)
        self.chair(cx+rx+4, cy, True)
        self.chair(cx, cy-ry-4)
        self.chair(cx, cy+ry+4)

    def counter(self, x, y, w, h, identifier):
        self.rect("牆面", x, y, w, h, "#8c8065", identifier, "櫃檯", EDGE, .9)
        self.rect("裝飾", x+1, y+1, w-2, h-2, "#c5b58a")
        if w > h:
            self.line("裝飾", x+2, y+h-2, x+w-2, y+h-2, "#777b66", 1)
        else:
            self.line("裝飾", x+w-2, y+2, x+w-2, y+h-2, "#777b66", 1)

    def stall(self, x, y, w, h, identifier, facing="down"):
        self.rect("牆面", x, y, w, h, "#d1d3c7", identifier, "未命名攤位", EDGE, 1.5)
        vertical = facing in ("left", "right")
        depth = (w if vertical else h)*.48
        if facing == "down":
            kitchen, counter = (x+1, y+1, w-2, depth), (x+1, y+h-8, w-2, 7)
        elif facing == "up":
            kitchen, counter = (x+1, y+h-depth-1, w-2, depth), (x+1, y+1, w-2, 7)
        elif facing == "left":
            kitchen, counter = (x+w-depth-1, y+1, depth, h-2), (x+1, y+1, 7, h-2)
        else:
            kitchen, counter = (x+1, y+1, depth, h-2), (x+w-8, y+1, 7, h-2)
        kx, ky, kw, kh = kitchen
        self.rect("裝飾", kx, ky, kw, kh, "#a6afa4", name="廚房後場")
        # Minimal stainless prep surface and sink, intentionally no shop branding.
        if min(kw, kh) > 12:
            self.rect("裝飾", kx+3, ky+3, max(4, kw-6), 6, "#cbd2c7", stroke="#7c8b80", width=.5)
            self.rect("裝飾", kx+5, ky+4, min(10, kw-9), 4, "#9bafa6")
        self.counter(*counter, identifier+"-counter")

    def recycling(self, x, y, identifier, vertical=False, count=3):
        w, h = (16, count*15+4) if vertical else (count*15+4, 16)
        self.rect("牆面", x, y, w, h, "#889783", identifier, "回收桶區", EDGE, .9)
        for i in range(count):
            bx, by = (x+3, y+3+i*15) if vertical else (x+3+i*15, y+3)
            self.rect("裝飾", bx, by, 10, 10, ("#a9b394", "#bfbb98", "#91aaa4")[i%3], stroke=EDGE, width=.6)
            self.add("裝飾", "ellipse", cx=bx+5, cy=by+4, rx=3, ry=1.5, fill="#53685e")
        self.label("回收區", x+w/2, y+h+9, 7)

    def stairs(self, x, y, w, h, identifier, vertical=True, label=True):
        self.rect("裝飾", x, y, w, h, "#d0d5c9", identifier, "樓梯踏階", EDGE, .8)
        length = h if vertical else w
        for offset in range(5, round(length), 5):
            if vertical:
                self.line("裝飾", x+1, y+offset, x+w-1, y+offset, "#8b9b8a", .65)
            else:
                self.line("裝飾", x+offset, y+1, x+offset, y+h-1, "#8b9b8a", .65)
        if label:
            self.label("樓梯", x+w/2, y+h/2, 7)

    def lift(self, x, y, w, h, identifier):
        self.rect("牆面", x, y, w, h, "#9da99d", identifier, "封閉井道", EDGE, 2)
        self.rect("裝飾", x+3, y+3, w-6, h-6, "#c7cdc0", stroke=EDGE, width=.6)
        self.line("裝飾", x+4, y+4, x+w-4, y+h-4, "#7c8e80", .8)
        self.line("裝飾", x+w-4, y+4, x+4, y+h-4, "#7c8e80", .8)

    def door(self, x, y, width=20, vertical=False, double=False, flip=False):
        group = self.add("裝飾", "g", name="門葉（非互動點）",
                         transform=f"translate({x:g},{y:g}) rotate({90 if vertical else 0})"+
                         (" scale(1,-1)" if flip else ""))
        half = width/2
        leaves = ((-half, half), (half, half)) if double else ((-half, width),)
        for index, (start, depth) in enumerate(leaves):
            self.add("裝飾", "path", parent=group, d=f"M{start:g},0 V{depth:g}", fill="none",
                     stroke="#ac805c", stroke_width=1.1)
            end = 0 if double else half
            self.add("裝飾", "path", parent=group,
                     d=f"M{end:g},0 A{depth:g},{depth:g} 0 0 {0 if index else 1} {start:g},{depth:g}",
                     fill="none", stroke="#b9ab91", stroke_width=.5)

    def write(self, path):
        ET.indent(self.root, space="  ")
        ET.ElementTree(self.root).write(Path(path), encoding="utf-8", xml_declaration=True)
