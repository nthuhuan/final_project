"""Wind Cloud Hall 1F entrance hall, with 水木書苑 as a separate enclosed venue."""
from indoor_art import Art, quadratic, EDGE, FLOOR
from stair_art import draw_switchback_stairs

# Exact intersection of the south entrance curve with the dividing wall x = p(2538, y).
SPLIT_POINT = (770.24, 528.706)
INTERACTIVE_FILL = "#c1c8b2"
CHECKPOINT_STYLE = (
    "fill:#fcffa9;fill-opacity:1;stroke:none;stroke-width:4.25838;"
    "stroke-linecap:round;stroke-linejoin:round;stroke-opacity:1"
)


def p(x, y):
    return (80 + (x - 1100) * .48, 100 + (y - 1000) * .48)


def south_curve():
    return quadratic(p(2660, 1830), p(2510, 1855), p(2465, 2040))


def build():
    a = Art(1)
    a.root.find("{*}desc").text = (
        "風雲樓一樓入口廳平面圖；左側水木書苑改為獨立場景，此處以灰綠色不可進入外廓標示，"
        "需由入口互動點進入水木書苑詳細地圖。右側保留大門、入口廳、電梯與樓梯互動點。"
    )
    curve = south_curve()

    # Walkable entrance hall and vertical circulation core on the east side.
    entrance_outline = [
        p(2538, 1230), p(2552, 1138), p(2655, 1138), (829, 119), (917, 119),
        (917, 275.2), p(2920, 1365),
        *quadratic(p(2920, 1365), p(2960, 1365), p(2960, 1410)),
        p(2960, 1600),
        *quadratic(p(2960, 1600), p(2960, 1640), p(2918, 1640)),
        p(2845, 1640), p(2845, 1785), p(2670, 1785), p(2660, 1830),
        *curve[:8], SPLIT_POINT,
    ]
    a.floor(entrance_outline, "floor-entrance-hall")

    # Solid non-walkable envelope for 水木書苑 (entered via its doorway portal).
    bookshop_envelope = [
        p(1255, 1722), p(1390, 1722),
        *quadratic(p(1390, 1722), p(1445, 1722), p(1445, 1675)),
        p(1445, 1380), p(1655, 1380),
        *quadratic(p(1655, 1380), p(1725, 1380), p(1725, 1292)),
        p(1860, 1292), p(2065, 1292), p(2080, 1230),
        p(2250, 1230), p(2250, 1123), p(2538, 1123),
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
    a.closed(bookshop_envelope, "bookshop-envelope", "水木書苑（由入口進入詳細圖）", INTERACTIVE_FILL)

    # Public lift and aligned 1F switchback core stair (counter-clockwise UP).
    x, y = p(2555, 1142)
    a.lift(x, y, 88 * .48, 80 * .48, "lift-2")
    a.wall(829, 119, 829, 189, "core-stair-left-wall")
    draw_switchback_stairs(
        a, 829, 119, 88, 88,
        entry_end="bottom", key="core-stairs", role="bottom",
        identifier="core-stairs", entry_depth=18.0, turn_depth=20.0,
    )
    a.label("電梯", *p(2600, 1272), 7)

    # Decorative threshold and door leaves at the bookshop entrance (non-walkable boundary remains sealed).
    a.line("裝飾", *p(2538, 1445), *p(2538, 1545), FLOOR, 3, name="水木書苑入口門檻示意")
    a.door(*p(2538, 1495), width=100 * .48, vertical=True, double=True, flip=True)
    bx, by = p(1960, 1650)
    a.label("水木書苑", bx, by - 4, 22, color="#35493e", kind="area")
    a.label("Shui-Mu Bookshop", bx, by + 20, 9, color="#526159", kind="area")
    a.label("水木書苑入口", 815, 306, 7.5)
    a.label("入口廳", *p(2702, 1660), 10, kind="area")

    # Two rows of entrance door symbols are decorative leaves, with open circulation between them.
    for index, cx in enumerate((2765, 2895), 1):
        a.door(*p(cx, 1500), width=88 * .48, vertical=True, double=True,
               flip=bool(index % 2))
        for cy in (1404, 1596):
            a.column(*p(cx, cy), 18 * .48, 14 * .48)
    a.label("大門", *p(2895, 1622), 8)

    # Preserve original authored portal IDs/coordinates, and add the 水木書苑 entrance portal.
    for identifier, label, cx, cy in (
        ("path113-1-1", "風雲樓2樓", 845.18884, 198.90218),
        ("path113-1-1-1", "風雲樓1", 909.76959, 340.55783),
        ("path113-1-1-5", "選擇樓層", 798.56384, 212.89273),
        ("fengyun-1f-bookshop-portal", "水木書苑", 788.0, 337.6),
    ):
        a.add("互動點", "circle", identifier=identifier, name=label,
              cx=cx, cy=cy, r=3.7966969, style=CHECKPOINT_STYLE)
    return a


def validation_cases():
    def pt(x, y):
        return [round(80 + (x - 1100) * .48), round(100 + (y - 1000) * .48)]

    targets = [
        ("入口門組", pt(2915, 1510)),
        ("入口廳", pt(2700, 1670)),
        ("水木書苑入口前", [788, 338]),
        ("電梯廳", pt(2655, 1290)),
        ("電梯互動點", [799, 213]),
        ("樓梯平台", [873, 198]),
        ("樓梯踏階", [895, 165]),
        ("樓梯轉折", [895, 130]),
        ("大門互動點", [910, 341]),
    ]
    return {
        "expected_size": [1150, 900],
        "radius": 1,
        "no_checkpoints": False,
        "required_checkpoint_names": ["風雲樓1", "風雲樓2樓", "選擇樓層", "水木書苑"],
        "walkable_points": [{"name": n, "point": v} for n, v in targets],
        "blocked_points": [{"name": n, "point": pt(x, y)} for n, x, y in (
            ("紅線外左翼", 1100, 1600),
            ("紅線外北側", 2100, 1100),
            ("水木書苑色塊中央", 1960, 1650),
            ("水木書苑色塊北側", 2390, 1180),
            ("水木書苑色塊門後", 2490, 1495),
            ("水木書苑色塊南側", 1950, 2250),
            ("移除職員電梯後仍在輪廓外", 2600, 1080),
            ("公共電梯", 2600, 1180),
            ("分隔牆上段", 2538, 1360),
            ("分隔牆下段", 2538, 1720),
        )] + [
            {"name": "樓梯中隔", "point": [873, 165]},
            {"name": "一樓封閉下樓側", "point": [850, 165]},
        ],
        "route_groups": [{
            "name": "大門至入口廳、電梯、樓梯與水木書苑入口",
            "start": pt(2820, 1500),
            "points": [{"name": n, "point": v} for n, v in targets],
        }],
        "blocked_probes": [
            {"name": "入口廳分隔牆", "start": pt(2558, 1360), "direction": [-1, 0], "max_displacement": 10},
            {"name": "水木書苑入口須以互動進入", "start": [788, 338], "direction": [-1, 0], "max_displacement": 17},
        ],
        "closeups": [
            {"name": "entrance-and-bookshop-portal", "center": pt(2690, 1460), "zoom": 3},
        ],
    }
