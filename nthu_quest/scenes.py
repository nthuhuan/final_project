"""Scene-qualified portals, explicit stairs and fresh-press elevator travel."""
from .strings import tr, label as display_name
import math
import pygame

from .camera import Camera
from .portals import pair_checkpoints, safe_spawn
from .settings import load_indoor_scale

SCENE_TITLES = {
    "campus": "校園", "foodcourt-1f": tr('scenes.scene_titles_01'),
    "fengyun-1f": tr('scenes.scene_titles_02'), "fengyun-2f": tr('scenes.scene_titles_03'), "fengyun-3f": tr('scenes.scene_titles_04'),
    "fengyun-bookshop": "水木書苑",
    "learning-center-1f": tr('scenes.scene_titles_05'),
    **{f"library-{number}f": tr('scenes.scene_titles_06', number=(number)) for number in range(1, 7)},
    "li-dorm-1f": tr('scenes.scene_titles_07'),
    "li-dorm-103": tr('scenes.scene_titles_08'),
    "campus-security-1f": "駐警隊",
    "administration-1f-main": tr('scenes.scene_titles_09'),
    "general-2-1f": tr('scenes.scene_titles_10'), "general-2-2f": tr('scenes.scene_titles_11'),
    **{f"ee-{number}f": tr('scenes.scene_titles_12', number=(number)) for number in range(1, 9)},
    "ee-125": tr('scenes.scene_titles_13'),
}
FENGYUN_FLOORS = ("fengyun-1f", "fengyun-2f", "fengyun-3f")
FENGYUN_POINTS = {
    "fengyun-1f": {"風雲樓1", "選擇樓層", "水木書苑"},
    "fengyun-2f": {"選擇樓層"},
    "fengyun-3f": {"風雲樓2", "選擇樓層"},
    "fengyun-bookshop": {"水木書苑"},
}
SERVICE_POINTS = {"li-dorm-1f": {"二區服務中心": "二區服務中心 · 禮齋一樓服務櫃檯"}}
ACTION_POINTS = {"fengyun-bookshop": {"筆記本", "櫃檯"},
                 "library-1f": {"影印機"},
                 "general-2-2f": {"第二綜合大樓206"},
                 "administration-1f-main": {"繳費機1", "繳費機2"},
                 "campus-security-1f": {"發卡中心"},
                 **{scene: set(points) for scene, points in SERVICE_POINTS.items()}}
# Authored markers reserved for later work are neither portals nor actions.
RESERVED_POINTS = {"ee-1f": {f"選擇樓層{n}" for n in range(1, 4)}}
FENGYUN_LINKS = (
    (("campus", "風雲樓1"), ("fengyun-1f", "風雲樓1")),
    (("campus", "風雲樓2"), ("fengyun-3f", "風雲樓2")),
    (("fengyun-1f", "水木書苑"), ("fengyun-bookshop", "水木書苑")),
)
LIBRARY_FLOORS = tuple(f"library-{number}f" for number in range(1, 7))
LIBRARY_POINTS = {
    "learning-center-1f": {"學習資源中心1", "學習資源中心2", "圖書館"},
    "library-1f": {"圖書館", "選擇樓層"},
    **{f"library-{number}f": {"選擇樓層"} for number in range(2, 7)},
}
LIBRARY_LINKS = (
    (("campus", "學習資源中心1"), ("learning-center-1f", "學習資源中心1")),
    (("campus", "學習資源中心2"), ("learning-center-1f", "學習資源中心2")),
    (("learning-center-1f", "圖書館"), ("library-1f", "圖書館")),
)
LI_DORM_POINTS = {"li-dorm-1f": {"禮齋1", "禮齋2", "103"},
                  "li-dorm-103": {"103"}}
LI_DORM_LINKS = (
    (("campus", "禮齋1"), ("li-dorm-1f", "禮齋1")),
    (("campus", "禮齋2"), ("li-dorm-1f", "禮齋2")),
    (("li-dorm-1f", "103"), ("li-dorm-103", "103")),
)
GENERAL_2_POINTS = {
    "general-2-1f": {*(f"第二綜合大樓{n}" for n in range(1, 4)),
                     *(f"選擇樓層{n}" for n in range(1, 4))},
    "general-2-2f": {*(f"選擇樓層{n}" for n in range(1, 4))},
}
GENERAL_2_LINKS = tuple(
    (("campus", f"第二綜合大樓{n}"), ("general-2-1f", f"第二綜合大樓{n}"))
    for n in range(1, 4)
)
ELEVATOR_GROUPS = {"風雲樓": FENGYUN_FLOORS, "圖書館": LIBRARY_FLOORS,
                   "第二綜合大樓": tuple(GENERAL_2_POINTS)}
