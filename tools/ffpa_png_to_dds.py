#!/usr/bin/env python3
"""Convert FFPA source art (PNG) into game DDS textures and preview sheets.

Run: python3 tools/ffpa_png_to_dds.py [--src DIR] [--out DIR] [--preview DIR]
                                      [--only banners,icons,scenes,milestones] [--check]

- Source defaults to ../ffpa-art-src next to this repository (kept outside the
  mod so masters are never published). Only banners/ icons/ scenes/ milestones/
  are read; previews/ (the artist's own sheets) is ignored.
- Output defaults to the repository root; paths follow the asset spec §9.
- DDS files carry a full mip chain that Pillow does not generate on its own:
  every level is resampled from level 0, encoded separately and concatenated.
- Per-scene crop boxes live in tools/ffpa_art_crops.json (asset spec §5.1).
- --check regenerates everything in memory and fails if any output is missing,
  different or stale. Nothing is written in that mode.

Spec: docs/superpowers/specs/2026-12-03-ffpa-custom-art-assets-spec.md
"""
from __future__ import annotations

import argparse
import io
import json
import math
import re
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SRC = ROOT.parent / 'ffpa-art-src'
CROPS = ROOT / 'tools' / 'ffpa_art_crops.json'

KINDS = {
    'banners': dict(prefix='ffpa_banner_', size=(2216, 400), mode='RGB'),
    'icons': dict(prefix='ffpa_icon_', size=(600, 600), mode='RGBA'),
    'scenes': dict(prefix='ffpa_scene_', size=(2560, 1440), mode='RGB'),
    'milestones': dict(prefix='ffpa_milestone_', size=(2560, 1600), mode='RGB'),
}
NAME = re.compile(r'^[a-z0-9_-]+$')

BANNER = (1108, 200)
ICON = (150, 150)
WIDE = (1920, 756)
LETTER = (640, 1024)
MILESTONE = (1280, 800)
SCENE_W, SCENE_H = KINDS['scenes']['size']
WIDE_MIN_W = 2200
LETTER_DEFAULT_W, LETTER_DEFAULT_Y = 800, 160
LETTER_MAX_W = 900                 # 900 * 1.6 = 1440, the full master height
LEGACY_SAFE = (230, 220, 2100, 1000)  # centre 2100x1000 box the first 20 scenes were drawn to
WIDE_PANEL = 0.31                  # right share of the widescreen image under the solid text panel
MILESTONE_PANEL = 0.43             # right share of the superevent image under the text panel
ALPHA_SNAP = 240                   # icon alpha >= this becomes 255 (spec §9)

OUT_DIRS = {
    'banners': ('gfx/interface/illustrations/journal', 'ffpa_je_group_illu_*.dds'),
    'icons': ('gfx/interface/icons/ffpa_icons', '*.dds'),
    'scenes': ('gfx/event_pictures/ffpa', 'ffpa_scene_*.dds'),
    'milestones': ('gfx/event_pictures/ffpa', 'ffpa_milestone_*.dds'),
}


# ---------------------------------------------------------------- DDS writing

def mip_sizes(w, h):
    count = int(math.floor(math.log2(max(w, h)))) + 1
    return [(max(1, w >> i), max(1, h >> i)) for i in range(count)]


def resample(img, size):
    if img.size == size:
        return img.copy()
    if img.mode == 'RGBA':
        # premultiply so transparent pixels do not bleed dark fringes into edges
        return img.convert('RGBa').resize(size, Image.LANCZOS).convert('RGBA')
    return img.resize(size, Image.LANCZOS)


def snap_alpha(img):
    r, g, b, a = img.split()
    return Image.merge('RGBA', (r, g, b, a.point(lambda v: 255 if v >= ALPHA_SNAP else v)))


def dxt5_payload(img):
    buf = io.BytesIO()
    img.convert('RGBA').save(buf, 'DDS', pixel_format='DXT5')
    data = buf.getvalue()
    if data[84:88] != b'DXT5':
        raise RuntimeError('Pillow did not write a plain DXT5 header')
    payload = data[128:]
    w, h = img.size
    expected = max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * 16
    if len(payload) != expected:
        raise RuntimeError(f'DXT5 payload {len(payload)} != {expected} for {w}x{h}')
    return payload


