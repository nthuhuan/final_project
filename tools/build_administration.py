"""Build completed Administration Building maps without overwriting hand edits."""
import argparse
import json
from pathlib import Path
import sys

from administration import BUILDERS

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nthu_quest.map_assets import BUILDING_DIRS


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--map',choices=tuple(BUILDERS),action='append',dest='maps')
    parser.add_argument('--output-dir',type=Path,default=BUILDING_DIRS["administration"])
    parser.add_argument('--force',action='store_true',help='Explicitly replace existing generated files.')
    args=parser.parse_args()
    names=list(dict.fromkeys(args.maps or BUILDERS))
    existing=[str(args.output_dir/(name+ext)) for name in names for ext in ('.svg','.validation.json')
              if (args.output_dir/(name+ext)).exists()]
    if existing and not args.force:
        parser.error('已有地圖或驗證資料，為保留手動編輯而停止；請用 --output-dir 另存：'+', '.join(existing))
    results=[(name,*BUILDERS[name]()) for name in names]
    args.output_dir.mkdir(parents=True,exist_ok=True)
    for name,art,cases in results:
        art.write(args.output_dir/(name+'.svg'))
        (args.output_dir/(name+'.validation.json')).write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(name,dict(art.inventory),'；互動點留空')


if __name__=='__main__':main()
