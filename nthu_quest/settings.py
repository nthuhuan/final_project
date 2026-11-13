"""Small, editable map settings, resolved relative to the project directory."""
import json
import math
from pathlib import Path

SETTINGS_PATH = Path(__file__).resolve().parents[1] / "map-settings.json"
DEFAULT_FOLLOW_ZOOM = 6.0


def load_follow_zoom(filename=SETTINGS_PATH):
    try:
        with Path(filename).open(encoding="utf-8-sig") as source:
            settings = json.load(source)
    except FileNotFoundError:
        return DEFAULT_FOLLOW_ZOOM
    except (OSError, ValueError) as error:
        raise ValueError(f"無法讀取地圖設定 {filename}：{error}") from error
    zoom = settings.get("follow_zoom", DEFAULT_FOLLOW_ZOOM) if isinstance(settings, dict) else None
    if isinstance(zoom, bool) or not isinstance(zoom, (int, float)) or not math.isfinite(zoom) or zoom <= 0:
        raise ValueError(f"地圖設定 {filename} 的 follow_zoom 必須是大於 0 的有限數字。")
    return float(zoom)
