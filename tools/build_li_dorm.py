"""Generate the supplied Li Dormitory floors and protect existing manual edits."""
import argparse
import json
from pathlib import Path
import sys

from li_dorm import build

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nthu_quest.map_assets import BUILDING_DIRS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--floor',type=int,choices=(1,2,3),action='append')
    parser.add_argument('--output-dir',type=Path,default=BUILDING_DIRS["li-dorm"])
    parser.add_argument('--force',action='store_true',help='Explicitly overwrite existing generated outputs.')
    args = parser.parse_args()
    floors = list(dict.fromkeys(args.floor or (1,2,3)))
    existing = [str(args.output_dir/f'li-dorm-{n}f{s}') for n in floors
                for s in ('.svg','.validation.json') if (args.output_dir/f'li-dorm-{n}f{s}').exists()]
    if existing and not args.force:
        parser.error('已有地圖或驗證資料；為保留手動修改而停止，請改用 --output-dir 或明確加 --force：'+', '.join(existing))
    results = [(n,*build(n)) for n in floors]
    args.output_dir.mkdir(parents=True,exist_ok=True)
    for n,art,cases in results:
        art.write(args.output_dir/f'li-dorm-{n}f.svg')
        (args.output_dir/f'li-dorm-{n}f.validation.json').write_text(
            json.dumps(cases,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        print(f'li-dorm-{n}f: {dict(art.inventory)}；互動點留空')


if __name__=='__main__':
    main()
