"""Fengyun 3F from the user's public-area, kitchen, counter and table markup."""
import math

from indoor_art import Art, quadratic, arc, FLOOR, EDGE, WALL
from stair_art import draw_switchback_stairs


VERTICAL_TABLES = (
    (584, 350, 110), (622, 350, 100), (660, 350, 115),
    (698, 350, 140), (738, 350, 145), (778, 350, 152),
    (820, 350, 138), (862, 350, 132), (910, 350, 142),
    (958, 350, 146), (1008, 350, 134),
)


def public_outline():
    """Trace the red selection, including its two deep inward cutouts."""
    points = [(78, 208)]
    points += quadratic((78, 208), (76, 190), (96, 208))[1:]
    points += quadratic((96, 208), (128, 245), (190, 244))[1:]
    points += [(266, 244), (282, 236), (282, 170)]
    points += [(345, 170)]
    points += [(345, 325), (490, 310), (482, 65), (674, 58),
               (682, 205), (725, 205), (725, 163), (813, 163), (813, 161), (994, 158)]
    points += quadratic((994, 158), (1047, 159), (1049, 220))[1:]
    points += quadratic((1049, 220), (1063, 355), (1043, 460))[1:]
    points += quadratic((1043, 460), (1030, 535), (989, 534))[1:]
    points += [(813, 525)]
    points += quadratic((813, 525), (790, 555), (741, 553))[1:]
    points += quadratic((741, 553), (648, 540), (638, 605))[1:]
    points += quadratic((638, 605), (645, 655), (594, 679))[1:]
    points += quadratic((594, 679), (508, 700), (501, 753))[1:]
    points += quadratic((501, 753), (512, 827), (463, 854))[1:]
    points += quadratic((463, 854), (403, 893), (347, 853))[1:]
    points += quadratic((347, 853), (302, 823), (300, 743))[1:]
    points += quadratic((300, 743), (283, 669), (310, 596))[1:]
    points += quadratic((310, 596), (340, 528), (346, 490))[1:]
    points += quadratic((346, 490), (364, 422), (291, 362))[1:]
    points += quadratic((291, 362), (250, 328), (190, 297))[1:]
    points += quadratic((190, 297), (137, 296), (111, 280))[1:]
    points += quadratic((111, 280), (77, 270), (78, 208))[1:]
    return points


def _spiral_stairs(a):
    """Walkable flight/fan, with a real center post and curved outer railing."""
    a.stairs(347, 733, 50, 37, "f3-spiral-straight-flight", label=False)
    outside = arc(397, 770, 50, 50, 180, 35, 28)
    a.polygon("裝飾", [(397, 770)]+outside, "#d0d5c9",
              "f3-spiral-fan", "南端旋梯踏階", EDGE, .8)
    for angle in range(35, 181, 13):
        radians = math.radians(angle)
        a.line("裝飾", 397+6*math.cos(radians), 770+6*math.sin(radians),
               397+49*math.cos(radians), 770+49*math.sin(radians), "#8b9b8a", .75)
    a.path("牆面", "M"+" L".join(f"{x:g},{y:g}" for x, y in outside),
           stroke=EDGE, width=1.5, identifier="f3-spiral-outer-railing", name="旋梯外側欄杆")
    a.add("牆面", "circle", "f3-spiral-center-post", "旋梯中心柱",
          cx=397, cy=770, r=4.5, fill=EDGE)
    a.label("旋轉樓梯", 403, 835, 8)


