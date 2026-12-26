"""Clean vector-based campus schematic map with buildings, road network, and live route."""
from .strings import map_label, tr
import math
import pygame

from .camera import MapView
from .ui_common import cjk_font_path


# Highlighted interactable / key campus buildings placed first during label layout.
PRIORITY_BUILDINGS = (
    "劉炯朗館",
    "學習資源中心",
    "第一綜合大樓",
    "第二綜合大樓",
    "第三綜合大樓",
    "第四綜合大樓",
    "風雲樓",
    "小吃部",
    "水木生活中心",
    "禮齋",
    "新齋",
    "駐警隊",
    "台達館",
    "台積館：科技管理學院",
    "人文社會學院",
    "教育館",
    "工程一館",
    "生命科學二館",
    "物理館",
    "化學館",
    "化工館",
    "材料科技館",
    "動機館",
    "體育館",
    "大禮堂",
    "清華名人堂",
    "旺宏館",
)

# Short display aliases so long official titles stay compact on the schematic map.
SHORT_LABELS = {
    "台積館：科技管理學院": tr('schematic_map.short_labels_01'),
    "君山音樂廳（聯電館）": tr('schematic_map.short_labels_02'),
    "創新育成中心（新）": tr('schematic_map.short_labels_03'),
    "創新育成中心（舊）": tr('schematic_map.short_labels_04'),
    "學習資源中心": tr('schematic_map.short_labels_05'),
    "第一綜合大樓": tr('schematic_map.short_labels_06'),
    "第二綜合大樓": "第二綜合大樓",
    "水木生活中心": "水木生活中心",
    "原住民族科學發展中心（竹屋）": "竹屋",
}

# Minor structures are labelled last, so they never hide a main building's name.
MINOR_BUILDINGS = frozenset((
    "原住民族科學發展中心（竹屋）", "學齋水塔", "齋區配水池", "儒齋蓄水池", "義齋曬衣場",
    "棒球場休息區與打擊練習場", "西院宿舍35", "宏亮美術館工務所",
    "藝術學院工務所", "清華大學配水池",
))


