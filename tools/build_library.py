"""Create editable outer hall and 1–6F library SVGs without overwriting manual edits."""
import argparse
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

import learning_center
import library_floors
from stair_art import preserve_checkpoints
from svg_rotate import rotate_svg_root, rotate_validation_cases

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nthu_quest.map_assets import indoor_map_path
SCENES=('learning-center-1f',*(f'library-{number}f' for number in range(1,7)))
# World-space shift from pre-alignment per-floor canvases to the unified 1400x1420 canvas.
LEGACY_WORLD_SHIFTS={
    'library-1f': ((1080, 1280), (222.0, 140.0)),
    'library-2f': ((1190, 1120), (84.0, 206.0)),
    'library-3f': ((1190, 1220), (84.0, 110.0)),
    'library-4f': ((1280, 1380), (-18.0, -72.0)),
    'library-5f': ((1180, 1200), (105.0, 134.0)),
    'library-6f': ((1140, 1240), (132.0, 110.0)),
}


def _checkpoint_shift(scene, svg_path):
    if scene not in LEGACY_WORLD_SHIFTS or not svg_path.exists():
        return (0.0, 0.0)
    expected_old, shift = LEGACY_WORLD_SHIFTS[scene]
    vb = [float(v) for v in re.split(r'[\s,]+', ET.parse(svg_path).getroot().attrib['viewBox'].strip())]
    current_size = (round(vb[2] / 4), round(vb[3] / 4))
    return shift if current_size == expected_old else (0.0, 0.0)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',choices=SCENES,action='append')
    parser.add_argument('--output-dir',type=Path,help="Override the per-building defaults with one output directory.")
    parser.add_argument('--force',action='store_true',help='Explicitly overwrite generated files; loses manual edits.')
    args=parser.parse_args()
    scenes=list(dict.fromkeys(args.scene or SCENES))
    directories={scene: args.output_dir or indoor_map_path(scene).parent for scene in scenes}
    destinations=[directories[scene]/(scene+suffix) for scene in scenes for suffix in ('.svg','.validation.json')]
    existing=[str(path) for path in destinations if path.exists()]
    if existing and not args.force:
        parser.error('已有地圖或驗證資料，為保留手動編輯而停止；改用 --output-dir 或明確加 --force：'+', '.join(existing))
    result=[]
    for scene in scenes:
        art,cases=learning_center.build() if scene=='learning-center-1f' else library_floors.build(int(scene[-2]))
        degrees=180 if scene=='learning-center-1f' else 90
        art.width,art.height=rotate_svg_root(art.root,degrees)
        cases=rotate_validation_cases(cases,degrees)
        result.append((scene,art,cases))
    for scene,art,cases in result:
        output_dir=directories[scene]
        output_dir.mkdir(parents=True,exist_ok=True)
        svg_path=output_dir/(scene+'.svg')
        val_path=output_dir/(scene+'.validation.json')
        shift=_checkpoint_shift(scene, svg_path)
        kept=preserve_checkpoints(svg_path, art, cases, val_path, shift=shift)
        art.write(svg_path)
        val_path.write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        note=f'保留 {kept} 個既有互動點' if kept else '互動點留空'
        print(f'{scene}: {dict(art.inventory)}；{note}')


if __name__=='__main__':
    main()
