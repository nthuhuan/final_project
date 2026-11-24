"""Editable shop fixtures traced from the user's annotated 1200x820 overview.

Apply only the three generated display groups; retain all existing architecture
and hand-authored checkpoints. This is not a whole-floor regeneration command.
"""
import argparse
from copy import deepcopy
import json
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

from indoor_art import Art, SVG, INK, EDGE

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nthu_quest.map_assets import indoor_map_path
GROUPS = {"牆面": "bookshop-display-collision", "裝飾": "bookshop-display-art",
          "文字": "bookshop-display-labels"}
# The attached screenshot uses the existing floor bounds, zoom=10/11 and
# origin=(-795/11,262/11). Cabinet positions are stored in game coordinates.
def point(x, y):
    return (round(x*1.1+79.5, 2), round(y*1.1-26.2, 2))


def fixture(identifier, lines, goods, title, single=False, face=1, label=None):
    return {"id": identifier, "segments": [(point(*a), point(*b)) for a, b in lines],
            "goods": goods, "title": title, "single": single, "face": face,
            "label": None if label is None else point(*label)}


FIXTURES = (
    fixture("west-north", [((173,304),(275,304))], "books", "文學小說", True, label=(224,319)),
    fixture("west-wall", [((174,328),(174,425))], "books", "人文歷史", True, -1),
    fixture("west-short", [((218,373),(274,373))], "pads", "便條貼紙", label=(246,389)),
    fixture("west-l", [((183,430),(277,430)),((277,430),(277,581))], "books", "參考工具書", label=(229,414)),
    fixture("west-middle", [((114,523),(247,523))], "covers", "藝術設計", label=(181,539)),
    fixture("west-south", [((123,611),(273,611))], "books", "漫畫圖文", label=(198,627)),
    fixture("south-wall", [((138,654),(280,666))], "covers", "期刊雜誌", True, -1, label=(210,642)),
    fixture("north-wall", [((310,273),(418,270))], "covers", "新書推薦", True, label=(364,285)),
    fixture("north-middle", [((307,305),(414,304))], "books", "人文社科", label=(360,320)),
    fixture("north-lower", [((308,349),(409,349))], "books", "科普外語", label=(358,365)),
    fixture("pens", [((457,309),(457,374))], "pens", "原子筆與鋼筆"),
    fixture("pencils", [((492,306),(492,373))], "pencils", "鉛筆與橡皮擦"),
    fixture("rulers", [((526,301),(526,370))], "rulers", "尺規與剪刀"),
    fixture("pouches", [((552,305),(552,385))], "pouches", "筆袋與收納包"),
    fixture("cards", [((334,431),(332,492))], "cards", "卡片與明信片"),
    fixture("tape", [((417,429),(417,509))], "tape", "膠帶與黏貼用品"),
    fixture("folders", [((466,429),(466,490))], "folders", "資料夾與文件套"),
    fixture("art", [((514,429),(514,492))], "art", "色鉛筆與繪畫用品"),
    fixture("craft", [((335,615),(450,615))], "craft", "手作包裝", label=(392,631)),
    fixture("notebooks", [((332,657),(447,658))], "notebooks", "筆記本", label=(390,674)),
)
ROUND_FIXTURES = (
    {"id": "round-stationery", "center": point(484,523), "radius": 17.5, "title": "精選文具", "goods": "tape"},
    {"id": "round-gifts", "center": point(530,521), "radius": 17.5, "title": "生活小物", "goods": "gifts"},
)
BOOK_COLORS = ("#a96e60", "#758d79", "#718f9f", "#d2b978", "#a18b9d", "#839b9b", "#c29570")


