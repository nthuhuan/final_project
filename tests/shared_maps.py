"""Parse each authored SVG once per test run.

The campus SVG alone is ~127 MB, and many test classes need the same real
maps. Game code only changes a map's ``elevation``, so every accessor resets
it before handing the cached map out.
"""
import functools
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
sys.modules.setdefault("numpy", None)  # As in main.py: the maps load three times as fast.

from nthu_quest.interior import InteriorMap  # noqa: E402
from nthu_quest.map_assets import indoor_map_path  # noqa: E402
from nthu_quest.map_manager import CampusMap  # noqa: E402


@functools.cache
def _campus():
    return CampusMap()


@functools.cache
def _interior(scene):
    return InteriorMap() if scene is None else InteriorMap(indoor_map_path(scene))


def campus_map():
    campus = _campus()
    campus.elevation = "ground"
    return campus


def interior_map(scene=None):
    """The food court when ``scene`` is None, otherwise that indoor floor."""
    floor = _interior(scene)
    if hasattr(floor, "elevation"):
        floor.elevation = "ground"
    return floor