def build():
    a = Art(3, 1150, 900)
    a.floor(public_outline(), "f3-public-floor")

    # Only the red contour is public. The west dining wing and the rounded
    # northern cap from the unmarked drawing are intentionally not recreated.
    # The western approach wraps around its upper staircase into the main stem.
    a.stairs(286, 178, 22, 44, "f3-west-stair-left", label=False)
    a.stairs(320, 178, 22, 44, "f3-west-stair-right", label=False)
    a.rect("牆面", 310, 182, 7, 30, "#a3ad9b", "f3-west-stair-well", "樓梯中央井", EDGE, .9)
    a.label("樓梯", 314, 229, 7)
    a.door(95, 218, width=20, vertical=True)

    # The public upper tower remains a corridor, while its rounded cap is cut.
    a.label("公共通道", 574, 142, 9, kind="area")
    a.door(600, 61, width=20)

    # Stair/elevator core at the north-west corner of the right dining wing.
    # The green-marked upper staff lift is omitted. Only the lower public lift
    # remains; the large X and the long room below it form one closed toolroom.
    a.lift(680, 211, 33, 34, "f3-lift-lower")
    a.rect("牆面", 610, 210, 65, 115, EDGE, "f3-toolroom", "封閉工具間", EDGE, 1.6)
    a.rect("裝飾", 612, 212, 61, 111, "#b2b6a5", name="工具間實體牆內色")
    a.label("工具間", 642, 286, 7)
    a.wall(725, 163, 725, 233, "f3-core-stair-left-wall")
    a.wall(813, 163, 813, 233, "f3-core-stair-right-wall")
    draw_switchback_stairs(
        a, 725, 163, 88, 88,
        entry_end="bottom", key="core-stairs", role="top",
        identifier="f3-core-stairs", entry_depth=18.0, turn_depth=20.0,
    )

    # Yellow lower foyer edge: preserve its shallow recess and one door group.
    # It separates the public elevator/stair lobby from the dining tables.
    a.wall(675, 325, 704, 325, "f3-foyer-west-step")
    a.wall(704, 325, 704, 343, "f3-foyer-west-recess")
    a.wall(704, 343, 722, 343, "f3-foyer-door-wall-left")
    a.wall(772, 343, 786, 343, "f3-foyer-door-wall-right")
    a.wall(786, 343, 786, 325, "f3-foyer-east-recess")
    a.wall(786, 325, 813, 325, "f3-foyer-east-step")
    a.door(747, 343, width=50, flip=True)
    a.label("電梯廳", 750, 287, 8)

    # Three upper-right stalls, rear kitchens in gray and blank front counters.
    a.stall(813, 165, 74, 160, "f3-stall-1", facing="down")
    a.stall(887, 165, 76, 160, "f3-stall-2", facing="down")
    final_stall = [(963, 165), (993, 162)]
    final_stall += quadratic((993, 162), (1043, 165), (1045, 221))[1:]
    final_stall += [(1047, 325), (963, 325)]
    a.polygon("牆面", final_stall, "#d1d3c7", "f3-stall-3", "未命名攤位", EDGE, 1.5)
    final_kitchen = [(965, 167), (991, 165)]
    final_kitchen += quadratic((991, 165), (1041, 167), (1042, 222))[1:]
    final_kitchen += [(1043, 241), (965, 241)]
    a.polygon("裝飾", final_kitchen, "#a6afa4", "f3-stall-3-kitchen", "廚房後場")
    a.rect("裝飾", 969, 174, 58, 7, "#cbd2c7", name="備餐檯示意", stroke="#7c8b80", width=.5)
    a.rect("裝飾", 975, 175, 12, 5, "#9bafa6", name="水槽示意")
    a.counter(964, 317, 81, 7, "f3-stall-3-counter")

    # The fourth kitchen has the source drawing's stepped western side. Its
    # service counter faces upwards into the open cross-corridor.
    stepped = [(439, 387), (540, 387), (540, 525), (490, 525),
               (490, 480), (469, 480), (469, 436), (439, 436)]
    a.polygon("牆面", stepped, "#d1d3c7", "f3-stall-4", "未命名階梯形攤位", EDGE, 1.5)
    a.polygon("裝飾", [(472, 438), (538, 438), (538, 523), (492, 523),
                      (492, 478), (472, 478)], "#a6afa4", name="廚房後場")
    a.rect("裝飾", 479, 444, 52, 7, "#cbd2c7", name="備餐檯示意", stroke="#7c8b80", width=.5)
    a.counter(440, 388, 98, 8, "f3-stall-4-counter")

    # The second yellow chain runs from the west door, around the stepped
    # kitchen, and across the lower dining edge. Leave the real west door open.
    roof_intersection_y = 325+(410-345)*(310-325)/(490-345)
    a.wall(410, roof_intersection_y, 410, 326, "f3-west-dining-wall-upper")
    a.wall(410, 374, 410, 385, "f3-west-dining-wall-lower")
    a.wall(410, 385, 439, 385, "f3-west-dining-wall-turn")
    a.wall(439, 385, 439, 387, "f3-west-dining-wall-kitchen-join")
    a.door(410, 350, width=48, vertical=True, double=True)
    a.wall(490, 525, 813, 525, "f3-dining-south-wall")

    # Blue marks: eleven vertical tables and one lower horizontal table.
    for index, (cx, y, length) in enumerate(VERTICAL_TABLES, 1):
        a.table(cx-4, y, 8, length, f"f3-dining-table-v-{index:02}")
    a.table(817, 508, 140, 8, "f3-dining-table-h-01")
    a.recycling(552, 487, "f3-recycling", count=3)
    a.label("公共用餐區", 910, 337, 8, kind="area")

    _spiral_stairs(a)
    return a


