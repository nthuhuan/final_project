"""Output handling shared by the indoor map build scripts.

Generated maps are edited by hand afterwards (checkpoints, tweaks), so the
scripts refuse to replace existing files unless --force is given.
"""
import json
import re
import xml.etree.ElementTree as ET


def output_paths(directory, slug):
    return directory/(slug+'.svg'), directory/(slug+'.validation.json')


def refuse_overwrite(parser, directory, slugs, force):
    existing = [str(path) for slug in slugs for path in output_paths(directory, slug) if path.exists()]
    if existing and not force:
        parser.error('已有地圖或驗證資料，為保留手動編輯而停止；請改用 --output-dir 另存，或明確加 --force：'
                     + ', '.join(existing))


def write_map(directory, slug, art, cases):
    svg_path, val_path = output_paths(directory, slug)
    directory.mkdir(parents=True, exist_ok=True)
    art.write(svg_path)
    val_path.write_text(json.dumps(cases, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def legacy_shift(svg_path, legacy_size, shift):
    """`shift` when the existing SVG still has its pre-alignment world size, else no shift."""
    if not svg_path.exists():
        return (0.0, 0.0)
    view_box = [float(v) for v in re.split(r'[\s,]+', ET.parse(svg_path).getroot().attrib['viewBox'].strip())]
    current_size = (round(view_box[2] / 4), round(view_box[3] / 4))
    return shift if current_size == tuple(legacy_size) else (0.0, 0.0)