ELEVATOR_MARKERS = {"選擇樓層", *(f"選擇樓層{n}" for n in range(1, 4))}
EE_FLOORS = tuple(f"ee-{number}f" for number in range(1, 9))
STAIR_GROUPS = {"劉炯朗館": EE_FLOORS, "圖書館": LIBRARY_FLOORS,
                "風雲樓": FENGYUN_FLOORS, "第二綜合大樓": tuple(GENERAL_2_POINTS)}
STAIR_HYSTERESIS = 2.0
STAIR_LANDING_OFFSET = 3.5
EE_POINTS = {
    "ee-1f": {"劉炯朗館1", "劉炯朗館2", "劉炯朗館3", "劉炯朗館125"},
    **{f"ee-{number}f": set() for number in range(2, 9)},
    "ee-125": {"劉炯朗館125"},
}
EE_LINKS = (
    *((("campus", f"劉炯朗館{n}"), ("ee-1f", f"劉炯朗館{n}")) for n in range(1, 4)),
    (("ee-1f", "劉炯朗館125"), ("ee-125", "劉炯朗館125")),
)
CAMPUS_SECURITY_POINTS = {"campus-security-1f": {"駐警隊"}}
CAMPUS_SECURITY_LINKS = (
    (("campus", "駐警隊"), ("campus-security-1f", "駐警隊")),
)
ADMINISTRATION_POINTS = {"administration-1f-main": {f"第一綜合大樓{n}" for n in range(1, 5)}}
ADMINISTRATION_LINKS = tuple((("campus", f"第一綜合大樓{n}"), ("administration-1f-main", f"第一綜合大樓{n}")) for n in range(1, 5))
INDOOR_SCENES = (*FENGYUN_POINTS, *LIBRARY_POINTS, *LI_DORM_POINTS, *GENERAL_2_POINTS,
                 *EE_POINTS, *CAMPUS_SECURITY_POINTS, *ADMINISTRATION_POINTS)

# Map each whole-floor indoor scene to (outdoor_landmark_name, reference_floor, mode).
# mode="area" compares floor_mask area against the outdoor building footprint;
# mode="long_side" is used for partial-wing maps (administration-1f-main).
SCENE_SCALE_SOURCES = {
    "foodcourt-1f": ("小吃部", "foodcourt-1f", "area"),
    "fengyun-1f": ("風雲樓", "fengyun-1f", "area"),
    "fengyun-2f": ("風雲樓", "fengyun-1f", "area"),
    "fengyun-3f": ("風雲樓", "fengyun-1f", "area"),
    "fengyun-bookshop": ("風雲樓", "fengyun-1f", "area"),
    "learning-center-1f": ("學習資源中心", "learning-center-1f", "area"),
    "li-dorm-1f": ("禮齋", "li-dorm-1f", "area"),
    "general-2-1f": ("第二綜合大樓", "general-2-1f", "area"),
    "general-2-2f": ("第二綜合大樓", "general-2-1f", "area"),
    **{scene: ("劉炯朗館", "ee-1f", "area") for scene in EE_FLOORS},
    "campus-security-1f": ("駐警隊", "campus-security-1f", "area"),
    "administration-1f-main": ("第一綜合大樓", "administration-1f-main", "long_side"),
}
# Two-layer hall -> sub-building maps multiply parent scale by the child-to-envelope ratio.
NESTED_BUILDING_SOURCES = {
    scene: ("learning-center-1f", "library-envelope", "library-1f")
    for scene in LIBRARY_FLOORS
}
# Single-room detail maps calibrate against actual chair/furniture dimensions so every
# room and whole-floor building shares the same human/furniture scale on screen.
DETAIL_ROOM_CHAIR_IDS = {
    "ee-125": "ee-125-r01-g01-chair-1",
    "li-dorm-103": "li-dorm-103-bed-1-chair",
}
REF_CHAIR_SCENE = ("campus-security-1f", "campus-security-1f-station-1-chair")
DEFAULT_CHAIR_OUTDOOR_UNITS = 2.24


