"""Authored interaction masks, name-based pairing and safe portal landings."""
from collections import defaultdict
from dataclasses import dataclass
import math

import pygame


@dataclass
class Checkpoint:
    id: str
    name: str
    mask: pygame.Mask
    bounds: pygame.Rect

    @property
    def center(self):
        return pygame.Vector2(self.bounds.topleft) + self.mask.centroid()

    def touches(self, position, radius):
        """Use the same rounded collision disk as CampusMap.can_stand."""
        x, y = round(position[0])-self.bounds.x, round(position[1])-self.bounds.y
        width, height = self.mask.get_size()
        for dy in range(-radius, radius+1):
            for dx in range(-radius, radius+1):
                if (dx*dx+dy*dy <= radius*radius and
                        0 <= x+dx < width and 0 <= y+dy < height and
                        self.mask.get_at((x+dx, y+dy))):
                    return True
        return False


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
