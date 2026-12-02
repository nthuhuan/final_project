"""Editable Fengyun 2F, following the user's red/black/purple/blue markup."""
from indoor_art import Art, quadratic, EDGE, WALL
from stair_art import draw_switchback_stairs


def outline():
    """Photo direction retained; outside the red outline stays outside the floor."""
    points = [(589, 91), (879, 91), (879, 184), (919, 184), (919, 145)]
    points += [(1007, 145)]
    points += [(1007, 507), (955, 507)]
    points += quadratic((955, 507), (871, 496), (846, 551))[1:]
    points += quadratic((846, 551), (828, 577), (828, 604))[1:]
    points += quadratic((828, 604), (822, 630), (778, 635))[1:]
    points += quadratic((778, 635), (723, 639), (722, 697))[1:]
    points += quadratic((722, 697), (719, 798), (642, 813))[1:]
    points += quadratic((642, 813), (547, 819), (536, 705))[1:]
    points += [(400, 704)]
    points += quadratic((400, 704), (300, 710), (300, 615))[1:]
    points += [(300, 473)]
    points += quadratic((300, 473), (300, 421), (264, 420))[1:]
    points += [(116, 420)]
    points += quadratic((116, 420), (80, 420), (80, 385))[1:]
    points += [(80, 298)]
    points += quadratic((80, 298), (80, 213), (190, 214))[1:]
    points += [(289, 214), (289, 208), (369, 208)]
    points += quadratic((369, 208), (392, 210), (392, 229))[1:]
    points += [(392, 245), (477, 245), (477, 277), (486, 277),
               (486, 265), (589, 265)]
    return points


LONG_TABLES = (
    (244, 242, 10, 120, "left-vertical-1"),
    (285, 242, 10, 131, "left-vertical-2"),
    (353, 264, 116, 10, "left-horizontal-1"),
    (347, 301, 120, 10, "left-horizontal-2"),
    (347, 351, 125, 10, "left-horizontal-3"),
    (694, 244, 139, 10, "right-horizontal-1"),
    (695, 304, 138, 10, "right-horizontal-2"),
    (682, 350, 174, 10, "right-horizontal-3"),
    (694, 137, 10, 74, "upper-vertical"),
    (778, 172, 47, 47, "upper-square"),
    (635, 604, 10, 88, "lower-vertical-1"),
    (681, 604, 10, 88, "lower-vertical-2"),
)
ROUND_TABLES = (
    (337, 606, 14, 18), (427, 612, 14, 18), (516, 617, 14, 18),
    (342, 661, 14, 17), (432, 675, 14, 17), (516, 676, 14, 17),
    (585, 745, 14, 18), (654, 750, 14, 18),
)


def build():
    a = Art(2, 1150, 900)
    a.floor(outline())
    # The printed northern boundary has a closed door. It is visual only here:
    # do not reconnect the curved cap excluded by the user's red outline.
    a.door(758, 91, 20)
    a.line("裝飾", 748, 91, 768, 91, "#ac805c", 1.4, name="上方封閉門葉")

    # The north-left stall has its kitchen above, while its counter faces right.
    # A generic facing='right' stall would put the kitchen on the wrong side.
    a.rect("牆面", 589, 91, 62, 132, "#d1d3c7", "f2-stall-01", "未命名攤位", EDGE, 1.5)
    a.rect("裝飾", 590, 92, 60, 73, "#a6afa4", name="廚房後場")
    a.rect("裝飾", 594, 96, 51, 7, "#cbd2c7", stroke="#7c8b80", width=.5)
    a.rect("裝飾", 598, 97, 13, 5, "#9bafa6")
    a.line("裝飾", 590, 165, 650, 165, EDGE, 1)
    a.counter(643, 165, 7, 57, "f2-stall-01-counter")

    # Centre island: three kitchens above, three customer fronts below.
    for i in range(3):
        a.stall(486+55*i, 265, 55, 95, f"f2-stall-{i+2:02}", facing="down")

    # Lower-left and lower-middle rows have the opposite customer-facing side.
    for i in range(2):
        a.stall(348+52*i, 477, 52, 92, f"f2-stall-{i+5:02}", facing="up")
    for i in range(4):
        a.stall(486+55*i, 477, 55, 98, f"f2-stall-{i+7:02}", facing="up")

    # The right pair's back-of-house joins the annotated rear kitchen on the right.
    for i in range(2):
        a.stall(789+82*i, 410, 82, 123, f"f2-stall-{i+11:02}", facing="up")
    a.rect("牆面", 953, 434, 54, 73, "#a6afa4", "f2-right-rear-kitchen", "廚房後場", EDGE, 1.5)
    a.rect("裝飾", 958, 440, 44, 8, "#cbd2c7", stroke="#7c8b80", width=.5)

    # The upper staff lift lies outside the public outline and is omitted.
    # Retain one public lift; the separate left-hand X and room below it are
    # one closed tool room, filled like the structural columns, with no access.
    a.lift(879, 186, 38, 39, "f2-lift-lower")
    a.rect("牆面", 843, 184, 36, 131, EDGE, "f2-tool-room", "封閉工具間", EDGE, 1.8)
    a.rect("裝飾", 844.5, 185.5, 33, 128, "#b2b6a5", name="實心工具間")
    a.label("工具間", 861, 270, 7)
    a.wall(919, 145, 919, 215, "f2-core-stair-left-wall")
    draw_switchback_stairs(
        a, 919, 145, 88, 88,
        entry_end="bottom", key="core-stairs", role="middle",
        identifier="f2-core-stairs", entry_depth=18.0, turn_depth=20.0,
    )
    a.label("電梯廳", 943, 274, 8)

    # The rectangle below the core is a public foyer, never a solid room.
    a.wall(879, 225, 879, 315)
    for x1, x2 in ((879, 927), (959, 1007)):
        a.wall(x1, 315, x2, 315)
    a.door(943, 315, 32)

    for x, y, w, h, identifier in LONG_TABLES:
        a.table(x, y, w, h, "f2-table-"+identifier)
    for i, (x, y, rx, ry) in enumerate(ROUND_TABLES, 1):
        a.round_table(x, y, rx, ry, f"f2-round-table-{i:02}")

    a.recycling(128, 301, "f2-recycling", vertical=True, count=4)
    a.label("公共用餐區", 414, 395, 9, kind="area")
    a.label("公共通道", 750, 389, 8)
    return a


