"""Small, editable map settings, resolved relative to the project directory."""
import json
import math
from dataclasses import dataclass
from pathlib import Path

SETTINGS_PATH = Path(__file__).resolve().parents[1] / "map-settings.json"
DEFAULT_FOLLOW_ZOOM = 6.0
DEFAULT_INDOOR_SCALE = 2.5
MIN_INDOOR_SCALE = 0.5
MAX_INDOOR_SCALE = 6.0
DEFAULT_MOVE_SPEED = 87.75
DEFAULT_SPRINT_MULTIPLIER = 1.5
DEFAULT_REAL_SECONDS_PER_GAME_MINUTE = 8.0
DEFAULT_DIALOGUE_CHARS_PER_SECOND = 20.0
DEFAULT_OLOO_OFF_ROAD_DECEL_SECONDS = 0.7
DEFAULT_SIDESTEP_START_MS = 100
DEFAULT_WIND_STRENGTH = 0.40
DEFAULT_RED_LIGHT_SECONDS = 75.0
MAX_RED_LIGHT_SECONDS = 99  # The walkers' sign has two digits.
DEFAULT_PLANE_SPEED = 120.0
DEFAULT_PLANE_SCALE = 1.0
DEFAULT_PLANE_START = (1.0, 0.80)
DEFAULT_PLANE_END = (0.0, 0.20)
MIN_PLANE_SCALE = 0.25
MAX_PLANE_SCALE = 3.0
DEFAULT_FOREST_COVERAGE = 0.65
DEFAULT_UI_SCALE = 1.4
MIN_UI_SCALE = 0.5
MAX_UI_SCALE = 3.0
DEFAULT_TEXT_SCALE = 1.2
MIN_TEXT_SCALE = 0.5
MAX_TEXT_SCALE = 2.5
DEFAULT_PLAYER_SCALE = 1.4
MIN_PLAYER_SCALE = 0.5
MAX_PLAYER_SCALE = 3.0
DEFAULT_OCCLUDER_OPACITY = 0.35
MIN_OCCLUDER_OPACITY = 0.0
MAX_OCCLUDER_OPACITY = 1.0


_parsed = {}


def _read_settings(filename):
    """Parse each settings file once per content.

    The small file is still read every time: mtime/size can miss a rewrite
    made within the same clock tick, the bytes cannot.
    """
    path = Path(filename)
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return _MISSING
    except OSError as error:
        raise ValueError(f"無法讀取地圖設定 {filename}：{error}") from error
    key = (str(path), raw)
    if key not in _parsed:
        try:
            settings = json.loads(raw.decode("utf-8-sig"))
        except ValueError as error:
            raise ValueError(f"無法讀取地圖設定 {filename}：{error}") from error
        _parsed.clear()
        _parsed[key] = settings
    return _parsed[key]


_MISSING = object()


def _load_value(key, default, filename):
    settings = _read_settings(filename)
    if settings is _MISSING:
        return default
    return settings.get(key, default) if isinstance(settings, dict) else None


def _load_positive_number(key, default, filename):
    value = _load_value(key, default, filename)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"地圖設定 {filename} 的 {key} 必須是大於 0 的有限數字。")
    return float(value)


def _load_fraction(key, default, filename):
    value = _load_value(key, default, filename)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
        raise ValueError(f"地圖設定 {filename} 的 {key} 必須是 0 到 1 之間的數字。")
    return float(value)


def load_follow_zoom(filename=SETTINGS_PATH):
    return _load_positive_number("follow_zoom", DEFAULT_FOLLOW_ZOOM, filename)


def load_indoor_scale(filename=SETTINGS_PATH):
    """Unified indoor magnification factor relative to outdoor map.svg scale."""
    value = _load_value("indoor_scale", DEFAULT_INDOOR_SCALE, filename)
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or not MIN_INDOOR_SCALE <= value <= MAX_INDOOR_SCALE):
        raise ValueError(
            f"地圖設定 {filename} 的 indoor_scale 必須是 {MIN_INDOOR_SCALE} 到 {MAX_INDOOR_SCALE} 之間的有限數字。"
        )
    return float(value)


