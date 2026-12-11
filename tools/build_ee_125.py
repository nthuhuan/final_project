"""Build the separate R125 detail map; preserve existing user edits by default."""
import argparse
from pathlib import Path
import sys

from ee_125 import build

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from build_common import refuse_overwrite, write_map
from nthu_quest.map_assets import BUILDING_DIRS


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=BUILDING_DIRS["ee"])
    parser.add_argument('--force',action='store_true',help='Explicitly replace existing R125 files.')
    args=parser.parse_args()
    refuse_overwrite(parser,args.output_dir,('ee-125',),args.force)
    art,cases=build()
    write_map(args.output_dir,'ee-125',art,cases)
    print('ee-125: 24 張雙人桌、48 張朝右座椅，右側黑板／投影幕與右下講桌')


if __name__=='__main__':
    main()