def validation_cases():
    public_points = [
        {"name": "西側曲線入口", "point": [105, 245]},
        {"name": "西側入口帶", "point": [220, 260]},
        {"name": "西北樓梯平台", "point": [314, 218]},
        {"name": "上方公共窄塔", "point": [580, 110]},
        {"name": "窄塔下端", "point": [580, 290]},
        {"name": "中央交會區", "point": [580, 338]},
        {"name": "左側攤位櫃檯前", "point": [490, 376]},
        {"name": "左側攤位旁通道", "point": [417, 450]},
        {"name": "曲線主通道", "point": [400, 620]},
        {"name": "下段通道", "point": [429, 720]},
        {"name": "旋梯直線踏階", "point": [367, 750]},
        {"name": "旋梯弧形踏階", "point": [383, 802]},
        {"name": "第一攤櫃檯前", "point": [850, 337]},
        {"name": "第二攤櫃檯前", "point": [925, 337]},
        {"name": "第三攤櫃檯前", "point": [1000, 337]},
        {"name": "回收區前", "point": [560, 473]},
        {"name": "回收區右側", "point": [614, 497]},
        {"name": "橫桌上方", "point": [880, 496]},
        {"name": "西側雙門洞", "point": [410, 350]},
        {"name": "西側雙門內側", "point": [426, 350]},
        {"name": "工具間左側通道", "point": [598, 280]},
        {"name": "公共電梯前", "point": [696, 258]},
        {"name": "電梯前廳", "point": [750, 287]},
        {"name": "前廳門組", "point": [747, 343]},
        {"name": "東北梯左踏階", "point": [746, 208]},
        {"name": "東北梯轉折平台", "point": [746, 173]},
        {"name": "東北梯入口平台", "point": [769, 242]},
        {"name": "下段分隔牆北側", "point": [690, 513]},
        {"name": "下段分隔牆南側", "point": [690, 540]},
    ]
    for index, x in enumerate((603, 640, 680, 720, 760, 800, 840, 886, 934, 982), 1):
        public_points.append({"name": f"餐桌間通道{index}", "point": [x, 410]})
    blocked = [
        {"name": "西側排除大廳", "point": [150, 490]},
        {"name": "上方排除圓頂", "point": [580, 25]},
        {"name": "窄塔左側排除空間", "point": [420, 220]},
        {"name": "西側樓梯中央井", "point": [313, 196]},
        {"name": "北側電梯井", "point": [696, 228]},
        {"name": "封閉工具間原大X區", "point": [654, 273]},
        {"name": "封閉工具間下段", "point": [650, 315]},
        {"name": "東北樓梯中隔", "point": [769, 208]},
        {"name": "東北樓梯頂樓封閉上樓側", "point": [791, 208]},
        {"name": "第一後廚", "point": [850, 190]},
        {"name": "第二後廚", "point": [925, 190]},
        {"name": "第三後廚", "point": [1000, 200]},
        {"name": "第一櫃檯", "point": [850, 321]},
        {"name": "第二櫃檯", "point": [925, 321]},
        {"name": "第三櫃檯", "point": [1000, 321]},
        {"name": "階梯形後廚", "point": [515, 495]},
        {"name": "階梯形前檯", "point": [490, 392]},
        {"name": "回收桶", "point": [560, 495]},
        {"name": "旋梯中心柱", "point": [397, 770]},
        {"name": "旋梯外側欄杆", "point": [347, 770]},
        {"name": "長桌座椅", "point": [576, 356]},
        {"name": "下側橫桌", "point": [880, 512]},
        {"name": "西側門洞上接牆", "point": [410, 322]},
        {"name": "西側門洞下接牆", "point": [410, 380]},
        {"name": "西側分隔牆右折", "point": [424, 385]},
        {"name": "回收區下沿長牆", "point": [650, 525]},
        {"name": "前廳左側折牆", "point": [690, 325]},
        {"name": "前廳下牆左段", "point": [710, 343]},
        {"name": "前廳下牆右段", "point": [780, 343]},
        {"name": "前廳右側折牆", "point": [797, 325]},
    ]
    for index, (cx, y, length) in enumerate(VERTICAL_TABLES, 1):
        blocked.append({"name": f"縱向長桌{index}", "point": [cx, y+length/2]})
    return {
        "expected_size": [1150, 900], "radius": 1, "no_checkpoints": True,
        "walkable_points": public_points, "blocked_points": blocked,
        "route_groups": [
            {"name": "三樓紅線公共區", "start": [105, 245], "points": public_points},
            {"name": "西側雙門可穿越", "start": [400, 350], "points": [[420, 350]]},
            {"name": "電梯前廳門可穿越", "start": [747, 335], "points": [[747, 348]]},
        ],
        "blocked_probes": [
            {"name": "第一攤前檯不可穿", "start": [850, 337], "direction": [0, -1], "max_displacement": 13},
            {"name": "階梯形攤前檯不可穿", "start": [490, 376], "direction": [0, 1], "max_displacement": 11},
            {"name": "縱桌不可穿", "start": [584, 341], "direction": [0, 1], "max_displacement": 8},
            {"name": "回收桶不可穿", "start": [560, 473], "direction": [0, 1], "max_displacement": 13},
            {"name": "西側門上接牆不可穿", "start": [400, 322], "direction": [1, 0], "max_displacement": 9},
            {"name": "西側門下接牆不可穿", "start": [400, 380], "direction": [1, 0], "max_displacement": 9},
            {"name": "前廳下牆不可穿", "start": [710, 350], "direction": [0, -1], "max_displacement": 6},
            {"name": "下段長牆北側不可穿", "start": [650, 516], "direction": [0, 1], "max_displacement": 8},
            {"name": "下段長牆南側不可穿", "start": [650, 536], "direction": [0, -1], "max_displacement": 10},
            {"name": "工具間不可穿", "start": [598, 280], "direction": [1, 0], "max_displacement": 11},
        ],
        "closeups": [
            {"name": "right-dining", "center": [802, 371], "zoom": 2.1, "size": [1400, 900]},
            {"name": "west-approach", "center": [287, 300], "zoom": 2.6, "size": [1200, 900]},
            {"name": "spiral-stair", "center": [403, 781], "zoom": 4.5, "size": [1100, 900]},
            {"name": "lift-foyer-and-toolroom", "center": [710, 274], "zoom": 4, "size": [1200, 900]},
            {"name": "west-door-and-south-wall", "center": [543, 439], "zoom": 3, "size": [1300, 900]},
        ],
    }
