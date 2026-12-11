"""Rebuild editable Wind Cloud Hall floors, preserving later manual edits by default."""
import argparse
import importlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from build_common import legacy_shift, output_paths, refuse_overwrite, write_map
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


# Pre-alignment world size of 2F/3F; their checkpoints move with the floor.
LEGACY_SIZE = (1150, 900)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--floor", choices=tuple(SCENES), action="append")
    parser.add_argument("--output-dir", type=Path, default=BUILDING_DIRS["fengyun"])
    parser.add_argument("--force", action="store_true", help="Explicitly replace existing generated SVG/cases.")
    args = parser.parse_args()
    selected = list(dict.fromkeys(args.floor or ("1", "2", "3", "bookshop")))
    refuse_overwrite(parser, args.output_dir, [SCENES[key][0] for key in selected], args.force)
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
    for slug, title, art, cases in generated:
        svg_path, val_path = output_paths(args.output_dir, slug)
        # fengyun-1f authors its own 4 checkpoints inside build(); 2F/3F preserve existing Inkscape markers.
        if slug in ("fengyun-2f", "fengyun-3f"):
            shift = legacy_shift(svg_path, LEGACY_SIZE, FLOOR_TRANSFORMS[slug][0])
            preserve_checkpoints(svg_path, art, cases, val_path, shift=shift)
        write_map(args.output_dir, slug, art, cases)
        print(f"已建立{title}：{args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
