"""Build EE-building floor SVGs; preserve existing user-edited maps by default."""
import argparse
import importlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from stair_art import preserve_checkpoints
from build_common import output_paths, refuse_overwrite, write_map
from nthu_quest.map_assets import BUILDING_DIRS
AVAILABLE = (8,7,6,5,4,3,2,1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--floor', type=int, choices=AVAILABLE, action='append')
    parser.add_argument('--output-dir', type=Path, default=BUILDING_DIRS["ee"])
    parser.add_argument('--force', action='store_true', help='Explicitly replace existing maps and validation data.')
    args = parser.parse_args()
    floors = list(dict.fromkeys(args.floor or AVAILABLE))
    refuse_overwrite(parser, args.output_dir, [f'ee-{n}f' for n in floors], args.force)
    results = [(n, *importlib.import_module(f'ee_{n}f').build()) for n in floors]
    for n, art, cases in results:
        svg_path, val_path = output_paths(args.output_dir, f'ee-{n}f')
        kept = preserve_checkpoints(svg_path, art, cases, val_path)
        write_map(args.output_dir, f'ee-{n}f', art, cases)
        note = f'保留 {kept} 個既有互動點' if kept else '僅含樓梯換層區'
        print(f'ee-{n}f: {dict(art.inventory)}；{note}')


if __name__ == '__main__':
    main()
