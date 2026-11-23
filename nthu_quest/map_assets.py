"""Resolve authored map assets independently of the working directory."""
from pathlib import Path

MAP_ROOT = Path(__file__).resolve().parents[1] / "nthu_map"
CAMPUS_MAP = MAP_ROOT / "campus" / "map.svg"
BUILDING_DIRS = {
    name: MAP_ROOT / "buildings" / name
    for name in (
        "administration", "campus-security", "ee", "fengyun", "foodcourt", "general-2",
        "learning-center", "li-dorm", "library",
    )
}


def indoor_map_path(scene_id):
    """Keep scene IDs stable while grouping their SVGs by building."""
    for name, directory in BUILDING_DIRS.items():
        if scene_id.startswith(name + "-"):
            return directory / f"{scene_id}.svg"
    raise ValueError(f"Unknown indoor map: {scene_id}")