def load_move_speed(filename=SETTINGS_PATH):
    """World units per second; legacy settings keep their original speed."""
    return _load_positive_number("move_speed", DEFAULT_MOVE_SPEED, filename)


def load_sprint_multiplier(filename=SETTINGS_PATH):
    """How many times walking speed the player runs while Shift is held."""
    value = _load_positive_number("sprint_multiplier", DEFAULT_SPRINT_MULTIPLIER, filename)
    if value < 1:
        raise ValueError(f"地圖設定 {filename} 的 sprint_multiplier 不可低於步行速度 1 倍。")
    return value


def load_real_seconds_per_game_minute(filename=SETTINGS_PATH):
    return _load_positive_number("real_seconds_per_game_minute", DEFAULT_REAL_SECONDS_PER_GAME_MINUTE, filename)


def load_dialogue_chars_per_second(filename=SETTINGS_PATH):
    return _load_positive_number("dialogue_chars_per_second", DEFAULT_DIALOGUE_CHARS_PER_SECOND, filename)


@dataclass(frozen=True)
class OlooMotion:
    acceleration_strength: float = 1.0
    coast_strength: float = 1.0
    brake_strength: float = 1.0
    top_speed_multiplier: float = 2.0
    turn_strength: float = 1.0
    road_assist: float = 1.0  # 0 rides exactly where the keys point.


def load_oloo_motion(filename=SETTINGS_PATH):
    defaults = OlooMotion()
    top = _load_positive_number("oloo_top_speed_multiplier", defaults.top_speed_multiplier, filename)
    if top < 1:
        raise ValueError(f"地圖設定 {filename} 的 oloo_top_speed_multiplier 不可低於步行速度 1 倍。")
    return OlooMotion(
        acceleration_strength=_load_positive_number("oloo_acceleration_strength", defaults.acceleration_strength, filename),
        coast_strength=_load_positive_number("oloo_coast_strength", defaults.coast_strength, filename),
        brake_strength=_load_positive_number("oloo_brake_strength", defaults.brake_strength, filename),
        top_speed_multiplier=top,
        turn_strength=_load_positive_number("oloo_turn_strength", defaults.turn_strength, filename),
        road_assist=_load_fraction("oloo_road_assist", defaults.road_assist, filename),
    )


def load_oloo_off_road_decel_seconds(filename=SETTINGS_PATH):
    """Time to slow from top speed to walking speed while riding off road."""
    return _load_positive_number("oloo_off_road_decel_seconds", DEFAULT_OLOO_OFF_ROAD_DECEL_SECONDS, filename)


def load_wind_strength(filename=SETTINGS_PATH):
    """How fast a gust pushes someone on foot, as a share of walking speed."""
    return _load_fraction("wind_strength", DEFAULT_WIND_STRENGTH, filename)


def load_red_light_seconds(filename=SETTINGS_PATH):
    """How long walkers wait at the traffic lights in front of 小吃部."""
    value = _load_positive_number("red_light_seconds", DEFAULT_RED_LIGHT_SECONDS, filename)
    if value > MAX_RED_LIGHT_SECONDS:
        raise ValueError(f"地圖設定 {filename} 的 red_light_seconds 不可超過 {MAX_RED_LIGHT_SECONDS} 秒。")
    return value


def load_plane_speed(filename=SETTINGS_PATH):
    """Distance on screen in pixels per second, independent of camera zoom."""
    return _load_positive_number("plane_speed", DEFAULT_PLANE_SPEED, filename)


def load_plane_scale(filename=SETTINGS_PATH):
    value = _load_positive_number("plane_scale", DEFAULT_PLANE_SCALE, filename)
    if not MIN_PLANE_SCALE <= value <= MAX_PLANE_SCALE:
        raise ValueError(
            f"地圖設定 {filename} 的 plane_scale 必須在 {MIN_PLANE_SCALE} 到 {MAX_PLANE_SCALE} 之間。"
        )
    return value