class DisplayPainter:
    def __init__(self, art):
        self.art, self.sequence = art, 0
        self.groups = {layer: art.add(layer, "g", identifier=identifier, name="水木書苑商品櫃位")
                       for layer, identifier in GROUPS.items()}

    def add(self, layer, tag, parent=None, identifier=None, **attrs):
        self.sequence += 1
        return self.art.add(layer, tag, identifier or f"bookshop-detail-{self.sequence:05d}",
                            parent=self.groups[layer] if parent is None else parent, **attrs)

    def rect(self, parent, x, y, width, height, fill, stroke="none", line=.35):
        return self.add("裝飾", "rect", parent, x=x, y=y, width=width, height=height,
                        fill=fill, stroke=stroke, stroke_width=line)

    def line(self, parent, x1, y1, x2, y2, color, width=.45):
        return self.add("裝飾", "path", parent, d=f"M{x1:g},{y1:g} L{x2:g},{y2:g}",
                        fill="none", stroke=color, stroke_width=width)

    def circle(self, parent, x, y, radius, fill, stroke="none", width=.4):
        return self.add("裝飾", "circle", parent, cx=x, cy=y, r=radius, fill=fill,
                        stroke=stroke, stroke_width=width)

    def label(self, text, position, identifier, size=5):
        self.add("文字", "text", identifier="bookshop-label-"+identifier, x=position[0], y=position[1],
                 font_size=size, fill="#536155", font_family="Microsoft JhengHei,Noto Sans CJK TC,sans-serif",
                 text_anchor="middle", dominant_baseline="middle", data_kind="facility").text = text

    def merchandise(self, parent, kind, x, y, index, face=1):
        color = BOOK_COLORS[index % len(BOOK_COLORS)]
        if kind == "books":
            w = (2.9, 3.7, 4.2, 3.2)[index % 4]
            self.rect(parent, x-w/2, y-2.7, w, 5.4, color, "#6d7565")
            self.rect(parent, x-w/2+.5, y-2.3, .5, 4.5, "#ded2ae")
            self.line(parent, x-w/2+.7, y+face*1.8, x+w/2-.5, y+face*1.8, "#e9dfc7", .4)
        elif kind in ("covers", "notebooks", "cards", "folders", "pads"):
            w = 6.4 if kind != "pads" else 4.8
            self.rect(parent, x-w/2+.5, y-2.1, w, 5, "#b9b599")
            self.rect(parent, x-w/2, y-2.8, w, 5.1, color, "#7c826c")
            if kind in ("notebooks", "folders"):
                self.rect(parent, x-w/2+.3, y-2.5, .8, 4.5, "#f0e5c8")
            if kind == "folders":
                self.rect(parent, x-w/2+1, y-3.2, 2.3, .8, color)
            elif kind == "covers":
                self.rect(parent, x-1.6, y-1.6, 3.1, 2.2, "#e9ddbf")
                self.line(parent, x-1.7, y+1.3, x+2.2, y+1.3, "#ede3ca")
            elif kind == "notebooks":
                self.rect(parent, x-.7, y-1.8, 2.8, 1.1, "#ece4d3")
                self.line(parent, x-1, y+1.2, x+2.2, y+1.2, "#d5ccb3", .3)
            elif kind in ("cards", "pads"):
                self.rect(parent, x-1.3, y-1.8, 2.6, 2.1, "#e4d5b4")
        elif kind in ("pens", "pencils", "art"):
            self.rect(parent, x-2.8, y-2.8, 5.6, 5.6, "#ddd5b9", "#9b9c83")
            for j in range(3):
                ink = ("#546f83", "#a15d57", "#5e7766")[j] if kind == "pens" else BOOK_COLORS[(index+j) % 7]
                self.rect(parent, x-1.8+j*1.3, y-2.1, .7, 3.9, ink)
                self.line(parent, x-1.45+j*1.3, y+1.8, x-1.45+j*1.3, y+2.3, "#53635b", .4)
            if kind == "pencils" and index % 2:
                self.rect(parent, x-.9, y-.2, 2.3, 2, "#e8c7b8", "#b19386")
        elif kind == "rulers":
            if index % 3 == 0:
                self.circle(parent, x-1.1, y-1, 1.25, "#a0b1a1", "#728577")
                self.circle(parent, x+1.3, y-1, 1.25, "#a0b1a1", "#728577")
                self.line(parent, x-.7, y, x+1.8, y+2.5, "#778787", .8)
                self.line(parent, x+.7, y, x-1.8, y+2.5, "#778787", .8)
            else:
                self.rect(parent, x-2.9, y-2.3, 5.8, 4.6, "#d8d1a5", "#9e9d7d")
                for j in range(4):
                    self.line(parent, x-2+j*1.3, y-2, x-2+j*1.3, y-.8, "#8e9076", .3)
        elif kind == "pouches":
            self.rect(parent, x-3.1, y-2.5, 6.2, 5, color, "#74816b")
            self.line(parent, x-2.5, y-1.4, x+2.5, y-1.4, "#e4d7b6", .5)
            self.circle(parent, x+2.2, y-.8, .5, "#b8ab86")
        elif kind in ("tape", "gifts"):
            self.circle(parent, x, y, 2.4, color, "#8c9279")
            self.circle(parent, x, y, 1, "#e9e0c6")
            if kind == "gifts":
                self.line(parent, x, y-2.5, x, y-3.5, "#a58e68", .6)
                self.circle(parent, x, y-4.1, .75, "none", "#9b896b")
        elif kind == "craft":
            self.rect(parent, x-3.1, y-2.7, 6.2, 5.4, color, "#8f9275")
            self.line(parent, x, y-2.5, x, y+2.4, "#e1c68e", .8)
            self.line(parent, x-2.8, y, x+2.8, y, "#e1c68e", .8)

    def straight(self, spec):
        for index, (start, end) in enumerate(spec["segments"], 1):
            dx, dy = end[0]-start[0], end[1]-start[1]
            length, angle = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))
            depth = 9 if spec["single"] else 16
            transform = f"translate({start[0]:g},{start[1]:g}) rotate({angle:g})"
            body = self.add("牆面", "g", identifier=f"bookshop-{spec['id']}-body-{index}", transform=transform,
                            data_fixture=spec["id"], data_faces="single" if spec["single"] else "double")
            self.add("牆面", "rect", body, x=0, y=-depth/2, width=length, height=depth,
                     fill="#958165", stroke=EDGE, stroke_width=.8,
                     name=spec["title"]+("｜單面靠邊櫃" if spec["single"] else "｜雙面商品櫃"))
            art = self.add("裝飾", "g", transform=transform)
            self.rect(art, .7, -depth/2+.7, length-1.4, depth-1.4, "#d2b58a")
            if spec["single"]:
                board = -spec["face"]*(depth/2-1.3)
                self.rect(art, 1, board-.55, length-2, 1.1, "#8f7a5b")
                rows = ((spec["face"], spec["face"]*.8),)
            else:
                self.rect(art, 1, -.6, length-2, 1.2, "#887758")
                rows = ((-1, -4), (1, 4))
            spacing = 5 if spec["goods"] == "books" else 8
            count = max(2, int((length-5)/spacing))
            for face, cy in rows:
                for item in range(count):
                    cx = 3+(item+.5)*(length-6)/count
                    self.merchandise(art, spec["goods"], cx, cy, item+index*3+(face+1)*2, face)
            self.line(art, .8, depth/2-.7, length-.8, depth/2-.7, "#af956d", .8)
        if spec["label"]:
            self.label(spec["title"], spec["label"], spec["id"], 6 if spec["id"] == "notebooks" else 5)

    def round(self, spec):
        cx, cy = spec["center"]
        radius = spec["radius"]
        self.add("牆面", "circle", identifier="bookshop-"+spec["id"]+"-body", cx=cx, cy=cy,
                 r=radius, fill="#958165", stroke=EDGE, stroke_width=.9, name=spec["title"]+"｜圓形展示櫃")
        art = self.groups["裝飾"]
        self.circle(art, cx, cy, radius-.8, "#d4b98c")
        self.circle(art, cx, cy, radius-2.5, "#e4d7b5", "#b49d73", .65)
        for index in range(10):
            angle = math.tau*index/10
            x, y = cx+math.cos(angle)*10.5, cy+math.sin(angle)*10.5
            self.line(art, cx+math.cos(angle)*4, cy+math.sin(angle)*4,
                      cx+math.cos(angle)*(radius-3), cy+math.sin(angle)*(radius-3), "#bda77e", .5)
            self.merchandise(art, spec["goods"], x, y, index)
        self.circle(art, cx, cy, 3.4, "#a18d68", "#837859")
        self.label(spec["title"], (cx, cy+radius+13), spec["id"], 4.8)


