"""Rebuild editable Wind Cloud Hall floors, preserving later manual edits by default."""
import argparse
import importlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nthu_quest.map_assets import BUILDING_DIRS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--floor", type=int, choices=(1, 2, 3), action="append")
    parser.add_argument("--output-dir", type=Path, default=BUILDING_DIRS["fengyun"])
    parser.add_argument("--force", action="store_true", help="Explicitly replace existing generated SVG/cases.")
    args = parser.parse_args()
    floors = sorted(set(args.floor or (1, 2, 3)))
    destinations = [args.output_dir/f"fengyun-{number}f{suffix}"
                    for number in floors for suffix in (".svg", ".validation.json")]
    existing = [str(path) for path in destinations if path.exists()]
    if existing and not args.force:
        parser.error("已有地圖或驗證點，為保留手動編輯而停止；請改用 --output-dir 或明確加 --force："+", ".join(existing))
    # Build every requested floor before touching files, so import/geometry errors fail early.
    generated = []
    for number in floors:
        module = importlib.import_module(f"fengyun_{number}f")
        generated.append((number, module.build(), module.validation_cases()))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for number, art, cases in generated:
        art.write(args.output_dir/f"fengyun-{number}f.svg")
        (args.output_dir/f"fengyun-{number}f.validation.json").write_text(
            json.dumps(cases, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        print(f"已建立風雲樓 {number}F：{args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
