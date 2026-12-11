"""Create editable outer hall and 1–6F library SVGs without overwriting manual edits."""
import argparse
from importlib import import_module
from pathlib import Path
import sys

import learning_center
from stair_art import preserve_checkpoints
from svg_rotate import rotate_svg_root, rotate_validation_cases

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from build_common import legacy_shift, output_paths, refuse_overwrite, write_map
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


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',choices=SCENES,action='append')
    parser.add_argument('--output-dir',type=Path,help="Override the per-building defaults with one output directory.")
    parser.add_argument('--force',action='store_true',help='Explicitly overwrite generated files; loses manual edits.')
    args=parser.parse_args()
    scenes=list(dict.fromkeys(args.scene or SCENES))
    directories={scene: args.output_dir or indoor_map_path(scene).parent for scene in scenes}
    for scene in scenes:
        refuse_overwrite(parser,directories[scene],(scene,),args.force)
    result=[]
    for scene in scenes:
        art,cases=learning_center.build() if scene=='learning-center-1f' else import_module(scene.replace('-','_')).build()
        degrees=180 if scene=='learning-center-1f' else 90
        art.width,art.height=rotate_svg_root(art.root,degrees)
        cases=rotate_validation_cases(cases,degrees)
        result.append((scene,art,cases))
    for scene,art,cases in result:
        svg_path,val_path=output_paths(directories[scene],scene)
        shift=legacy_shift(svg_path,*LEGACY_WORLD_SHIFTS[scene]) if scene in LEGACY_WORLD_SHIFTS else (0.0,0.0)
        kept=preserve_checkpoints(svg_path, art, cases, val_path, shift=shift)
        write_map(directories[scene],scene,art,cases)
        note=f'保留 {kept} 個既有互動點' if kept else '互動點留空'
        print(f'{scene}: {dict(art.inventory)}；{note}')


if __name__=='__main__':
    main()
