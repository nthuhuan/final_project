"""Convert the authored SVG geometry into flat colors and collision masks."""
from dataclasses import dataclass
from pathlib import Path as FilePath
import math
import xml.etree.ElementTree as ET

import pygame
from svgelements import Path, Circle, Close, Line, CubicBezier, QuadraticBezier

LABEL = "{http://www.inkscape.org/namespaces/inkscape}label"
SCALE = 0.25
COLORS = {
    "terrain": "#acc591", "road": "#eee4c9",
    "water": "#76b9cc", "buildings": "#b88f76",
}


@dataclass
class Landmark:
    name: str
    mask: pygame.Mask
    bounds: pygame.Rect
    entrance: pygame.Vector2 | None = None


def contours(shape):
    """Flatten curves; keep subpaths separate so courtyards remain holes."""
    path = Path(shape)
    for subpath in path.as_subpaths():
        points = []
        for segment in subpath:
            if segment.start is None:
                continue
            steps = 1 if isinstance(segment, (Line, Close)) else max(1, math.ceil(segment.length(error=0.1) * SCALE / 2))
            for i in range(steps + 1):
                t = i / steps
                if isinstance(segment, (Line, Close)):
                    p = segment.start if i == 0 else segment.end
                elif isinstance(segment, CubicBezier):
                    p = ((1-t)**3 * segment.start + 3*(1-t)**2*t * segment.control1
                         + 3*(1-t)*t*t * segment.control2 + t**3 * segment.end)
                elif isinstance(segment, QuadraticBezier):
                    p = (1-t)**2 * segment.start + 2*(1-t)*t * segment.control + t*t * segment.end
                else:
                    p = segment.point(t)
                points.append((round(p.x * SCALE), round(p.y * SCALE)))
        if len(points) >= 3:
            yield points


class CampusMap:
    def __init__(self, filename=None):
        filename = filename or FilePath(__file__).resolve().parents[1] / "nthu_map/map.svg"
        with open(filename, "rb") as source:
            if source.read(80).startswith(b"version https://git-lfs"):
                raise ValueError("地圖尚未下載，請先執行 git lfs pull。")
        root = ET.parse(filename).getroot()
        viewbox = [float(v) for v in root.attrib["viewBox"].split()]
        if viewbox[:2] != [0, 0]:
            raise ValueError("This map loader expects a viewBox starting at 0,0.")
        self.size = (round(viewbox[2] * SCALE), round(viewbox[3] * SCALE))
        self.surface = pygame.Surface(self.size)
        self.surface.fill("#243c36")
        self.walkable = pygame.Mask(self.size)
        self.collision_edges = {}
        self.landmarks = {}
        self.shape_count = 0
        for layer in root.findall("{*}g"):
            kind = layer.get(LABEL)
            if kind not in COLORS or "display:none" in layer.get("style", "").replace(" ", ""):
                continue
            for element in layer:
                tag = element.tag.rsplit("}", 1)[-1]
                if tag == "path":
                    shape = Path(element.attrib["d"])
                elif tag == "circle":
                    shape = Circle(**element.attrib)
                else:
                    raise ValueError(f"Unsupported SVG element in {kind}: {tag}")
                if element.get("transform") or layer.get("transform"):
                    raise ValueError("Bake SVG transforms into geometry before loading this map.")
                polygons = list(contours(shape))
                if not polygons:
                    continue
                if kind != "road":
                    for polygon in polygons:
                        for a, b in zip(polygon, polygon[1:] + polygon[:1]):
                            if a == b:
                                continue
                            edge = (pygame.Vector2(a), pygame.Vector2(b))
                            for gy in range((min(a[1], b[1])-16)//64, (max(a[1], b[1])+16)//64+1):
                                for gx in range((min(a[0], b[0])-16)//64, (max(a[0], b[0])+16)//64+1):
                                    self.collision_edges.setdefault((gx, gy), []).append(edge)
                # Work in a local rectangle rather than allocating a map per building.
                xs = [x for poly in polygons for x, _ in poly]
                ys = [y for poly in polygons for _, y in poly]
                bounds = pygame.Rect(min(xs), min(ys), max(xs)-min(xs)+1, max(ys)-min(ys)+1)
                mask = pygame.Mask(bounds.size)
                for poly in polygons:
                    part = pygame.Surface(bounds.size, pygame.SRCALPHA)
                    pygame.draw.polygon(part, "white", [(x-bounds.x, y-bounds.y) for x, y in poly])
                    # The current SVG uses separate contours for holes (even-odd fill).
                    contour_mask = pygame.mask.from_surface(part)
                    overlap = mask.overlap_mask(contour_mask, (0, 0))
                    mask.draw(contour_mask, (0, 0))
                    mask.erase(overlap, (0, 0))
                paint = mask.to_surface(setcolor=pygame.Color(COLORS[kind]), unsetcolor=(0, 0, 0, 0))
                self.surface.blit(paint, bounds)
                if kind == "terrain":
                    self.walkable.draw(mask, bounds.topleft)
                elif kind in ("water", "buildings"):
                    self.walkable.erase(mask, bounds.topleft)
                if kind == "buildings":
                    name = element.get(LABEL, element.get("id"))
                    self.landmarks[name] = Landmark(name, mask, bounds)
                self.shape_count += 1
        for name in ("新齋", "第四綜合大樓"):
            landmark = self.landmarks[name]
            landmark.entrance = self.find_entrance(landmark)
        self.overview = pygame.transform.smoothscale(self.surface, (680, 680))

    def wall_normal(self, position, radius):
        """Use SVG edges, not individual raster stair steps, for wall direction.

        The mask still decides whether every proposed movement is safe.
        """
        position = pygame.Vector2(position)
        edges = getattr(self, "collision_edges", {}).get((int(position.x)//64, int(position.y)//64), ())
        nearest_distance = (radius + 3)**2
        nearest = None
        for start, end in edges:
            along = end - start
            fraction = max(0, min(1, (position-start).dot(along)/along.length_squared()))
            offset = start + along*fraction - position
            distance = offset.length_squared()
            if 1e-12 < distance < nearest_distance:
                normal = offset.normalize()
                if self.can_stand(position + normal * 3, radius):
                    continue
                nearest_distance = distance
                nearest = normal
        return nearest

    def can_stand(self, position, radius=5):
        x, y = round(position[0]), round(position[1])
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx*dx + dy*dy > radius*radius:
                    continue
                px, py = x+dx, y+dy
                if not (0 <= px < self.size[0] and 0 <= py < self.size[1]):
                    return False
                if not self.walkable.get_at((px, py)):
                    return False
        return True

    def find_entrance(self, landmark):
        """Choose a walkable approach just outside the traced building boundary.

        The source contains no door metadata. This is an explicit prototype
        approach point, not a claim about the location of the real entrance.
        """
        candidates = []
        rect = landmark.bounds
        for y in range(rect.top-14, rect.bottom+15, 3):
            for x in range(rect.left-14, rect.right+15, 3):
                if not self.can_stand((x, y), radius=9):
                    continue
                nearby = landmark.mask.overlap(pygame.Mask((29, 29), fill=True),
                                               (x-14-rect.x, y-14-rect.y))
                if nearby:
                    candidates.append(pygame.Vector2(x, y))
        if not candidates:
            raise ValueError(f"No accessible approach found for {landmark.name}")
        # Prefer the southern side; this keeps approach points stable on reload.
        return min(candidates, key=lambda p: p.distance_squared_to((rect.centerx, rect.bottom+12)))
