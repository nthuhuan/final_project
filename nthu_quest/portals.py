"""Authored interaction masks, name-based pairing and safe portal landings."""
from collections import defaultdict
from dataclasses import dataclass
import math

import pygame

INTERACTION_BOX_WIDTH = 14.0
INTERACTION_BOX_HEIGHT = 10.0


def make_interaction_box(center, *, width=INTERACTION_BOX_WIDTH, height=INTERACTION_BOX_HEIGHT,
                         scale=1.0, min_bounds=None):
    """Build a world-space rectangular trigger box centered on an interaction point."""
    s = max(0.5, float(scale))
    w = max(1.0, float(width) * s)
    h = max(1.0, float(height) * s)
    cx, cy = float(center[0]), float(center[1])
    left, top = cx - w / 2.0, cy - h / 2.0
    right, bottom = cx + w / 2.0, cy + h / 2.0
    if min_bounds is not None:
        left = min(left, float(min_bounds.left))
        top = min(top, float(min_bounds.top))
        right = max(right, float(min_bounds.right))
        bottom = max(bottom, float(min_bounds.bottom))
    return (left, top, right - left, bottom - top)


def box_touches(box, position, radius=0.0):
    """Return True when the player's collision disk overlaps a world-space box."""
    left, top, width, height = box
    px, py = float(position[0]), float(position[1])
    cx = max(left, min(px, left + width))
    cy = max(top, min(py, top + height))
    dx, dy = px - cx, py - cy
    r = max(0.0, float(radius))
    return dx * dx + dy * dy <= r * r + 1e-9


@dataclass
class Checkpoint:
    id: str
    name: str
    mask: pygame.Mask
    bounds: pygame.Rect

    @property
    def center(self):
        # The mask never changes after loading; centroid() scans every pixel.
        cached = self.__dict__.get("_center")
        if cached is None:
            cached = self.__dict__["_center"] = pygame.Vector2(self.bounds.topleft) + self.mask.centroid()
        return cached.copy()

    def touches(self, position, radius):
        """Use the same rounded collision disk as CampusMap.can_stand."""
        x, y = round(position[0])-self.bounds.x, round(position[1])-self.bounds.y
        width, height = self.mask.get_size()
        if x < -radius or y < -radius or x >= width+radius or y >= height+radius:
            return False
        for dy in range(-radius, radius+1):
            for dx in range(-radius, radius+1):
                if (dx*dx+dy*dy <= radius*radius and
                        0 <= x+dx < width and 0 <= y+dy < height and
                        self.mask.get_at((x+dx, y+dy))):
                    return True
        return False


