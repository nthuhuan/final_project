"""Build the campus security office; preserve hand-edited SVGs by default."""
import argparse
from pathlib import Path
import sys

from campus_security import SLUG, build

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from build_common import refuse_overwrite, write_map
from nthu_quest.map_assets import BUILDING_DIRS


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=BUILDING_DIRS['campus-security'])
    parser.add_argument('--force',action='store_true',help='Explicitly replace the existing generated files.')
    args=parser.parse_args()
    refuse_overwrite(parser,args.output_dir,(SLUG,),args.force)
    art,cases=build()
    write_map(args.output_dir,SLUG,art,cases)
    print(SLUG,dict(art.inventory),'；上方入口、四個桌區，互動點留空')


if __name__=='__main__':
    main()
