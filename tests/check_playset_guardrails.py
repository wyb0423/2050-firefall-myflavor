"""Read-only playset and FFPA structural checks. No game process is needed."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

from script_support import ROOT, definitions, fields, one, parse
from validate_localization import parse as parse_loc

from generate_global_ig_compat import source_files


def database(files, directory):
    objects = {}
    for relative, (_, _, path) in sorted(files.items(), key=lambda item: (item[1][0], item[0])):
        if not relative.startswith('common/' + directory + '/'):
            continue
        for name, body in definitions(path, allow_duplicates=True).items():
            operation, _, key = name.rpartition(':')
            if operation == 'INJECT':
                objects.setdefault(key, []).extend(body)
            else:
                objects[key] = body
    return objects


def slots(files):
    result = defaultdict(list)
    for key, body in database(files, 'prestige_goods').items():
        result[one(body, 'base_good')].append(key)
    return result


def check_goods(before, after):
    baseline, current = slots(before), slots(after)
    overflow = {base: len(keys) for base, keys in baseline.items() if len(keys) > 3}
    print('Upstream >3:', json.dumps(overflow, sort_keys=True))
    for base, keys in current.items():
        assert len(keys) <= 3 or keys == baseline[base], (base, baseline[base], keys)
    available = {key: index for keys in current.values() for index, key in enumerate(keys)}
    used = {}
    for path in (ROOT / 'common/company_types').rglob('*.txt'):
        for company, body in definitions(path).items():
            for products in fields(body, 'possible_prestige_goods'):
                for key in products:
                    assert key in available and available[key] < 3, (company, key, available.get(key))
                    used[key] = available[key]
    print('PASS 1: no new overflow; shared slot indices:', used)


def nested(block, key):
    yield from fields(block, key)
    for child in block:
        if isinstance(child, list):
            yield from nested(child, key)


def check_blocs(files):
    identities = database(files, 'power_bloc_identities')
    principles = database(files, 'power_bloc_principles')
    groups = database(files, 'power_bloc_principle_groups')
    requirements = {level: body for body in groups.values() for levels in fields(body, 'levels') for level in levels}
    count = 0

    def legal(principle, candidates, primary=False):
        nonlocal count
        assert candidates and principle in principles and principle in requirements, (principle, candidates)
        group = requirements[principle]
        for identity in candidates:
            assert identity in identities and identity not in fields(group, 'blocking_identity'), (identity, principle)
            allowed = fields(group, 'unlocking_identity')
            assert not allowed or identity in allowed, (identity, principle, allowed)
        count += 1
        return not primary or candidates <= set(fields(group, 'primary_for_identity'))

    def inspect(block, candidates):
        for create in fields(block, 'create_power_bloc'):
            identity = one(create, 'identity')
            assert any([legal(key, {identity}, True) for key in fields(create, 'principle')]), identity
        for key in fields(block, 'add_principle'):
            legal(key, candidates)
        for child in block:
            if not isinstance(child, list):
                continue
            branch = candidates
            for limit in fields(child, 'limit'):
                for identity in fields(limit, 'has_identity'):
                    branch = branch & {identity.removeprefix('identity:')}
                for negative in fields(limit, 'NOT'):
                    if len(negative) == 3:
                        branch = branch - {key.removeprefix('identity:') for key in fields(negative, 'has_identity')}
            inspect(child, branch)

    for folder in ('common', 'events'):
        for path in (ROOT / folder).rglob('*.txt'):
            text = path.read_text(encoding='utf-8-sig')
            if 'create_power_bloc' in text or 'add_principle' in text:
                inspect(parse(text), set(identities))
    assert count
    print(f'PASS 2: {count} bloc principle assignments')


def check_bars(catalogs):
    count = 0
    for path in (ROOT / 'common/scripted_progress_bars').rglob('*.txt'):
        for name, body in definitions(path).items():
            if 'yes' in fields(body, 'default_green'):
                assert not any(fields(body, key) for key in ('marker', 'progress_texture', 'background_texture')), name
            for key in fields(body, 'desc') + fields(body, 'second_desc'):
                key = key.strip('"')
                for catalog in catalogs:
                    value = catalog.get(key, key)
                    for ref in re.findall(r'\$([\w.]+)\$', value):
                        value = value.replace('$' + ref + '$', catalog.get(ref, ''))
                    assert '\\n' not in value and '\n' not in value, (name, key)
            count += 1
    print(f'PASS 3: {count} progress bars')


def event_keys(event, role):
    for value in fields(event, role):
        if isinstance(value, list):
            yield from (key for key in nested(value, 'desc') if isinstance(key, str))
        else:
            yield value.strip('"')


def check_events(catalogs, verbose):
    locks = 0
    warnings = set()
    total = 0
    for path in (ROOT / 'events').rglob('*.txt'):
        for name, event in definitions(path).items():
            total += 1
            for immediate in fields(event, 'immediate'):
                for removed in nested(immediate, 'remove_variable'):
                    if '_scheduled' not in removed:
                        continue
                    prefix = removed.split('_scheduled')[0] + '_fired'
                    written = [one(value, 'name') if isinstance(value, list) else value
                               for value in nested(immediate, 'set_variable')]
                    assert any(key == prefix or key.startswith(prefix + '_v') for key in written), (name, removed)
                    locks += 1
            prose = set(event_keys(event, 'desc')) | set(event_keys(event, 'flavor'))
            options = {key for option in fields(event, 'option') for key in event_keys(option, 'name')}
            assert not prose & options, (name, prose & options)
            for key in prose:
                for catalog, minimum in zip(catalogs, (25, 75)):
                    value = catalog.get(key, '')
                    if key.startswith('ffpa_'):
                        assert value.strip(), (name, key)
                    if value and (len(value) < minimum or '新一代的事业等待着检验' in value):
                        warnings.add(key)
    for catalog in catalogs:
        for key, value in catalog.items():
            if key.startswith(('ffpa_', 'je_ffpa_')) and ('_tt' in key or '_status' in key or '_reason' in key):
                assert value.strip() and not re.search(
                    r'阶段验收后点亮|工作正在推进。|检查工程的实际条件与推进进度|全部必要目标均已实现|'
                    r'\b(?:TODO|TBD|placeholder)\b|[Ll]ights up (?:after|when)', value), key
    print(f'PASS 4: {locks} immediate schedule locks')
    print(f'PASS 5: {total} events, no option collisions or structural placeholders')
    print(f'WARN: {len(warnings)} short or provisional prose keys (--list-prose for review)')
    if verbose:
        print('\n'.join(sorted(warnings)))


def check_formation(game, files):
    rel = 'events/misc_unifications.txt'
    path = ROOT / rel
    assert files[rel][2] == path
    vanilla, actual = definitions(game / rel), definitions(path)
    assert vanilla.keys() == actual.keys()
    assert {k for k in actual if vanilla[k] != actual[k]} == {'formation.3'}
    matches = []
    for name, (_, _, event) in files.items():
        if name.startswith('events/'):
            code = event.read_text(encoding='utf-8-sig', errors='replace')
            matches.extend([name] * len(re.findall(r'(?m)^\s*formation\.3\s*=\s*\{', code)))
    assert matches == [rel], matches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-root', type=Path, required=True)
    parser.add_argument('--content-load', type=Path, required=True)
    parser.add_argument('--list-prose', action='store_true')
    args = parser.parse_args()
    playset = json.loads(args.content_load.read_text(encoding='utf-8-sig'))
    paths = [Path(mod['path']) for mod in playset['enabledMods']]
    assert sum(path.name == ROOT.name for path in paths) == 1, 'Expected one FFPA mount'
    roots = [args.game_root] + [ROOT if path.name == ROOT.name else path for path in paths]
    assert all(path.is_dir() for path in roots), [path for path in roots if not path.is_dir()]
    files = source_files(roots)
    check_goods(source_files([path for path in roots if path != ROOT]), files)
    check_blocs(files)
    check_formation(args.game_root, files)
    catalogs = [{key: value for path in (ROOT / 'localization' / language).rglob('*.yml')
                 for key, value in parse_loc(path.read_text(encoding='utf-8-sig'), language).items()}
                for language in ('simp_chinese', 'english')]
    check_bars(catalogs)
    check_events(catalogs, args.list_prose)


if __name__ == '__main__':
    main()
