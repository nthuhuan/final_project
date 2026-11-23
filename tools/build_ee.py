"""Build EE-building floor SVGs; preserve existing user-edited maps by default."""
import argparse
import importlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nthu_quest.map_assets import BUILDING_DIRS
AVAILABLE = (8,7,6,5,4,3,2,1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--floor', type=int, choices=AVAILABLE, action='append')
    parser.add_argument('--output-dir', type=Path, default=BUILDING_DIRS["ee"])
    parser.add_argument('--force', action='store_true', help='Explicitly replace existing maps and validation data.')
    args = parser.parse_args()
    floors = list(dict.fromkeys(args.floor or AVAILABLE))
    targets = [args.output_dir/f'ee-{n}f{suffix}' for n in floors
               for suffix in ('.svg','.validation.json')]
    existing = [str(p) for p in targets if p.exists()]
    if existing and not args.force:
        parser.error('已有地圖或驗證資料；請另選 --output-dir，或明確使用 --force：'+', '.join(existing))
    results = [(n, *importlib.import_module(f'ee_{n}f').build()) for n in floors]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for n, art, cases in results:
        art.write(args.output_dir/f'ee-{n}f.svg')
        (args.output_dir/f'ee-{n}f.validation.json').write_text(
            json.dumps(cases,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        print(f'ee-{n}f: {dict(art.inventory)}；互動點留空')


if __name__ == '__main__':
    main()