@dataclass
class StairTransition:
    id: str
    stair_id: str
    role: str
    origin: pygame.Vector2
    side_axis: pygame.Vector2
    into_axis: pygame.Vector2
    half_width: float
    half_depth: float
    flight_length: float = 70.0
    entry_depth: float = 22.0

    @property
    def can_up(self):
        return self.role != "top"

    @property
    def can_down(self):
        return self.role != "bottom"

    def local_coords(self, position):
        delta = pygame.Vector2(position) - self.origin
        return delta.dot(self.side_axis), delta.dot(self.into_axis)

    def world_point(self, u, v):
        return self.origin + self.side_axis * u + self.into_axis * v

    def stairwell_bounds(self):
        """World-space bounding rectangle covering the full stairwell outer walls."""
        u_max = self.half_width + 2.0
        v_min = -(self.half_depth + self.flight_length + self.entry_depth + 1.0)
        v_max = self.half_depth + 2.0
        corners = (
            self.world_point(-u_max, v_min),
            self.world_point(u_max, v_min),
            self.world_point(u_max, v_max),
            self.world_point(-u_max, v_max),
        )
        xs = [p.x for p in corners]
        ys = [p.y for p in corners]
        return (min(xs), min(ys), max(xs), max(ys))

    def dim_factor(self, position):
        """Return 0..1 exterior dimming strength as the player nears the turning landing."""
        u, v = self.local_coords(position)
        if abs(u) > self.half_width + 1.5:
            return 0.0
        v_flight_start = -(self.half_depth + self.flight_length)
        v_flight_end = -self.half_depth
        if v <= v_flight_start or v > self.half_depth + 2.0:
            return 0.0
        if v >= v_flight_end:
            return 1.0
        span = max(1e-6, v_flight_end - v_flight_start)
        t = max(0.0, min(1.0, (v - v_flight_start) / span))
        return t * t * (3.0 - 2.0 * t)

    def contains(self, position, margin=0.0):
        u, v = self.local_coords(position)
        return (abs(u) <= self.half_width + margin
                and abs(v) <= self.half_depth + margin)

    def landing_point(self, map_data, u, v, radius):
        """Map a local turning-landing coordinate onto a verified standable point."""
        max_u = max(0.0, self.half_width - radius - 1.0)
        max_v = max(0.0, self.half_depth - radius - 1.0)
        safe_u = max(-max_u, min(u, max_u))
        safe_v = max(-max_v, min(v, max_v))
        candidate = self.world_point(safe_u, safe_v)
        if map_data.can_stand(candidate, radius):
            return candidate
        sign = 1.0 if safe_u >= 0 else -1.0
        for du in (0.0, 1.5, 3.0, 5.0, 8.0, 11.0, -1.5):
            test_u = max(-max_u, min(safe_u + sign * du, max_u))
            for dv in (0.0, 2.0, -2.0, 4.0, -4.0, 6.0, -6.0):
                test_v = max(-max_v, min(safe_v + dv, max_v))
                point = self.world_point(test_u, test_v)
                if map_data.can_stand(point, radius):
                    return point
        raise ValueError(f"樓梯換層區「{self.stair_id}」附近沒有能容納角色的落點。")


def read_checkpoints(root, size, layer_name="互動點"):
    """Read actual SVG geometry without adding paint or traversal priority."""
    # Kept local so CampusMap and the indoor loader can share this module.
    from .map_manager import DEFAULT_STYLE, LABEL, _elements, _fill_mask, _geometry, _opacity, _style

    checkpoints = {}
    root_style = _style(root, DEFAULT_STYLE)
    inherited = {key: root_style[key] for key in DEFAULT_STYLE}
    for layer in root.findall("{*}g"):
        if layer.get(LABEL) != layer_name:
            continue
        for element, style, matrix, _ in _elements(
                layer, inherited, root.get("transform", ""), _opacity(root_style.get("opacity", "1"))):
            if element.get("data-trigger") == "stair":
                continue
            fills, strokes, _ = _geometry(element, style, matrix)
            polygons = fills + strokes
            if not polygons:
                continue
            xs = [x for polygon in polygons for x, _ in polygon]
            ys = [y for polygon in polygons for _, y in polygon]
            bounds = pygame.Rect(math.floor(min(xs)), math.floor(min(ys)),
                                 math.ceil(max(xs))-math.floor(min(xs))+1,
                                 math.ceil(max(ys))-math.floor(min(ys))+1)
            bounds = bounds.clip(pygame.Rect((0, 0), size))
            if not bounds.width or not bounds.height:
                continue
            mask = _fill_mask(fills, bounds, style["fill-rule"])
            mask.draw(_fill_mask(strokes, bounds, union=True), (0, 0))
            if not mask.count():
                continue
            identifier = element.get("id")
            if not identifier or identifier in checkpoints:
                raise ValueError(f"{layer_name}物件必須使用不重複的 ID：{identifier or '未命名'}")
            name = element.get(LABEL, identifier).strip()
            checkpoints[identifier] = Checkpoint(identifier, name, mask, bounds)
    return checkpoints


