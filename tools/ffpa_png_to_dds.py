#!/usr/bin/env python3
"""Convert FFPA source art (PNG) into game DDS textures and preview sheets.

Run: python3 tools/ffpa_png_to_dds.py [--src DIR] [--out DIR] [--preview DIR]
                                      [--only banners,icons,scenes,milestones,companies,prestige_goods,company_backgrounds] [--check]

- Source defaults to ../ffpa-art-src next to this repository (kept outside the
  mod so masters are never published). Only banners/ icons/ scenes/ milestones/ companies/
  prestige_goods/ and company_backgrounds/ are read; previews/ (the artist's own sheets) is ignored.
- Output defaults to the repository root; paths follow the asset spec §9.
- DDS files carry a full mip chain that Pillow does not generate on its own:
  every level is resampled from level 0, encoded separately and concatenated.
- Per-scene crop boxes live in tools/ffpa_art_crops.json (asset spec §5.1).
  Set "wide" or "event" to false to disable that export. Optional long_event
  and balanced_event boxes reuse the same ordinary scene master. The source_only
  list excludes retired masters that may still be present in older archives.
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

COMPANY_BACKGROUNDS = {
    'ffpa_bg_cleanroom': (1027, 496),
    'ffpa_bg_electric_freight': (1027, 496),
    'ffpa_bg_heavy_assembly': (1027, 495),
}

KINDS = {
    'company_backgrounds': dict(prefix='ffpa_bg_', mode='RGB'),
    'banners': dict(prefix='ffpa_banner_', size=(2216, 400), mode='RGB'),
    'icons': dict(prefix='ffpa_icon_', size=(600, 600), mode='RGBA'),
    'scenes': dict(prefix='ffpa_scene_', size=(2560, 1440), mode='RGB'),
    'milestones': dict(prefix='ffpa_milestone_', size=(2560, 1600), mode='RGB'),
    'companies': dict(prefix='ffpa_company_', size=(512, 512), mode='RGBA'),
    'prestige_goods': dict(prefix='ffpa_', size=(512, 512), mode='RGBA', suffix='_prestige'),
}
NAME = re.compile(r'^[a-z0-9_-]+$')

BANNER = (1108, 200)
ICON = (150, 150)
WIDE = (1920, 756)
EVENT = (1700, 1200)               # default event window picture, vanilla eventwindow size
EVENT_VARIANTS = ('long_event', 'balanced_event')
MILESTONE = (1280, 800)
COMMERCIAL_ICON = (256, 256)
SCENE_W, SCENE_H = KINDS['scenes']['size']
WIDE_MIN_W = 2200
EVENT_MIN_W = EVENT[0]
EVENT_MAX_W = SCENE_H * EVENT[0] // EVENT[1]  # 2040 = 1440 * 1700 / 1200, the full master height
LEGACY_SAFE = (230, 220, 2100, 1000)  # centre 2100x1000 box the first 20 scenes were drawn to
WIDE_PANEL = 0.31                  # right share of the widescreen image under the solid text panel
MILESTONE_PANEL = 0.43             # right share of the superevent image under the text panel
ALPHA_SNAP = 240                   # icon alpha >= this becomes 255 (spec §9)

OUT_DIRS = {
    'company_backgrounds': ('gfx/interface/icons/company_icons/company_backgrounds', 'ffpa_bg_*.dds'),
    'banners': ('gfx/interface/illustrations/journal', 'ffpa_je_group_illu_*.dds'),
    'icons': ('gfx/interface/icons/ffpa_icons', '*.dds'),
    'scenes': ('gfx/event_pictures/ffpa', 'ffpa_scene_*.dds'),
    'milestones': ('gfx/event_pictures/ffpa', 'ffpa_milestone_*.dds'),
    'companies': ('gfx/interface/icons/company_icons', 'ffpa_company_*.dds'),
    'prestige_goods': ('gfx/interface/icons/goods_icons/prestige_goods', 'ffpa_*_prestige.dds'),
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

def scan(src, kinds, source_only):
    found, problems = {}, []
    for kind in kinds:
        spec, folder = KINDS[kind], src / kind
        found[kind] = []
        if not folder.is_dir():
            problems.append(f'missing folder {folder}')
            continue
        for f in sorted(folder.iterdir()):
            if f.name.startswith('.') or f.is_dir() or f.relative_to(src).as_posix() in source_only:
                continue
            suffix = spec.get('suffix', '')
            if (f.suffix != '.png' or not f.stem.startswith(spec['prefix'])
                    or not f.stem.endswith(suffix) or not NAME.match(f.stem)):
                problems.append(f'{kind}/{f.name}: expected {spec["prefix"]}<id>{suffix}.png in lowercase')
                continue
            expected = spec.get('size')
            if kind == 'company_backgrounds':
                if f.stem not in COMPANY_BACKGROUNDS:
                    problems.append(f'{f.name}: unknown company background')
                    continue
                expected = tuple(2 * n for n in COMPANY_BACKGROUNDS[f.stem])
            with Image.open(f) as img:
                if img.size != expected or img.mode != spec['mode']:
                    problems.append(f'{kind}/{f.name}: {img.size} {img.mode}, expected {expected} {spec["mode"]}')
                    continue
            found[kind].append(f)
        if kind == 'company_backgrounds':
            for name in sorted(COMPANY_BACKGROUNDS.keys() - {f.stem for f in found[kind]}):
                problems.append(f'{kind}/{name}.png missing')
    return found, problems


def load_crops(entries, scene_ids):
    problems = [f'{CROPS.name}: unknown scene {k}' for k in sorted(set(entries) - set(scene_ids))]
    crops = {}
    for sid in scene_ids:
        e = entries.get(sid, {})
        extra = set(e) - {'wide', 'event', 'skip', *EVENT_VARIANTS}
        if extra:
            problems.append(f'{sid}: unknown keys {sorted(extra)}')
        if 'skip' in e:
            crops[sid] = {'skip': str(e['skip'])}
            continue
        crops[sid] = {}
        for name in ('wide', 'event', *EVENT_VARIANTS):
            part = e.get(name, False if name in EVENT_VARIANTS else {})
            if part is False:
                continue
            if not isinstance(part, dict):
                problems.append(f'{sid}.{name}: expected a crop box')
                continue
            if name in EVENT_VARIANTS and ('event' not in crops[sid] or 'frame_ratio' not in part):
                problems.append(f'{sid}.{name}: variant needs a base event and an explicit frame_ratio')
                continue
            wide = name == 'wide'
            allowed = {'x', 'y', 'w'} if wide else {'x', 'y', 'w', 'frame_ratio'}
            if set(part) - allowed:
                problems.append(f'{sid}.{name}: unknown crop keys {sorted(set(part) - allowed)}')
            if 'frame_ratio' in part and not wide:
                # Match the crop to the visible frame before storing it in a
                # 1700x1200 texture. Leave wide and legacy crops unchanged.
                ratio = part['frame_ratio']
                if not isinstance(ratio, (int, float)) or not 1.5 <= ratio <= 1.8:
                    problems.append(f'{sid}.{name}: expected frame_ratio in [1.5, 1.8]')
                    continue
                min_w = math.ceil(EVENT[1] * ratio)
                max_w = min(SCENE_W, round(SCENE_H * ratio))
                w = int(part.get('w', max_w))
                h = round(w / ratio)
            else:
                size = WIDE if wide else EVENT
                min_w, max_w = (WIDE_MIN_W, SCENE_W) if wide else (EVENT_MIN_W, EVENT_MAX_W)
                w = int(part.get('w', max_w))
                h = round(w * size[1] / size[0])
            x = int(part.get('x', (SCENE_W - w) // 2))
            y = int(part.get('y', (SCENE_H - h) // 2))
            if not (min_w <= w <= max_w and 0 <= x <= SCENE_W - w and 0 <= y <= SCENE_H - h):
                problems.append(f'{sid}.{name}: box {x},{y} {w}x{h} outside limits (w {min_w}-{max_w})')
            crops[sid][name] = (x, y, w, h)
        if not crops[sid]:
            problems.append(f'{sid}: enable at least one window or use skip')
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
        if 'wide' in c:
            x, y, w, h = c['wide']
            px = x + w * (1 - WIDE_PANEL)
            d.rectangle(rect((px, y, x + w - px, h)), fill=(200, 40, 40, 90))
            d.rectangle(rect(c['wide']), outline=(230, 190, 90, 255), width=2)
        if 'event' in c:
            d.rectangle(rect(c['event']), outline=(120, 220, 120, 255), width=2)
        for variant in EVENT_VARIANTS:
            if variant in c:
                d.rectangle(rect(c[variant]), outline=(98, 192, 255, 255), width=2)
    return overlay(master.resize((tw, th), Image.LANCZOS), draw)


def wide_cell(img):
    small = img.resize((960, 378), Image.LANCZOS)
    px = int(960 * (1 - WIDE_PANEL))
    return overlay(small, lambda d: d.rectangle([px, 0, 959, 377], fill=(20, 18, 16, 235)))


def event_cell(img, box):
    # Undo the storage squeeze for the gallery, using the intended window shape.
    _, _, w, h = box
    return img.resize((425, round(425 * h / w)), Image.LANCZOS).convert('RGBA')


def milestone_cell(img):
    small = img.resize((640, 400), Image.LANCZOS)
    px = int(640 * (1 - MILESTONE_PANEL))
    return overlay(small, lambda d: d.rectangle([px, 0, 639, 399], fill=(20, 18, 16, 235)))


# ---------------------------------------------------------------------- main

def build(found, crops):
    outputs, previews = {}, {k: [] for k in ('banners', 'icons', 'scene_crops', 'scenes_wide', 'scenes_event', 'milestones', 'companies', 'prestige_goods')}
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
        label = '  '.join(f'{kind} {x},{y} {w}x{h}' for kind, (x, y, w, h) in c.items())
        previews['scene_crops'].append((f'{sid}  {label}', crop_cell(master, c)))
        for suffix, box in c.items():
            wide = suffix == 'wide'
            base = resample(crop(master, box), WIDE if wide else EVENT)
            data = encode(base, 'DXT5')
            rel = f'gfx/event_pictures/ffpa/ffpa_scene_{sid}_{suffix}.dds'
            if rel in outputs:
                raise ValueError(f'duplicate scene output: {rel}')
            outputs[rel] = data
            decoded = decode(data, base)
            cell = wide_cell(decoded) if wide else event_cell(decoded, box)
            label = f'{sid}  {suffix}' if suffix in EVENT_VARIANTS else sid
            previews['scenes_wide' if wide else 'scenes_event'].append((label, cell))
    for f in found.get('milestones', []):
        base = resample(Image.open(f).convert('RGB'), MILESTONE)
        data = encode(base, 'DXT5')
        outputs[f'gfx/event_pictures/ffpa/{f.stem}.dds'] = data
        previews['milestones'].append((f.stem, milestone_cell(decode(data, base))))
    for kind in ('companies', 'prestige_goods'):
        for f in found.get(kind, []):
            base = resample(Image.open(f).convert('RGBA'), COMMERCIAL_ICON)
            data = encode(base, 'BGRA')
            outputs[f'{OUT_DIRS[kind][0]}/{f.stem}.dds'] = data
            previews[kind].append((f.stem, icon_cell(decode(data, base))))
    previews['company_backgrounds'] = []
    for f in found.get('company_backgrounds', []):
        with Image.open(f) as master:
            base = resample(master, COMPANY_BACKGROUNDS[f.stem])
        # Match the low contrast behind the white company text in the original UI.
        base = base.point([round(22 + v * 0.53) for v in range(256)] * 3)
        data = encode(base, 'BGRA')
        outputs[f'{OUT_DIRS["company_backgrounds"][0]}/{f.stem}.dds'] = data
        previews['company_backgrounds'].append((f.stem, decode(data, base).convert('RGBA')))
    return outputs, previews


def write_previews(previews, folder):
    folder.mkdir(parents=True, exist_ok=True)
    layout = {
        'company_backgrounds': (1, 1027, 496),
        'banners': (1, 1108, 200), 'icons': (5, 194, 232), 'scene_crops': (2, 640, 360),
        'scenes_wide': (2, 960, 378), 'scenes_event': (4, 425, 300),
        'milestones': (2, 640, 400), 'companies': (2, 194, 232), 'prestige_goods': (2, 194, 232),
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
    config = json.loads(CROPS.read_text(encoding='utf-8'))
    found, problems = scan(args.src, kinds, set(config.get('source_only', [])))
    # Crop boxes only apply to scenes; checking them on a banners/icons-only run
    # would flag every configured scene as unknown.
    crops, crop_problems = (load_crops(config.get('scenes', {}), [f.stem for f in found['scenes']])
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
