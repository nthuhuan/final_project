"""Create editable outer hall and 1–6F library SVGs without overwriting manual edits."""
import argparse
import json
from pathlib import Path
import sys

import learning_center
import library_floors

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nthu_quest.map_assets import indoor_map_path
SCENES=('learning-center-1f',*(f'library-{number}f' for number in range(1,7)))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',choices=SCENES,action='append')
    parser.add_argument('--output-dir',type=Path,help="Override the per-building defaults with one output directory.")
    parser.add_argument('--force',action='store_true',help='Explicitly overwrite generated files; loses manual edits.')
    args=parser.parse_args()
    scenes=list(dict.fromkeys(args.scene or SCENES))
    directories={scene: args.output_dir or indoor_map_path(scene).parent for scene in scenes}
    destinations=[directories[scene]/(scene+suffix) for scene in scenes for suffix in ('.svg','.validation.json')]
    existing=[str(path) for path in destinations if path.exists()]
    if existing and not args.force:
        parser.error('已有地圖或驗證資料，為保留手動編輯而停止；改用 --output-dir 或明確加 --force：'+', '.join(existing))
    result=[]
    for scene in scenes:
        art,cases=learning_center.build() if scene=='learning-center-1f' else library_floors.build(int(scene[-2]))
        result.append((scene,art,cases))
    for scene,art,cases in result:
        output_dir=directories[scene]
        output_dir.mkdir(parents=True,exist_ok=True)
        art.write(output_dir/(scene+'.svg'))
        (output_dir/(scene+'.validation.json')).write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(f'{scene}: {dict(art.inventory)}；互動點留空')


if __name__=='__main__':
    main()
