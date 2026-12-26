"""Editable indoor maps using the current campus geometry and movement rules."""
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import pygame

from .ui_common import cjk_font_path
from .map_assets import indoor_map_path
from .art_types import ART_SCALE
from .strings import label as display_name
from .map_manager import (
    CampusMap, DEFAULT_STYLE, LABEL, SCALE, _elements, _fill_mask, _geometry,
    _opacity, _paint, _style, _transform,
)

LAYERS = ("地板", "牆面", "裝飾", "文字", "互動點")


def _bounds(polygons, size):
    xs = [x for poly in polygons for x, _ in poly]
    ys = [y for poly in polygons for _, y in poly]
    bounds = pygame.Rect(math.floor(min(xs)), math.floor(min(ys)),
                         math.ceil(max(xs))-math.floor(min(xs))+1,
                         math.ceil(max(ys))-math.floor(min(ys))+1)
    return bounds.clip(pygame.Rect((0, 0), size))


class InteriorMap(CampusMap):
    """The five SVG layers share CampusMap's swept collision implementation."""

    def __init__(self, filename=None):
        from .portals import read_checkpoints, read_stair_transitions

        filename = filename or indoor_map_path("foodcourt-1f")
        self.root = ET.parse(filename).getroot()
        viewbox = [float(v) for v in re.split(r"[\s,]+", self.root.attrib["viewBox"].strip())]
        if len(viewbox) != 4 or viewbox[:2] != [0, 0] or not all(
                math.isfinite(v) and v > 0 for v in viewbox[2:]):
            raise ValueError("室內 SVG 必須使用從 0,0 開始的正數 viewBox。")
        self.size = tuple(round(value*SCALE) for value in viewbox[2:])
        if min(self.size) < 1:
            raise ValueError("室內 SVG 畫布過小。")
        self.title = self.root.findtext("{*}title") or Path(filename).stem
        self.surface = pygame.Surface(self.size)
        self.surface.fill("#253d35")
        native_size = tuple(value*ART_SCALE for value in self.size)
        self.art_surface = pygame.Surface(native_size)
        self.art_surface.fill("#253d35")
        self.walkable = pygame.Mask(self.size)
        self.floor_mask = pygame.Mask(self.size)
        walls = pygame.Mask(self.size)
        self.collision_edges = {}
        self.barrier_lines = {}
        self.labels = []
        self.rooms = {}
        self.geometry_bounds = []
        self.checkpoints = read_checkpoints(self.root, self.size, "互動點")
        self.stair_transitions = read_stair_transitions(self.root, self.size, "互動點")
        self.interactions = list(self.checkpoints.values())
        root_style = _style(self.root, DEFAULT_STYLE)
        inherited = {key: root_style[key] for key in DEFAULT_STYLE}
        # Inkscape namedview/defs and the paper background are editor metadata,
        # outside the semantic layers. They must never become floor or walls.
        for layer in self.root.findall("{*}g"):
            kind = layer.get(LABEL)
            if kind not in LAYERS or kind == "互動點":
                continue
            for element, style, matrix, opacity in _elements(
                    layer, inherited, self.root.get("transform", ""),
                    _opacity(root_style.get("opacity", "1"))):
                if kind == "文字":
                    if element.tag.rsplit("}", 1)[-1] != "text":
                        raise ValueError("室內文字圖層僅支援 SVG text。")
                    point = pygame.Vector2(float(element.get("x", "0")), float(element.get("y", "0")))
                    self.labels.append({
                        "text": "".join(element.itertext()).strip(),
                        "point": _transform([point], matrix)[0],
                        "size": float(element.get("font-size", "5"))*math.hypot(matrix.a, matrix.b)*SCALE,
                        "color": style["color"] if style["fill"] == "currentColor" else style["fill"],
                        "anchor": element.get("text-anchor", "start"),
                        "baseline": element.get("dominant-baseline", "auto"),
                        "kind": element.get("data-kind", "facility"),
                    })
                    continue
                fills, strokes, _ = _geometry(element, style, matrix)
                polygons = fills+strokes
                if not polygons:
                    continue
                bounds = _bounds(polygons, self.size)
                if not bounds.w or not bounds.h:
                    continue
                self.geometry_bounds.append((element.get("id", ""),
                    (min(x for poly in polygons for x, _ in poly),
                     min(y for poly in polygons for _, y in poly),
                     max(x for poly in polygons for x, _ in poly),
                     max(y for poly in polygons for _, y in poly))))
                fill = _fill_mask(fills, bounds, style["fill-rule"])
                stroke = _fill_mask(strokes, bounds, union=True)
                mask = fill.copy()
                mask.draw(stroke, (0, 0))
                # Keep the world-resolution surface for camera/tool consumers,
                # and separately paint native art from vector geometry so thin
                # grout and counter details retain the campus art pixel size.
                for scale, target, target_size in (
                        (1, self.surface, self.size), (ART_SCALE, self.art_surface, native_size)):
                    if scale == 1:
                        paint_bounds, paint_fill, paint_stroke = bounds, fill, stroke
                    else:
                        native_fill = [[(x*scale, y*scale) for x, y in poly] for poly in fills]
                        native_stroke = [[(x*scale, y*scale) for x, y in poly] for poly in strokes]
                        paint_bounds = _bounds(native_fill+native_stroke, target_size)
                        if not paint_bounds.w or not paint_bounds.h:
                            continue
                        paint_fill = _fill_mask(native_fill, paint_bounds, style["fill-rule"])
                        paint_stroke = _fill_mask(native_stroke, paint_bounds, union=True)
                    for polygons_to_paint, paint_mask, paint_key, opacity_key in (
                            (fills, paint_fill, "fill", "fill-opacity"),
                            (strokes, paint_stroke, "stroke", "stroke-opacity")):
                        if polygons_to_paint:
                            color = style["color"] if style[paint_key] == "currentColor" else style[paint_key]
                            _paint(target, paint_mask, paint_bounds, color, opacity*_opacity(style[opacity_key]))
                if kind == "地板":
                    self.floor_mask.draw(fill, bounds.topleft)
                    self._index_edges(fills)
                elif kind == "牆面":
                    walls.draw(mask, bounds.topleft)
                    self._index_edges(polygons)
                    identifier = element.get("id", "")
                    if identifier.startswith("room-"):
                        self.rooms[identifier[5:]] = pygame.Vector2(bounds.center)
        self.walkable.draw(self.floor_mask, (0, 0))
        self.walkable.erase(walls, (0, 0))
        if not self.walkable.count():
            raise ValueError("室內地圖沒有可走地板。")
        rectangles = self.floor_mask.get_bounding_rects()
        self.overview_bounds = rectangles[0].unionall(rectangles[1:])


