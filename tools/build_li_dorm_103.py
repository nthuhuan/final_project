"""Build Li Dorm R103 without overwriting existing hand-edited room assets."""
import argparse
from pathlib import Path
import sys

from li_dorm_103 import SLUG, build

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from build_common import refuse_overwrite, write_map
from nthu_quest.map_assets import BUILDING_DIRS


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=BUILDING_DIRS['li-dorm'])
    parser.add_argument('--force',action='store_true',help='Explicitly replace the generated R103 files.')
    args=parser.parse_args()
    refuse_overwrite(parser,args.output_dir,(SLUG,),args.force)
    art,cases=build()
    write_map(args.output_dir,SLUG,art,cases)
    print(SLUG,dict(art.inventory),'；僅中央直向走道、門口一個互動點')


if __name__=='__main__':
    main()
