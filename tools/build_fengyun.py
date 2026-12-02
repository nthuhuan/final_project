"""Rebuild editable Wind Cloud Hall floors, preserving later manual edits by default."""
import argparse
import importlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nthu_quest.map_assets import BUILDING_DIRS
from stair_art import preserve_checkpoints, translate_svg_root, translate_validation_cases


SCENES = {
    "1": ("fengyun-1f", "fengyun_1f", "風雲樓 1F"),
    "2": ("fengyun-2f", "fengyun_2f", "風雲樓 2F"),
    "3": ("fengyun-3f", "fengyun_3f", "風雲樓 3F"),
    "bookshop": ("fengyun-bookshop", "fengyun_bookshop", "風雲樓水木書苑"),
}
# Align core-stairs across 1F–3F onto x=[859,947], y=[119,207] on a unified 1220x900 canvas.
FLOOR_TRANSFORMS = {
    "fengyun-1f": ((30.0, 0.0), (1220, 900)),
    "fengyun-2f": ((-60.0, -26.0), (1220, 900)),
    "fengyun-3f": ((134.0, -44.0), (1220, 900)),
}


def _existing_shift(slug, svg_path):
    if slug not in FLOOR_TRANSFORMS or not svg_path.exists():
        return (0.0, 0.0)
    shift, (new_w, new_h) = FLOOR_TRANSFORMS[slug]
    vb = [float(v) for v in re.split(r"[\s,]+", ET.parse(svg_path).getroot().attrib["viewBox"].strip())]
    current_size = (round(vb[2] / 4), round(vb[3] / 4))
    return shift if current_size == (1150, 900) else (0.0, 0.0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--floor", choices=tuple(SCENES), action="append")
    parser.add_argument("--output-dir", type=Path, default=BUILDING_DIRS["fengyun"])
    parser.add_argument("--force", action="store_true", help="Explicitly replace existing generated SVG/cases.")
    args = parser.parse_args()
    selected = list(dict.fromkeys(args.floor or ("1", "2", "3", "bookshop")))
    destinations = [args.output_dir / f"{SCENES[key][0]}{suffix}"
                    for key in selected for suffix in (".svg", ".validation.json")]
    existing = [str(path) for path in destinations if path.exists()]
    if existing and not args.force:
        parser.error("已有地圖或驗證點，為保留手動編輯而停止；請改用 --output-dir 或明確加 --force："+", ".join(existing))
    # Build every requested scene before touching files, so import/geometry errors fail early.
    generated = []
    for key in selected:
        slug, module_name, title = SCENES[key]
        module = importlib.import_module(module_name)
        art, cases = module.build(), module.validation_cases()
        if slug in FLOOR_TRANSFORMS:
            (dx, dy), (new_w, new_h) = FLOOR_TRANSFORMS[slug]
            translate_svg_root(art.root, dx, dy, new_w, new_h)
            cases = translate_validation_cases(cases, dx, dy, new_w, new_h)
        generated.append((slug, title, art, cases))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for slug, title, art, cases in generated:
        svg_path = args.output_dir / f"{slug}.svg"
        val_path = args.output_dir / f"{slug}.validation.json"
        # fengyun-1f authors its own 4 checkpoints inside build(); 2F/3F preserve existing Inkscape markers.
        if slug in ("fengyun-2f", "fengyun-3f"):
            shift = _existing_shift(slug, svg_path)
            preserve_checkpoints(svg_path, art, cases, val_path, shift=shift)
        art.write(svg_path)
        val_path.write_text(
            json.dumps(cases, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        print(f"已建立{title}：{args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