class CampusSchematicMap:
    """Instant schematic overview map of NTHU campus with roads, buildings, and route."""

    BG_COLOR = "#132622"
    CARD_BG = "#1a332d"
    CARD_BORDER = "#6d937e"
    LAND_FILL = "#dce5d1"
    HILL_FILL = "#c5d6b7"
    LAWN_FILL = "#cfe0bc"
    WATER_FILL = "#78acc9"
    CONSTRUCTION_FILL = "#c9d4d0"
    ROAD_OUTLINE = "#8d9c92"
    ROAD_FILL = "#f7f6ee"
    FOOTPATH_COLOR = "#d8c69e"
    BUILDING_FILL = "#9eb3a5"
    BUILDING_BORDER = "#5a7164"
    KEY_BUILDING_FILL = "#5f967a"
    KEY_BUILDING_BORDER = "#24483a"
    ROUTE_GLOW = (255, 168, 38, 120)
    ROUTE_OUTER = "#e07a16"
    ROUTE_INNER = "#ffe470"
    PLAYER_COLOR = "#e04f47"
    TARGET_COLOR = "#f5c542"
    OLOO_COLOR = "#38e2b0"

    def __init__(self, campus, scenes=None, *, ui_scale=1.0, text_scale=1.0):
        self.campus = campus
        self.scenes = scenes
        self.ui_scale = max(0.5, float(ui_scale))
        self.text_scale = max(0.5, float(text_scale))
        self.font_name = cjk_font_path()
        self._fonts = {}
        self._cache_key = None
        self._base_surface = None
        self._map_rect = None
        self._scale = 1.0
        self._origin = pygame.Vector2()
        self._bounds = self._compute_bounds()
        self._key_building_names = self._collect_key_buildings()

    def _font(self, size):
        actual = max(9, round(size * self.ui_scale * self.text_scale))
        if actual not in self._fonts:
            self._fonts[actual] = pygame.font.Font(self.font_name, actual)
        return self._fonts[actual]

    def _compute_bounds(self):
        rects = self.campus.terrain_mask.get_bounding_rects() if hasattr(self.campus, "terrain_mask") else []
        if rects:
            bounds = rects[0].unionall(rects[1:])
        else:
            bounds = pygame.Rect((0, 0), self.campus.size)
        pad = 36
        bounds = bounds.inflate(pad * 2, pad * 2).clip(pygame.Rect((0, 0), self.campus.size))
        if bounds.w <= 0 or bounds.h <= 0:
            bounds = pygame.Rect((0, 0), self.campus.size)
        return bounds

    def _collect_key_buildings(self):
        names = set(PRIORITY_BUILDINGS[:12])
        if self.scenes is not None and hasattr(self.scenes, "campus_groups"):
            for title, _ in self.scenes.campus_groups:
                names.add(title)
            names.add("第一綜合大樓")
        return names

    def _project_point(self, point):
        return (
            self._origin.x + (float(point[0]) - self._bounds.x) * self._scale,
            self._origin.y + (float(point[1]) - self._bounds.y) * self._scale,
        )

    def _project_points(self, points):
        ox, oy = self._origin.x, self._origin.y
        bx, by = self._bounds.x, self._bounds.y
        s = self._scale
        return [(ox + (p[0] - bx) * s, oy + (p[1] - by) * s) for p in points]

    def _draw_shape_mask(self, surface, mask, bounds, color):
        if not mask.count():
            return
        left, top = self._project_point(bounds.topleft)
        right, bottom = self._project_point(bounds.bottomright)
        w = max(1, round(right - left))
        h = max(1, round(bottom - top))
        surf = mask.to_surface(setcolor=pygame.Color(color), unsetcolor=(0, 0, 0, 0))
        scaled = pygame.transform.smoothscale(surf, (w, h)) if (w < bounds.w or h < bounds.h) else pygame.transform.scale(surf, (w, h))
        surface.blit(scaled, (round(left), round(top)))

    def _build_base(self, viewport):
        s_ui = self.ui_scale
        margin_x = max(16, round(24 * s_ui))
        margin_y = max(16, round(20 * s_ui))
        card = pygame.Rect(
            viewport.x + margin_x,
            viewport.y + margin_y,
            max(200, viewport.w - margin_x * 2),
            max(160, viewport.h - margin_y * 2),
        )
        title_font = self._font(18)
        sub_font = self._font(12)
        header_h = max(40, title_font.get_height() + round(16 * s_ui))
        footer_h = max(32, sub_font.get_height() + round(14 * s_ui))
        map_rect = pygame.Rect(
            card.x + 12,
            card.y + header_h,
            max(80, card.w - 24),
            max(80, card.h - header_h - footer_h),
        )
        fit_x, fit_y = map_rect.w / self._bounds.w, map_rect.h / self._bounds.h
        # Leave room for horizontal panning on wide screens without excessive
        # magnification on ultrawide displays.
        fit = min(fit_x, fit_y)
        scale = max(MapView.ZOOM * fit, min(1.12 * fit_x, 2.8 * fit))
        self._map_rect = map_rect
        self._fit = fit
        self._base_scale = scale
        self._scale = scale

        base = pygame.Surface(viewport.size)
        base.fill(self.BG_COLOR)

        local_card = card.move(-viewport.x, -viewport.y)
        local_map = map_rect.move(-viewport.x, -viewport.y)
        pygame.draw.rect(base, self.CARD_BG, local_card, border_radius=14)
        pygame.draw.rect(base, self.CARD_BORDER, local_card, 2, border_radius=14)
        pygame.draw.rect(base, "#162d28", local_map, border_radius=10)

        # Cache the enlarged map separately so panning only moves one blit.
        frame = base
        base = pygame.Surface((math.ceil(self._bounds.w * scale), math.ceil(self._bounds.h * scale)))
        base.fill("#162d28")
        self._origin = pygame.Vector2()

        # 1. Terrain base & natural zones
        if hasattr(self.campus, "terrain_mask"):
            self._draw_shape_mask(base, self.campus.terrain_mask,
                                  pygame.Rect((0, 0), self.campus.size), self.LAND_FILL)
        shapes = getattr(self.campus, "render_shapes", ())
        for kind, color in (
            ("山壁", self.HILL_FILL),
            ("草皮", self.LAWN_FILL),
            ("water", self.WATER_FILL),
            ("打造未來的清華", self.CONSTRUCTION_FILL),
        ):
            for shape in shapes:
                if shape.kind == kind:
                    self._draw_shape_mask(base, shape.mask, shape.bounds, color)

        # 2. Road & footpath schematic lines
        road_w = max(2, round(4.5 * scale))
        path_w = max(1, round(2.2 * scale))
        for shape in shapes:
            if shape.kind == "road":
                self._draw_shape_mask(base, shape.mask, shape.bounds, self.ROAD_FILL)
        network = getattr(self.campus, "road_network", None)
        if network is not None:
            for edge in network.edges:
                pts = self._project_points(edge.points)
                if len(pts) < 2:
                    continue
                if edge.kind == "road_mid":
                    pygame.draw.lines(base, self.ROAD_OUTLINE, False, pts, road_w + 2)
                    pygame.draw.lines(base, self.ROAD_FILL, False, pts, road_w)
                else:
                    pygame.draw.lines(base, self.FOOTPATH_COLOR, False, pts, path_w)
        else:
            for shape in shapes:
                if shape.kind in ("小徑", "階梯"):
                    for line, closed in shape.lines:
                        if len(line) >= 2:
                            pygame.draw.lines(base, self.FOOTPATH_COLOR, closed, self._project_points(line), path_w)

        # 3. Building footprints
        for shape in shapes:
            if shape.kind != "buildings":
                continue
            is_key = shape.name in self._key_building_names
            fill = self.KEY_BUILDING_FILL if is_key else self.BUILDING_FILL
            border = self.KEY_BUILDING_BORDER if is_key else self.BUILDING_BORDER
            drew_poly = False
            for poly in shape.polygons:
                if len(poly) >= 3:
                    pts = self._project_points(poly)
                    pygame.draw.polygon(base, fill, pts)
                    pygame.draw.polygon(base, border, pts, 1)
                    drew_poly = True
            if not drew_poly:
                self._draw_shape_mask(base, shape.mask, shape.bounds, fill)

        # 4. Building labels with priority ordering & overlap avoidance
        key_font = self._font(15)
        normal_font = self._font(13)
        landmarks = getattr(self.campus, "landmarks", {})
        priority_index = {name: i for i, name in enumerate(PRIORITY_BUILDINGS)}

        def sort_key(item):
            name, lm = item
            is_key = name in self._key_building_names
            return (0 if is_key else 2 if name in MINOR_BUILDINGS else 1, priority_index.get(name, 999), -lm.bounds.w * lm.bounds.h, name)

        placed, self.labelled = [], []
        label_clip = base.get_rect().inflate(-8, -8)
        rows = getattr(self.campus, "oloo_lines", ())
        for start, end in rows:
            center = self._project_point(pygame.Vector2(start).lerp(end, .5))
            dot = pygame.draw.circle(base, "#124c46", center, 6)
            pygame.draw.circle(base, self.OLOO_COLOR, center, 4)
            placed.append(dot)
        station_dots = placed.copy()
        for name, lm in sorted(landmarks.items(), key=sort_key):
            if not name or name.lower().startswith("unknown") or name.startswith(("path", "rect", "polygon")):
                continue
            is_key = name in self._key_building_names
            text = map_label(name, SHORT_LABELS.get(name, name))
            font = key_font if is_key else normal_font
            center = self._project_point(lm.bounds.center)
            if not label_clip.collidepoint(center):
                continue
            img = font.render(text, True, "#ffffff" if is_key else "#1a332b")
            pad_x = 5 if is_key else 3
            pad_y = 2 if is_key else 1
            pill = img.get_rect(center=(round(center[0]), round(center[1]))).inflate(pad_x * 2, pad_y * 2)
            pill = pill.clamp(label_clip)
            if any(pill.inflate(4, 3).colliderect(dot) for dot in station_dots):
                # Keep the adjacent building's name readable beside the station.
                for dy in (-pill.h, pill.h):
                    candidate = pill.move(0, dy)
                    if label_clip.contains(candidate) and candidate.inflate(4, 3).collidelist(placed) == -1:
                        pill = candidate
                        break
            if any(pill.inflate(4, 3).colliderect(other) for other in placed):
                continue
            placed.append(pill)
            self.labelled.append(name)
            if is_key:
                pygame.draw.rect(base, "#1d3d33", pill, border_radius=4)
                pygame.draw.rect(base, "#8cc4a6", pill, 1, border_radius=4)
            else:
                bg = pygame.Surface(pill.size, pygame.SRCALPHA)
                pygame.draw.rect(bg, (238, 244, 232, 195), bg.get_rect(), border_radius=3)
                base.blit(bg, pill.topleft)
            base.blit(img, img.get_rect(center=pill.center))

        self._map_surface = base
        self._crop_key = None
        self._crop = None
        base = frame
        self._labels = placed

        # 5. Header title & footer legend
        title_img = title_font.render(tr('schematic_map.title_img_01'), True, "#f3f1e6")
        hint_img = sub_font.render(tr('schematic_map.hint_img_01'), True, "#a9c5b4")
        if title_img.get_width() + hint_img.get_width() + 48 > local_card.w:
            title_img = title_font.render(tr('schematic_map.title_img_02'), True, "#f3f1e6")
            hint_img = sub_font.render(tr('schematic_map.hint_img_02'), True, "#a9c5b4")
        base.blit(title_img, (local_card.x + 18, local_card.y + (header_h - title_img.get_height()) // 2))
        base.blit(hint_img, hint_img.get_rect(midright=(local_card.right - 18, local_card.y + header_h // 2)))

        legend_y = local_map.bottom + footer_h // 2
        lx = local_card.x + 18
        legend_items = (
            (self.KEY_BUILDING_FILL, tr('schematic_map.legend_items_01')),
            (self.ROAD_FILL, tr('schematic_map.legend_items_02')),
            (self.ROUTE_INNER, tr('schematic_map.legend_items_03')),
            (self.PLAYER_COLOR, tr('schematic_map.legend_items_04')),
        )
        if rows:
            legend_items += ((self.OLOO_COLOR, "oloo"),)
        for color, label in legend_items:
            swatch = pygame.Rect(lx, legend_y - 5, 14, 10)
            pygame.draw.rect(base, color, swatch, border_radius=3)
            pygame.draw.rect(base, "#0f211d", swatch, 1, border_radius=3)
            txt = sub_font.render(label, True, "#dce8de")
            base.blit(txt, txt.get_rect(midleft=(swatch.right + 6, legend_y)))
            lx = swatch.right + 6 + txt.get_width() + 18

        self._base_surface = base
        self._cache_key = (tuple(viewport), self.ui_scale, self.text_scale)

    def _blit_map(self, screen, ratio):
        if math.isclose(ratio, 1):
            screen.blit(self._map_surface, self._origin)
            return
        # Scale just the visible crop, never a full six-times enlarged atlas.
        area = self._map_rect.move(-self._origin)
        source = pygame.Rect(math.floor(area.x / ratio), math.floor(area.y / ratio),
                             math.ceil(area.w / ratio) + 2, math.ceil(area.h / ratio) + 2)
        source = source.clip(self._map_surface.get_rect())
        size = (round(source.w * ratio), round(source.h * ratio))
        if self._crop_key != (source, size):
            self._crop = pygame.transform.smoothscale(self._map_surface.subsurface(source), size)
            self._crop_key = (source, size)
        screen.blit(self._crop, self._origin + pygame.Vector2(source.topleft) * ratio)

    def draw(self, screen, viewport, player_position, *, route=None, target=None, pulse_time=0.0,
             parked_oloo=None, view=None):
        key = (tuple(viewport), self.ui_scale, self.text_scale)
        if self._base_surface is None or self._cache_key != key:
            self._build_base(viewport)
        screen.blit(self._base_surface, viewport.topleft)

        prev_clip = screen.get_clip()
        screen.set_clip(self._map_rect)
        if view is None:
            view = MapView(player_position if player_position is not None else self._bounds.center)
        self._scale = view.scale(self._map_rect, self._fit, self._base_scale)
        offset = view.origin(self._bounds, self._map_rect, self._scale)
        top_left = offset + pygame.Vector2(self._bounds.topleft) * self._scale
        self._origin = pygame.Vector2(round(top_left.x), round(top_left.y))
        ratio = self._scale / self._base_scale
        self._blit_map(screen, ratio)

        # Draw live navigation route on top of the schematic road network
        route_pts = []
        if route is not None and len(route.points) >= 2:
            route_pts = list(route.points)
        if route_pts:
            screen_route = self._project_points(route_pts)
            # Include short connectors from player -> route start and route end -> target
            if player_position is not None:
                p_scr = self._project_point(player_position)
                if math.hypot(p_scr[0] - screen_route[0][0], p_scr[1] - screen_route[0][1]) > 2:
                    screen_route.insert(0, p_scr)
            if target is not None and target[0] == "campus":
                t_scr = self._project_point(target[1])
                if math.hypot(t_scr[0] - screen_route[-1][0], t_scr[1] - screen_route[-1][1]) > 2:
                    screen_route.append(t_scr)
            glow_w = max(8, round(10 * self.ui_scale))
            outer_w = max(4, round(5 * self.ui_scale))
            inner_w = max(2, round(2.5 * self.ui_scale))
            glow_layer = pygame.Surface(self._map_rect.size, pygame.SRCALPHA)
            local_route = [(x - self._map_rect.x, y - self._map_rect.y) for x, y in screen_route]
            pygame.draw.lines(glow_layer, self.ROUTE_GLOW, False, local_route, glow_w)
            screen.blit(glow_layer, self._map_rect.topleft)
            pygame.draw.lines(screen, self.ROUTE_OUTER, False, screen_route, outer_w)
            pygame.draw.lines(screen, self.ROUTE_INNER, False, screen_route, inner_w)
        elif target is not None and target[0] == "campus" and player_position is not None:
            # Short-range direct navigation fallback when already right beside target
            p_scr = self._project_point(player_position)
            t_scr = self._project_point(target[1])
            outer_w = max(4, round(5 * self.ui_scale))
            inner_w = max(2, round(2.5 * self.ui_scale))
            pygame.draw.line(screen, self.ROUTE_OUTER, p_scr, t_scr, outer_w)
            pygame.draw.line(screen, self.ROUTE_INNER, p_scr, t_scr, inner_w)

        # Draw target pin and unobstructed destination banner in top-left map margin
        if target is not None and target[0] == "campus":
            tx, ty = self._project_point(target[1])
            pin_r = max(6, round(7 * self.ui_scale))
            pygame.draw.circle(screen, "#2b1c08", (round(tx), round(ty)), pin_r + 2)
            pygame.draw.circle(screen, self.TARGET_COLOR, (round(tx), round(ty)), pin_r)
            pygame.draw.circle(screen, "#ffffff", (round(tx), round(ty)), max(2, pin_r // 3))
            lbl_font = self._font(12)
            lbl = lbl_font.render(tr('schematic_map.lbl_01', value=(target[2])), True, "#182c26")
            pill = lbl.get_rect(topleft=(self._map_rect.x + 14, self._map_rect.y + 12)).inflate(16, 8)
            pill.topleft = (self._map_rect.x + 14, self._map_rect.y + 12)
            pill = pill.clamp(self._map_rect.inflate(-10, -10))
            pygame.draw.rect(screen, self.TARGET_COLOR, pill, border_radius=7)
            pygame.draw.rect(screen, "#3b2c0c", pill, 2, border_radius=7)
            screen.blit(lbl, lbl.get_rect(center=pill.center))

        if parked_oloo is not None and self._map_rect.collidepoint(self._project_point(parked_oloo)):
            center = self._project_point(parked_oloo)
            label = self._font(10).render(tr('schematic_map.label_01'), True, "#ffffff")
            rect = label.get_rect().inflate(12, 6)
            for dx, dy in ((0, -1), (0, 1), (1, 0), (-1, 0), (1, -1), (-1, -1), (1, 1), (-1, 1)):
                rect.center = (round(center[0] + dx * (rect.w / 2 + 16)),
                               round(center[1] + dy * (rect.h / 2 + 16)))
                local = rect.move(-self._origin)
                label_area = pygame.Rect(round(local.x / ratio), round(local.y / ratio),
                                         math.ceil(rect.w / ratio), math.ceil(rect.h / ratio))
                if self._map_rect.contains(rect) and label_area.collidelist(self._labels) == -1:
                    break
            rect.clamp_ip(self._map_rect)
            pygame.draw.line(screen, "#124c46", center, rect.center, 3)
            pygame.draw.circle(screen, "#124c46", center, 14)
            pygame.draw.circle(screen, self.OLOO_COLOR, center, 12)
            pygame.draw.rect(screen, "#124c46", rect, border_radius=4)
            pygame.draw.rect(screen, self.OLOO_COLOR, rect, 1, border_radius=4)
            screen.blit(label, label.get_rect(center=rect.center))

        # Draw player current position marker with subtle pulse ring
        if player_position is not None:
            px, py = self._project_point(player_position)
            dot_r = max(5, round(6 * self.ui_scale))
            pulse = 0.5 + 0.5 * math.sin(pulse_time * 4.5)
            ring_r = round(dot_r + 3 + pulse * 5)
            ring_surf = pygame.Surface((ring_r * 2 + 4, ring_r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(ring_surf, (224, 79, 71, round(150 - 90 * pulse)),
                               (ring_r + 2, ring_r + 2), ring_r, max(2, round(2 * self.ui_scale)))
            screen.blit(ring_surf, (round(px) - ring_r - 2, round(py) - ring_r - 2))
            pygame.draw.circle(screen, "#ffffff", (round(px), round(py)), dot_r + 2)
            pygame.draw.circle(screen, self.PLAYER_COLOR, (round(px), round(py)), dot_r)

        screen.set_clip(prev_clip)
        return self._scale, self._origin
