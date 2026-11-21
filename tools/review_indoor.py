"""Preview a layered indoor SVG and check routes with the current game engine.
 
This is an authoring tool, not a game scene or a portal editor. Empty interaction
layers are supported. Cases use game coordinates and explicit route-group starts.
"""
from argparse import ArgumentParser
from array import array
from collections import deque
import json
import math
import os
from pathlib import Path
import re
import sys
import time
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / ".deps"))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

from nthu_quest.interior import InteriorMap as IndoorReviewMap, LAYERS
from nthu_quest.map_manager import LABEL
from nthu_quest.portals import safe_spawn
from nthu_quest.player import Player
from nthu_quest.settings import load_move_speed


def named_point(item, fallback):
    if isinstance(item, dict):
        name, point = item.get("name", fallback), item["point"]
    else:
        name, point = fallback, item
    if len(point) != 2 or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in point):
        raise ValueError(f"{name} 的 point 必須是兩個有限數字。")
    return str(name), tuple(point)


def verify(floor, cases, max_nodes):
    checks = []

    def check(name, passed, detail=""):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    radius = cases.get("radius", 1)
    if isinstance(radius, bool) or not isinstance(radius, int) or radius < 0:
        raise ValueError("radius 必須是非負整數。")
    root = floor.root
    ids = [e.get("id") for e in root.iter() if e.get("id")]
    check("unique_svg_ids", len(ids) == len(set(ids)))
    check("five_layers", [g.get(LABEL) for g in root.findall("{*}g")] == list(LAYERS))
    check("supported_geometry", True, "由目前 nthu_quest.map_manager 解析")
    if "expected_size" in cases:
        check("size", list(floor.size) == cases["expected_size"], list(floor.size))
    if cases.get("no_checkpoints", True):
        points = [e.get("id", "") for e in root.iter() if e.get("data-checkpoint") is not None]
        check("no_checkpoints", not floor.interactions and not points,
              {"interaction_objects": len(floor.interactions), "linked_ids": points})
    if "required_checkpoint_names" in cases:
        expected = cases["required_checkpoint_names"]
        if (not isinstance(expected, list) or
                any(not isinstance(name, str) or not name.strip() for name in expected) or
                len(expected) != len(set(expected))):
            raise ValueError("required_checkpoint_names 必須是不重複的非空名稱清單。")
        names = [point.name for point in floor.checkpoints.values()]
        check("required_checkpoint_names", set(names) == set(expected) and
              len(names) == len(expected) and len(names) == len(set(names)),
              {"expected": expected, "actual": names})
    for point in floor.checkpoints.values():
        try:
            spawn = safe_spawn(floor, point, radius)
            check(f"checkpoint_safe_spawn:{point.name}",
                  point.touches(spawn, radius) and floor.can_stand(spawn, radius), list(spawn))
        except ValueError as error:
            check(f"checkpoint_safe_spawn:{point.name}", False, str(error))
    outside = [identifier for identifier, (left, top, right, bottom) in floor.geometry_bounds
               if left < 0 or top < 0 or right > floor.size[0] or bottom > floor.size[1]]
    check("geometry_in_canvas", not outside, outside)
    outside_labels = [label["text"] for label in floor.labels
                      if not (0 <= label["point"][0] < floor.size[0] and
                              0 <= label["point"][1] < floor.size[1])]
    check("labels_in_canvas", not outside_labels, outside_labels)
    for index, item in enumerate(cases.get("walkable_points", []), 1):
        name, point = named_point(item, str(index))
        check(f"walkable:{name}", floor.can_stand(point, radius), point)
    for index, item in enumerate(cases.get("blocked_points", []), 1):
        name, point = named_point(item, str(index))
        check(f"blocked:{name}", not floor.can_stand(point, 0), point)

    # This eroded mask exactly matches CampusMap.can_stand at integer centers.
    # Cardinal, one-unit BFS edges cannot cross a subpixel/raster wall because
    # today's can_move samples the same rounded endpoints and midpoint.
    eligible = floor.walkable.copy()
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            if dx * dx + dy * dy <= radius * radius:
                eligible = eligible.overlap_mask(floor.walkable, (-dx, -dy))
    width, height = floor.size
    for index, item in enumerate(cases.get("disconnected_pairs", []), 1):
        first = named_point(item["first"], "first")[1]
        second = named_point(item["second"], "second")[1]
        first_node, second_node = (tuple(round(v) for v in point) for point in (first, second))
        valid = all(0 <= x < width and 0 <= y < height and eligible.get_at((x, y))
                    for x, y in (first_node, second_node))
        separated = valid and not eligible.connected_component(first_node).get_at(second_node)
        check(f"disconnected:{item.get('name', index)}", separated,
              {"first": first, "second": second, "both_walkable": bool(valid)})
    speed = load_move_speed()
    for group_index, group in enumerate(cases.get("route_groups", []), 1):
        name = str(group.get("name", group_index))
        _, initial = named_point(group["start"], name)
        start = tuple(round(v) for v in initial)
        valid_start = floor.can_stand(initial, radius) and floor.can_stand(start, radius)
        check(f"route_start:{name}", valid_start, initial)
        if not valid_start:
            continue
        targets = [named_point(item, str(index)) for index, item in enumerate(group.get("points", []), 1)]
        remaining = {tuple(round(v) for v in point) for _, point in targets}
        previous = array("i", [-2]) * (width * height)
        start_index = start[1] * width + start[0]
        previous[start_index] = -1
        queue = deque([start_index])
        visited = 1
        remaining.discard(start)
        capped = False
        while queue and remaining:
            index = queue.popleft()
            x, y = index % width, index // width
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if not (0 <= nx < width and 0 <= ny < height):
                    continue
                next_index = ny * width + nx
                if previous[next_index] != -2 or not eligible.get_at((nx, ny)):
                    continue
                if visited >= max_nodes:
                    capped = True
                    break
                previous[next_index] = index
                visited += 1
                queue.append(next_index)
                remaining.discard((nx, ny))
            if capped:
                break
        check(f"search_completed:{name}", not capped, {"visited": visited, "unreached": len(remaining)})
        for target_name, target in targets:
            node = tuple(round(v) for v in target)
            target_index = node[1] * width + node[0]
            reached = (0 <= node[0] < width and 0 <= node[1] < height and
                       previous[target_index] != -2 and floor.can_stand(target, radius))
            check(f"reachable:{name}:{target_name}", reached, target)
            if not reached:
                continue
            route = []
            while target_index >= 0:
                route.append((target_index % width, target_index // width))
                target_index = previous[target_index]
            player = Player(initial, radius=radius, speed=speed)
            replayed = True
            for waypoint in [*reversed(route), target]:
                delta = pygame.Vector2(waypoint) - player.position
                if delta.length_squared():
                    player.move(delta, delta.length() / player.speed, floor)
                if player.position.distance_to(waypoint) > .01 or not floor.can_stand(player.position, radius):
                    replayed = False
                    break
            check(f"walk_replayed:{name}:{target_name}", replayed, {"waypoints": len(route), "speed": speed})
    for index, item in enumerate(cases.get("blocked_probes", []), 1):
        player = Player(item["start"], radius=radius, speed=speed)
        initial = player.position.copy()
        valid = floor.can_stand(initial, radius)
        for _ in range(max(1, round(item.get("seconds", 1) * 60))):
            player.move(item["direction"], 1 / 60, floor, item.get("sprint", False))
            valid = valid and floor.can_stand(player.position, radius)
        distance = player.position.distance_to(initial)
        check(f"blocked_probe:{item.get('name', index)}", valid and distance <= item["max_displacement"],
              {"displacement": round(distance, 3)})
    return {"passed": all(item["passed"] for item in checks), "checks": checks,
            "size": list(floor.size), "radius": radius,
            "walkable_components": [c.count() for c in floor.walkable.connected_components()],
            "engine": "current nthu_quest.map_manager.CampusMap and nthu_quest.player.Player",
            "scope": "單層結構、碰撞及互動點安全落點驗證；不包含校園配對與場景切換測試"}


def render(floor, output, size=(1600, 1100), center=None, zoom=None):
    image = pygame.Surface(size)
    image.fill("#253d35")
    top = 76
    if zoom is None:
        bounds = floor.overview_bounds
        zoom = min((size[0] - 64) / bounds.w, (size[1] - top - 32) / bounds.h)
        center = pygame.Vector2(bounds.topleft)+pygame.Vector2(bounds.size)/2
    else:
        center = pygame.Vector2(center)
    origin = pygame.Vector2(size[0] / 2, top + (size[1] - top) / 2) - center * zoom
    scaled = pygame.transform.scale(floor.surface, (max(1, round(floor.size[0] * zoom)),
                                                  max(1, round(floor.size[1] * zoom))))
    image.blit(scaled, (round(origin.x), round(origin.y)))
    font_name = pygame.font.match_font("microsoftjhenghei,notosanscjk,arialunicode,dejavusans")
    fonts = {}
    image.set_clip(pygame.Rect(0, top, size[0], size[1] - top))
    for label in floor.labels:
        pixels = max(12 if label["kind"] != "area" else 15, round(label["size"] * zoom))
        if pixels not in fonts:
            fonts[pixels] = pygame.font.Font(font_name, pixels)
        face = fonts[pixels].render(label["text"], True, label["color"])
        rect = face.get_rect()
        point = pygame.Vector2(label["point"]) * zoom + origin
        if label["anchor"] == "middle":
            rect.centerx = round(point.x)
        elif label["anchor"] == "end":
            rect.right = round(point.x)
        else:
            rect.left = round(point.x)
        if label["baseline"] in ("middle", "central"):
            rect.centery = round(point.y)
        else:
            rect.bottom = round(point.y - fonts[pixels].get_descent())
        image.blit(face, rect)
    image.set_clip(None)
    pygame.draw.rect(image, "#253d35", (0, 0, size[0], top))
    title = pygame.font.Font(font_name, 28).render(floor.title, True, "#edf2e8")
    image.blit(title, (32, 22))
    pygame.image.save(image, str(output))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--svg", required=True, type=Path)
    parser.add_argument("--cases", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--max-nodes", type=int, default=1000000)
    args = parser.parse_args()
    if args.max_nodes < 1:
        parser.error("max-nodes 必須是正整數。")
    started = time.perf_counter()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    pygame.init()
    try:
        cases = json.loads(args.cases.read_text(encoding="utf-8-sig"))
        floor = IndoorReviewMap(args.svg)
        result = verify(floor, cases, args.max_nodes)
        render(floor, args.output_dir / "overview.png")
        for index, item in enumerate(cases.get("closeups", []), 1):
            zoom = item.get("zoom", 3)
            if not isinstance(zoom, (int, float)) or not math.isfinite(zoom) or zoom <= 0:
                raise ValueError("closeups.zoom 必須是有限正數。")
            name = re.sub(r"[^\w.-]", "_", str(item.get("name", index)))
            render(floor, args.output_dir / f"closeup-{index}-{name}.png",
                   tuple(item.get("size", (1200, 900))), item["center"], zoom)
        pygame.image.save(floor.walkable.to_surface(setcolor="#e5f0df", unsetcolor="#263b35"),
                          str(args.output_dir / "walkable-mask.png"))
    except (ValueError, KeyError, OSError, ET.ParseError) as error:
        result = {"passed": False, "error": str(error), "checks": []}
    finally:
        pygame.quit()
    result["elapsed_seconds"] = round(time.perf_counter() - started, 3)
    result["svg"] = str(args.svg.resolve())
    report = args.output_dir / "validation.json"
    report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": result["passed"], "checks": len(result["checks"]),
                      "failed": [c["name"] for c in result["checks"] if not c["passed"]],
                      "error": result.get("error"), "report": str(report.resolve())}, ensure_ascii=False))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
