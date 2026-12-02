"""Small, editable map settings, resolved relative to the project directory."""
import json
import math
from pathlib import Path

SETTINGS_PATH = Path(__file__).resolve().parents[1] / "map-settings.json"
DEFAULT_FOLLOW_ZOOM = 6.0
DEFAULT_MOVE_SPEED = 87.75
DEFAULT_FOREST_COVERAGE = 0.65
DEFAULT_UI_SCALE = 1.4
MIN_UI_SCALE = 0.5
MAX_UI_SCALE = 3.0


def _load_value(key, default, filename):
    try:
        with Path(filename).open(encoding="utf-8-sig") as source:
            settings = json.load(source)
    except FileNotFoundError:
        return default
    except (OSError, ValueError) as error:
        raise ValueError(f"無法讀取地圖設定 {filename}：{error}") from error
    return settings.get(key, default) if isinstance(settings, dict) else None


def _load_positive_number(key, default, filename):
    value = _load_value(key, default, filename)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"地圖設定 {filename} 的 {key} 必須是大於 0 的有限數字。")
    return float(value)


def load_follow_zoom(filename=SETTINGS_PATH):
    return _load_positive_number("follow_zoom", DEFAULT_FOLLOW_ZOOM, filename)


def load_move_speed(filename=SETTINGS_PATH):
    """World units per second; legacy settings keep their original speed."""
    return _load_positive_number("move_speed", DEFAULT_MOVE_SPEED, filename)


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
