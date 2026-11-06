"""Read the authored campus geometry for the renderer and collision system."""
from dataclasses import dataclass
from pathlib import Path as FilePath
import math
import xml.etree.ElementTree as ET

import pygame
from svgelements import Circle, Close, CubicBezier, Ellipse, Line, Matrix, Path, QuadraticBezier, Rect

from .campus_art import CampusArt

LABEL = "{http://www.inkscape.org/namespaces/inkscape}label"
SCALE = 0.25
LAYERS = {
    "terrain": "terrain", "road": "road", "water": "water", "buildings": "building",
    "山壁": "cliff", "草皮": "lawn", "樹木": "tree", "樹木（衛星樹冠示意）": "tree",
    "停車位": "parking", "腳踏車停靠點": "rack", "打造未來的清華": "planned",
    "小徑與階梯": "trail", "新增道路與階梯": "trail", "補充道路與階梯（二）": "trail",
}
SHAPES = {"circle": Circle, "ellipse": Ellipse, "rect": Rect}


@dataclass
class Landmark:
    name: str
    mask: pygame.Mask
    bounds: pygame.Rect
    entrance: pygame.Vector2 | None = None


def contours(path, minimum_points=3):
    """Flatten curves while preserving independent rings and open strokes."""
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
                point = (round(p.x * SCALE), round(p.y * SCALE))
                if not points or point != points[-1]:
                    points.append(point)
        if len(points) >= minimum_points:
            yield points


def style(element):
    attributes = dict(element.attrib)
    for declaration in element.get("style", "").split(";"):
        key, separator, value = declaration.partition(":")
        if separator:
            attributes[key.strip()] = value.strip()
    return attributes


def read_path(element, layer):
    tag = element.tag.rsplit("}", 1)[-1]
    if tag == "path":
        path = Path(element.attrib["d"])
        if element.get("transform"):
            path *= Matrix(element.get("transform"))
    elif tag in SHAPES:
        path = Path(SHAPES[tag](**element.attrib))
    else:
        raise ValueError(f"Unsupported SVG element in {layer.get(LABEL)}: {tag}")
    if layer.get("transform"):
        path *= Matrix(layer.get("transform"))
    path.reify()
    return path


def rasterize(polygons):
    # Use a local surface for each footprint and XOR each contour for holes.
    xs = [x for poly in polygons for x, _ in poly]
    ys = [y for poly in polygons for _, y in poly]
    bounds = pygame.Rect(min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1)
    mask = pygame.Mask(bounds.size)
    part = pygame.Surface(bounds.size, pygame.SRCALPHA)
    for poly in polygons:
        part.fill((0, 0, 0, 0))
        pygame.draw.polygon(part, "white", [(x - bounds.x, y - bounds.y) for x, y in poly])
        contour_mask = pygame.mask.from_surface(part)
        overlap = mask.overlap_mask(contour_mask, (0, 0))
        mask.draw(contour_mask, (0, 0))
        mask.erase(overlap, (0, 0))
    return mask, bounds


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
        self.art = CampusArt(self.size)
        self.surface = self.art.surface
        self.walkable = pygame.Mask(self.size)
        water = pygame.Mask(self.size)
        roads = pygame.Mask(self.size)
        solids = pygame.Mask(self.size)
        cliffs = []
        self.collision_edges = {}
        self.landmarks = {}
        self.layer_counts = {}
        for layer in root.findall("{*}g"):
            label = layer.get(LABEL)
            kind = LAYERS.get(label)
            layer_style = style(layer)
            if kind is None or layer_style.get("display") == "none":
                continue
            count = 0
            for element in layer:
                if element.tag.rsplit("}", 1)[-1] in ("title", "desc", "metadata"):
                    continue
                element_style = layer_style | style(element)
                if element_style.get("display") == "none":
                    continue
                path = read_path(element, layer)
                identifier = element.get("id", "")
                if kind in ("trail", "rack", "planned"):
                    strokes = list(contours(path, minimum_points=2))
                    width = max(1, round(float(element_style.get("stroke-width", "1")) * SCALE))
                    stroke_kind = "tread" if kind == "trail" and "tread" in identifier else kind
                    for points in strokes:
                        if stroke_kind == "trail":
                            mask, bounds = self.art.trail(points, width, water)
                            roads.draw(mask, bounds.topleft)
                        else:
                            fill = "#76938b" if kind == "rack" and element_style.get("fill") != "none" else None
                            self.art.stroke(stroke_kind, points, width, fill)
                    count += bool(strokes)
                    continue
                polygons = list(contours(path))
                if not polygons:
                    continue
                mask, bounds = rasterize(polygons)
                if kind in ("terrain", "water", "building", "cliff", "tree"):
                    self.index_edges(polygons)
                if kind == "terrain":
                    self.walkable.draw(mask, bounds.topleft)
                elif kind == "water":
                    water.draw(mask, bounds.topleft)
                elif kind == "road":
                    roads.draw(mask, bounds.topleft)
                elif kind == "cliff":
                    cliffs.append((mask, bounds))
                elif kind in ("building", "tree"):
                    solids.draw(mask, bounds.topleft)
                if kind == "building":
                    name = element.get(LABEL, identifier)
                    self.landmarks[name] = Landmark(name, mask, bounds)
                    self.art.building(mask, bounds, polygons, name, identifier)
                elif kind == "tree":
                    self.art.tree(bounds, identifier)
                elif kind == "parking":
                    self.art.parking(mask, bounds)
                else:
                    self.art.ground(kind, mask, bounds)
                    if kind == "water":
                        crossing = mask.overlap_mask(roads, (-bounds.x, -bounds.y))
                        if crossing.count():
                            self.art.ground("road", crossing, bounds)
                count += 1
            self.layer_counts[label] = self.layer_counts.get(label, 0) + count
        self.shape_count = sum(self.layer_counts.values())
        forest_exclusions = solids.copy()
        forest_exclusions.draw(roads, (0, 0))
        forest_exclusions.draw(water, (0, 0))
        for mask, bounds in cliffs:
            self.art.forest(mask, bounds, forest_exclusions)
            solids.draw(mask, bounds.topleft)
        # Roads only cut through water. Buildings, trees, and cliffs stay solid.
        water.erase(roads, (0, 0))
        self.walkable.erase(water, (0, 0))
        self.walkable.erase(solids, (0, 0))
        self.art.finish()
        for name in ("新齋", "第四綜合大樓"):
            landmark = self.landmarks[name]
            landmark.entrance = self.find_entrance(landmark)

    def index_edges(self, polygons):
        for polygon in polygons:
            for a, b in zip(polygon, polygon[1:] + polygon[:1]):
                if a == b:
                    continue
                edge = (pygame.Vector2(a), pygame.Vector2(b))
                for gy in range((min(a[1], b[1])-16)//64, (max(a[1], b[1])+16)//64+1):
                    for gx in range((min(a[0], b[0])-16)//64, (max(a[0], b[0])+16)//64+1):
                        self.collision_edges.setdefault((gx, gy), []).append(edge)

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
