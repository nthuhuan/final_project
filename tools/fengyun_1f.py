"""Wind Cloud Hall 1F, traced from the user's annotated public footprint."""
from indoor_art import Art, quadratic, EDGE
from bookshop_displays import add_bookshop_displays, extend_validation_cases
 

def build():
    a = Art(1)
    # Trace in the supplied photo's coordinate space, then apply one uniform scale.
    def p(x, y):
        return (80+(x-1100)*.48, 100+(y-1000)*.48)

    outline = [p(1255, 1722), p(1390, 1722)]
    outline += quadratic(p(1390, 1722), p(1445, 1722), p(1445, 1675))
    outline += [p(1445, 1380), p(1655, 1380)]
    outline += quadratic(p(1655, 1380), p(1725, 1380), p(1725, 1292))
    outline += [p(1860, 1292), p(2065, 1292), p(2080, 1230), p(2538, 1230),
                p(2552, 1138), p(2655, 1138), p(2660, 1040), p(2845, 1040),
                p(2845, 1365), p(2920, 1365)]
    outline += quadratic(p(2920, 1365), p(2960, 1365), p(2960, 1410))
    outline += [p(2960, 1600)]
    outline += quadratic(p(2960, 1600), p(2960, 1640), p(2918, 1640))
    outline += [p(2845, 1640), p(2845, 1785), p(2670, 1785), p(2660, 1830)]
    outline += quadratic(p(2660, 1830), p(2510, 1855), p(2465, 2040))
    outline += quadratic(p(2465, 2040), p(2450, 2080), p(2375, 2080))
    outline += quadratic(p(2375, 2080), p(2250, 2080), p(2195, 2220))
    outline += [p(2195, 2340)]
    outline += quadratic(p(2195, 2340), p(2160, 2460), p(2020, 2460))
    outline += quadratic(p(2020, 2460), p(1850, 2460), p(1800, 2290))
    outline += [p(1450, 2250)]
    outline += quadratic(p(1450, 2250), p(1255, 2250), p(1255, 2050))
    a.floor(outline, "floor-bookshop-and-entrance")

    # The counter is behind the north edge, facing the bookstore's public area.
    north_room = [p(2250, 1123), p(2538, 1123), p(2538, 1230), p(2250, 1230)]
    a.closed(north_room, "room-north-service", "北側櫃檯後場")
    x, y = p(2274, 1210)
    a.counter(x, y, 240*.48, 18*.48, "north-counter")
    a.label("櫃檯", *p(2390, 1190), 7)

    # Only the public lift is shown; the upper staff lift is outside this floor.
    x, y = p(2555, 1142)
    a.lift(x, y, 88*.48, 80*.48, "lift-2")
    x, y = p(2670, 1050)
    a.stairs(x, y, 48*.48, 140*.48, "core-stair-left", label=False)
    # The opposite ascending flight is overhead and not visible on 1F.
    x, y = p(2719, 1090)
    a.rect("牆面", x, y, 53*.48, 100*.48, "#b9c1b2", "core-stair-well", "樓梯中井", EDGE, 1)
    a.label("樓梯", *p(2750, 1224), 7)
    a.label("電梯", *p(2600, 1272), 7)

    # The long wall separates the entrance hall from 水木書苑, with the original double doorway.
    for y1, y2 in ((1230, 1445), (1545, 1875)):
        a.wall(*p(2538, y1), *p(2538, y2), width=2.2)
    a.door(*p(2538, 1495), width=100*.48, vertical=True, double=True, flip=True)
    a.label("水木書苑", *p(1960, 1650), 16, kind="area")
    a.label("入口廳", *p(2702, 1660), 10, kind="area")

    # The basement access is enclosed, with the same solid treatment as columns.
    for cx, cy, w, h in ((1650, 1805, 55, 78), (1975, 1815, 55, 78),
                         (1518, 2040, 55, 63), (1645, 2045, 55, 63)):
        a.column(*p(cx, cy), w*.48, h*.48)
    x, y = p(1785, 1885)
    a.rect("牆面", x, y, 200*.48, 170*.48, EDGE,
           "bookshop-basement-enclosure", "地下室入口封閉區")
    a.rect("裝飾", x+1, y+1, 200*.48-2, 170*.48-2, "#b2b6a5")

    # Two rows of entrance door symbols are decorative leaves, with open circulation between them.
    for index, cx in enumerate((2765, 2895), 1):
        a.door(*p(cx, 1500), width=88*.48, vertical=True, double=True,
               flip=bool(index%2))
        for cy in (1404, 1596):
            a.column(*p(cx, cy), 18*.48, 14*.48)
    a.label("大門", *p(2895, 1622), 8)
    a.door(*p(2195, 2320), width=82*.48, vertical=True, double=True, flip=True)
    a.label("出口", *p(2090, 2370), 7)
    add_bookshop_displays(a)
    return a


def validation_cases():
    def p(x, y):
        return [round(80+(x-1100)*.48), round(100+(y-1000)*.48)]
    targets = [("入口門組", p(2915, 1510)), ("入口廳", p(2700, 1670)),
               ("書苑門洞", p(2538, 1495)), ("水木書苑中央", p(1950, 1650)),
               ("書苑上緣", p(1810, 1430)), ("櫃檯前", p(2370, 1300)),
               ("電梯廳", p(2655, 1290)), ("樓梯平台", p(2755, 1208)),
               ("樓梯踏階", p(2690, 1120)), ("書苑左側", p(1350, 1860)),
               ("書苑南側", p(1600, 2180)), ("地下室圍區左側", p(1750, 1960)),
               ("地下室圍區右側", p(2020, 1960)), ("地下室圍區上側", p(1885, 1840)),
               ("地下室圍區下側", p(1885, 2100)),
               ("南端出口", p(2125, 2330)), ("曲線通道", p(2450, 1960))]
    cases = {
        "expected_size": [1150, 900], "radius": 1, "no_checkpoints": True,
        "walkable_points": [{"name": n, "point": v} for n, v in targets],
        "blocked_points": [{"name": n, "point": p(x, y)} for n, x, y in (
            ("紅線外左翼", 1100, 1600), ("紅線外北側", 2100, 1100),
            ("櫃檯後場", 2390, 1150), ("櫃檯本體", 2390, 1220),
            ("移除職員電梯後仍在輪廓外", 2600, 1080), ("公共電梯", 2600, 1180),
            ("地下室原直梯", 1810, 1940), ("地下室原橫梯", 1900, 1990),
            ("地下室封閉邊緣", 1970, 2040),
            ("梯中井", 2742, 1140), ("分隔牆上段", 2538, 1360),
            ("分隔牆下段", 2538, 1720), ("柱一", 1650, 1805),
            ("柱二", 1975, 1815), ("柱三", 1518, 2040), ("柱四", 1645, 2045))],
        "route_groups": [{"name": "大門至書苑與南出口", "start": p(2820, 1500),
                          "points": [{"name": n, "point": v} for n, v in targets]}],
        "blocked_probes": [
            {"name": "入口廳分隔牆", "start": p(2558, 1360), "direction": [-1, 0], "max_displacement": 10},
            {"name": "前檯不可穿越", "start": p(2390, 1250), "direction": [0, -1], "max_displacement": 13},
            {"name": "地下室圍區不可穿越", "start": p(1760, 1960), "direction": [1, 0], "max_displacement": 13}],
        "closeups": [{"name": "entrance-and-core", "center": p(2690, 1390), "zoom": 3},
                     {"name": "bookshop-basement", "center": p(1850, 1950), "zoom": 3}]
    }
    return extend_validation_cases(cases)
