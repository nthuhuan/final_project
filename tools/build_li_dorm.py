"""Generate the supplied Li Dormitory floors and protect existing manual edits."""
import argparse
from pathlib import Path
import sys

from li_dorm import build

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from build_common import refuse_overwrite, write_map
from nthu_quest.map_assets import BUILDING_DIRS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--floor',type=int,choices=(1,2,3),action='append')
    parser.add_argument('--output-dir',type=Path,default=BUILDING_DIRS["li-dorm"])
    parser.add_argument('--force',action='store_true',help='Explicitly overwrite existing generated outputs.')
    args = parser.parse_args()
    floors = list(dict.fromkeys(args.floor or (1,2,3)))
    refuse_overwrite(parser,args.output_dir,[f'li-dorm-{n}f' for n in floors],args.force)
    results = [(n,*build(n)) for n in floors]
    for n,art,cases in results:
        write_map(args.output_dir,f'li-dorm-{n}f',art,cases)
        print(f'li-dorm-{n}f: {dict(art.inventory)}；互動點留空')


if __name__=='__main__':
    main()
