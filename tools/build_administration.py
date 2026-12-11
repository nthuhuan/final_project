"""Build completed Administration Building maps without overwriting hand edits."""
import argparse
from pathlib import Path
import sys

from administration import BUILDERS

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from build_common import refuse_overwrite, write_map
from nthu_quest.map_assets import BUILDING_DIRS


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--map',choices=tuple(BUILDERS),action='append',dest='maps')
    parser.add_argument('--output-dir',type=Path,default=BUILDING_DIRS["administration"])
    parser.add_argument('--force',action='store_true',help='Explicitly replace existing generated files.')
    args=parser.parse_args()
    names=list(dict.fromkeys(args.maps or BUILDERS))
    refuse_overwrite(parser,args.output_dir,names,args.force)
    results=[(name,*BUILDERS[name]()) for name in names]
    for name,art,cases in results:
        write_map(args.output_dir,name,art,cases)
        print(name,dict(art.inventory),'；互動點留空')


if __name__=='__main__':main()
