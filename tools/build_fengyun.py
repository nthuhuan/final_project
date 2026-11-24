"""Rebuild editable Wind Cloud Hall floors, preserving later manual edits by default."""
import argparse
import importlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nthu_quest.map_assets import BUILDING_DIRS


SCENES = {
    "1": ("fengyun-1f", "fengyun_1f", "風雲樓 1F"),
    "2": ("fengyun-2f", "fengyun_2f", "風雲樓 2F"),
    "3": ("fengyun-3f", "fengyun_3f", "風雲樓 3F"),
    "bookshop": ("fengyun-bookshop", "fengyun_bookshop", "風雲樓水木書苑"),
}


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
        generated.append((slug, title, module.build(), module.validation_cases()))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for slug, title, art, cases in generated:
        art.write(args.output_dir / f"{slug}.svg")
        (args.output_dir / f"{slug}.validation.json").write_text(
            json.dumps(cases, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        print(f"已建立{title}：{args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