def load_plane_route(filename=SETTINGS_PATH):
    """Where the flight starts and ends, in viewport fractions from the top left."""
    def point(key, default):
        value = _load_value(key, default, filename)
        if (not isinstance(value, (list, tuple)) or len(value) != 2
                or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 1
                       for v in value)):
            raise ValueError(f"地圖設定 {filename} 的 {key} 必須是 [x, y]，兩者均須為 0 到 1 之間的數字。")
        return tuple(value)

    start = point("plane_start", DEFAULT_PLANE_START)
    end = point("plane_end", DEFAULT_PLANE_END)
    if start == end:
        raise ValueError(f"地圖設定 {filename} 的 plane_start 和 plane_end 不可相同。")
    return start, end


def load_sidestep_start_ms(filename=SETTINGS_PATH):
    """Start offset within the bundled 745 ms sidestep recording."""
    value = _load_value("sidestep_start_ms", DEFAULT_SIDESTEP_START_MS, filename)
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not 0 <= value <= 700:
        raise ValueError(f"地圖設定 {filename} 的 sidestep_start_ms 必須是 0 到 700 之間的毫秒數。")
    return float(value)


def load_audio_volumes(defaults, filename=SETTINGS_PATH):
    """Merge per-sample gains with the defaults from the audio catalog."""
    overrides = _load_value("audio_volumes", {}, filename)
    if not isinstance(overrides, dict):
        raise ValueError(f"地圖設定 {filename} 的 audio_volumes 必須是 JSON 物件。")
    volumes = defaults.copy()
    for name, value in overrides.items():
        if name not in defaults:
            raise ValueError(f"地圖設定 {filename} 的 audio_volumes.{name} 沒有對應的聲音。")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
            raise ValueError(f"地圖設定 {filename} 的 audio_volumes.{name} 必須是 0 到 1 之間的數字。")
        volumes[name] = float(value)
    return volumes


def load_forest_coverage(filename=SETTINGS_PATH):
    """Fraction of procedural planting sites kept, from bare earth to dense forest."""
    value = _load_value("forest_coverage", DEFAULT_FOREST_COVERAGE, filename)
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or not 0 <= value <= 1):
        raise ValueError(f"地圖設定 {filename} 的 forest_coverage 必須是 0 到 1 之間的有限數字。")
    return float(value)


def load_ui_scale(filename=SETTINGS_PATH):
    """UI scale multiplier for HUD, phone, dialogs, and marker labels."""
    value = _load_value("ui_scale", DEFAULT_UI_SCALE, filename)
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or not MIN_UI_SCALE <= value <= MAX_UI_SCALE):
        raise ValueError(
            f"地圖設定 {filename} 的 ui_scale 必須是 {MIN_UI_SCALE} 到 {MAX_UI_SCALE} 之間的有限數字。"
        )
    return float(value)


def load_text_scale(filename=SETTINGS_PATH):
    """Font size multiplier for HUD, dialogs, phone, and map labels."""
    value = _load_value("text_scale", DEFAULT_TEXT_SCALE, filename)
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or not MIN_TEXT_SCALE <= value <= MAX_TEXT_SCALE):
        raise ValueError(
            f"地圖設定 {filename} 的 text_scale 必須是 {MIN_TEXT_SCALE} 到 {MAX_TEXT_SCALE} 之間的有限數字。"
        )
    return float(value)


def load_player_scale(filename=SETTINGS_PATH):
    """Visual scale multiplier for character sprites without changing collision."""
    value = _load_value("player_scale", DEFAULT_PLAYER_SCALE, filename)
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or not MIN_PLAYER_SCALE <= value <= MAX_PLAYER_SCALE):
        raise ValueError(
            f"地圖設定 {filename} 的 player_scale 必須是 {MIN_PLAYER_SCALE} 到 {MAX_PLAYER_SCALE} 之間的有限數字。"
        )
    return float(value)


def load_occluder_opacity(filename=SETTINGS_PATH):
    """Opacity (0..1) applied to a single building or tree occluding the player."""
    value = _load_value("occluder_opacity", DEFAULT_OCCLUDER_OPACITY, filename)
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or not MIN_OCCLUDER_OPACITY <= value <= MAX_OCCLUDER_OPACITY):
        raise ValueError(
            f"地圖設定 {filename} 的 occluder_opacity 必須是 {MIN_OCCLUDER_OPACITY} 到 {MAX_OCCLUDER_OPACITY} 之間的有限數字。"
        )
    return float(value)
