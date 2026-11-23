"""Build the separate R125 detail map; preserve existing user edits by default."""
import argparse
import json
from pathlib import Path
import sys

from ee_125 import build

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nthu_quest.map_assets import BUILDING_DIRS


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=BUILDING_DIRS["ee"])
    parser.add_argument('--force',action='store_true',help='Explicitly replace existing R125 files.')
    args=parser.parse_args()
    paths=[args.output_dir/('ee-125'+suffix) for suffix in ('.svg','.validation.json')]
    existing=[str(p) for p in paths if p.exists()]
    if existing and not args.force:
        parser.error('已有教室圖或驗證檔，為保留手動修改而停止；請用 --output-dir 另存：'+', '.join(existing))
    art,cases=build()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    art.write(paths[0])
    paths[1].write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('ee-125: 24 張雙人桌、48 張朝右座椅，右側黑板／投影幕與右下講桌')


if __name__=='__main__':
    main()