def _oriented_long_side(mask):
    outline = mask.outline()
    if len(outline) < 3:
        rects = mask.get_bounding_rects()
        return max(rects[0].w, rects[0].h) if rects else 0.0
    pts = [pygame.Vector2(p) for p in outline]
    best = None
    for deg in range(0, 180, 3):
        rad = math.radians(deg)
        u = pygame.Vector2(math.cos(rad), math.sin(rad))
        v = pygame.Vector2(-u.y, u.x)
        us = [p.dot(u) for p in pts]
        vs = [p.dot(v) for p in pts]
        w, h = max(us) - min(us), max(vs) - min(vs)
        area = w * h
        if best is None or area < best[0]:
            best = (area, max(w, h))
    return best[1] if best is not None else 0.0


def _bounds_geom_size(floor, element_id):
    for gid, (x0, y0, x1, y1) in getattr(floor, "geometry_bounds", ()):
        if gid == element_id:
            w, h = x1 - x0, y1 - y0
            if w > 0 and h > 0:
                return math.sqrt(w * h)
    return 0.0


def compute_indoor_scales(campus, interiors):
    """Compare indoor floor pixels against outdoor map.svg building footprints.

    Whole-building floors calibrate against their outdoor landmark (or oriented
    long side for partial wings). Two-layer sub-buildings (library inside
    learning-center) chain parent * (child / envelope). Single-room detail maps
    (ee-125, li-dorm-103) calibrate against chair geometry so furniture and
    player proportions match across every indoor scene.
    """
    scales = {"campus": 1.0}
    landmarks = getattr(campus, "landmarks", {})

    # Pass 1: Whole-building floors directly anchored to map.svg landmarks.
    for scene_id, floor in interiors.items():
        source = SCENE_SCALE_SOURCES.get(scene_id)
        if source is None:
            continue
        landmark_name, ref_scene, mode = source
        landmark = landmarks.get(landmark_name)
        ref_floor = interiors.get(ref_scene, floor)
        if landmark is None or not hasattr(ref_floor, "floor_mask"):
            scales[scene_id] = 1.0
            continue
        if mode == "long_side":
            out_long = _oriented_long_side(landmark.mask)
            ob = getattr(ref_floor, "overview_bounds", None)
            in_long = max(ob.w, ob.h) if ob is not None else 0.0
            ratio = (in_long / out_long) if (out_long > 0 and in_long > 0) else 1.0
        else:
            out_area = landmark.mask.count()
            in_area = ref_floor.floor_mask.count()
            ratio = math.sqrt(in_area / out_area) if (out_area > 0 and in_area > 0) else 1.0
        scales[scene_id] = max(1.0, ratio)

    # Pass 2: Two-layer sub-buildings (e.g., library inside learning-center-1f).
    for scene_id, floor in interiors.items():
        nested = NESTED_BUILDING_SOURCES.get(scene_id)
        if nested is None:
            continue
        parent_scene, envelope_id, ref_scene = nested
        parent_floor = interiors.get(parent_scene)
        parent_scale = scales.get(parent_scene, 1.0)
        ref_floor = interiors.get(ref_scene, floor)
        env_size = _bounds_geom_size(parent_floor, envelope_id) if parent_floor is not None else 0.0
        in_area = ref_floor.floor_mask.count() if hasattr(ref_floor, "floor_mask") else 0
        if env_size > 0 and in_area > 0 and parent_scale > 0:
            sub_ratio = math.sqrt(in_area) / env_size
            scales[scene_id] = max(1.0, parent_scale * sub_ratio)
        else:
            scales[scene_id] = max(1.0, parent_scale)

    # Pass 3: Single-room detail maps calibrated to shared chair/furniture scale.
    ref_chair_outdoor = DEFAULT_CHAIR_OUTDOOR_UNITS
    ref_scene_id, ref_chair_id = REF_CHAIR_SCENE
    if ref_scene_id in interiors and scales.get(ref_scene_id, 0) > 1.0:
        ref_chair_px = _bounds_geom_size(interiors[ref_scene_id], ref_chair_id)
        if ref_chair_px > 0:
            ref_chair_outdoor = ref_chair_px / scales[ref_scene_id]

    for scene_id, floor in interiors.items():
        if scene_id in scales:
            continue
        chair_id = DETAIL_ROOM_CHAIR_IDS.get(scene_id)
        if chair_id is not None:
            chair_px = _bounds_geom_size(floor, chair_id)
            if chair_px > 0 and ref_chair_outdoor > 0:
                scales[scene_id] = max(1.0, chair_px / ref_chair_outdoor)
                continue
        scales[scene_id] = 1.0

    return scales


