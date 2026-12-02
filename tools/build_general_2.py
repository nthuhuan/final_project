"""Build one General Building II floor map without overwriting user edits."""
import argparse
import json
from pathlib import Path
import sys

from general_2 import build as build_first_floor
from general_2_2f import build as build_second_floor
from stair_art import preserve_checkpoints

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nthu_quest.map_assets import BUILDING_DIRS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--floor',type=int,choices=(1,2),default=1)
    parser.add_argument('--output-dir',type=Path,default=BUILDING_DIRS["general-2"])
    parser.add_argument('--force',action='store_true',help='Explicitly replace existing output files.')
    args = parser.parse_args()
    slug = f'general-2-{args.floor}f'
    paths = [args.output_dir/(slug+suffix) for suffix in ('.svg','.validation.json')]
    existing = [str(p) for p in paths if p.exists()]
    if existing and not args.force:
        parser.error('已有地圖或驗證資料，為保留手動編輯而停止；請改用 --output-dir 或明確加 --force：'+', '.join(existing))
    art,cases = build_first_floor() if args.floor==1 else build_second_floor()
    preserve_checkpoints(paths[0], art, cases, paths[1], shift=(0.0, 0.0))
    args.output_dir.mkdir(parents=True,exist_ok=True)
    art.write(paths[0])
    paths[1].write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(f'{slug}: {dict(art.inventory)}')


if __name__ == '__main__':
    main()