def add_bookshop_displays(art):
    painter = DisplayPainter(art)
    for spec in FIXTURES:
        painter.straight(spec)
    for spec in ROUND_FIXTURES:
        painter.round(spec)
    painter.label("書寫文具", point(508,284), "writing-zone", 5)
    painter.label("紙品收納", point(473,409), "paper-zone", 5)


def extend_validation_cases(cases):
    # A previously open spot now lies on the marked L cabinet. Keep its aisle.
    for collection in (cases["walkable_points"], cases["route_groups"][0]["points"]):
        collection[:] = [item for item in collection if not item.get("name", "").startswith("商品櫃位：")]
        for item in collection:
            if item.get("name") == "地下室圍區左側":
                item["point"] = [400, 561]
            elif item.get("name") == "書苑上緣":
                item["point"] = [421, 291]
    cases["blocked_points"][:] = [item for item in cases["blocked_points"]
                                   if not item.get("name", "").startswith("商品櫃位：")]
    approaches, blocked = [], []
    for spec in FIXTURES:
        for index, (start, end) in enumerate(spec["segments"], 1):
            dx, dy = end[0]-start[0], end[1]-start[1]
            length = math.hypot(dx, dy)
            mid = ((start[0]+end[0])/2, (start[1]+end[1])/2)
            normal = (-dy/length, dx/length)
            blocked.append({"name": f"商品櫃位：{spec['title']}{index}", "point": list(mid)})
            for face in (spec["face"],) if spec["single"] else (-1, 1):
                distance = (4.5 if spec["single"] else 8)+4.5
                approaches.append({"name": f"商品櫃位：{spec['id']}第{index}段{'正' if face == 1 else '反'}面",
                                   "point": [round(mid[j]+normal[j]*distance*face) for j in (0,1)]})
    for spec in ROUND_FIXTURES:
        blocked.append({"name": "商品櫃位："+spec["title"], "point": list(spec["center"])})
        for index in range(4):
            angle = math.pi*index/2
            approaches.append({"name": f"商品櫃位：{spec['id']}周邊{index+1}",
                               "point": [round(spec["center"][0]+math.cos(angle)*(spec["radius"]+4.5)),
                                         round(spec["center"][1]+math.sin(angle)*(spec["radius"]+4.5))]})
    cases["walkable_points"].extend(deepcopy(approaches))
    cases["route_groups"][0]["points"].extend(deepcopy(approaches))
    cases["blocked_points"].extend(blocked)
    cases["blocked_probes"] = [item for item in cases.get("blocked_probes", [])
                                if not item.get("name", "").startswith("商品櫃位：")]
    cases["blocked_probes"].extend([
        {"name": "商品櫃位：L形書櫃不能穿越", "start": [332,426], "direction": [0,1], "max_displacement": 14},
        {"name": "商品櫃位：雙面筆櫃不能穿越", "start": [600,350], "direction": [-1,0], "max_displacement": 11},
        {"name": "商品櫃位：筆記本櫃不能穿越", "start": [505,674], "direction": [0,1], "max_displacement": 16},
        {"name": "商品櫃位：圓櫃不能穿越", "start": [612,525], "direction": [0,1], "max_displacement": 8},
        {"name": "商品櫃位：單面期刊櫃不能穿越", "start": [320,683], "direction": [0,1], "max_displacement": 15},
    ])
    cases["closeups"] = [item for item in cases.get("closeups", []) if not item.get("name", "").startswith("bookshop-goods-")]
    cases["closeups"].extend([
        {"name": "bookshop-goods-books", "center": list(point(310,340)), "zoom": 4, "size": [1500,1000]},
        {"name": "bookshop-goods-stationery", "center": list(point(490,435)), "zoom": 4, "size": [1500,1000]},
        {"name": "bookshop-goods-notebooks", "center": list(point(304,613)), "zoom": 4, "size": [1500,1000]},
    ])
    return cases