class SceneManager:
    def __init__(self, campus, interior, player, camera, interiors=None, *, indoor_scale=None):
        self.campus = campus
        self.interior = interior  # Legacy food-court API.
        self.player = player
        self.campus_camera = camera
        self.indoor_scale = load_indoor_scale() if indoor_scale is None else max(0.5, float(indoor_scale))
        self.interior_camera = Camera(camera.follow_zoom)
        self.interiors = {"foodcourt-1f": interior}
        for scene_id, floor in (interiors or {}).items():
            if scene_id not in SCENE_TITLES or scene_id == "campus":
                raise ValueError(tr('scenes.init_01', scene_id=(scene_id)))
            if scene_id == "foodcourt-1f" and floor is not interior:
                raise ValueError(tr('scenes.init_02'))
            self.interiors[scene_id] = floor
        self.maps = {"campus": campus, **self.interiors}
        self.scene_scales = compute_indoor_scales(campus, self.interiors)
        self.visual_scales = {
            "campus": 1.0,
            **{scene_id: self.scene_scales.get(scene_id, 1.0) / self.indoor_scale for scene_id in self.interiors},
        }
        self.cameras = {
            scene_id: Camera(camera.follow_zoom / self.visual_scales.get(scene_id, 1.0))
            for scene_id in self.interiors
        }
        self.cameras["campus"] = camera
        self.interior_camera = self.cameras["foodcourt-1f"]
        self.scene = "campus"
        campus.elevation = player.elevation = "ground"
        self.start = campus.landmarks["新齋"].entrance.copy()
        self.home_scene = "campus"
        self.home_position = self.start.copy()
        self.home_elevation = "ground"
        # Preserve the existing food-court-only interface.
        self.links = pair_checkpoints(campus.checkpoints, interior.checkpoints)
        if not self.links:
            raise ValueError(tr('scenes.init_03'))
        self.portal_links = {}
        for inside_id, outside_id in self.links.items():
            self._add_link(("foodcourt-1f", inside_id), ("campus", outside_id))
        self.elevator_stops = {}
        for building, expected_points, links in (
                ("風雲樓", FENGYUN_POINTS, FENGYUN_LINKS),
                (tr('scenes.init_04'), LIBRARY_POINTS, LIBRARY_LINKS),
                ("禮齋", LI_DORM_POINTS, LI_DORM_LINKS),
                ("第二綜合大樓", GENERAL_2_POINTS, GENERAL_2_LINKS),
                ("劉炯朗館", EE_POINTS, EE_LINKS),
                ("駐警隊", CAMPUS_SECURITY_POINTS, CAMPUS_SECURITY_LINKS),
                (tr('scenes.init_05'), ADMINISTRATION_POINTS, ADMINISTRATION_LINKS)):
            loaded_floors = set(self.interiors) & set(expected_points)
            if not loaded_floors:
                continue
            missing = set(expected_points)-loaded_floors
            if missing:
                raise ValueError(building+tr('scenes.init_06')+"、".join(sorted(missing)))
            for scene_id, expected in expected_points.items():
                expected = expected | ACTION_POINTS.get(scene_id, set())
                names = [point.name for point in self.maps[scene_id].checkpoints.values()]
                if len(names) != len(set(names)):
                    raise ValueError(tr('scenes.init_07', value=(SCENE_TITLES[scene_id])))
                absent = expected-set(names)
                extra = set(names)-expected-RESERVED_POINTS.get(scene_id, set())
                if absent:
                    raise ValueError(tr('scenes.init_08', value=(SCENE_TITLES[scene_id]))+"、".join(sorted(absent)))
                if extra:
                    raise ValueError(tr('scenes.init_09', value=(SCENE_TITLES[scene_id]))+"、".join(sorted(extra)))
                stops = {name: self._named_point(scene_id, name).id
                         for name in sorted(expected & ELEVATOR_MARKERS)}
                if stops:
                    self.elevator_stops[scene_id] = stops
            for first, second in links:
                self._add_link((first[0], self._named_point(*first).id),
                               (second[0], self._named_point(*second).id))
        # Preserve the primary-stop API for existing single-elevator callers.
        self.elevators = {scene: next(iter(stops.values())) for scene, stops in self.elevator_stops.items()}
        endpoints = set(self.portal_links) | {(scene, identifier)
                     for scene, stops in self.elevator_stops.items() for identifier in stops.values()}
        self.portal_spawns = {}
        for scene_id, identifier in sorted(endpoints):
            previous_level = campus.elevation
            try:
                if scene_id == "campus" and campus.checkpoints[identifier].name == "風雲樓2":
                    campus.elevation = "bridge"
                self.portal_spawns[scene_id, identifier] = safe_spawn(
                    self.maps[scene_id], self.maps[scene_id].checkpoints[identifier], player.radius)
            except ValueError as error:
                raise ValueError(tr('scenes.format_01', value=(SCENE_TITLES[scene_id]), error=(error))) from error
            finally:
                campus.elevation = previous_level
        # Items, checkout and service counters are contextual actions, never portals.
        self.action_points = {scene: {name: self._named_point(scene, name) for name in sorted(names)}
                              for scene, names in ACTION_POINTS.items() if scene in self.maps}
        self.action_positions = {}
        for scene, points in self.action_points.items():
            for name, point in points.items():
                try:
                    self.action_positions[scene, name] = safe_spawn(self.maps[scene], point, player.radius)
                except ValueError as error:
                    raise ValueError(tr('scenes.format_02', value=(SCENE_TITLES[scene]), error=(error))) from error
        self.campus_spawns = {outside_id: self.portal_spawns["campus", outside_id]
                              for outside_id in self.links.values()}
        self.indoor_spawns = {inside_id: self.portal_spawns["foodcourt-1f", inside_id]
                              for inside_id in self.links}
        self.elevator_buildings = {scene: building for building, floors in ELEVATOR_GROUPS.items()
                                   for scene in floors if scene in self.elevators}
        initial_group = next((floors for floors in ELEVATOR_GROUPS.values()
                              if any(scene in self.elevators for scene in floors)), ())
        self.stair_links = {}
        self.stair_spawns = {}
        for building, floors in STAIR_GROUPS.items():
            if not all(scene_id in self.maps for scene_id in floors):
                continue
            for lower, upper in zip(floors, floors[1:]):
                lower_stairs = getattr(self.maps[lower], "stair_transitions", {})
                upper_stairs = getattr(self.maps[upper], "stair_transitions", {})
                shared = sorted(set(lower_stairs) & set(upper_stairs))
                if not shared:
                    raise ValueError(tr('scenes.init_10', building=(building), value=(SCENE_TITLES[lower]), value_2=(SCENE_TITLES[upper])))
                for stair_id in shared:
                    low_zone = lower_stairs[stair_id]
                    high_zone = upper_stairs[stair_id]
                    if not low_zone.can_up:
                        raise ValueError(tr('scenes.init_11', value=(SCENE_TITLES[lower]), stair_id=(stair_id)))
                    if not high_zone.can_down:
                        raise ValueError(tr('scenes.init_12', value=(SCENE_TITLES[upper]), stair_id=(stair_id)))
                    self.stair_links[lower, stair_id, "up"] = (upper, stair_id)
                    self.stair_links[upper, stair_id, "down"] = (lower, stair_id)
            for scene_id in floors:
                for stair_id, zone in getattr(self.maps[scene_id], "stair_transitions", {}).items():
                    try:
                        self.stair_spawns[scene_id, stair_id] = zone.landing_point(
                            self.maps[scene_id], 0.0, 0.0, player.radius)
                    except ValueError as error:
                        raise ValueError(tr('scenes.format_03', value=(SCENE_TITLES[scene_id]), error=(error))) from error
        self.floor_choices = [(scene, SCENE_TITLES[scene]) for scene in initial_group]
        self.selected_floor = 0
        self.floor_menu_open = False
        self._floor_menu_source = None
        self._stair_approach = None
        self._space_down = False
        self._acted = False
        self._transitioned = False

    def _named_point(self, scene_id, name):
        matches = [point for point in self.maps[scene_id].checkpoints.values() if point.name == name]
        if not matches:
            raise ValueError(tr('scenes.named_point_01', value=(SCENE_TITLES[scene_id]), name=(name)))
        if len(matches) > 1:
            raise ValueError(tr('scenes.named_point_02', value=(SCENE_TITLES[scene_id]), name=(name)))
        return matches[0]

    def _add_link(self, first, second):
        for source, target in ((first, second), (second, first)):
            if source in self.portal_links and self.portal_links[source] != target:
                raise ValueError(tr('scenes.add_link_01', source=(source)))
            self.portal_links[source] = target

    @property
    def indoors(self):
        return self.scene != "campus"

    @property
    def active_map(self):
        return self.maps[self.scene]

    @property
    def camera(self):
        return self.cameras[self.scene]

    @property
    def active_scale(self):
        return self.scene_scales.get(self.scene, 1.0)

    @property
    def active_visual_scale(self):
        return self.visual_scales.get(self.scene, 1.0)

    @property
    def scene_title(self):
        return SCENE_TITLES[self.scene]

    @property
    def checkpoints(self):
        return [point for point in self.active_map.checkpoints.values()
                if (self.scene, point.id) in self.portal_spawns]

    @property
    def campus_groups(self):
        groups = [("小吃部", [self.campus.checkpoints[key] for key in self.campus_spawns])]
        for title, destinations in (("風雲樓", set(FENGYUN_POINTS)),
                                    ("學習資源中心", {"learning-center-1f"}),
                                    ("禮齋", set(LI_DORM_POINTS)),
                                    ("第二綜合大樓", set(GENERAL_2_POINTS)),
                                    ("劉炯朗館", {"ee-1f"}),
                                    ("駐警隊", set(CAMPUS_SECURITY_POINTS)),
                                    (tr('scenes.init_05'), set(ADMINISTRATION_POINTS))):
            points = [self.campus.checkpoints[identifier]
                      for (scene, identifier), (target, _) in self.portal_links.items()
                      if scene == "campus" and target in destinations]
            if points:
                groups.append((title, points))
        return groups

    @property
    def floor_menu_title(self):
        return display_name(self.elevator_buildings.get(self.scene, tr('scenes.floor_menu_title_01')))+tr('scenes.floor_menu_title_02')

    @property
    def transitioned(self):
        return self._transitioned

    def nearby_checkpoint(self):
        nearby = [point for point in self.checkpoints
                  if point.touches(self.player.position, self.player.radius)
                  and self.active_map.can_stand(self.player.position, self.player.radius)
                  and self.active_map.can_move(self.player.position,
                        self.portal_spawns[self.scene, point.id], self.player.radius)]
        return min(nearby, key=lambda point: point.center.distance_squared_to(self.player.position), default=None)

    def nearby_service_point(self):
        nearby = [point for name, point in self.action_points.get(self.scene, {}).items()
                  if name in SERVICE_POINTS.get(self.scene, {})
                  and point.touches(self.player.position, self.player.radius)
                  and self.active_map.can_stand(self.player.position, self.player.radius)
                  and self.active_map.can_move(self.player.position,
                        self.action_positions[self.scene, name], self.player.radius)]
        return min(nearby, key=lambda point: point.center.distance_squared_to(self.player.position), default=None)

    @property
    def prompt(self):
        if self.floor_menu_open:
            return tr('scenes.prompt_01')
        point = self.nearby_checkpoint()
        if point is None:
            return None
        if point.id in self.elevator_stops.get(self.scene, {}).values():
            return tr('scenes.prompt_02')
        destination, _ = self.portal_links[self.scene, point.id]
        if destination == "campus":
            return tr('scenes.prompt_03')
        if destination == "foodcourt-1f":
            return tr('scenes.prompt_04')
        return tr('scenes.prompt_07', value=(tr('scenes.prompt_05') if self.indoors else tr('scenes.prompt_06')), value_2=(SCENE_TITLES[destination]))

    def begin_frame(self):
        self._acted = False
        self._transitioned = False

    def release_space(self):
        self._space_down = False

    def focus_lost(self):
        self.cancel_floor_selection()
        self.release_space()
        if hasattr(self.player, "cancel_sidestep"):
            self.player.cancel_sidestep()
        self._acted = True
        self._transitioned = True

    def enter(self, interior_id):
        """Retain the original food-court preview and transition entry point."""
        self.enter_scene("foodcourt-1f", interior_id)

    def enter_scene(self, scene_id, checkpoint_id=None):
        """Enter an authored, safe landing for previews or ordinary travel."""
        if scene_id not in self.maps:
            raise ValueError(tr('scenes.enter_scene_01', scene_id=(scene_id)))
        if scene_id == "campus" and checkpoint_id is None:
            self.player.position.update(self.start)
        else:
            if checkpoint_id is None:
                candidates = [identifier for scene, identifier in self.portal_links if scene == scene_id]
                if not candidates:
                    stair_candidates = sorted(stair_id for scene, stair_id in self.stair_spawns if scene == scene_id)
                    if not stair_candidates:
                        raise ValueError(tr('scenes.enter_scene_02', value=(SCENE_TITLES[scene_id])))
                    self.enter_scene_at(scene_id, self.stair_spawns[scene_id, stair_candidates[0]])
                    return
                checkpoint_id = min(candidates, key=lambda key: self.maps[scene_id].checkpoints[key].name)
            if (scene_id, checkpoint_id) not in self.portal_spawns:
                raise ValueError(tr('scenes.enter_scene_03', value=(SCENE_TITLES[scene_id]), checkpoint_id=(checkpoint_id)))
            self.player.position.update(self.portal_spawns[scene_id, checkpoint_id])
        self.scene = scene_id
        level = "ground"
        if scene_id == "campus" and checkpoint_id is not None:
            if self.campus.checkpoints[checkpoint_id].name == "風雲樓2":
                level = "bridge"
        self.campus.elevation = self.player.elevation = level
        self.player._contact_normal = None
        self.player._contact_map = None
        if hasattr(self.player, "cancel_sidestep"):
            self.player.cancel_sidestep()
        if self.indoors:
            self.cameras[scene_id] = Camera(self.campus_camera.follow_zoom / self.visual_scales.get(scene_id, 1.0))
            if scene_id == "foodcourt-1f":
                self.interior_camera = self.cameras[scene_id]
        self.floor_menu_open = False
        self._floor_menu_source = None
        self._stair_approach = None
        self._acted = True
        self._transitioned = True

    def enter_scene_at(self, scene_id, position, *, stair_approach=None, preserve_camera=False):
        """Enter a scene directly at a verified standable coordinate (e.g., walk-on stairs)."""
        if scene_id not in self.maps:
            raise ValueError(tr('scenes.enter_scene_01', scene_id=(scene_id)))
        if not self.maps[scene_id].can_stand(position, self.player.radius):
            raise ValueError(tr('scenes.enter_scene_at_01', value=(SCENE_TITLES[scene_id]), value_2=(tuple(position))))
        previous_camera = self.camera
        self.player.position.update(position)
        self.scene = scene_id
        self.campus.elevation = self.player.elevation = "ground"
        self.player._contact_normal = None
        self.player._contact_map = None
        if hasattr(self.player, "cancel_sidestep"):
            self.player.cancel_sidestep()
        if self.indoors:
            next_camera = Camera(self.campus_camera.follow_zoom / self.visual_scales.get(scene_id, 1.0))
            if preserve_camera:
                next_camera.overview = previous_camera.overview
                next_camera.blend = previous_camera.blend
                next_camera.velocity = previous_camera.velocity
            self.cameras[scene_id] = next_camera
            if scene_id == "foodcourt-1f":
                self.interior_camera = next_camera
        self.floor_menu_open = False
        self._floor_menu_source = None
        self._stair_approach = stair_approach
        self._acted = True
        self._transitioned = True

    def check_stair_transition(self, previous_position):
        """Switch floors seamlessly when walking across a stair turning-landing seam."""
        if self.floor_menu_open or self._transitioned:
            return False
        transitions = getattr(self.active_map, "stair_transitions", None)
        if not transitions:
            self._stair_approach = None
            return False
        inside_any = False
        for stair_id, zone in transitions.items():
            if not zone.contains(self.player.position, margin=2.0):
                continue
            inside_any = True
            u_prev, v_prev = zone.local_coords(previous_position)
            u_curr, v_curr = zone.local_coords(self.player.position)
            approach = self._stair_approach
            if approach is None or approach[:2] != (self.scene, stair_id):
                if u_prev <= -STAIR_HYSTERESIS:
                    approach = (self.scene, stair_id, "up")
                elif u_prev >= STAIR_HYSTERESIS:
                    approach = (self.scene, stair_id, "down")
                elif u_curr <= -STAIR_HYSTERESIS:
                    approach = (self.scene, stair_id, "up")
                elif u_curr >= STAIR_HYSTERESIS:
                    approach = (self.scene, stair_id, "down")
                else:
                    approach = None
                self._stair_approach = approach
            else:
                if u_curr <= -STAIR_HYSTERESIS and approach[2] == "up":
                    self._stair_approach = (self.scene, stair_id, "up")
                elif u_curr >= STAIR_HYSTERESIS and approach[2] == "down":
                    self._stair_approach = (self.scene, stair_id, "down")
            if approach is None or abs(v_curr) > zone.half_depth + 0.5:
                continue
            direction = None
            if approach[2] == "up" and zone.can_up and u_curr >= STAIR_HYSTERESIS:
                direction = "up"
            elif approach[2] == "down" and zone.can_down and u_curr <= -STAIR_HYSTERESIS:
                direction = "down"
            if direction is None:
                continue
            link = self.stair_links.get((self.scene, stair_id, direction))
            if link is None:
                continue
            target_scene, target_stair_id = link
            target_zone = self.maps[target_scene].stair_transitions[target_stair_id]
            target_u = u_curr
            v_ratio = v_curr / zone.half_depth if zone.half_depth > 1e-6 else 0.0
            target_v = v_ratio * target_zone.half_depth
            landing = target_zone.landing_point(self.maps[target_scene], target_u, target_v, self.player.radius)
            next_side = "down" if direction == "up" else "up"
            self.enter_scene_at(
                target_scene, landing,
                stair_approach=(target_scene, target_stair_id, next_side),
                preserve_camera=True,
            )
            return True
        if not inside_any:
            self._stair_approach = None
        return False

    def move_floor_selection(self, delta):
        if self.floor_menu_open:
            self.selected_floor = (self.selected_floor+delta) % len(self.floor_choices)

    def cancel_floor_selection(self):
        if not self.floor_menu_open:
            return False
        self.floor_menu_open = False
        self._floor_menu_source = None
        self._acted = True
        self._transitioned = True
        return True

    def _confirm_floor(self):
        source = self._floor_menu_source
        point = self.nearby_checkpoint()
        if source != (self.scene, None if point is None else point.id):
            self.cancel_floor_selection()
            return True
        destination, _ = self.floor_choices[self.selected_floor]
        if destination == self.scene:
            self.cancel_floor_selection()
        else:
            self.enter_scene(destination, self.elevator_stops[destination][point.name])
        return True

    def press_space(self, on_interact=None, *, item_action=None, before_travel=None, moving=False):
        """Menus take priority. Leave moving world presses for the sidestep."""
        if self._space_down:
            return False
        self._space_down = True
        if self._acted or self._transitioned:
            return False
        if self.floor_menu_open:
            return self._confirm_floor()
        if item_action is not None:
            self._acted = bool(item_action())
            return self._acted
        if moving:
            return False
        point = self.nearby_checkpoint()
        if point is None:
            if on_interact is not None and on_interact():
                self._acted = True
                return True
            return False
        if point.id in self.elevator_stops.get(self.scene, {}).values():
            building = self.elevator_buildings[self.scene]
            self.floor_choices = [(scene, SCENE_TITLES[scene]) for scene in ELEVATOR_GROUPS[building]]
            self.floor_menu_open = True
            self._floor_menu_source = (self.scene, point.id)
            self.selected_floor = next(index for index, (scene, _) in enumerate(self.floor_choices)
                                       if scene == self.scene)
            self._acted = True
            self._transitioned = True
            return True
        destination = self.portal_links[self.scene, point.id]
        if before_travel is not None and not before_travel(*destination):
            self._acted = True
            return True
        self.enter_scene(*destination)
        return True

    def set_home(self, scene, position):
        if scene not in self.maps or not self.maps[scene].can_stand(position, self.player.radius):
            raise ValueError(tr('scenes.set_home_01'))
        self.home_scene = scene
        self.home_position = pygame.Vector2(position)
        self.home_elevation = self.campus.elevation if scene == "campus" else "ground"

    def reset(self):
        self.enter_scene(self.home_scene)
        self.player.position.update(self.home_position)
        self.campus.elevation = self.player.elevation = self.home_elevation