def validation_cases():
    public = [
        ("左翼上方通道", (198, 235)), ("左翼兩縱桌之間", (270, 305)),
        ("左翼回收區前", (165, 336)), ("左中橫桌上方", (410, 248)),
        ("左中兩橫桌間", (408, 288)), ("中島櫃檯前", (567, 375)),
        ("下左攤位前", (400, 464)), ("下中攤位前", (595, 463)),
        ("右側兩攤前", (870, 393)), ("主通道下段", (750, 530)),
        ("上方長桌左側", (677, 178)), ("上方方桌左側", (750, 194)),
        ("上方橫桌上側", (740, 232)), ("右中桌間", (765, 330)),
        ("下方兩排小桌間", (432, 646)), ("下方縱桌間", (663, 646)),
        ("下方圓弧端部", (620, 784)),
        ("電梯前廳", (943, 282)), ("前廳唯一門洞", (943, 315)),
        ("前廳門洞內側", (943, 304)), ("前廳門洞外側", (943, 328)),
        ("工具間左側通道", (835, 280)), ("梯廳平台", (963, 224)),
        ("樓梯左踏階", (940, 190)), ("樓梯右踏階", (985, 190)),
        ("樓梯轉折左", (940, 155)), ("樓梯轉折右", (985, 155)),
    ]
    blocked = [
        ("上方廚房", (618, 130)), ("上方直櫃檯", (646, 192)),
        ("中島廚房", (565, 284)), ("中島前檯", (565, 356)),
        ("下左後廚", (370, 550)), ("下中後廚", (622, 553)),
        ("右側後廚", (870, 505)), ("右側附屬廚房", (980, 474)),
        ("刪除職員電梯後的輪廓外", (899, 165)), ("保留的公共電梯井", (899, 206)),
        ("工具間原X區", (861, 205)), ("工具間中段", (861, 250)),
        ("工具間延伸下段", (861, 300)),
        ("前廳左側實牆", (922, 315)), ("前廳原右門改實牆", (985, 315)),
        ("樓梯中隔", (963, 190)), ("回收桶", (135, 324)),
        ("紅線外上方弧帽", (727, 40)), ("紅線外左上扇形區", (360, 160)),
        ("紅線外左下梯區", (205, 454)),
    ]
    counters = [((646, 192), (661, 192))]
    counters += [((513.5+55*i, 356), (513.5+55*i, 373)) for i in range(3)]
    counters += [((374+52*i, 481), (374+52*i, 464)) for i in range(2)]
    counters += [((513.5+55*i, 481), (513.5+55*i, 464)) for i in range(4)]
    counters += [((830+82*i, 414), (830+82*i, 396)) for i in range(2)]
    for i, (solid, approach) in enumerate(counters, 1):
        blocked.append((f"第{i}座櫃檯", solid))
        public.append((f"第{i}座櫃檯前", approach))
    for x, y, w, h, identifier in LONG_TABLES:
        blocked.append(("餐桌:"+identifier, (x+w/2, y+h/2)))
        if h > w:
            blocked.append(("座椅:"+identifier, (x-4, y+6)))
            public.append(("餐桌旁:"+identifier, (x-11, y+h/2)))
        else:
            blocked.append(("座椅:"+identifier, (x+6, y-4)))
            public.append(("餐桌旁:"+identifier, (x+w/2, y+h+12)))
    for i, (x, y, rx, _) in enumerate(ROUND_TABLES, 1):
        blocked.append((f"小餐桌:{i}", (x, y)))
        blocked.append((f"小餐桌座椅:{i}", (x-rx-4, y)))
        public.append((f"小餐桌旁:{i}", (x+rx+10, y)))
    return {
        "expected_size": [1150, 900], "radius": 1, "no_checkpoints": True,
        "walkable_points": [{"name": n, "point": list(p)} for n, p in public],
        "blocked_points": [{"name": n, "point": list(p)} for n, p in blocked],
        "route_groups": [{"name": "2F連續公共區", "start": [200, 385],
                          "points": [{"name": n, "point": list(p)} for n, p in public]}],
        "blocked_probes": [
            {"name": "公共側不能穿中島櫃檯", "start": [565, 380], "direction": [0, -1],
             "seconds": 2, "max_displacement": 24},
            {"name": "公共側不能穿下排櫃檯", "start": [595, 462], "direction": [0, 1],
             "seconds": 2, "max_displacement": 16},
            {"name": "工具間不能從左側進入", "start": [830, 280], "direction": [1, 0],
             "seconds": 1, "max_displacement": 14},
            {"name": "前廳原右門不能穿牆", "start": [985, 330], "direction": [0, -1],
             "seconds": 1, "max_displacement": 16},
        ],
        "closeups": [
            {"name": "centre-stalls-and-tables", "center": [530, 328], "zoom": 3},
            {"name": "lower-stalls-and-dining", "center": [548, 610], "zoom": 3},
            {"name": "upper-counter-and-core", "center": [813, 191], "zoom": 3},
            {"name": "left-dining-and-recycling", "center": [251, 318], "zoom": 3},
        ],
    }
