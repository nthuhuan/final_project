"""Small, editable map settings, resolved relative to the project directory."""
import json
import math
from pathlib import Path

SETTINGS_PATH = Path(__file__).resolve().parents[1] / "map-settings.json"
DEFAULT_FOLLOW_ZOOM = 6.0
DEFAULT_MOVE_SPEED = 87.75


def _load_positive_number(key, default, filename):
    try:
        with Path(filename).open(encoding="utf-8-sig") as source:
            settings = json.load(source)
    except FileNotFoundError:
        return default
    except (OSError, ValueError) as error:
        raise ValueError(f"無法讀取地圖設定 {filename}：{error}") from error
    value = settings.get(key, default) if isinstance(settings, dict) else None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"地圖設定 {filename} 的 {key} 必須是大於 0 的有限數字。")
    return float(value)


def load_follow_zoom(filename=SETTINGS_PATH):
    return _load_positive_number("follow_zoom", DEFAULT_FOLLOW_ZOOM, filename)


def load_move_speed(filename=SETTINGS_PATH):
    """World units per second; legacy settings keep their original speed."""
    return _load_positive_number("move_speed", DEFAULT_MOVE_SPEED, filename)
