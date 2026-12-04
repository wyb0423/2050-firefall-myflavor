"""Run with python3 tests/validate_localization.py [--game-root GAME --upstream MOD ...].

Checks the project's single-line localization format, rich text, bilingual keys,
and scope-independent concept links. This does not test the in-game layout.
"""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ROW = re.compile(r' ([\w.-]+):\d* "((?:[^"\\]|\\[n"\\])*)"')
TAG = re.compile(r'#!|#([A-Za-z_]+)(?:;tooltip:\[(?:ROOT.GetCountry|JournalEntry.GetCountry|Country).GetTooltipTag\],([\w.-]+))? ')
BASE_STYLES = {
    'bold', 'b', 'v', 'V', 'p', 'P', 'n', 'N', 'r', 'G', 'O', 'gold',
    'tooltippable', 'U', 'I', 'italic', 'lore', 'yellow', 'header', 'h1', 'grey', 'blue',
}
CUSTOM_TEXTFORMATTING = ROOT / 'gui/ffpa_textformatting.gui'
CUSTOM_STYLES = set(
    re.findall(r'^\s*name\s*=\s*(ffpa_[\w]+)\s*$', CUSTOM_TEXTFORMATTING.read_text(encoding='utf-8-sig'), re.M)
) if CUSTOM_TEXTFORMATTING.exists() else set()
STYLES = BASE_STYLES | CUSTOM_STYLES
LIGHT_PAPER_WINDOWS = {'com_event_window_letter_paper', 'com_event_window_telegram'}
LIGHT_UNSAFE_STYLES = {'v', 'V', 'white', 'yellow', 'O', 'gold', 'ffpa_section_header', 'ffpa_gold_header', 'ffpa_epigraph', 'ffpa_sub_note'}
CONCEPT = re.compile(r'\[(concept_[\w-]+)\]|\[Concept\(\'(concept_[\w-]+)\',')
ICON = re.compile(r'@([\w-]+)!')


def parse(text, language):
    lines = text.splitlines()
    assert lines[0] == f'l_{language}:', 'Invalid language header'
    entries = {}
    for number, line in enumerate(lines[1:], 2):
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        match = ROW.fullmatch(line)
        assert match, f'Line {number}: malformed entry, quote or escape'
        key, value = match.groups()
        assert key not in entries, f'Duplicate key: {key}'
        depth = 0
        for tag in TAG.finditer(value):
            if tag[0] == '#!':
                depth -= 1
                assert depth >= 0, f'{key}: unmatched closing tag'
            else:
                assert (tag[1] == 'tooltippable') == bool(tag[2]), f'{key}: malformed named tooltip'
                assert tag[1] in STYLES, f'{key}: unverified style {tag[1]}'
                depth += 1
        assert depth == 0, f'{key}: unclosed rich-text tag'
        assert '#' not in TAG.sub('', value), f'{key}: malformed rich-text tag'
        assert value.count('[') == value.count(']'), f'{key}: unbalanced reference'
        assert value.count('$') % 2 == 0, f'{key}: unbalanced localization reference'
        assert r'\\n' not in value, f'{key}: double-escaped line break'
        entries[key] = value
    return entries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-root', type=Path)
    parser.add_argument('--upstream', type=Path, action='append', default=[])
    args = parser.parse_args()
    json.loads((ROOT / '.metadata/metadata.json').read_text(encoding='utf-8-sig'))
    # Ensure the check actually rejects the editing errors it is meant to catch.
    for bad in [' x: "#bold open"', ' x: "close#!"', ' x: "bad "quote""',
                ' x: "line\nbreak"', r' x: "bad\q"', r' x: "literal\\n"']:
        try:
            parse('l_english:\n' + bad, 'english')
        except AssertionError:
            pass
        else:
            raise AssertionError(f'Invalid sample was accepted: {bad}')
    catalogs = {}
    for language in ['english', 'simp_chinese']:
        catalogs[language] = {}
        for path in sorted((ROOT / 'localization' / language).glob('*.yml')):
            raw = path.read_bytes()
            assert raw.startswith(b'\xef\xbb\xbf'), f'{path}: missing UTF-8 BOM'
            entries = parse(raw.decode('utf-8-sig'), language)
            assert not catalogs[language].keys() & entries.keys(), f'{path}: duplicate across files'
            catalogs[language].update(entries)
            other_language = 'simp_chinese' if language == 'english' else 'english'
            counterpart = ROOT / 'localization' / other_language / path.name.replace(language, other_language)
            other = parse(counterpart.read_text(encoding='utf-8-sig'), other_language)
            assert entries.keys() == other.keys(), f'{path}: bilingual key mismatch'
    for language, entries in catalogs.items():
        for key, value in entries.items():
            for tag in TAG.finditer(value):
                if tag[2]: assert tag[2] in entries, f'{key}: missing tooltip {tag[2]}'
            for reference in re.findall(r'\$(ffpa_[\w.-]+|je_ffpa_[\w.-]+)\$', value):
                assert reference in entries, f'{key}: unresolved local reference {reference}'
    # Guard light-paper CMF windows against washed-out white/gold/yellow text tags.
    paper_keys = set()
    for event_file in sorted((ROOT / 'events').glob('ffpa_*.txt')):
        block_text = event_file.read_text(encoding='utf-8-sig')
        for chunk in re.split(r'\n(?=[A-Za-z0-9_.]+\s*=\s*\{)', block_text):
            win = re.search(r'\bgui_window\s*=\s*(\w+)', chunk)
            if win and win.group(1) in LIGHT_PAPER_WINDOWS:
                for field_match in re.finditer(r'\b(?:desc|flavor)\s*=\s*([\w.-]+)', chunk):
                    paper_keys.add(field_match.group(1))
    for language, entries in catalogs.items():
        for key in paper_keys & entries.keys():
            used = {t.group(1) for t in TAG.finditer(entries[key]) if t.group(0) != '#!'}
            bad_paper = used & LIGHT_UNSAFE_STYLES
            assert not bad_paper, f'{language}:{key}: light-paper window uses dark-UI tag(s) {sorted(bad_paper)}'
    if args.game_root:
        concepts = set()
        icons = set()
        for source in [args.game_root, *args.upstream]:
            assert (source / 'common').is_dir(), f'Missing game/mod root: {source}'
            for path in (source / 'common/game_concepts').glob('*.txt'):
                concepts.update(re.findall(r'^\s*(concept_[\w-]+)\s*=\s*\{', path.read_text(encoding='utf-8-sig'), re.M))
            for path in (source / 'gui').rglob('*texticons*.gui'):
                icons.update(re.findall(r'\bicon\s*=\s*([\w-]+)', path.read_text(encoding='utf-8-sig')))
        for entries in catalogs.values():
            for key, value in entries.items():
                for pair in CONCEPT.findall(value):
                    reference = pair[0] or pair[1]
                    assert reference in concepts, f'{key}: unknown concept {reference}'
                for icon_name in ICON.findall(value):
                    assert icon_name in icons, f'{key}: unknown text icon @{icon_name}!'
    print(f'PASS: all localization files, {len(catalogs["english"])} keys per language; encoding, syntax, tags and references')


if __name__ == '__main__':
    main()
