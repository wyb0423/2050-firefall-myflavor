"""Locate archived Victoria 3 frames, notes and source positions. Read-only."""
import argparse
import hashlib
import json
import os
from pathlib import Path


def locate(override):
    if override:
        return Path(override).expanduser().resolve()
    for start in (Path.cwd(), Path(__file__).resolve().parent):
        for parent in (start, *start.parents):
            lab = parent / 'style-alignment'
            if (lab / 'reference/index.json').is_file():
                return lab
    return Path.home() / 'Documents/Paradox Interactive/Victoria 3/mod/style-alignment'


def select(cards, term):
    # Prefer a specimen ID or a complete control/window name to a partial match.
    key = term.strip().casefold()
    if not key:
        return []
    direct = [c for c in cards if c['id'].casefold() == key]
    exact = [c for c in cards if key in (s.casefold() for s in c['items'])]
    return direct or exact or [
        c for c in cards
        if key in ' '.join([c['title'], c['group'], c['note'], c['expect'], *c['items']]).casefold()
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default=os.environ.get('VIC3_STYLE_ALIGNMENT'),
                        help='style-alignment 项目根目录')
    parser.add_argument('queries', nargs='+', help='样本编号、样式、窗口名或关键词，多个条件取并集')
    args = parser.parse_args()
    root = locate(args.root)
    ref = root / 'reference'
    try:
        cards = json.loads((ref / 'index.json').read_text(encoding='utf-8'))
        catalog = json.loads((ref / 'catalog.json').read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        parser.error(f'无法读取校准资料，请核对 --root 或 VIC3_STYLE_ALIGNMENT。{exc}')

    found = {}
    failed = False
    for query in args.queries:
        matches = select(cards, query)
        if not matches:
            print(f'没有匹配的样本　{query}')
            failed = True
        for card in matches:
            found[card['id']] = card

    print(f"Victoria 3 {catalog['version']} / CMF {catalog['cmf']}　{ref / 'guide.md'}")
    print(f"图鉴　{root / 'report.html'}#{'+'.join(list(found)[:2])}")
    for key, card in found.items():
        image = (root / card['file']).resolve()
        source = (root / card['src']).resolve()
        status = '历史对照，源码为现行版' if card['historical'] else '实机样本'
        if key in ('J03', 'J03A', 'J03B', 'E36', 'T06'):
            status += '，含异常'
        print(f"\n{key} {card['title']}（{status}）　{card['note']}")
        if card.get('measure'):
            for row in card['measure']:
                print('  ' + '  |  '.join(row))
        if card['related']:
            print('关联　' + ' '.join(card['related']))
        if not source.is_file():
            failed = True
            print(f'源码缺失　{source}')
        else:
            print(f"源码　{source}  L{card['line']}")
        try:
            if hashlib.sha256(image.read_bytes()).hexdigest() != card['sha256']:
                raise ValueError('截图与索引校验值不符')
        except (OSError, ValueError) as exc:
            failed = True
            print(f'原图未验证　{image}　{exc}')
        else:
            print(f'原图　{image}')
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