def read_stair_transitions(root, size, layer_name="互動點"):
    """Read walk-through stair turning-landing triggers from the interaction layer."""
    from .map_manager import DEFAULT_STYLE, LABEL, _elements, _geometry, _opacity, _style

    transitions = {}
    root_style = _style(root, DEFAULT_STYLE)
    inherited = {key: root_style[key] for key in DEFAULT_STYLE}
    for layer in root.findall("{*}g"):
        if layer.get(LABEL) != layer_name:
            continue
        for element, style, matrix, _ in _elements(
                layer, inherited, root.get("transform", ""), _opacity(root_style.get("opacity", "1"))):
            if element.get("data-trigger") != "stair":
                continue
            stair_id = (element.get("data-stair-id") or "").strip()
            role = (element.get("data-stair-role") or "middle").strip()
            if not stair_id:
                raise ValueError("樓梯換層區缺少 data-stair-id。")
            if stair_id in transitions:
                raise ValueError(f"樓梯換層區 ID 重複：{stair_id}")
            if role not in {"bottom", "middle", "top"}:
                raise ValueError(f"樓梯換層區「{stair_id}」的 role 無效：{role}")
            fills, strokes, _ = _geometry(element, style, matrix)
            polygons = fills or strokes
            if not polygons or len(polygons[0]) < 4:
                raise ValueError(f"樓梯換層區「{stair_id}」必須是四頂點多邊形。")
            v0, v1, v2, v3 = (pygame.Vector2(point) for point in polygons[0][:4])
            origin = (v0 + v1 + v2 + v3) / 4
            side_vec = ((v1 - v0) + (v2 - v3)) / 2
            into_vec = ((v3 - v0) + (v2 - v1)) / 2
            width, depth = side_vec.length(), into_vec.length()
            if width <= 1e-6 or depth <= 1e-6:
                raise ValueError(f"樓梯換層區「{stair_id}」幾何退化。")
            if not (0 <= origin.x <= size[0] and 0 <= origin.y <= size[1]):
                raise ValueError(f"樓梯換層區「{stair_id}」超出畫布範圍。")
            identifier = element.get("id") or f"stair-{stair_id}"
            flight_length = float(element.get("data-flight-length", "70"))
            entry_depth = float(element.get("data-entry-depth", "22"))
            transitions[stair_id] = StairTransition(
                id=identifier,
                stair_id=stair_id,
                role=role,
                origin=origin,
                side_axis=side_vec / width,
                into_axis=into_vec / depth,
                half_width=width / 2,
                half_depth=depth / 2,
                flight_length=flight_length,
                entry_depth=entry_depth,
            )
    return transitions


def pair_checkpoints(campus_points, indoor_points):
    """Return indoor ID -> campus ID for unique, exactly matching labels."""
    if not indoor_points:
        raise ValueError("室內地圖缺少互動點。")
    exterior_names = defaultdict(list)
    for checkpoint in campus_points.values():
        exterior_names[checkpoint.name].append(checkpoint.id)
    pairs, indoor_names = {}, set()
    for checkpoint in indoor_points.values():
        if not checkpoint.name:
            raise ValueError(f"室內互動點 {checkpoint.id} 缺少名稱。")
        if checkpoint.name in indoor_names:
            raise ValueError(f"室內互動點名稱重複：{checkpoint.name}")
        indoor_names.add(checkpoint.name)
        matches = exterior_names.get(checkpoint.name, ())
        if not matches:
            raise ValueError(f"室內互動點「{checkpoint.name}」找不到同名的校園互動點。")
        if len(matches) > 1:
            raise ValueError(f"校園互動點名稱重複，無法配對：{checkpoint.name}")
        pairs[checkpoint.id] = matches[0]
    return pairs


def safe_spawn(map_data, checkpoint, radius):
    """Choose the nearest standable position that still touches this portal."""
    if isinstance(radius, bool) or not isinstance(radius, int) or radius < 0:
        raise ValueError("角色碰撞半徑必須是非負整數。")
    center = checkpoint.center
    if checkpoint.touches(center, radius) and map_data.can_stand(center, radius):
        return center
    bounds = checkpoint.bounds.inflate(radius*2, radius*2).clip(pygame.Rect((0, 0), map_data.size))
    candidates = sorted(((x, y) for y in range(bounds.top, bounds.bottom)
                         for x in range(bounds.left, bounds.right)),
                        key=lambda point: (center.distance_squared_to(point), point))
    for point in candidates:
        if checkpoint.touches(point, radius) and map_data.can_stand(point, radius):
            return pygame.Vector2(point)
    raise ValueError(f"互動點「{checkpoint.name}」附近沒有能容納角色的落點。")
