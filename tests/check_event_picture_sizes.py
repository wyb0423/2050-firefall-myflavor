#!/usr/bin/env python3
'''Check FFPA event pictures and custom icons: DDS size, format and references.

Standard library only; validates headers and exact full mip payload sizes.
Static check only: it does not prove how the game lays out or shows the art.
'''
import argparse
import re
import struct
import sys
from pathlib import Path

SIZES = {'banner': (1108, 200), 'wide': (1920, 756), 'event': (1700, 1200), 'milestone': (1280, 800),
         'icon': (150, 150), 'company': (256, 256), 'prestige': (256, 256)}
PICS = 'gfx/event_pictures/ffpa'
ICONS = 'gfx/interface/icons'
SCENE = re.compile(r'^ffpa_scene_([a-z0-9_]+)_(wide|event)[.]dds$')
BACKGROUNDS = f'{ICONS}/company_icons/company_backgrounds'
COMPANY_SIZES = {
    'ffpa_bg_heavy_assembly.dds': (1027, 495),
    'ffpa_bg_cleanroom.dds': (1027, 496),
    'ffpa_bg_electric_freight.dds': (1027, 496),
}
ASSETS = {
    'banner': ('gfx/interface/illustrations/journal', 'ffpa_je_group_illu_*.dds'),
    'milestone': (PICS, 'ffpa_milestone_*.dds'),
    'icon': (f'{ICONS}/ffpa_icons', '*.dds'),
    'company': (f'{ICONS}/company_icons', 'ffpa_company_*.dds'),
    'prestige': (f'{ICONS}/goods_icons/prestige_goods', 'ffpa_*_prestige.dds'),
}
REF = re.compile(
    r'(?:gfx/interface/illustrations/journal/ffpa_je_group_illu_|gfx/event_pictures/ffpa/|gfx/interface/icons/(?:ffpa_icons/|'
    r'company_icons/company_backgrounds/ffpa_bg_|company_icons/ffpa_|goods_icons/prestige_goods/ffpa_))[A-Za-z0-9_.-]+[.]dds')
SCAN = ('events', 'gui', 'common')


def check_file(path, kind, root, problems):
    rel = path.relative_to(root).as_posix()
    with path.open('rb') as f:
        head = f.read(128)
    if len(head) < 128:
        problems.append(f'{rel}: shorter than a DDS header')
        return
    magic, size, _flags, h, w, _pitch, _depth, mips = struct.unpack_from('<4sIIIIIII', head, 0)
    if magic != b'DDS ' or size != 124:
        problems.append(f'{rel}: not a DDS header')
        return
    want_w, want_h = COMPANY_SIZES[path.name] if kind == 'background' else SIZES[kind]
    if (w, h) != (want_w, want_h):
        problems.append(f'{rel}: {w}x{h}, expected {want_w}x{want_h}')
    dxt5 = kind in ('banner', 'wide', 'event', 'milestone')
    pf = struct.unpack_from('<II4sIIIII', head, 76)
    expected_pf = ((32, 4, b'DXT5', 0, 0, 0, 0, 0) if dxt5 else
                   (32, 0x41, bytes(4), 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000))
    fmt = 'DXT5' if dxt5 else 'BGRA32'
    if pf != expected_pf:
        problems.append(f'{rel}: pixel format {pf!r}, expected {fmt}')
    levels = max(want_w, want_h).bit_length()
    if mips != levels:
        problems.append(f'{rel}: {mips} mip level(s), expected full {levels}-level chain')
    length = 128
    for i in range(levels):
        lw, lh = max(1, want_w >> i), max(1, want_h >> i)
        length += ((lw + 3) // 4) * ((lh + 3) // 4) * 16 if dxt5 else lw * lh * 4
    actual = path.stat().st_size
    if actual != length:
        problems.append(f'{rel}: {actual} bytes, expected {length} bytes for full {fmt} mip chain')


def main(argv=None):
    ap = argparse.ArgumentParser(description='Check FFPA picture and icon DDS sizes, formats, mip chains and references.')
    ap.add_argument('--root', default=str(Path(__file__).resolve().parent.parent), help='mod root (default: this repository)')
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    pics = root / PICS
    problems = []
    counts = dict.fromkeys(SIZES, 0)
    if not pics.is_dir():
        problems.append(f'{PICS}: folder missing')
    else:
        for p in sorted(pics.glob('ffpa_scene_*.dds')):
            m = SCENE.match(p.name)
            if not m:
                problems.append(f'{PICS}/{p.name}: scene picture must end in _wide.dds or _event.dds')
                continue
            counts[m.group(2)] += 1
            check_file(p, m.group(2), root, problems)
    for kind, (folder, pattern) in ASSETS.items():
        for p in sorted((root / folder).glob(pattern)):
            counts[kind] += 1
            check_file(p, kind, root, problems)
    backgrounds = {p.name for p in (root / BACKGROUNDS).glob('ffpa_bg_*.dds')}
    if backgrounds != set(COMPANY_SIZES):
        problems.append(f'{BACKGROUNDS}: missing or unexpected backgrounds {sorted(backgrounds ^ set(COMPANY_SIZES))}')
    for name in sorted(backgrounds & set(COMPANY_SIZES)):
        check_file(root / BACKGROUNDS / name, 'background', root, problems)
    refs = set()
    for d in SCAN:
        base = root / d
        if not base.is_dir():
            continue
        for f in sorted(base.rglob('*')):
            if f.suffix not in ('.txt', '.gui') or not f.is_file():
                continue
            text = f.read_text(encoding='utf-8-sig', errors='replace')
            for ref in REF.findall(text):
                refs.add((ref, f.relative_to(root).as_posix()))
    for ref, src in sorted(refs):
        name = ref.rsplit('/', 1)[1]
        if not (root / ref).is_file():
            problems.append(f'{src}: {ref} does not exist')
        if ref.startswith(PICS + '/') and name.startswith('ffpa_scene_') and not SCENE.match(name):
            problems.append(f'{src}: {ref} is not a _wide or _event scene picture')
    # These assets have explicit paths in events and prestige goods definitions.
    # Include the reverse check so a stale export cannot slip back into the mod.
    referenced = {ref for ref, _ in refs}
    for folder, pattern in ((PICS, 'ffpa_scene_*.dds'), ASSETS['prestige']):
        for picture in sorted((root / folder).glob(pattern)):
            rel = picture.relative_to(root).as_posix()
            if rel not in referenced:
                problems.append(f'{rel}: no runtime reference')
    for p in problems:
        print('FAIL:', p)
    if problems:
        return 1
    n_refs = len(referenced)
    print('PASS: ' + ', '.join(f'{n} {kind} ({SIZES[kind][0]}x{SIZES[kind][1]})'
                                for kind, n in counts.items())
          + f', {len(backgrounds)} company backgrounds with correct formats and full mip chains; {n_refs} referenced FFPA assets exist.')
    print('NOT TESTED: in-game layout, cropping quality or which window type each event actually opens.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
