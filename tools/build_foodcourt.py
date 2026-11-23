"""Author the editable food-court floor; never overwrite hand edits by default."""
import argparse
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nthu_quest.map_assets import indoor_map_path
SVG = "http://www.w3.org/2000/svg"
INK = "http://www.inkscape.org/namespaces/inkscape"
LAYER_NAMES = ("地板", "牆面", "裝飾", "文字", "互動點")
FLOOR, EDGE, WALL = "#e9e5dc", "#627067", "#d8dacf"
STALLS = (
    (("好富熟成", "黑咖哩"), "#786542"),
    (("包子商行",), "#6d8995"),
    (("一番快餐",), "#9d6953"),
    (("蘇記牛肉麵",), "#97735c"),
    (("漢城異國", "美食"), "#768875"),
    (("比司多", "早午餐"), "#8b8769"),
)
VERTICAL_TABLE_X = (396, 437, 470, 507, 543, 580, 617, 658, 698, 728, 761)
HORIZONTAL_TABLES = ((614, 485, 84), (714, 490, 62), (620, 513, 78),
                     (717, 515, 61), (624, 551, 138))


def build():
    ET.register_namespace("", SVG)
    ET.register_namespace("inkscape", INK)
    root = ET.Element(f"{{{SVG}}}svg", {
        "width": "4000", "height": "3040", "viewBox": "0 0 4000 3040",
    })
    ET.SubElement(root, f"{{{SVG}}}title").text = "國立清華大學小吃部｜一樓"
    ET.SubElement(root, f"{{{SVG}}}desc").text = (
        "依使用者提供的20261115_121048.jpg平面圖及店名標註製作，採遊戲比例而非公尺。"
        "六攤位下方雙線依使用者確認為不可穿越櫃檯。上、下、左、右均指來源照片方向，非地理方位。"
        "依後續overview.png標註切除右下外廊、兩店上移、調整麥當勞櫃檯，新增16張長桌與4個回收桶。"
        "店家設備僅為簡化視覺示意；未確認的左側小隔間保留封閉。互動點層保持空白，由使用者標點。"
    )
    # A paper background outside semantic layers never becomes walkable floor.
    ET.SubElement(root, f"{{{SVG}}}rect", {"id": "canvas-background", "x": "0", "y": "0",
                  "width": "4000", "height": "3040", "fill": "#253d35"})
    layers = {}
    for index, name in enumerate(LAYER_NAMES):
        layers[name] = ET.SubElement(root, f"{{{SVG}}}g", {
            "id": f"floor-layer-{index}", f"{{{INK}}}groupmode": "layer",
            f"{{{INK}}}label": name, "transform": "scale(4)",
        })
    sequence = 0

    def add(layer, tag, identifier=None, name=None, parent=None, **attrs):
        nonlocal sequence
        sequence += 1
        attrs = {key.replace("_", "-"): f"{value:g}" if isinstance(value, (float, int))
                 else str(value) for key, value in attrs.items()}
        attrs["id"] = identifier or f"detail-{sequence:04}"
        if name:
            attrs[f"{{{INK}}}label"] = name
        return ET.SubElement(parent if parent is not None else layers[layer], f"{{{SVG}}}{tag}", attrs)

    def rect(layer, x, y, w, h, fill, identifier=None, name=None, stroke="none", width=.7):
        return add(layer, "rect", identifier, name, x=x, y=y, width=w, height=h,
                   fill=fill, stroke=stroke, stroke_width=width)

    def line(layer, x1, y1, x2, y2, color, width=.7, identifier=None, name=None):
        return add(layer, "path", identifier, name, d=f"M{x1:g},{y1:g} L{x2:g},{y2:g}",
                   fill="none", stroke=color, stroke_width=width, stroke_linecap="square")

    def wall(x1, y1, x2, y2, identifier=None, width=2):
        line("牆面", x1, y1, x2, y2, EDGE, width, identifier)

    def label(text, x, y, size=6, color="#526159", kind="facility", anchor="middle"):
        e = add("文字", "text", x=x, y=y, font_size=size, fill=color,
                font_family="Microsoft JhengHei,Noto Sans CJK TC,sans-serif",
                text_anchor=anchor, dominant_baseline="middle", data_kind=kind)
        e.text = text

    def tiles(x, y, w, h, spacing=10):
        # Ground lines precede walls and never create walkable fill or obstacles.
        for tx in range(math.ceil((x+1)/spacing)*spacing, math.floor((x+w-1)/spacing)*spacing+1, spacing):
            line("地板", tx, y+1, tx, y+h-1, "#d8d5ca", .32)
        for ty in range(math.ceil((y+1)/spacing)*spacing, math.floor((y+h-1)/spacing)*spacing+1, spacing):
            line("地板", x+1, ty, x+w-1, ty, "#d8d5ca", .32)

    def door(x, y, width=18, vertical=False, double=False, flip=False):
        transform = f"translate({x:g},{y:g}) rotate({90 if vertical else 0})"
        if flip:
            transform += " scale(1,-1)"
        g = add("裝飾", "g", name="門葉及開啟弧線（非阻擋）", transform=transform)
        half = width/2
        if double:
            paths = (f"M{-half:g},0 V{half:g}", f"M{half:g},0 V{half:g}")
            arcs = (f"M0,0 A{half:g},{half:g} 0 0 1 {-half:g},{half:g}",
                    f"M0,0 A{half:g},{half:g} 0 0 0 {half:g},{half:g}")
        else:
            paths = (f"M{-half:g},0 V{width:g}",)
            arcs = (f"M{half:g},0 A{width:g},{width:g} 0 0 1 {-half:g},{width:g}",)
        for d in paths:
            add("裝飾", "path", parent=g, d=d, fill="none", stroke="#ac805c", stroke_width=1.25)
        for d in arcs:
            add("裝飾", "path", parent=g, d=d, fill="none", stroke="#b9ab91", stroke_width=.55)

    def column(x, y, width=4):
        rect("牆面", x-width/2, y-width/2, width, width, EDGE, name="結構柱")
        rect("裝飾", x-width/2+.7, y-width/2+.7, width-1.4, width-1.4, "#a9b2a1")

    def closed_room(x, y, w, h, identifier, name=None):
        rect("牆面", x, y, w, h, WALL, identifier, name, EDGE, 1.6)
        rect("裝飾", x+2, y+2, w-4, h-4, "#eeede4")

    def chair(x, y, identifier, vertical):
        w, h = (5, 6) if vertical else (6, 5)
        rect("牆面", x-w/2, y-h/2, w, h, "#8d8e78", identifier, "長桌座椅", "#777f6e", .5)
        rect("裝飾", x-w/2+.6, y-h/2+.6, w-1.2, h-1.2,
             "#c2a278" if int(x+y)%2 else "#dedcc8")

    def long_table(x, y, w, h, identifier, vertical=False):
        rect("牆面", x, y, w, h, "#9e9175", identifier, "縱向長桌" if vertical else "橫向長桌", "#7b816d", .8)
        rect("裝飾", x+.8, y+.8, w-1.6, h-1.6, "#d6bc8e", name="木色長桌檯面")
        if vertical:
            line("裝飾", x+w/2, y+2, x+w/2, y+h-2, "#b99f77", .5)
            for index, cy in enumerate((377, 399, 421, 443), 1):
                for side in (-1, 1):
                    chair(x+w/2+side*9, cy, f"{identifier}-chair-{index}-{'l' if side < 0 else 'r'}", True)
        else:
            line("裝飾", x+2, y+h/2, x+w-2, y+h/2, "#b99f77", .5)
            count = max(3, round(w/18))
            for index in range(count):
                cx = x+6+index*(w-12)/(count-1)
                for side in (-1, 1):
                    chair(cx, y+h/2+side*9, f"{identifier}-chair-{index+1}-{'t' if side < 0 else 'b'}", False)

    # Cut the red-marked verandas from the floor itself, not just its paint.
    add("地板", "path", "building-floor", "一樓主體地板",
        d="M118,70 H370 V130 H790 V574 H70 V202 H118 Z", fill=FLOOR)
    rect("地板", 167, 107, 202, 219, "#e2e9d8", "seven-eleven-floor", "7-11完整店面範圍")
    rect("地板", 167, 395, 134, 178, "#eee2cd", "mcdonalds-floor", "麥當勞完整店面範圍")
    rect("地板", 72, 264, 43, 88, "#dbe5df", "recycling-area-floor", "回收區")
    rect("地板", 98, 112, 21, 30, "#dce4db", "upper-left-porch", "左上門外平台")
    rect("地板", 576, 110, 24, 23, "#dce4db", "upper-stair-landing", "上方短階梯")
    for area in ((118, 70, 252, 60), (118, 130, 672, 72), (70, 202, 720, 372)):
        tiles(*area)

    # Exterior boundary with real gaps at visible doorways.
    wall(118, 70, 370, 70, "upper-left-top-wall")
    wall(118, 70, 118, 118)
    wall(118, 138, 118, 202)
    door(118, 128, 20, vertical=True, double=True, flip=True)
    wall(370, 70, 370, 77)
    wall(370, 95, 370, 130)
    door(370, 86, 18, vertical=True)
    wall(370, 130, 576, 130, width=1.5)
    wall(600, 130, 790, 130, width=1.5)
    wall(790, 130, 790, 420)
    wall(790, 464, 790, 574)
    door(790, 442, 28, vertical=True, double=True)
    wall(70, 202, 118, 202)
    wall(70, 202, 70, 358)
    wall(70, 388, 70, 574)
    door(70, 373, 26, vertical=True, double=True)
    wall(70, 574, 142, 574)
    wall(162, 574, 312, 574)
    door(152, 574, 20, flip=True)
    wall(338, 574, 370, 574)
    wall(580, 574, 590, 574)
    wall(610, 574, 790, 574, width=1.5)
    door(600, 574, 20, double=True, flip=True)
    # Glazing is decoration over a blocking wall, never an invisible opening.
    for x in range(176, 350, 34):
        line("裝飾", x, 70, x+25, 70, "#a0b7b3", 1.2)
    for x in range(388, 774, 68):
        column(x, 130, 3.5)
    for y in range(114, 128, 3):
        line("裝飾", 578, y, 598, y, "#96a392", .8)

    # 7-Eleven: preserve the large room, west door, columns and broad bottom gap.
    wall(118, 146, 166, 146)
    wall(166, 106, 370, 106)
    wall(166, 106, 166, 214)
    wall(166, 234, 166, 326)
    door(166, 224, 20, vertical=True, flip=True)
    wall(118, 202, 118, 318)
    wall(370, 106, 370, 338)
    wall(166, 326, 300, 326)
    for x in (230, 300):
        for y in (132, 200, 314):
            column(x, y, 4)
    # Simplified shelf islands are explicitly visual equipment, not surveyed fixtures.
    for x in (212, 256, 300):
        for y in (174, 224):
            rect("裝飾", x, y, 25, 7, "#b1baaa", name="7-11陳列架示意", stroke="#81917e")
            line("裝飾", x+1, y+3.5, x+24, y+3.5, "#e1dcc4", 1)
    rect("牆面", 178, 284, 58, 12, "#b2beb3", "seven-eleven-counter", "7-11收銀檯", "#7c9283")
    rect("裝飾", 180, 286, 54, 8, "#c9d0be", name="7-11收銀檯面")
    rect("裝飾", 178, 112, 180, 15, "#f2efe4", "seven-eleven-sign")
    for y, color in ((113, "#e08641"), (116, "#68866a"), (119, "#bf5b4a")):
        rect("裝飾", 180, y, 176, 2, color)
    label("7-11", 268, 147, 12, "#456b56", "area")

    # Six named food stalls. The customer-facing counters are genuine blockers.
    for index, (names, accent) in enumerate(STALLS):
        x, center = 370+70*index, 405+70*index
        wall(x, 158, center-11, 158)
        wall(center+11, 158, x+70, 158)
        door(center, 158, 22, double=True)
        wall(x, 158, x, 338, width=2.2)
        wall(x, 288, x+54, 288, width=1.2)
        rect("牆面", x+1.2, 326, 67.6, 12, "#b7a58a", f"stall-{index+1}-counter",
             " ".join(names)+"・不可穿越櫃檯", EDGE, 1)
        rect("裝飾", x+3, 328, 64, 6, "#d5c9b0", name="櫃檯檯面")
        line("裝飾", x+4, 336, x+66, 336, accent, 1.2)
        rect("裝飾", x+5, 298, 60, 17, accent, name="攤位識別色帶")
        for row, name in enumerate(names):
            label(name, center, 304+(row-(len(names)-1)/2)*7.2, 6, "#fff6df")
        # Equipment uses a quiet generic vocabulary; no unverified store-specific floor plan.
        rect("裝飾", x+7, 244, 38, 10, "#b6bdb1", name="備餐設備示意", stroke="#8a988b")
        rect("裝飾", x+49, 211, 12, 25, "#d2d6cd", name="設備櫃示意", stroke="#8a988b")
        if index == 1:
            # Bamboo steamers and buns: a small pictogram, not an equipment survey.
            for offset in (0, 3):
                add("裝飾", "ellipse", name="蒸籠示意", cx=center-12, cy=245+offset,
                    rx=10, ry=3, fill="#cfb48a", stroke="#9b8769", stroke_width=.6)
            for offset in (-5, 0, 5):
                add("裝飾", "circle", cx=center-12+offset, cy=244, r=2, fill="#f7eed6")
        elif index in (0, 3):
            add("裝飾", "ellipse", name="餐盤示意", cx=center-12, cy=248, rx=12, ry=4,
                fill="#ecebdc", stroke="#8a988b", stroke_width=.6)
            add("裝飾", "ellipse", cx=center-15, cy=248, rx=5, ry=2.3,
                fill="#9a7853" if index == 0 else "#b28c5d")
            add("裝飾", "ellipse", cx=center-6, cy=248, rx=3.5, ry=2.3, fill="#f3e7c9")
        elif index in (2, 4):
            for offset, color in ((0, "#b2966e"), (10, "#91a477"), (20, "#cbba8b")):
                rect("裝飾", x+10+offset, 246, 8, 5, color, name="保溫餐盤示意")
        else:
            for offset in (0, 12):
                rect("裝飾", x+11+offset, 245, 9, 7, "#dfc38b", name="吐司示意", stroke="#ad936d", width=.5)
        column(x, 202, 4)
        column(x, 288, 4)
    wall(790, 158, 790, 338)
    column(608, 202, 4)
    column(608, 284, 4)
    label("上方通廊", 478, 143, 5.5)
    label("櫃檯前通道", 570, 360, 6.5)

    # Left service strip: unidentified cells remain closed, as in the source workflow.
    closed_room(70, 202, 30, 52, "room-upper-left-cell", "未標用途隔間")
    closed_room(120, 318, 44, 34, "room-accessible-wc", "無障礙廁所")
    label("無障礙", 142, 330, 4.8)
    label("廁所", 142, 340, 4.8)
    for index, (x, y, w, h) in enumerate(((70, 408, 40, 82), (70, 490, 40, 24),
                                        (70, 514, 40, 24), (70, 538, 40, 36),
                                        (126, 410, 38, 82), (126, 492, 38, 55),
                                        (166, 326, 48, 26), (214, 326, 20, 26)), 1):
        closed_room(x, y, w, h, f"room-left-cell-{index}", "左側隔間・用途未標示")
    rect("裝飾", 132, 548, 20, 2, "#ac805c", name="封閉小隔間門葉示意")
    label("左側通道", 143, 395, 5.5)

    # McDonald's occupies the entire highlighted bay. The purple mark gives
    # its vertical serving counter; it replaces the old right-side thin wall.
    wall(166, 394, 302, 394)
    wall(166, 394, 166, 476)
    wall(166, 492, 166, 574)
    door(166, 484, 16, vertical=True, flip=True)
    rect("裝飾", 168, 396, 132, 16, "#b45c4b", name="麥當勞招牌識別色帶")
    label("麥當勞", 234, 404, 8, "#ffe394", "area")
    rect("牆面", 288, 414, 14, 148, "#b59e7b", "mcdonalds-counter", "麥當勞右側縱向櫃檯", "#8d826d", .9)
    rect("裝飾", 290, 416, 10, 144, "#d9c39a", name="麥當勞櫃檯檯面")
    line("裝飾", 301, 419, 301, 557, "#b45c4b", 1)
    for y in (432, 478, 524):
        rect("裝飾", 275, y, 8, 18, "#5f6e65", name="點餐菜單螢幕示意")
        rect("裝飾", 276.5, y+1.5, 5, 6, "#e6d6b1")
        line("裝飾", 277, y+10, 281, y+10, "#e4d8bf", .6)
        line("裝飾", 277, y+14, 281, y+14, "#e4d8bf", .6)
    column(234, 574, 5)
    column(300, 574, 5)

    # Move the complete pair up by 44; both bottom edges now meet wall y=574.
    closed_room(370, 486, 104, 88, "room-studio-a", "studio A")
    closed_room(474, 486, 106, 88, "room-juice-shop", "果汁店")
    rect("裝飾", 377, 493, 90, 15, "#5f655f", name="studio A識別色帶")
    label("studio A", 422, 501, 9, "#f4f0df", "area")
    rect("裝飾", 413, 524, 18, 27, "#89978f", name="展示裝置示意", stroke="#627067")
    rect("裝飾", 415, 526, 14, 21, "#d3ded8")
    rect("裝飾", 481, 493, 92, 15, "#9aa77b", name="果汁店識別色帶")
    label("果汁店", 527, 501, 8, "#fff8df", "area")
    # The visible short partition sits inside the already blocked shop area.
    line("裝飾", 474, 534, 496, 534, EDGE, 1.4, "juice-shop-inner-partition", "原圖可見內部分隔短線")
    for x in (510, 532):
        rect("裝飾", x, 533, 12, 15, "#dddcc0", name="果汁設備示意", stroke="#9d9e86")
        rect("裝飾", x+1.5, 538, 9, 8, "#cfb77e" if x == 510 else "#adbf8c")
        rect("裝飾", x-1, 548, 14, 4, "#9eac9f")

    # Blue annotation: one row of 11 vertical tables, then 2+2+1 horizontal.
    for index, center_x in enumerate(VERTICAL_TABLE_X, 1):
        long_table(center_x-4, 365, 8, 88, f"dining-table-v-{index:02}", vertical=True)
    for index, (x, y, length) in enumerate(HORIZONTAL_TABLES, 1):
        long_table(x, y, length, 8, f"dining-table-h-{index:02}")
    label("公共用餐區", 535, 468, 8, "#688273", "area")

    # Orange circles identify four bins: two stacked, then a smaller pair.
    label("回收區", 94, 261, 5.5)
    for index, (cx, cy, w, h) in enumerate(((95, 283, 12, 16), (95, 310, 12, 16),
                                          (79, 342, 9, 10), (95, 342, 9, 10)), 1):
        rect("牆面", cx-w/2, cy-h/2, w, h, "#879f91", f"recycling-bin-{index}", "回收桶", "#637f70", .7)
        rect("裝飾", cx-w/2+.6, cy-h/2+.6, w-1.2, h*.45, "#bfad7e", name="回收桶上蓋")
        add("裝飾", "ellipse", cx=cx, cy=cy-h*.2, rx=w*.29, ry=h*.13,
            fill="#536d60", name="回收桶投入口")
    # Columns are taken from visible structural positions, not furniture guesses.
    for x, y in ((118, 70), (166, 146), (166, 326), (370, 130), (790, 130),
                 (790, 574), (370, 574), (580, 574), (646, 574), (716, 574)):
        column(x, y, 4)

    label("小吃部 1F", 70, 35, 11, "#edf2e8", "area", "start")
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)+b"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=indoor_map_path("foodcourt-1f"))
    parser.add_argument("--force", action="store_true", help="覆寫前確認尚未在SVG手動標點或修改")
    args = parser.parse_args()
    if args.output.exists() and not args.force:
        parser.error("輸出已存在；請改用 --output 另存，以保留手工修改及檢查點。")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(build())
    print(args.output.resolve())


if __name__ == "__main__":
    main()