def dds_header(w, h, mips, fmt, top_len):
    caps_f, height_f, width_f, pitch_f, pf_f, mip_f, linear_f = 0x1, 0x2, 0x4, 0x8, 0x1000, 0x20000, 0x80000
    if fmt == 'DXT5':
        flags = caps_f | height_f | width_f | pf_f | mip_f | linear_f          # 0xA1007, as vanilla
        pitch = top_len
        pf = struct.pack('<II4sIIIII', 32, 0x4, b'DXT5', 0, 0, 0, 0, 0)
    else:
        flags = caps_f | height_f | width_f | pitch_f | pf_f | mip_f           # 0x2100F, as vanilla
        pitch = w * 4
        pf = struct.pack('<II4sIIIII', 32, 0x41, b'\0\0\0\0', 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    caps = 0x1000 | 0x8 | 0x400000                                            # TEXTURE|COMPLEX|MIPMAP
    header = (struct.pack('<4sIIIIIII', b'DDS ', 124, flags, h, w, pitch, 0, mips)
              + b'\0' * 44 + pf + struct.pack('<IIIII', caps, 0, 0, 0, 0))
    assert len(header) == 128
    return header


def encode(base, fmt):
    parts = []
    for i, size in enumerate(mip_sizes(*base.size)):
        level = base if i == 0 else resample(base, size)
        if fmt == 'BGRA':
            parts.append(snap_alpha(level.convert('RGBA')).tobytes('raw', 'BGRA'))
        else:
            parts.append(dxt5_payload(level))
    return dds_header(base.size[0], base.size[1], len(parts), fmt, len(parts[0])) + b''.join(parts)


def decode(data, fallback):
    """Read level 0 back so previews show the encoded result, not the master."""
    try:
        img = Image.open(io.BytesIO(data))
        img.load()
        return img.convert('RGBA')
    except Exception as exc:  # preview only; the DDS itself is already validated
        print(f'  ! preview uses the unencoded image ({exc})', file=sys.stderr)
        return fallback.convert('RGBA')


# ------------------------------------------------------------- sources/crops

def scan(src, kinds):
    found, problems = {}, []
    for kind in kinds:
        spec, folder = KINDS[kind], src / kind
        found[kind] = []
        if not folder.is_dir():
            problems.append(f'missing folder {folder}')
            continue
        for f in sorted(folder.iterdir()):
            if f.name.startswith('.') or f.is_dir():
                continue
            if f.suffix != '.png' or not f.stem.startswith(spec['prefix']) or not NAME.match(f.stem):
                problems.append(f'{kind}/{f.name}: expected {spec["prefix"]}<id>.png in lowercase')
                continue
            with Image.open(f) as img:
                if img.size != spec['size'] or img.mode != spec['mode']:
                    problems.append(f'{kind}/{f.name}: {img.size[0]}x{img.size[1]} {img.mode}, '
                                    f'expected {spec["size"][0]}x{spec["size"][1]} {spec["mode"]}')
                    continue
            found[kind].append(f)
    return found, problems


def load_crops(path, scene_ids):
    cfg = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    entries = cfg.get('scenes', {})
    problems = [f'{path.name}: unknown scene {k}' for k in sorted(set(entries) - set(scene_ids))]
    crops = {}
    for sid in scene_ids:
        e = entries.get(sid, {})
        extra = set(e) - {'wide', 'letter', 'skip'}
        if extra:
            problems.append(f'{sid}: unknown keys {sorted(extra)}')
        if 'skip' in e:
            crops[sid] = {'skip': str(e['skip'])}
            continue
        wide, letter = e.get('wide', {}), e.get('letter', {})
        for name, part in (('wide', wide), ('letter', letter)):
            if set(part) - {'x', 'y', 'w'}:
                problems.append(f'{sid}.{name}: only x, y, w are allowed')
        w = int(wide.get('w', SCENE_W))
        h = round(w * WIDE[1] / WIDE[0])
        x = int(wide.get('x', (SCENE_W - w) // 2))
        y = int(wide.get('y', (SCENE_H - h) // 2))
        if not (WIDE_MIN_W <= w <= SCENE_W and 0 <= x <= SCENE_W - w and 0 <= y <= SCENE_H - h):
            problems.append(f'{sid}.wide: box {x},{y} {w}x{h} outside limits (w {WIDE_MIN_W}-{SCENE_W})')
        lw = int(letter.get('w', LETTER_DEFAULT_W))
        lh = round(lw * LETTER[1] / LETTER[0])
        lx = int(letter.get('x', (SCENE_W - lw) // 2))
        ly = int(letter.get('y', LETTER_DEFAULT_Y))
        if not (LETTER[0] <= lw <= LETTER_MAX_W and 0 <= lx <= SCENE_W - lw and 0 <= ly <= SCENE_H - lh):
            problems.append(f'{sid}.letter: box {lx},{ly} {lw}x{lh} outside limits (w {LETTER[0]}-{LETTER_MAX_W})')
        crops[sid] = {'wide': (x, y, w, h), 'letter': (lx, ly, lw, lh)}
    return crops, problems


def crop(img, box):
    x, y, w, h = box
    return img.crop((x, y, x + w, y + h))


# ------------------------------------------------------------------ previews

FONT = ImageFont.load_default(size=14)
BG_DARK, BG_LIGHT = (26, 26, 26, 255), (216, 210, 196, 255)


def overlay(img, draw_fn):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    return Image.alpha_composite(img.convert('RGBA'), layer)


def sheet(cells, cols, cell_w, cell_h, pad=16, label_h=20):
    rows = max(1, math.ceil(len(cells) / cols))
    out = Image.new('RGBA', (pad + cols * (cell_w + pad), pad + rows * (cell_h + label_h + pad)), BG_DARK)
    d = ImageDraw.Draw(out)
    for i, (label, img) in enumerate(cells):
        x = pad + (i % cols) * (cell_w + pad)
        y = pad + (i // cols) * (cell_h + label_h + pad)
        d.text((x, y), label, fill=(230, 220, 200, 255), font=FONT)
        out.alpha_composite(img, (x, y + label_h))
    return out


def banner_cell(img):
    w, h = img.size
    def draw(d):
        d.line([(w * 0.35, 0), (w * 0.35, h)], fill=(255, 255, 255, 170), width=2)   # title area ends
        d.ellipse([w / 2 - 60, h / 2 - 60, w / 2 + 60, h / 2 + 60], outline=(230, 80, 80, 220), width=2)
    return overlay(img, draw)


def icon_cell(img):
    sizes, gap = (100, 30, 24), 8
    cell = Image.new('RGBA', (sum(sizes) + gap * 4, (100 + gap * 2) * 2), (0, 0, 0, 0))
    for row, bg in enumerate((BG_DARK, BG_LIGHT)):
        y0 = row * (100 + gap * 2)
        cell.alpha_composite(Image.new('RGBA', (cell.width, 100 + gap * 2), bg), (0, y0))
        x = gap
        for s in sizes:
            cell.alpha_composite(resample(img, (s, s)), (x, y0 + gap + (100 - s) // 2))
            x += s + gap
    return cell


def crop_cell(master, c):
    tw, th = 640, 360
    s = tw / SCENE_W
    def rect(box):
        x, y, w, h = box
        return [x * s, y * s, (x + w) * s - 1, (y + h) * s - 1]
    def draw(d):
        d.rectangle(rect(LEGACY_SAFE), outline=(255, 255, 255, 150))
        if 'skip' in c:
            d.rectangle([0, 0, tw - 1, th - 1], fill=(0, 0, 0, 160))
            return
        x, y, w, h = c['wide']
        px = x + w * (1 - WIDE_PANEL)
        d.rectangle(rect((px, y, x + w - px, h)), fill=(200, 40, 40, 90))
        d.rectangle(rect(c['wide']), outline=(230, 190, 90, 255), width=2)
        d.rectangle(rect(c['letter']), outline=(90, 200, 230, 255), width=2)
    return overlay(master.resize((tw, th), Image.LANCZOS), draw)


def wide_cell(img):
    small = img.resize((960, 378), Image.LANCZOS)
    px = int(960 * (1 - WIDE_PANEL))
    return overlay(small, lambda d: d.rectangle([px, 0, 959, 377], fill=(20, 18, 16, 235)))


def letter_cell(img, frac=0.2):
    # approximation of the letter window: alpha 0.5, faded towards every edge, over a dark entry background
    small = img.resize((320, 512), Image.LANCZOS).convert('RGBA')
    w, h = small.size
    ramp = lambda n: [min(1.0, min(i, n - 1 - i) / max(1, int(n * frac))) for i in range(n)]
    rx, ry = ramp(w), ramp(h)
    mask = Image.new('L', small.size)
    mask.putdata([int(255 * 0.5 * a * b) for b in ry for a in rx])
    small.putalpha(mask)
    return Image.alpha_composite(Image.new('RGBA', small.size, (46, 42, 38, 255)), small)


def milestone_cell(img):
    small = img.resize((640, 400), Image.LANCZOS)
    px = int(640 * (1 - MILESTONE_PANEL))
    return overlay(small, lambda d: d.rectangle([px, 0, 639, 399], fill=(20, 18, 16, 235)))


# ---------------------------------------------------------------------- main

def build(found, crops):
    outputs, previews = {}, {k: [] for k in ('banners', 'icons', 'scene_crops', 'scenes_wide', 'scenes_letter', 'milestones')}
    for f in found.get('banners', []):
        base = resample(Image.open(f).convert('RGB'), BANNER)
        data = encode(base, 'DXT5')
        rel = f'gfx/interface/illustrations/journal/ffpa_je_group_illu_{f.stem[len("ffpa_banner_"):]}.dds'
        outputs[rel] = data
        previews['banners'].append((f.stem, banner_cell(decode(data, base))))
    for f in found.get('icons', []):
        base = resample(Image.open(f).convert('RGBA'), ICON)
        data = encode(base, 'BGRA')
        outputs[f'gfx/interface/icons/ffpa_icons/{f.stem}.dds'] = data
        previews['icons'].append((f.stem[len('ffpa_icon_'):], icon_cell(decode(data, base))))
    for f in found.get('scenes', []):
        master, c, sid = Image.open(f).convert('RGB'), crops[f.stem], f.stem[len('ffpa_scene_'):]
        if 'skip' in c:
            previews['scene_crops'].append((f'{sid}  SKIP', crop_cell(master, c)))
            print(f'  skip {f.stem}: {c["skip"]}')
            continue
        x, y, w, h = c['wide']
        lx, ly, lw, lh = c['letter']
        previews['scene_crops'].append((f'{sid}  wide {x},{y} {w}x{h}  letter {lx},{ly} {lw}x{lh}', crop_cell(master, c)))
        for suffix, size, cell, key in (('wide', WIDE, wide_cell, 'scenes_wide'), ('letter', LETTER, letter_cell, 'scenes_letter')):
            base = resample(crop(master, c[suffix]), size)
            data = encode(base, 'DXT5')
            outputs[f'gfx/event_pictures/ffpa/ffpa_scene_{sid}_{suffix}.dds'] = data
            previews[key].append((sid, cell(decode(data, base))))
    for f in found.get('milestones', []):
        base = resample(Image.open(f).convert('RGB'), MILESTONE)
        data = encode(base, 'DXT5')
        outputs[f'gfx/event_pictures/ffpa/{f.stem}.dds'] = data
        previews['milestones'].append((f.stem, milestone_cell(decode(data, base))))
    return outputs, previews


def write_previews(previews, folder):
    folder.mkdir(parents=True, exist_ok=True)
    layout = {
        'banners': (1, 1108, 200), 'icons': (5, 194, 232), 'scene_crops': (2, 640, 360),
        'scenes_wide': (2, 960, 378), 'scenes_letter': (6, 320, 512), 'milestones': (2, 640, 400),
    }
    written = []
    for key, cells in previews.items():
        if not cells:
            continue
        cols, cw, ch = layout[key]
        path = folder / f'preview_{key}.png'
        sheet(cells, cols, cw, ch).convert('RGB').save(path)
        written.append(path)
    return written


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--src', type=Path, default=DEFAULT_SRC)
    ap.add_argument('--out', type=Path, default=ROOT)
    ap.add_argument('--preview', type=Path, help='write preview sheets (PNG) into this folder')
    ap.add_argument('--only', help='comma-separated subset of ' + ','.join(KINDS))
    ap.add_argument('--check', action='store_true', help='fail if outputs are missing, different or stale')
    args = ap.parse_args(argv)

    kinds = args.only.split(',') if args.only else list(KINDS)
    unknown = [k for k in kinds if k not in KINDS]
    if unknown:
        ap.error(f'unknown kinds {unknown}')
    found, problems = scan(args.src, kinds)
    # Crop boxes only apply to scenes; checking them on a banners/icons-only run
    # would flag every configured scene as unknown.
    crops, crop_problems = (load_crops(CROPS, [f.stem for f in found['scenes']])
                            if 'scenes' in kinds else ({}, []))
    problems += crop_problems
    if problems:
        print('Source problems, nothing converted:')
        for p in problems:
            print('  -', p)
        return 1

    outputs, previews = build(found, crops)

    expected = {}
    for kind in kinds:
        folder, pattern = OUT_DIRS[kind]
        expected.setdefault(folder, set()).add(pattern)
    stale = sorted(str(p.relative_to(args.out)) for folder, patterns in expected.items() for pattern in patterns
                   for p in (args.out / folder).glob(pattern) if str(p.relative_to(args.out)) not in outputs)

    differing, written = [], 0
    for rel, data in sorted(outputs.items()):
        path = args.out / rel
        if path.exists() and path.read_bytes() == data:
            continue
        if args.check:
            differing.append(rel)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        written += 1

    total = sum(len(d) for d in outputs.values())
    for kind in kinds:
        print(f'{kind}: {len(found.get(kind, []))} source file(s)')
    print(f'{len(outputs)} DDS file(s), {total / 1e6:.1f} MB; {"would differ" if args.check else "written"}: '
          f'{len(differing) if args.check else written}')
    for p in stale:
        print('  stale (not produced by any source):', p)
    for p in differing:
        print('  out of date:', p)
    if args.preview:
        for p in write_previews(previews, args.preview):
            print('preview:', p)
    if args.check and (differing or stale):
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
