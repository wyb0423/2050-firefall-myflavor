#!/usr/bin/env python3
'''Check FFPA scene event pictures: DDS size, format and references.

Standard library only (no Pillow); reads just the 128-byte DDS header.
- every gfx/event_pictures/ffpa/ffpa_scene_*.dds ends in _wide.dds or _event.dds;
- _wide is 1920x756 (widescreen event window), _event is 1700x1200 (default
  event window); both DXT5, with a mip chain, and long enough for the top level;
- every gfx/event_pictures/ffpa/*.dds referenced from events/, gui/ or common/
  exists, and scene references use _wide or _event.
Static check only: it does not prove how the game lays out or shows the picture.
'''
import argparse
import re
import struct
import sys
from pathlib import Path

SIZES = {'wide': (1920, 756), 'event': (1700, 1200)}
PICS = 'gfx/event_pictures/ffpa'
SCENE = re.compile(r'^ffpa_scene_([a-z0-9_]+)_(wide|event)[.]dds$')
REF = re.compile(r'gfx/event_pictures/ffpa/[A-Za-z0-9_.-]+[.]dds')
SCAN = ('events', 'gui', 'common')


def header(path):
    with open(path, 'rb') as f:
        head = f.read(128)
    if len(head) < 128:
        return None
    magic, size, _flags, h, w, _pitch, _depth, mips = struct.unpack_from('<4sIIIIIII', head, 0)
    return magic, size, w, h, mips, head[84:88]


def check_file(path, kind, root, problems):
    rel = path.relative_to(root).as_posix()
    hd = header(path)
    if hd is None:
        problems.append(f'{rel}: shorter than a DDS header')
        return
    magic, size, w, h, mips, fourcc = hd
    if magic != b'DDS ' or size != 124:
        problems.append(f'{rel}: not a DDS header')
        return
    want_w, want_h = SIZES[kind]
    if (w, h) != (want_w, want_h):
        problems.append(f'{rel}: {w}x{h}, expected {want_w}x{want_h}')
    if fourcc != b'DXT5':
        problems.append(f'{rel}: format {fourcc!r}, expected DXT5')
    if mips < 2:
        problems.append(f'{rel}: {mips} mip level(s), expected a mip chain')
    top = ((w + 3) // 4) * ((h + 3) // 4) * 16
    length = path.stat().st_size
    if length < 128 + top:
        problems.append(f'{rel}: {length} bytes, too short for {w}x{h} DXT5')


def main(argv=None):
    ap = argparse.ArgumentParser(description='Check FFPA scene event picture DDS sizes and references.')
    ap.add_argument('--root', default=str(Path(__file__).resolve().parent.parent), help='mod root (default: this repository)')
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    pics = root / PICS
    problems = []
    counts = {'wide': 0, 'event': 0}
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
        if name.startswith('ffpa_scene_') and not SCENE.match(name):
            problems.append(f'{src}: {ref} is not a _wide or _event scene picture')
    for p in problems:
        print('FAIL:', p)
    if problems:
        return 1
    n_wide, n_event = counts['wide'], counts['event']
    n_refs = len({r for r, _ in refs})
    print(f'PASS: {n_wide} _wide (1920x756) and {n_event} _event (1700x1200) DXT5 scene pictures with mip chains; {n_refs} referenced FFPA event picture(s) exist.')
    print('NOT TESTED: in-game layout, cropping quality or which window type each event actually opens.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