class IndoorRenderer:
    """Two-art-pixel floor rendering with screen-readable Chinese labels."""

    STAIR_DIM_COLOR = (25, 43, 37)

    def __init__(self, interior, *, text_scale=1.0, player_scale=1.0, world_scale=1.0):
        self.interior = interior
        self.text_scale = max(0.5, float(text_scale))
        self.player_scale = max(0.5, float(player_scale))
        self.world_scale = max(0.5, float(world_scale))
        self.font_name = cjk_font_path()
        self.fonts = {}
        self.text_images = {}
        self.hidden_labels = set()
        self.npcs = []
        self.label_groups = []
        for label in interior.labels:
            x, y = label["point"]
            # Authoring title/footer text lies outside floor and belongs to the
            # SVG document, while the game already supplies its own interface.
            if not (0 <= round(x) < interior.size[0] and 0 <= round(y) < interior.size[1]
                    and interior.floor_mask.get_at((round(x), round(y)))):
                continue
            candidate = next((group for group in self.label_groups
                              if group[-1]["anchor"] == label["anchor"]
                              and group[-1]["color"] == label["color"]
                              and group[-1]["kind"] == label["kind"]
                              and abs(group[-1]["point"][0]-x) < .01
                              and abs(group[-1]["point"][1]-y) <= 10), None)
            if candidate is None:
                self.label_groups.append([label])
            else:
                candidate.append(label)
        for group in self.label_groups:
            group.sort(key=lambda label: label["point"][1])
        self.label_groups = self._without_repeats(self.label_groups)
        self.label_groups.sort(key=lambda group: (group[0]["kind"] != "area", -group[0]["size"]))

    @staticmethod
    def _without_repeats(groups):
        """A bilingual sign would say the same thing twice once its Chinese line is translated."""
        translated = [(display_name(label["text"]).casefold(), label["point"]) for group in groups for label in group
                      if display_name(label["text"]) != label["text"]]

        def repeats(label):
            x, y = label["point"]
            return any(label["text"].casefold() == words and abs(point[0]-x) < 1 and abs(point[1]-y) < 40
                       for words, point in translated)

        kept = ([label for label in group if not repeats(label)] for group in groups)
        return [group for group in kept if group]

    def prepare_overview(self):
        # This modest indoor floor already has a complete native-resolution cache.
        return self.interior.art_surface

    def _text(self, label, pixels):
        key = label["text"], label["color"], pixels
        if key not in self.text_images:
            if pixels not in self.fonts:
                self.fonts[pixels] = pygame.font.Font(self.font_name, pixels)
            self.text_images[key] = self.fonts[pixels].render(display_name(label["text"]), True, label["color"])
        return self.text_images[key]

    def _draw_labels(self, screen, zoom, origin, viewport, *, overview=None):
        is_overview = (zoom < 2) if overview is None else bool(overview)
        effective_zoom = zoom * math.sqrt(self.world_scale)
        occupied = []
        for group in self.label_groups:
            group = [label for label in group if label["text"] not in self.hidden_labels]
            if not group:
                continue
            min_px = max(8, round((14 if group[0]["kind"] == "area" else 10) * self.text_scale))
            max_px = max(min_px, round((28 if group[0]["kind"] == "area" else 24) * self.text_scale))
            pixels = max(min_px, min(max_px, round(group[0]["size"]*effective_zoom*self.text_scale)))
            faces = [self._text(label, pixels) for label in group]
            center_y = sum(label["point"][1] for label in group)/len(group)
            line_h = max((face.get_height() for face in faces), default=pixels)
            spacing = max(line_h+2, (group[-1]["point"][1]-group[0]["point"][1])*zoom/max(1, len(group)-1))
            rects = []
            for index, (label, face) in enumerate(zip(group, faces)):
                point = pygame.Vector2(label["point"][0], center_y)*zoom+origin
                point.y += (index-(len(group)-1)/2)*spacing
                rect = face.get_rect()
                if label["anchor"] == "middle":
                    rect.centerx = round(point.x)
                elif label["anchor"] == "end":
                    rect.right = round(point.x)
                else:
                    rect.left = round(point.x)
                rect.centery = round(point.y)
                rects.append(rect)
            area = rects[0].unionall(rects[1:])
            if not area.colliderect(viewport):
                continue
            # On the full map, preserve clear larger landmarks rather than
            # allowing a dense group of screen-size text to cover its neighbors.
            if is_overview and any(area.inflate(4, 2).colliderect(other) for other in occupied):
                continue
            occupied.append(area)
            if is_overview and sum(pygame.Color(group[0]["color"])[:3]) > 600:
                # A multi-line shop name needs more screen height than its
                # tiny full-map sign. Extend the existing sign color behind
                # the text instead of leaving pale lettering over floor tiles.
                sample = (round(group[0]["point"][0]), round(center_y))
                pygame.draw.rect(screen, self.interior.surface.get_at(sample),
                                 area.inflate(4, 4), border_radius=2)
            for face, rect in zip(faces, rects):
                screen.blit(face, rect)

    def stair_dim_state(self, position, camera):
        """Return (world_bounds, dim_strength) while ascending/descending a stairwell."""
        transitions = getattr(self.interior, "stair_transitions", None)
        if not transitions:
            return None
        blend = getattr(camera, "blend", 0.0)
        if blend >= 1.0:
            return None
        best_zone, best_dim = None, 0.0
        for zone in transitions.values():
            dim = zone.dim_factor(position)
            if dim > best_dim:
                best_zone, best_dim = zone, dim
        dim = best_dim * (1.0 - blend)
        if dim <= 1e-4:
            return None
        return best_zone.stairwell_bounds(), dim

    def _draw_stair_dim(self, screen, bounds, dim, zoom, origin, viewport):
        alpha = max(0, min(255, round(dim * 255)))
        if alpha <= 0:
            return
        left, top, right, bottom = bounds
        x1 = round(left * zoom + origin.x)
        y1 = round(top * zoom + origin.y)
        x2 = round(right * zoom + origin.x)
        y2 = round(bottom * zoom + origin.y)
        cut = pygame.Rect(x1, y1, max(0, x2 - x1), max(0, y2 - y1)).clip(viewport)
        strips = (
            pygame.Rect(viewport.left, viewport.top, viewport.w, max(0, cut.top - viewport.top)),
            pygame.Rect(viewport.left, cut.bottom, viewport.w, max(0, viewport.bottom - cut.bottom)),
            pygame.Rect(viewport.left, cut.top, max(0, cut.left - viewport.left), cut.h),
            pygame.Rect(cut.right, cut.top, max(0, viewport.right - cut.right), cut.h),
        )
        if alpha >= 255:
            for rect in strips:
                if rect.w and rect.h:
                    screen.fill(self.STAIR_DIM_COLOR, rect)
            return
        for rect in strips:
            if rect.w and rect.h:
                veil = pygame.Surface(rect.size)
                veil.fill(self.STAIR_DIM_COLOR)
                veil.set_alpha(alpha)
                screen.blit(veil, rect.topleft)

    def draw(self, screen, camera, position, viewport, player_image=None, *, afterimages=None):
        if afterimages is None:
            afterimages = getattr(self, "afterimages", None)
        zoom, origin = camera.transform(self.interior.size, position, viewport,
                                        overview_bounds=self.interior.overview_bounds)
        corner = (pygame.Vector2(viewport.topleft)-origin)/zoom*ART_SCALE
        source = pygame.Rect(math.floor(corner.x), math.floor(corner.y),
                             math.ceil(viewport.w/zoom*ART_SCALE)+2,
                             math.ceil(viewport.h/zoom*ART_SCALE)+2)
        source = source.clip(self.interior.art_surface.get_rect())
        previous = screen.get_clip()
        screen.set_clip(viewport)
        screen.fill("#253d35", viewport)
        if source.w and source.h:
            factor = zoom/ART_SCALE
            scaled_size = (max(1, round(source.w*factor)), max(1, round(source.h*factor)))
            sub = self.interior.art_surface.subsurface(source)
            image = (pygame.transform.smoothscale(sub, scaled_size) if factor < 1.0
                     else pygame.transform.scale(sub, scaled_size))
            target = origin+pygame.Vector2(source.topleft)*factor
            screen.blit(image, (round(target.x), round(target.y)))
        is_overview = bool(getattr(camera, "overview", False) or getattr(camera, "blend", 0.0) > 0.5)
        self._draw_labels(screen, zoom, origin, viewport, overview=is_overview)
        dim_state = self.stair_dim_state(position, camera)
        if dim_state is not None:
            self._draw_stair_dim(screen, dim_state[0], dim_state[1], zoom, origin, viewport)
        actors = [(pos, img, 1) for pos, img in self.npcs]
        if afterimages:
            for ghost_pos, ghost_image in afterimages:
                actors.append((ghost_pos, ghost_image, 0))
        if player_image is not None:
            actors.append((position, player_image, 2))
        actors.sort(key=lambda item: (item[0][1], item[2]))
        for actor_pos, actor_image, _ in actors:
            factor = max(zoom*self.world_scale/ART_SCALE*self.player_scale,
                         12*self.player_scale/actor_image.get_height())
            actor = pygame.transform.scale(actor_image, (max(1, round(actor_image.get_width()*factor)),
                                                         max(1, round(actor_image.get_height()*factor))))
            feet = pygame.Vector2(actor_pos)*zoom+origin
            screen.blit(actor, actor.get_rect(midbottom=(round(feet.x), round(feet.y))))
        screen.set_clip(previous)
        return zoom, origin
