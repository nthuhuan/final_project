"""Standalone 水木書苑 interior, separated from Wind Cloud Hall 1F."""
from indoor_art import Art, quadratic, EDGE, FLOOR
from bookshop_displays import add_bookshop_displays, extend_validation_cases
from fengyun_1f import p, south_curve, SPLIT_POINT, CHECKPOINT_STYLE


def build():
    a = Art("bookshop", width=925, height=900, slug="fengyun-bookshop",
            title="國立清華大學風雲樓｜水木書苑")
    a.root.find("{*}desc").text = (
        "水木書苑獨立室內平面圖，由風雲樓一樓入口廳的「水木書苑」互動點進入。"
        "保留原書苑公共地板、北側櫃檯後場、四根結構柱、地下室封閉區、全部商品展示櫃與南側裝飾出口，"
        "並於東側出入口配置「水木書苑」互動點，以及既有的「筆記本」與「櫃檯」互動點。"
    )
    curve = south_curve()

    outline = [
        p(1255, 1722), p(1390, 1722),
        *quadratic(p(1390, 1722), p(1445, 1722), p(1445, 1675)),
        p(1445, 1380), p(1655, 1380),
        *quadratic(p(1655, 1380), p(1725, 1380), p(1725, 1292)),
        p(1860, 1292), p(2065, 1292), p(2080, 1230), p(2538, 1230),
        SPLIT_POINT,
        *curve[8:],
        *quadratic(p(2465, 2040), p(2450, 2080), p(2375, 2080)),
        *quadratic(p(2375, 2080), p(2250, 2080), p(2195, 2220)),
        p(2195, 2340),
        *quadratic(p(2195, 2340), p(2160, 2460), p(2020, 2460)),
        *quadratic(p(2020, 2460), p(1850, 2460), p(1800, 2290)),
        p(1450, 2250),
        *quadratic(p(1450, 2250), p(1255, 2250), p(1255, 2050)),
    ]
    a.floor(outline, "floor-bookshop")

    # The counter is behind the north edge, facing the bookstore's public area.
    north_room = [p(2250, 1123), p(2538, 1123), p(2538, 1230), p(2250, 1230)]
    a.closed(north_room, "room-north-service", "北側櫃檯後場")
    x, y = p(2274, 1210)
    a.counter(x, y, 240 * .48, 18 * .48, "north-counter")
    a.label("櫃檯", *p(2390, 1190), 7)

    # Decorative doorway on the east wall leading back to Wind Cloud Hall 1F.
    a.line("裝飾", *p(2538, 1445), *p(2538, 1545), FLOOR, 3, name="水木書苑出入口門檻示意")
    a.door(*p(2538, 1495), width=100 * .48, vertical=True, double=True, flip=False)
    a.label("出入口", 740, 376, 7.5)
    a.label("水木書苑", *p(1960, 1650), 16, kind="area")

    # Structural columns and sealed basement stair enclosure.
    for cx, cy, w, h in (
        (1650, 1805, 55, 78), (1975, 1815, 55, 78),
        (1518, 2040, 55, 63), (1645, 2045, 55, 63),
    ):
        a.column(*p(cx, cy), w * .48, h * .48)
    x, y = p(1785, 1885)
    a.rect("牆面", x, y, 200 * .48, 170 * .48, EDGE,
           "bookshop-basement-enclosure", "地下室入口封閉區")
    a.rect("裝飾", x + 1, y + 1, 200 * .48 - 2, 170 * .48 - 2, "#b2b6a5")

    # Decorative south exit door.
    a.door(*p(2195, 2320), width=82 * .48, vertical=True, double=True, flip=True)
    a.label("出口", *p(2090, 2370), 7)

    add_bookshop_displays(a)

    # Portal back to 風雲樓 1F plus preserved authored 筆記本 & 櫃檯 action points.
    for identifier, label, cx, cy in (
        ("fengyun-bookshop-portal", "水木書苑", 755.0, 337.6),
        ("path113-1-1-1-8", "筆記本", 509.02328, 683.57556),
        ("path113-1-1-1-1", "櫃檯", 701.99902, 217.29671),
    ):
        a.add("互動點", "circle", identifier=identifier, name=label,
              cx=cx, cy=cy, r=3.7966969, style=CHECKPOINT_STYLE)
    return a


def validation_cases():
    def pt(x, y):
        return [round(80 + (x - 1100) * .48), round(100 + (y - 1000) * .48)]

    targets = [
        ("書苑出入口內側", [755, 338]),
        ("水木書苑中央", pt(1950, 1650)),
        ("書苑上緣", pt(1810, 1430)),
        ("櫃檯前", pt(2370, 1300)),
        ("櫃檯互動點", [702, 217]),
        ("筆記本互動點", [509, 684]),
        ("書苑左側", pt(1350, 1860)),
        ("書苑南側", pt(1600, 2180)),
        ("地下室圍區左側", pt(1750, 1960)),
        ("地下室圍區右側", pt(2020, 1960)),
        ("地下室圍區上側", pt(1885, 1840)),
        ("地下室圍區下側", pt(1885, 2100)),
        ("南端出口", pt(2125, 2330)),
        ("曲線通道", pt(2450, 1960)),
    ]
    cases = {
        "expected_size": [925, 900],
        "radius": 1,
        "no_checkpoints": False,
        "required_checkpoint_names": ["水木書苑", "筆記本", "櫃檯"],
        "walkable_points": [{"name": n, "point": v} for n, v in targets],
        "blocked_points": [{"name": n, "point": pt(x, y)} for n, x, y in (
            ("紅線外左翼", 1100, 1600),
            ("紅線外北側", 2100, 1100),
            ("東側牆外入口廳區", 2620, 1500),
            ("櫃檯後場", 2390, 1150),
            ("櫃檯本體", 2390, 1220),
            ("地下室原直梯", 1810, 1940),
            ("地下室原橫梯", 1900, 1990),
            ("地下室封閉邊緣", 1970, 2040),
            ("東牆上段", 2538, 1360),
            ("東牆下段", 2538, 1720),
            ("柱一", 1650, 1805),
            ("柱二", 1975, 1815),
            ("柱三", 1518, 2040),
            ("柱四", 1645, 2045),
        )],
        "route_groups": [{
            "name": "書苑出入口至全區商品櫃、櫃檯與南出口",
            "start": [755, 338],
            "points": [{"name": n, "point": v} for n, v in targets],
        }],
        "blocked_probes": [
            {"name": "東側出入口須以互動離開", "start": [755, 338], "direction": [1, 0], "max_displacement": 14},
            {"name": "前檯不可穿越", "start": pt(2390, 1250), "direction": [0, -1], "max_displacement": 13},
            {"name": "地下室圍區不可穿越", "start": pt(1760, 1960), "direction": [1, 0], "max_displacement": 13},
        ],
        "closeups": [
            {"name": "bookshop-entrance-and-counter", "center": [720, 285], "zoom": 3},
            {"name": "bookshop-basement", "center": pt(1850, 1950), "zoom": 3},
        ],
    }
    return extend_validation_cases(cases)
