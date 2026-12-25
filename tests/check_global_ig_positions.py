"""Fixed-stack source and actual-script subset checks; not an engine simulation.

python3 tests/check_global_ig_positions.py --game-root GAME \
    --upstream CMF --upstream KAI --upstream TECHRES --upstream WWR \
    --upstream FIREFALL --upstream FIREFALL_COMPAT [--load-order LOAD]
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

from script_support import ROOT, definitions, entries, fields, one, parse

import generate_global_ig_compat as gen
import generate_postwar_compat as postwar


def check_colonial_events(original):
    """Preserve all three compatibility calls and the original resettlement option."""
    event = one(original, 'colonial_administration_events.1')
    options = {one(o, 'name'): o for o in fields(event, 'option')}
    for letter in ('a', 'b', 'c', 'e'):
        tooltip = one(options['colonial_administration_events.1.' + letter], 'custom_tooltip')
        target = one(tooltip, 'scope:newly_formed_colonial_nation_scope')
        calls = fields(target, 'firefall_grant_colonial_exploitation')
        assert calls == ([] if letter == 'c' else ['yes'])
        assert fields(target, 'activate_law').count('law_type:law_colonial_resettlement') == (letter == 'c')


def source_checks(roots):
    outputs = gen.build(roots)
    for rel, expected in outputs.items():
        assert (ROOT / rel).read_text(encoding='utf-8-sig') == expected, f'Drift: {rel}'
    manifest = json.loads(outputs[gen.REPORT])
    colonial = 'events/colonial_administration_events.txt'
    assert Path(colonial) in outputs
    # A generated upstream copy must not accidentally shadow our own content.
    covered = {(Path(item['output']).parent.as_posix(), item['key']) for item in manifest['objects']
               if item['key'] != '(whole file)'}
    for category in {category for category, _ in covered}:
        for path in (ROOT / category).glob('*.txt'):
            if path.relative_to(ROOT) in outputs: continue
            for key, _ in gen.objects(path.read_text(encoding='utf-8-sig')):
                assert (category, key.removeprefix('REPLACE:').removeprefix('REPLACE_OR_CREATE:')) not in covered, (path, key)
    sources = gen.source_files(roots)
    for item in manifest['objects']:
        if item['file'].startswith('events/'):
            assert item['key'] == '(whole file)' and item['output'] == item['file']
        original = sources[item['file']][2].read_text(encoding='utf-8-sig')
        actual = (ROOT / item['output']).read_text(encoding='utf-8-sig')
        if item['key'] != '(whole file)':
            original = next(body for key, body in gen.objects(original)
                            if key.removeprefix('REPLACE:').removeprefix('REPLACE_OR_CREATE:') == item['key'])
            actual = next(body for key, body in gen.objects(actual)
                          if key.removeprefix('REPLACE:').removeprefix('REPLACE_OR_CREATE:') == item['key'])
        assert hashlib.sha256(original.encode()).hexdigest() == item['source_sha256']
        if Path(item['output']).parent.as_posix() in gen.REPLACEMENT_DATABASES:
            assert gen.tokens(actual)[0][0] == 'REPLACE:' + item['key']
            actual = actual.removeprefix('REPLACE:')
            original = original.removeprefix('REPLACE:').removeprefix('REPLACE_OR_CREATE:')
        for source in gen.MAPPINGS:
            for verb in ('has', 'add', 'remove'):
                value = ('ideology:' if verb == 'has' else '') + 'ideology_' + source
                actual = re.sub(r'\bffpa_global_ig_' + verb + '_' + source + r'\s*=\s*yes\b',
                                verb + '_ideology = ' + value, actual)
        expected = parse(original)
        if item['file'] == colonial:
            assert item['source'] == 'com.wyb.2050-firefall-v115-compat'
            check_colonial_events(expected)
        assert parse(actual) == expected, f'Unrelated override change: {item["key"]}'
    sample = '# has_ideology = ideology:ideology_moralist\nx = "add_ideology = ideology_patriotic"'
    assert gen.adapt(sample) == (sample, {})

    # Read approved values independently from the design's tables, not MAPPINGS.
    spec = (ROOT / 'docs/superpowers/specs/2026-09-22-global-interest-group-positions-design.md').read_text()
    sections = [('paternalistic', '### 4.1', '### 4.2'),
                ('hierarchic', '### 4.2', '## 5.'),
                ('laissez_faire', '## 5.', '## 6.'),
                ('reactionary', '### 6.1', '### 6.2'),
                ('patriotic', '### 6.2', '## 7.'),
                ('isolationist', '## 7.', '## 8.')]
    approved = {}
    for source, start, end in sections:
        section = spec.split(start, 1)[1].split(end, 1)[0]
        approved[source] = dict(re.findall(r'\| `(law_\w+)` \| [^|]+ \| (\w+) \|', section))
        assert approved[source], source
    approved.update(moralist={'law_monarchy': 'neutral'}, proletarian={'law_command_economy': 'neutral'})
    snapshot = ROOT / gen.DEFINITIONS
    actual = definitions(snapshot)
    landowner_governance = one(actual[gen.target('paternalistic')], 'lawgroup_governance_principles')
    assert one(landowner_governance, 'law_monarchy') == 'strongly_approve', 'Landowners must prefer monarchy'
    assert one(landowner_governance, 'law_presidential_republic') == 'approve'

    vanilla = definitions(roots[0] / 'common/ideologies/00_ig_ideologies.txt')
    inherited = {
        'paternalistic': ('law_labour_suffrage', 'law_military_bureaucrats', 'law_communal_administration'),
        'hierarchic': ('law_revolutionary_guard',),
        'patriotic': ('law_extraordinary_commission',),
        'isolationist': ('law_internal_colonization',),
        'proletarian': ('law_no_workers_rights', 'law_regulatory_bodies', 'law_worker_protections'),
    }
    assert set(actual) == {gen.target(s) for s in approved}
    law_keys = {k.split(':')[-1] for root in roots for file in (root / 'common/laws').glob('*.txt')
                for k in definitions(file, allow_duplicates=True)}
    for source, values in approved.items():
        ideology = actual[gen.target(source)]
        checked = set()
        for group, _, laws in entries(vanilla['ideology_' + source]):
            if not group.startswith('lawgroup_'):
                continue
            target_laws = one(ideology, group)
            for law, _, vanilla_stance in entries(laws):
                stance = one(target_laws, law)
                if law in inherited.get(source, ()):
                    assert stance == vanilla_stance, (source, group, law, stance, vanilla_stance)
                    checked.add(law)
        assert checked == set(inherited.get(source, ())), (source, checked)
        stances = {law: stance for group, _, block in entries(ideology) if group.startswith('lawgroup_')
                   for law, _, stance in entries(block)}
        assert stances.keys() <= law_keys, (source, stances.keys() - law_keys)
        assert {law: stances[law] for law in values} == values, source
        icon = one(ideology, 'icon').strip('"')
        assert any((root / icon).exists() for root in roots), icon
    assert hashlib.sha256(snapshot.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == (
        '68f8fbe9b3cf5af95edd3456449ba360452ae69b8bd010cc87b4088a9c432eb6'
    ), 'Review changes to the approved 1.15.3 ideology definitions.'
    for lang in ('english', 'simp_chinese'):
        path = ROOT / f'localization/{lang}/ffpa_global_ig_l_{lang}.yml'
        assert path.read_bytes().startswith(b'\xef\xbb\xbf')
        keys = re.findall(r'^ (\w+):', path.read_text(encoding='utf-8-sig'), re.M)
        assert len(keys) == 16 and set(keys) == {key + suffix for key in actual for suffix in ('', '_desc')}
    assert not list((ROOT / 'common/interest_groups').glob('*global*'))
    print(f'PASS: eight definitions, landowner monarchy preference, nine inherited law stances, '
          f'bilingual keys/icons, {len(manifest["objects"])} compatibility copies verified, including three preserved colonial law calls.')


def script_checks():
    effects = definitions(ROOT / 'common/scripted_effects/ffpa_global_ig_effects.txt')
    effects.update(definitions(ROOT / 'common/scripted_effects/ffpa_eastern_mediterranean_effects.txt'))
    effects.update(definitions(ROOT / 'common/scripted_effects/ffpa_north_american_identity.txt'))
    overrides = definitions(ROOT / 'common/scripted_effects/zzzz_ffpa_global_ig_compat.txt')
    assert all(key.startswith('REPLACE:') for key in overrides)
    effects.update((key.removeprefix('REPLACE:'), body) for key, body in overrides.items())
    triggers = definitions(ROOT / 'common/scripted_triggers/ffpa_global_ig_triggers.txt')

    # Deliberately only this feature's executed subset; unknown operations fail.
    def condition(block, country, ig=None):
        results = []
        for key, op, value in entries(block):
            assert op == '=', (key, op)
            if key in ('AND', 'OR', 'NOT', 'NOR'):
                children = [condition([k, o, v], country, ig) for k, o, v in entries(value)]
                result = {'AND': all(children), 'OR': any(children), 'NOT': not all(children), 'NOR': not any(children)}[key]
            elif key == 'ROOT': result = condition(value, country)
            elif key == 'has_ideology': result = value.removeprefix('ideology:') in country['igs'][ig]
            elif key == 'is_interest_group_type': result = ig == value
            elif key == 'country_definition': result = country['tag'] == value.removeprefix('cd:')
            elif key == 'has_variable': result = value in country['vars']
            elif key == 'BPM_is_active_trigger': result = value == 'no'
            elif key in triggers: result = condition(triggers[key], country, ig) == (value == 'yes')
            else: raise AssertionError(('Unsupported condition', key))
            results.append(result)
        return all(results)

    def run(block, country, ig=None):
        taken = False
        for key, op, value in entries(block):
            if key == 'limit': continue
            if key in ('if', 'else_if', 'else'):
                if key == 'if': taken = False
                if not taken and (key == 'else' or condition(one(value, 'limit'), country, ig)):
                    run(value, country, ig); taken = True
            elif key.startswith('ig:'):
                group = key.removeprefix('ig:')
                assert group in country['igs'] or op == '?=', group
                if group in country['igs']: run(value, country, group)
            elif key == 'every_interest_group':
                for group in country['igs']:
                    if not fields(value, 'limit') or condition(one(value, 'limit'), country, group):
                        run(value, country, group)
            elif key == 'add_ideology':
                country['igs'][ig].add(value); country['writes'] += 1
            elif key == 'remove_ideology':
                country['igs'][ig].discard(value); country['writes'] += 1
            elif key == 'set_variable':
                assert isinstance(value, str)
                country['vars'].add(value); country['writes'] += 1
            elif key == 'set_ig_trait':
                assert ig and value.startswith('ig_trait:ig_trait_ffpa_usa_')
                country.setdefault('traits', {}).setdefault(ig, set()).add(value)
                country['writes'] += 1
            elif key == 'set_interest_group_name':
                country.setdefault('names', {})[ig] = value; country['writes'] += 1
            elif key in effects:
                assert value == 'yes'; run(effects[key], country, ig)
            else: raise AssertionError(('Unsupported effect', key))

    def country(tag='USA'):
        state = {'tag': tag, 'vars': {'existing_save_marker'}, 'writes': 0,
                 'igs': {f'ig_{s}': set() for s in ('landowners', 'industrialists', 'petty_bourgeoisie', 'rural_folk', 'devout', 'trade_unions', 'armed_forces', 'intelligentsia')}}
        for source, (group, _, _) in gen.MAPPINGS.items():
            state['igs']['ig_' + group].add('ideology_' + source)
        state['igs']['ig_armed_forces'] = {'ideology_jingoist', 'ideology_patriotic'}
        state['igs']['ig_intelligentsia'] = {'ideology_liberal'}
        return state

    normalize = effects['ffpa_global_ig_ensure_positions_v1']
    state = country(); run(normalize, state)
    for source, (group, _, _) in gen.MAPPINGS.items():
        assert gen.target(source) in state['igs']['ig_' + group]
        assert 'ideology_' + source not in state['igs']['ig_' + group]
    assert state['igs']['ig_armed_forces'] == {'ideology_jingoist', 'ideology_patriotic'}
    assert state['igs']['ig_intelligentsia'] == {'ideology_liberal'}
    saved = deepcopy(state); run(normalize, state); assert state == saved
    for source, (group, _, _) in gen.MAPPINGS.items():
        for initial in (set(), {'ideology_other_country'}, {gen.target(source)}, {gen.target(source), 'ideology_' + source}):
            state = country(); state['igs']['ig_' + group] = set(initial)
            run(normalize, state)
            assert state['igs']['ig_' + group] == initial - {'ideology_' + source}
            saved = deepcopy(state); run(normalize, state); assert state == saved
        state = country(); del state['igs']['ig_' + group]; run(normalize, state)
        state = country(); state['igs']['ig_intelligentsia'] = {'ideology_' + source}
        run(normalize, state)
        assert state['igs']['ig_intelligentsia'] == {'ideology_' + source}
        run(effects['ffpa_global_ig_add_' + source], state, 'ig_intelligentsia')
        assert state['igs']['ig_intelligentsia'] == {'ideology_' + source}

    # Known national and late-tech replacements always outrank default identity.
    specials = {'paternalistic': ['ideology_ffpa_provincial_compact'],
                'laissez_faire': ['ideology_ffpa_tur_state_developmentalism', 'ideology_ffpa_mediterranean_developmentalism', 'ideology_neoliberism', 'ideology_ffpa_usa_continental_market'],
                'reactionary': ['ideology_ffpa_anatolian_civic_statism', 'ideology_ffpa_new_rome_civicism', 'ideology_ffpa_usa_local_constitutionalism'],
                'moralist': ['ideology_ffpa_imperial_symphonia']}
    for source, targets in specials.items():
        for special in targets:
            state = country(); group = 'ig_' + gen.MAPPINGS[source][0]
            state['igs'][group] = {'ideology_' + source, gen.target(source), special}
            run(normalize, state); assert state['igs'][group] == {special}
            run(effects['ffpa_global_ig_add_' + source], state, group)
            assert state['igs'][group] == {special}

    packages = [('TUR', 'ffpa_apply_tur_formation_ideologies_v1', 'ffpa_tur_formation_ideologies_v1'),
                ('BYZ', 'ffpa_apply_byz_formation_ideologies_v1', 'ffpa_byz_formation_ideologies_v1'),
                ('TUR', 'ffpa_apply_tur_provincial_compact_v1', 'ffpa_tur_provincial_compact_ideology_v1'),
                ('BYZ', 'ffpa_apply_byz_imperial_symphonia_v1', 'ffpa_byz_imperial_symphonia_v1')]
    for tag, effect, old_marker in packages:
        outcomes = []
        for global_first in (False, True):
            state = country(tag); state['vars'].add(old_marker)  # old save
            if global_first: run(normalize, state)
            run(effects[effect], state); run(normalize, state)
            expected = {
                'ffpa_apply_tur_formation_ideologies_v1': ('ig_industrialists', 'ideology_ffpa_tur_state_developmentalism'),
                'ffpa_apply_byz_formation_ideologies_v1': ('ig_industrialists', 'ideology_ffpa_mediterranean_developmentalism'),
                'ffpa_apply_tur_provincial_compact_v1': ('ig_landowners', 'ideology_ffpa_provincial_compact'),
                'ffpa_apply_byz_imperial_symphonia_v1': ('ig_devout', 'ideology_ffpa_imperial_symphonia'),
            }[effect]
            assert expected[1] in state['igs'][expected[0]], effect
            assert gen.target('hierarchic') in state['igs']['ig_landowners']
            assert gen.target('patriotic') in state['igs']['ig_petty_bourgeoisie']
            assert old_marker in state['vars'] and 'existing_save_marker' in state['vars']
            assert any('global_ig_bridge' in key for key in state['vars'])
            saved = deepcopy(state); run(effects[effect], state); run(normalize, state); assert state == saved
            outcomes.append((state['igs'], state['vars']))
        assert outcomes[0] == outcomes[1], effect
        state = country('USA'); saved = deepcopy(state); run(effects[effect], state); assert state == saved

    state = country(); run(normalize, state)
    state['igs']['ig_industrialists'].add('ideology_individualist')
    run(effects['ztr_apply_late_progressist_ideologies'], state)
    assert 'ideology_neoliberism' in state['igs']['ig_industrialists']
    assert gen.target('laissez_faire') not in state['igs']['ig_industrialists']
    assert 'ideology_individualist' in state['igs']['ig_industrialists']
    saved = deepcopy(state); run(normalize, state); assert state == saved
    print('PASS: actual effect subset: bounded allocation, repeats, missing IGs/sources, national/late-tech precedence and both formation orders.')

    identity = effects['ffpa_usa_ensure_identity_v2']
    name_marker, ideology_marker, trait_marker = (f'ffpa_usa_identity_{k}_v2' for k in ('names','ideologies','traits'))
    def usa(key):
        return 'ideology_ffpa_usa_' + key + '_v2'
    expected = {
        'armed_forces': {usa('defense_baseline')},
        'industrialists': {usa('commerce_recovery'), 'ideology_individualist'},
        'intelligentsia': {usa('constitutional_republic'), usa('cautious_liberal'), 'ideology_anti_clerical', 'ideology_anti_slavery'},
        'petty_bourgeoisie': {usa('local_autonomy'), usa('civic_order'), 'ideology_meritocratic'},
        'landowners': {usa('states_rights')},
        'rural_folk': {usa('agrarian_protection')},
        'devout': {usa('denominational_tradition')},
        'trade_unions': {usa('labor_defensive')},
    }
    # Old vanilla, globally normalized and late-tech saves converge; unrelated
    # ideology slots and all pre-existing save markers survive the conversion.
    outcomes = []
    for source in ('vanilla', 'global', 'late'):
        for global_first in (False, True):
            state = country()
            state['igs']['ig_industrialists'].add('ideology_individualist')
            state['igs']['ig_petty_bourgeoisie'].add('ideology_meritocratic')
            state['igs']['ig_intelligentsia'].update({'ideology_republican', 'ideology_anti_clerical', 'ideology_anti_slavery'})
            if source == 'global': run(normalize, state)
            if source == 'late':
                state['igs']['ig_industrialists'].discard('ideology_laissez_faire')
                state['igs']['ig_industrialists'].add('ideology_neoliberism')
                state['igs']['ig_intelligentsia'].discard('ideology_liberal')
                state['igs']['ig_intelligentsia'].add('ideology_liberal_modern')
            untouched = deepcopy(state['igs'])
            if global_first: run(normalize, state)
            run(identity, state); run(normalize, state)
            for group, ideologies in expected.items(): assert state['igs']['ig_' + group] == ideologies, (source, group)
            assert state['vars'] == {'existing_save_marker', name_marker, ideology_marker, trait_marker}
            assert state['traits'].keys() == untouched.keys()
            assert all(len(pair) == 2 for pair in state['traits'].values())
            assert len(state['names']) == 8 and len(set(state['names'].values())) == 8
            saved = deepcopy(state); run(identity, state); run(normalize, state); assert state == saved
            outcomes.append((state['igs'], state['names'], state['vars']))
    assert all(outcome == outcomes[0] for outcome in outcomes)

    # Native later technological changes still execute, but a national economic
    # slot is not a default laissez-faire source and must not be overwritten.
    run(effects['ztr_apply_late_progressist_ideologies'], state)
    assert usa('commerce_recovery') in state['igs']['ig_industrialists']
    assert 'ideology_neoliberism' not in state['igs']['ig_industrialists']
    assert 'ideology_neoliberal_progressist' in state['igs']['ig_industrialists']
    saved = deepcopy(state); run(identity, state); run(normalize, state); assert state == saved
    # Later events own subsequent changes; monthly recovery is not enforcement.
    state['names']['ig_devout'] = 'later_name'
    state['igs']['ig_intelligentsia'] = {'later_ideology'}
    saved = deepcopy(state); run(identity, state); assert state == saved
    state['tag'] = 'CAN'; run(identity, state); state['tag'] = 'USA'
    run(identity, state); assert state == saved

    for marker in (name_marker, ideology_marker, trait_marker):
        state = country(); state['vars'].add(marker)
        state['names'] = {'ig_devout': 'existing_name'}
        before = deepcopy(state); run(identity, state)
        if marker == name_marker: assert state['names'] == before['names']
        elif marker == ideology_marker: assert state['igs'] == before['igs']
        else: assert 'traits' not in state
        assert {name_marker, ideology_marker} <= state['vars']
    for group in country()['igs']:
        state = country(); del state['igs'][group]; run(identity, state)
        assert group not in state['igs'] and group not in state['names']
    for tag in ('CAN', 'TUR', 'BYZ', 'ZZZGEORGIA'):
        state = country(tag); before = deepcopy(state); run(identity, state); assert state == before
    for ideologies in (set(), {'ideology_other_country'}):
        state = country(); state['igs'] = {g: set(ideologies) for g in state['igs']}
        before = deepcopy(state['igs']); run(identity, state); assert state['igs'] == before
    hooks = definitions(ROOT / 'common/on_actions/ffpa_north_american_on_actions.txt')
    assert one(one(one(hooks['ffpa_na_formed_v2'], 'effect'), 'if'), 'ffpa_usa_ensure_identity_v2') == 'yes'
    pulse = fields(one(hooks['ffpa_na_country_monthly_v2'], 'effect'), 'if')[0]
    assert one(pulse, 'ffpa_usa_ensure_all_v2') == 'yes'
    dispatch = definitions(ROOT/'common/scripted_effects/ffpa_usa_v2_dispatch.txt')
    assert one(one(dispatch['ffpa_usa_ensure_all_v2'], 'if'), 'ffpa_usa_politics_v2_ensure') == 'yes'
    politics = definitions(ROOT/'common/scripted_effects/ffpa_usa_politics_v2.txt')
    assert one(one(politics['ffpa_usa_politics_v2_ensure'], 'if'), 'ffpa_usa_ensure_identity_v2') == 'yes'
    print('PASS: eight USA identities, ten initial ideologies, sixteen traits, both hook orders, partial markers, foreign/missing groups and late-tech coexistence.')


def existing_contracts():
    ideologies = definitions(ROOT / 'common/ideologies/ffpa_eastern_mediterranean_ideologies.txt')
    liberalism = ideologies['ideology_ffpa_rhomaic_liberalism']
    assert not fields(liberalism, 'lawgroup_citizenship')
    for group in ('policing', 'internal_security', 'free_speech', 'rights_of_women'):
        assert fields(liberalism, 'lawgroup_' + group)
    universal = ideologies['ideology_ffpa_rhomaic_civic_universalism']
    assert one(one(universal, 'lawgroup_citizenship'), 'law_multicultural') == 'strongly_approve'
    text = (ROOT / 'common/scripted_effects/ffpa_eastern_mediterranean_effects.txt').read_text()
    for operation in ('remove_ideology = ideology_liberal', 'remove_ideology = ideology_liberal_modern',
                      'add_ideology = ideology_ffpa_rhomaic_liberalism', 'set_variable = ffpa_byz_rhomaic_civic_universalism_v2'):
        assert re.search(r'^\s*' + operation + r'\s*$', text, re.M)
    for lang in ('english', 'simp_chinese'):
        assert 'ideology_ffpa_rhomaic_liberalism_desc:' in (ROOT / f'localization/{lang}/ffpa_l_{lang}.yml').read_text()
    hooks = definitions(ROOT / 'common/on_actions/ffpa_global_ig_on_actions.txt')
    for hook in ('on_game_started_after_lobby', 'on_country_formed', 'on_monthly_pulse_country'):
        assert set(k for k, _, _ in entries(hooks[hook])) == {'on_actions'}
    print('PASS: Rhomaic assertions and additive startup/formation/monthly registration.')


def postwar_checks(database, laws):
    """Verify the optional group replacements against the unchanged IG fixtures."""
    from collections import Counter
    patches = definitions(ROOT / postwar.OUTPUT)
    if not patches:
        assert 'law_ffpa_provisional_council' not in laws
        return
    expected = postwar.stance_table()
    actual = {}
    additions = set()
    for raw, patch in patches.items():
        assert raw.startswith('INJECT:ideology_ffpa_'), raw
        key = raw.removeprefix('INJECT:')
        source = database['common/ideologies', key]
        actual[key] = {}
        for group, op, block in entries(patch):
            assert op == '='
            old = fields(source, group)
            if not old:
                additions.add((key, group))
            assert len(old) <= 1 and block[:-3] == (old[0] if old else []), (key, group)
            law, op, stance = block[-3:]
            assert op == '=' and postwar.GROUPS[law] == group and law not in actual[key], (key, group)
            if law in laws:
                assert one(laws[law], 'group') == group
            actual[key][law] = stance
    assert actual == expected and len(actual) == 33 and additions == postwar.EXTRA
    assert Counter(law for row in actual.values() for law in row) == dict(
        zip(postwar.GROUPS, [18, 8, 5, 8, 9, 7]))
    assert 'ideology_ffpa_global_ig_civil_patriotism' not in actual
    assert actual['ideology_ffpa_usa_states_rights_v2']['law_ffpa_local_defense_corps'] == 'approve'
    assert actual['ideology_ffpa_usa_defense_baseline_v2']['law_ffpa_local_defense_corps'] == 'disapprove'
    print('PASS: 33 Flavor Pack ideologies, 52 intact law groups, three new opinions and 55 postwar stances.')


def usa_definition_checks(roots, load_order=None):
    playset = None
    if load_order:
        mods, core = postwar.read_playset(load_order)
        playset = [roots[0], *mods]
    from itertools import product
    from generate_usa_charter_rules import load_laws
    laws = load_laws([*roots, ROOT] if playset is None else playset)
    if playset is not None:
        outputs = postwar.build(playset, core is not None)
        for path, generated in outputs.items():
            assert (ROOT / path).read_bytes() == generated.encode('utf-8'), path
        # Resolve the same other dependencies without Core, including both charter versions.
        inactive = postwar.build([p for p in playset if p != core], False)
        assert not any('law_ffpa_' in text for text in inactive.values())
        assert not parse(inactive[postwar.OUTPUT])
        for folder in ('common', 'events', 'localization'):
            for path in (ROOT / folder).rglob('*'):
                if path.suffix in ('.txt', '.yml') and path.relative_to(ROOT).as_posix() not in outputs:
                    assert 'law_ffpa_' not in path.read_text(encoding='utf-8-sig'), path
        print('PASS: active playset generated files and Core-disabled profile with no transitional references.')
    files = gen.source_files([*roots, ROOT])
    database = {}
    for rel, (_, _, path) in sorted(files.items(), key=lambda item: (item[1][0], item[0])):
        category = Path(rel).parent.as_posix()
        if category not in ('common/government_types', 'common/ideologies', 'common/scripted_effects', 'common/scripted_triggers'): continue
        for key, body in gen.objects(path.read_text(encoding='utf-8-sig')):
            if rel == postwar.OUTPUT:
                # This exact optional injection is validated against its unmodified
                # pre-image below, before checking the regional source contracts.
                assert key.startswith('INJECT:ideology_ffpa_'), (rel, key)
                continue
            assert not key.startswith('INJECT:'), (rel, key)
            database[category, key.removeprefix('REPLACE:').removeprefix('REPLACE_OR_CREATE:')] = parse(body)[2]
    postwar_checks(database, laws)
    ideologies = definitions(ROOT / 'common/ideologies/ffpa_north_american_ideologies.txt')
    governments = definitions(ROOT / 'common/government_types/00_ffpa_american_governments.txt')
    assert len(ideologies) == 22 and len(governments) == 15
    for key, block in ideologies.items():
        assert database['common/ideologies', key] == block
        icon = one(block, 'icon').strip('"')
        assert any((root / icon).exists() for root in roots), icon
        for group, _, values in entries(block):
            if not group.startswith('lawgroup_'): continue
            for law, op, stance in entries(values):
                assert op == '=' and one(laws[law], 'group') == group, (key, group, law)
                assert stance in ('strongly_approve', 'approve', 'neutral', 'disapprove', 'strongly_disapprove')
    liberal = ideologies['ideology_ffpa_usa_civic_liberalism']
    republican = ideologies['ideology_ffpa_usa_civic_republicanism']
    assert one(liberal, 'priority') == '100'
    assert one(one(liberal, 'lawgroup_citizenship'), 'law_multicultural') == 'strongly_approve'
    assert not fields(republican, 'lawgroup_citizenship')
    for law in ('law_presidential_republic', 'law_parliamentary_republic'):
        assert one(one(republican, 'lawgroup_governance_principles'), law) == 'strongly_approve'
    assert one(one(ideologies['ideology_ffpa_usa_continental_market'], 'lawgroup_trade_policy'), 'law_free_trade') == 'strongly_approve'
    assert one(one(ideologies['ideology_ffpa_usa_local_constitutionalism'], 'lawgroup_trade_policy'), 'law_free_trade') == 'disapprove'

    # Execute actual possible blocks, using the installed native franchise
    # trigger and variant parents, rather than assuming single-party = no votes.
    franchise = database['common/scripted_triggers', 'country_has_voting_franchise']
    def has_law(active, value):
        target = value.removeprefix('law_type:')
        for law in active:
            while law:
                if law == target: return True
                parents = fields(laws[law], 'parent')
                law = parents[0].removeprefix('law_type:') if parents else None
        return False

    def possible(block, tag, active, regency=False, domain=False):
        results = []
        for key, op, value in entries(block):
            assert op == '=' or key.startswith('modifier:') and op == '>'
            if key in ('AND', 'OR', 'NOT', 'NOR'):
                children = [possible([k, o, v], tag, active, regency, domain) for k, o, v in entries(value)]
                result = {'AND': all(children), 'OR': any(children), 'NOT': not all(children), 'NOR': not any(children)}[key]
            elif key == 'country_definition': result = value == 'cd:' + tag
            elif key == 'has_law': result = value.removeprefix('law_type:') in active
            elif key == 'has_law_or_variant': result = has_law(active, value)
            elif key == 'country_has_voting_franchise': result = possible(franchise, tag, active, regency, domain) == (value == 'yes')
            elif key == 'has_gov_regency': result = regency == (value == 'yes')
            elif key == 'is_domain_alliance_gov': result = domain == (value == 'yes')
            elif key == 'text': continue
            elif key == 'custom_tooltip': result = possible(value, tag, active, regency, domain)
            elif key.startswith('modifier:'):
                # Law-only fixtures: no population, event or character modifiers.
                modifier = key.removeprefix('modifier:')
                total = sum(float(v) for law in active for block in fields(laws[law], 'modifier') for v in fields(block, modifier))
                result = total > float(value)
            else: raise AssertionError(('Unsupported government condition', key))
            results.append(result)
        return all(results)

    reached = set()
    for tag, governance, power, regency, domain in product(
            ('USA', 'CAN', 'TUR', 'BYZ', 'ZZZGEORGIA'),
            ('monarchy', 'presidential_republic', 'parliamentary_republic', 'theocracy', 'council_republic', 'corporate_state', 'social_monarchy'),
            ('autocracy', 'oligarchy', 'landed_voting', 'wealth_voting', 'census_voting', 'universal_suffrage', 'single_party_state', 'technocracy', 'anarchy'),
            (False, True), (False, True)):
        active = {'law_' + governance, 'law_' + power}
        matches = [key for key, block in governments.items() if possible(one(block, 'possible'), tag, active, regency, domain)]
        assert len(matches) <= 1, (active, matches)
        if tag != 'USA' or regency or domain:
            assert not matches, (tag, active, matches)
        else:
            assert len(matches) == 1, (active, matches)
            reached.update(matches)
            voting = possible(franchise, tag, active)
            special = power in ('technocracy', 'single_party_state')
            transfer = 'dictatorial'
            if governance in ('monarchy', 'social_monarchy'):
                expected = 'constitutional_cabinet' if voting else 'imperial_government'
                transfer = 'hereditary'
            elif governance == 'theocracy':
                expected = 'ecclesiastical_council'
            elif governance == 'corporate_state':
                expected = 'corporate_directorate' if voting and not special else 'corporate_directorate_appointed'
                if voting and not special: transfer = 'presidential_elective'
            elif governance == 'council_republic':
                expected = 'council_directorate'
                if special:
                    expected, transfer = 'council_executive', 'presidential_elective'
                elif voting or power == 'anarchy':
                    expected, transfer = 'council_government', 'parliamentary_elective'
            elif power == 'technocracy':
                expected = 'technical_commission'
            elif power == 'single_party_state':
                expected = 'single_party_federal' if governance == 'presidential_republic' else 'single_party_parliamentary'
                transfer = 'presidential_elective'
            elif governance == 'presidential_republic':
                expected = 'federal_government' if voting else 'presidential_directorate'
                if voting: transfer = 'presidential_elective'
            else:
                expected = 'federal_cabinet' if voting else 'congressional_directorate'
                if voting: transfer = 'parliamentary_elective'
            assert matches == ['gov_ffpa_usa_' + expected]
            block = governments[matches[0]]
            assert one(block, 'transfer_of_power') == transfer
            for callback, effect in (('on_government_type_change', 'change_to_'), ('on_post_government_type_change', 'post_change_to_')):
                assert one(block, callback) == [effect + transfer, '=', 'yes']
                assert ('common/scripted_effects', effect + transfer) in database
            if expected in ('federal_government', 'federal_cabinet', 'single_party_federal', 'single_party_parliamentary'):
                assert one(block, 'new_leader_on_reform_government') == ('yes' if governance == 'parliamentary_republic' else 'no')
    assert reached == governments.keys()
    if 'law_ffpa_provisional_council' in laws:
        active = {'law_presidential_republic', 'law_ffpa_provisional_council'}
        assert not possible(franchise, 'USA', active)
        # Earlier filenames win when a country-specific government and the
        # generic council fallback both match the same constitutional setup.
        gov_files = {p.name: p for root in (playset or [*roots, ROOT])
                     for p in (root / 'common/government_types').glob('*.txt')}
        general = gov_files['02_ffpa_provisional_council.txt']
        generic = definitions(general)['gov_ffpa_provisional_council']
        assert general.name < gov_files['02_presidential_republics.txt'].name
        assert possible(one(generic, 'possible'), 'ZZZRHONE', active)
        for tag, region, expected in (
                ('USA', 'american', 'gov_ffpa_usa_presidential_directorate'),
                ('TUR', 'turkish', 'gov_ffpa_turkish_presidential_state'),
                ('BYZ', 'byzantine', 'gov_ffpa_byzantine_presidential_oligarchy')):
            filename = f'00_ffpa_{region}_governments.txt'
            assert filename < general.name and gov_files[filename] == ROOT / 'common/government_types' / filename
            region_govs = definitions(gov_files[filename])
            matches = [k for k, b in region_govs.items() if possible(one(b, 'possible'), tag, active)]
            assert matches == [expected], (tag, matches)
            assert one(region_govs[expected], 'transfer_of_power') == 'dictatorial'
        tur = definitions(ROOT / 'common/scripted_triggers/ffpa_turkish_route_pillars.txt')
        reform = tur['ffpa_tur_reform_defense_laws_v2']
        for army, expected in [('law_ffpa_local_defense_corps', False), ('law_professional_army', True),
                               ('law_mass_conscription', True)]:
            assert possible(reform, 'TUR', {army}) == expected, army
        byz = definitions(ROOT / 'common/scripted_effects/ffpa_permanent_governance_effects.txt')
        reform = byz['ffpa_start_byz_military_register_professional_v1']
        limit = one(one(reform, 'if'), 'limit')
        assert not possible(limit, 'BYZ', {'law_ffpa_local_defense_corps'})
        assert possible(limit, 'BYZ', {'law_professional_army'})
        assert one(one(reform, 'else'), 'activate_law') == 'law_type:law_professional_army'
        print('PASS: non-voting councils in USA, TUR and BYZ; local defense does not satisfy army reforms.')

    effect = (ROOT / 'common/scripted_effects/ffpa_north_american_identity.txt').read_text()
    # This is the contract permitting the charter check to isolate this call.
    assert not re.search(r'\b(?:activate_law|add_modifier|trigger_event|add_journal_entry|every_\w+)\s*=', effect)
    assert set(re.findall(r'set_variable\s*=\s*(\w+)', effect)) == {f'ffpa_usa_identity_{k}_v2' for k in ('names', 'ideologies', 'traits')}
    names = set(re.findall(r'set_interest_group_name\s*=\s*(\w+)', effect))
    required = names | {k + suffix for k in (*ideologies, *governments) for suffix in ('', '_desc')} | {'RULER_TITLE_FFPA_USA_CHAIR'}
    traits = set(re.findall(r'set_ig_trait = ig_trait:(\w+)', effect))
    assert len(traits) == 16
    required.update(k + suffix for k in traits for suffix in ('', '_desc'))
    required.update({'RULER_TITLE_FFPA_USA_ELDER', 'RULER_TITLE_FFPA_USA_DIRECTOR'})
    required.update('dyn_c_ffpa_usa_' + key for key in ('adj','technical','corporate','labor','ecclesiastical','kingdom'))
    required.update('ffpa_usa_' + key for key in ('pan_american_trade_agreement','common_market_of_the_americas',
        'western_hemisphere_defense','continental_defense_pact','atlantic_pacific_alliance','interamerican_council',
        'north_american_partnership','american_reconstruction_compact'))
    for lang in ('english', 'simp_chinese'):
        path = ROOT / f'localization/{lang}/ffpa_north_american_identity_l_{lang}.yml'
        assert path.read_bytes().startswith(b'\xef\xbb\xbf')
        keys = re.findall(r'^ (\w+):', path.read_text(encoding='utf-8-sig'), re.M)
        assert len(keys) == len(required) and set(keys) == required
        catalog = '\n'.join(p.read_text(encoding='utf-8-sig') for root in [*roots, ROOT] for p in (root / 'localization' / lang).rglob('*.yml'))
        for block in governments.values():
            for field in ('male_ruler', 'female_ruler', 'male_heir', 'female_heir'):
                for title in fields(block, field): assert re.search(r'^\s*' + title.strip('"') + r':', catalog, re.M), title
    print('PASS: USA final-stack laws/icons/titles, 22 ideologies, 15 variants and 1,260 government combinations with native callbacks and special-government fallbacks.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-root', type=Path, required=True)
    parser.add_argument('--upstream', type=Path, action='append', default=[])
    parser.add_argument('--load-order', type=Path, help='also check the optional postwar overlay and governments')
    args = parser.parse_args()
    source_checks([args.game_root, *args.upstream])
    script_checks()
    existing_contracts()
    usa_definition_checks([args.game_root, *args.upstream], args.load_order)
