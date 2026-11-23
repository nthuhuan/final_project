"""Build the campus security office; preserve hand-edited SVGs by default."""
import argparse
import json
from pathlib import Path
import sys

from campus_security import SLUG, build

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from nthu_quest.map_assets import BUILDING_DIRS


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=BUILDING_DIRS['campus-security'])
    parser.add_argument('--force',action='store_true',help='Explicitly replace the existing generated files.')
    args=parser.parse_args()
    paths=[args.output_dir/(SLUG+suffix) for suffix in ('.svg','.validation.json')]
    existing=[str(p) for p in paths if p.exists()]
    if existing and not args.force:
        parser.error('已有駐警隊圖或驗證檔，為保留手動修改而停止；請用 --output-dir 另存：'+', '.join(existing))
    art,cases=build()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    art.write(paths[0])
    paths[1].write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(SLUG,dict(art.inventory),'；上方入口、四個桌區，互動點留空')


if __name__=='__main__':
    main()
