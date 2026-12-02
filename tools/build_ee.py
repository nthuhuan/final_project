"""Build EE-building floor SVGs; preserve existing user-edited maps by default."""
import argparse
import copy
import importlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from indoor_art import INK
from nthu_quest.map_assets import BUILDING_DIRS
AVAILABLE = (8,7,6,5,4,3,2,1)
LABEL_ATTR = f'{{{INK}}}label'


def _preserve_existing_checkpoints(existing_svg, art, cases, existing_validation):
    if not existing_svg.exists():
        return 0
    old_root = ET.parse(existing_svg).getroot()
    preserved = []
    for layer in old_root.findall('{*}g'):
        if layer.get(LABEL_ATTR) != '互動點':
            continue
        for child in list(layer):
            if child.get('data-trigger') == 'stair':
                continue
            preserved.append(copy.deepcopy(child))
    if preserved:
        target_layer = art.layers['互動點']
        for child in preserved:
            target_layer.append(child)
        cases['no_checkpoints'] = False
        if existing_validation.exists():
            old_cases = json.loads(existing_validation.read_text(encoding='utf8'))
            if 'required_checkpoint_names' in old_cases:
                cases['required_checkpoint_names'] = old_cases['required_checkpoint_names']
    return len(preserved)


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
        svg_path = args.output_dir/f'ee-{n}f.svg'
        val_path = args.output_dir/f'ee-{n}f.validation.json'
        kept = _preserve_existing_checkpoints(svg_path, art, cases, val_path)
        art.write(svg_path)
        val_path.write_text(
            json.dumps(cases,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        note = f'保留 {kept} 個既有互動點' if kept else '僅含樓梯換層區'
        print(f'ee-{n}f: {dict(art.inventory)}；{note}')


if __name__ == '__main__':
    main()