def apply(svg_path, cases_path, replace=False):
    ET.register_namespace("", SVG)
    ET.register_namespace("inkscape", INK)
    tree = ET.parse(svg_path)
    root = tree.getroot()
    layers = {g.get(f"{{{INK}}}label"): g for g in root.findall(f"{{{SVG}}}g")}
    if any(name not in layers for name in GROUPS):
        raise ValueError("地圖缺少牆面、裝飾或文字圖層。")
    existing = [g for name, layer in layers.items() for g in layer
                if g.get("id") in GROUPS.values()]
    if existing and not replace:
        raise ValueError("櫃位群組已存在，請先檢查手動編輯；要替換請明確加 --replace-displays。")
    checkpoint_layer = layers.get("互動點")
    original_checkpoints = None if checkpoint_layer is None else ET.tostring(checkpoint_layer)
    art = Art(1)
    add_bookshop_displays(art)
    for name, identifier in GROUPS.items():
        for child in list(layers[name]):
            if child.get("id") == identifier:
                layers[name].remove(child)
        generated = next(child for child in art.layers[name] if child.get("id") == identifier)
        layers[name].append(generated)
    if original_checkpoints != (None if checkpoint_layer is None else ET.tostring(checkpoint_layer)):
        raise ValueError("互動點圖層不得變更。")
    identifiers = [element.get("id") for element in root.iter() if element.get("id")]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("新增櫃位造成重複的 SVG ID。")
    cases = extend_validation_cases(json.loads(cases_path.read_text(encoding="utf-8-sig")))
    ET.indent(root, space="  ")
    tree.write(svg_path, encoding="utf-8", xml_declaration=True)
    cases_path.write_text(json.dumps(cases, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--svg", type=Path, default=indoor_map_path("fengyun-bookshop"))
    parser.add_argument("--cases", type=Path, default=indoor_map_path("fengyun-bookshop").with_suffix(".validation.json"))
    parser.add_argument("--replace-displays", action="store_true")
    args = parser.parse_args()
    apply(args.svg, args.cases, args.replace_displays)
    print("已配置 20 組直線／L 形櫃與 2 座圓形櫃；保留原建築及互動點。")


if __name__ == "__main__":
    main()
