"""Build one General Building II floor map without overwriting user edits."""
import argparse
from pathlib import Path
import sys

from general_2 import build as build_first_floor
from general_2_2f import build as build_second_floor
from stair_art import preserve_checkpoints

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from build_common import output_paths, refuse_overwrite, write_map
from nthu_quest.map_assets import BUILDING_DIRS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--floor',type=int,choices=(1,2),default=1)
    parser.add_argument('--output-dir',type=Path,default=BUILDING_DIRS["general-2"])
    parser.add_argument('--force',action='store_true',help='Explicitly replace existing output files.')
    args = parser.parse_args()
    slug = f'general-2-{args.floor}f'
    refuse_overwrite(parser,args.output_dir,(slug,),args.force)
    art,cases = build_first_floor() if args.floor==1 else build_second_floor()
    svg_path, val_path = output_paths(args.output_dir,slug)
    preserve_checkpoints(svg_path, art, cases, val_path, shift=(0.0, 0.0))
    write_map(args.output_dir,slug,art,cases)
    print(f'{slug}: {dict(art.inventory)}')


if __name__ == '__main__':
    main()
