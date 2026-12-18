"""Cross-module TUR/BYZ regression using installed modifier types and the real scripted effects."""
import argparse
from copy import deepcopy
from itertools import product
from math import inf
from pathlib import Path
import re
import subprocess
import sys

from check_byz_overhaul_v2 import REGIONS, GENERATED, installed_keys
from check_tur_overhaul_v2 import FRONTS, TurJournalCountry, phase2_country, read, walk_assignments
from check_usa_governance import without
from script_support import ROOT, definitions, entries, fields, journal_outcome, one
from validate_localization import parse as parse_loc

EAST = 'ffpa_eastern_mediterranean'
CW = 'je_ffpa_tur_ottoman_commonwealth'
CONSENSUS = 'ffpa_tur_commonwealth_consensus_v3'
BACKLASH = 'ffpa_tur_commonwealth_backlash_v3'
MODERN = 'je_ffpa_tur_republic_modernization_v2'
ARROWS = ('civil_code', 'literacy', 'equality', 'defense', 'tax', 'republicanism')
ROUTES = {
    'porte': ('fundamental_law provincial_councils waqf charter',
              'rumelia aegean_cyprus levant mesopotamia egypt ifriqiya hejaz_red_sea'),
    'republic': ('assembly education civil_military settlement', 'western_pact mosul'),
    'directorate': ('cadastre combines technical_corps settlement', 'rumelia levant mesopotamia caucasus_corridor'),
}
RETIRED = {'ffpa_tur_capital_supply_expenses_v2', 'ffpa_tur_modernization_legacy_v2',
           'ffpa_tur_pact_legacy_v2', 'ffpa_tur_landbridge_legacy_v2'}
EVENTS = definitions(ROOT / 'events/ffpa_turkish_flavor_events.txt')
JOURNALS = read('journal_entries', EAST + '_journal_entries')
PILLARS = read('journal_entries', 'ffpa_turkish_route_pillars')
FORECAST = read('script_values', 'ffpa_journal_forecasts')


def generated(game, upstream):
    subprocess.run([sys.executable, str(ROOT / 'tools/generate_consolidated_modifiers.py'), '--check'], check=True)
    vanilla = installed_keys([game], 'modifier_type_definitions')
    installed = installed_keys([game, *upstream, ROOT], 'modifier_type_definitions')
    mods = read('static_modifiers', GENERATED)
    assert len(mods) == 80
    syncs = read('scripted_effects', GENERATED)
    live = {one(call, 'ID') for effect in syncs.values()
            for key, call in walk_assignments(effect) if key == 'ffpa_cons_keep_v3'}
    assert len(live) == 135 and set(mods) <= live
    for module in ('turkish_flavor', 'permanent_governance', 'eastern_mediterranean'):
        mods.update({k: v for k, v in read('static_modifiers', f'ffpa_{module}_modifiers').items() if k in live})
    assert mods.keys() == live
    for lang in ('english', 'simp_chinese'):
        keys = {key for path in (ROOT / 'localization' / lang).glob('*.yml')
                for key in parse_loc(path.read_text(encoding='utf-8-sig'), lang)}
        assert live <= keys, (lang, live - keys)
    types = {k for body in mods.values() for k, _, _ in entries(body) if k != 'icon'}
    assert len(types) == 67 and types <= installed, types - installed
    print('Types supplied by the load stack beyond vanilla:', sorted(types - vanilla))
    retired = re.compile(r'\badd_modifier\s*=\s*(?:\{\s*name\s*=\s*)?(' + '|'.join(RETIRED) + r')\b')
    for folder in ('common', 'events'):
        for path in (ROOT / folder).rglob('*.txt'):
            script = re.sub(r'#.*', '', path.read_text(encoding='utf-8-sig'))
            assert not retired.search(script), path
            assert not re.search(r'\bid\s*=\s*ffpa_tur_flavor\.17\d\b', script), path
    print(f'PASS: {len(mods)} active modifiers, {len(types)} installed types, no retired grants or follow-ups.')


def migrate(s, tag):
    effect = 'ffpa_migrate_tur_byz_refinement_v3'
    s.run(effect)
    assert s.country['variables']['ffpa_tur_byz_refinement_migrated_v3'] == (1 if tag == 'TUR' else 2)
    before = deepcopy((s.country, s.events, s.bars, s.claims))
    s.run(effect)
    assert (s.country, s.events, s.bars, s.claims) == before


def steady(s, tag, expected, legacy):
    mods = s.country['modifiers']
    mods.update(dict.fromkeys(legacy, (inf, 1)))
    migrate(s, tag)
    assert not (legacy - expected).intersection(mods) and not RETIRED.intersection(mods), mods
    assert set(mods) == expected and not s.events, mods
    assert all(duration == inf for duration, _ in mods.values())
    return len(mods)


def founding_reward():
    # .102 can precede the route choice. All three constitutions share this first reward.
    grant = ['if', '=', one(one(EVENTS['ffpa_tur_flavor.102'], 'option'), 'if')]
    for route, (debates, _) in ROUTES.items():
        s = phase2_country()
        v, mods = s.country['variables'], s.country['modifiers']
        v['ffpa_tur_overhaul_migrated_v2'] = 1
        s.run(grant)
        assert mods == {'ffpa_tur_federal_reunion_v2': (inf, 1)}
        project = 'ottoman' if route == 'porte' else route
        s.run(f'ffpa_set_tur_state_project_{project}_v1')
        assert mods == {'ffpa_tur_federal_reunion_v2': (inf, 1)}
        v[f'ffpa_tur_{route}_{debates.split()[0]}_choice_v1'] = 1
        for other in ROUTES:
            s.run(f'ffpa_ensure_tur_{other}_constitution_v3')
        s.run(grant)
        assert mods == {f'ffpa_cons_tur_{route}_constitution_1_v3': (inf, 1)}
    print('PASS: .102 founding reward before, during and after all three route choices.')


def full_routes():
    counts = {}
    for i, (route, (debates, fronts)) in enumerate(ROUTES.items(), 1):
        s = phase2_country(factory=TurJournalCountry)
        s.country['journals'].add('je_ffpa_tur_bread_and_capital_v1')
        v = s.country['variables']
        choice = i * 2 - 1
        v.update(ffpa_tur_state_project_v1=i, ffpa_tur_route_terminal_v2=i, ffpa_tur_capital_reserve_v1=80,
                 ffpa_tur_center_reform_stage_v2=3, ffpa_tur_center_legacy_choice_v2=choice,
                 ffpa_tur_anatolian_plan_congress_choice_v1=1, ffpa_tur_straits_convention_choice_v1=1)
        v.update({f'ffpa_tur_{route}_{name}_choice_v1': 1 for name in debates.split()})
        v.update({f'ffpa_tur_front_{name}_complete_v1': 1 for name in fronts.split()})
        expected = {f'ffpa_cons_tur_{route}_constitution_11_v3',
                    ('ffpa_tur_porte_waqf_autonomy_v2', 'ffpa_tur_rep_civilian_supremacy_v2',
                     'ffpa_tur_dir_central_corps_v2')[i - 1],
                    ('ffpa_tur_porte_central_charter_v2', 'ffpa_tur_republic_assembly_settlement_v2',
                     'ffpa_tur_directorate_etatist_settlement_v2')[i - 1],
                    f'ffpa_cons_tur_frontier_hegemony_{route}_{255 if i == 1 else 15}_v3',
                    'ffpa_tur_anatolian_state_combines_v1', 'ffpa_tur_straits_open_passage_country_v2',
                    'ffpa_tur_capital_supply_secure_v1',
                    f'ffpa_cons_tur_center_administration_3_{choice}_v3'}
        old = RETIRED | {'ffpa_tur_federal_reunion_v2', 'ffpa_tur_center_reform_tax_v2',
                         'ffpa_tur_center_reform_audit_v2', f'ffpa_tur_center_legacy_{choice}_v2'}
        old.update(f'ffpa_tur_front_{name}_country_v2' for name in fronts.split())
        if i == 1:
            v['ffpa_tur_ottoman_commonwealth_complete'] = 1
            s.country['modifiers']['ffpa_ottoman_civic_compact'] = (inf, 1)
            expected.add('ffpa_ottoman_civic_compact')
            old.add('ffpa_tur_porte_parliamentary_law_v2')
        elif i == 2:
            v.update({f'ffpa_tur_reform_{arrow}_complete_v2': 1 for arrow in ARROWS})
            v.update(ffpa_tur_modernization_complete_v2=1, ffpa_tur_pact_complete_v2=1)
            s.country['modifiers']['ffpa_tur_anatolian_citizenship'] = (inf, 1)
            expected.update(('ffpa_tur_anatolian_citizenship', 'ffpa_cons_tur_six_arrows_codex_63_v3'))
            old.update(('ffpa_tur_rep_civilian_supremacy_v2', 'ffpa_tur_reform_civil_code_v2'))
        else:
            v.update({f'ffpa_tur_landbridge_stage{n}_v2': 1 for n in range(1, 5)})
            v.update(ffpa_tur_landbridge_stage3_choice_v2=1, ffpa_tur_landbridge_complete_v2=1)
            expected.add('ffpa_cons_tur_landbridge_master_4_1_v3')
            old.add('ffpa_tur_dir_national_cadastre_v2')
        counts[route] = steady(s, 'TUR', expected, old)

    s = phase2_country('BYZ', TurJournalCountry)
    s.country['journals'].add('je_ffpa_byz_public_polity_v1')
    v = s.country['variables']
    v.update(ffpa_byz_renovatio_imperii_complete_v1=1, ffpa_byz_military_reform_complete_v2=1,
             ffpa_byz_reform_uses_legacy_choice_v2=1, ffpa_byz_military_reform_stage_v1=3)
    v.update({f'ffpa_byz_{region}_restored_complete_v1': 1 for region in REGIONS})
    v.update({f'ffpa_byz_public_{key}_state_v1': 0 for key in ('law', 'welfare', 'recognition')})
    v.update({f'ffpa_byz_western_{key}_choice_v2': 1 for key in ('investment', 'cadastre', 'citizenship', 'representation')})
    keep = {'ffpa_byz_route_senate_public_law_v2', 'ffpa_rhomaic_civic_compact_v2', 'ffpa_byz_legacy_modern_themes_v2'}
    s.country['modifiers'].update(dict.fromkeys(keep, (inf, 1)))
    old = {'ffpa_byz_renovatio_imperii_v1', 'ffpa_byz_mediterranean_industrial_credit_v2',
           'ffpa_byz_western_universal_citizenship'}
    old.update(f'ffpa_byz_{region}_restored_v2' for region in REGIONS)
    old.update(f'ffpa_byz_public_{key}_intact_v1' for key in ('law', 'welfare', 'recognition'))
    expected = keep | {'ffpa_byz_western_universal_citizenship_v2', 'ffpa_byz_western_common_electoral_roll_v2',
                       'ffpa_byz_mediterranean_industrial_credit_v2', 'ffpa_byz_western_uniform_cadastre_burden_v2',
                       'ffpa_cons_byz_restoration_hegemony_full_v3', 'ffpa_cons_byz_public_polity_intact_7_v3'}
    counts['BYZ'] = steady(s, 'BYZ', expected, old)
    assert counts == dict(porte=9, republic=10, directorate=9, BYZ=9), counts
    print('PASS: full route permanent slots after two migrations', counts)


def zones(s, trigger):
    return fields(one(s.triggers[trigger], 'OR'), 'state_region')


def culture_and_fronts():
    culture = read('cultures', 'ffpa_imperial_cultures')['ffpa_ottoman']
    assert sorted(one(culture, 'traditions')) == ['arab_cultural_sphere', 'tradition_persianate', 'tradition_rumelian']
    assert sorted(one(culture, 'obsessions')) == ['coffee', 'tobacco']
    ceremony = definitions(ROOT / 'events/ffpa_eastern_mediterranean_events.txt')['ffpa_flavor.3']
    option = one(ceremony, 'option')
    target = 'cu:ffpa_ottoman'
    assert one(option, 'add_primary_culture') == target
    states = one(one(option, 'custom_tooltip'), 'every_scope_state')
    homeland = one(one(states, 'state_region'), 'if')
    assert one(homeland, 'add_homeland') == one(one(one(homeland, 'limit'), 'NOT'), 'is_homeland') == target
    pops = one(states, 'every_scope_pop')
    assert ('pop_acceptance', '>=', 'acceptance_status_3') in entries(one(pops, 'limit'))
    assert one(one(one(pops, 'limit'), 'NOT'), 'culture') == target
    change = one(pops, 'change_pop_culture')
    assert one(change, 'target') == target and float(one(change, 'value')) == .20
    s = phase2_country(factory=TurJournalCountry)
    core = zones(s, 'ffpa_is_tur_commonwealth_core_state')
    outer = zones(s, 'ffpa_is_tur_cw_peripheral_state_v3')
    assert len(set(core)) == 11 and len(set(outer)) == 31 and not set(core).intersection(outer)
    for region in core + outer + ['s:STATE_BAVARIA']:
        state = s.scope(state_region=region, is_incorporated='yes', is_split_state='no', turmoil=.249)
        limit = one(states, 'limit')
        assert s.cond(limit, state) == (region in core + outer)
        state['turmoil'] = .25
        assert s.cond(limit, state) == (region in core)
        state.update(turmoil=0, is_incorporated='no')
        assert not s.cond(limit, state)
        state.update(is_incorporated='yes', is_split_state='yes')
        assert not s.cond(limit, state)

    for number in (*range(61, 69), 161, 162):
        result = EVENTS[f'ffpa_tur_flavor.{number}']
        assert len(fields(result, 'option')) == (3 if number == 65 else 2)
        assert not re.search(r'ffpa_tur_flavor\.17\d\b|ffpa_tur_frontier_settlement_[1-6]_v2_option', str(result))
    mods = read('static_modifiers', 'ffpa_turkish_flavor_modifiers')
    for i, route in enumerate(ROUTES, 1):
        s.country['variables']['ffpa_tur_state_project_v1'] = i
        s.run('ffpa_mobilize_tur_front_v3')
        key = f'ffpa_tur_frontier_mobilization_{route}_v3'
        assert key in mods and s.country['modifiers'] == {key: (96, 1)}

    # A v2 secondary popup may be pending alongside a still valid primary result.
    for slug in FRONTS:
        prefix = f'ffpa_tur_front_{slug}'
        s.country['variables'][prefix + '_settlement_pending_v2'] = 1
        s.country['variables'][prefix + '_result_pending_v2'] = 1
    migrate(s, 'TUR')
    for slug in FRONTS:
        prefix = f'ffpa_tur_front_{slug}'
        assert prefix + '_settlement_pending_v2' not in s.country['variables']
        assert prefix + '_result_pending_v2' in s.country['variables']
    egypt = one(fields(EVENTS['ffpa_tur_flavor.67'], 'option')[0], 'if')
    corridor, = [effect for effect in fields(egypt, 'hidden_effect') if 'ffpa_tur_egypt_grain_corridor_v3' in effect]
    reserve = 'ffpa_tur_capital_reserve_v1'
    for start, end in [(None, 75), (30, 55), (89, 100)]:
        s = phase2_country()
        if start is not None:
            s.country['variables'][reserve] = start
        s.run(corridor)
        assert s.country['variables'][reserve] == end
        assert s.country['variables']['ffpa_tur_egypt_grain_corridor_v3'] == 1
    print('PASS: culture, 11 core and 31 peripheral regions, 10 settlements, 3 mobilizations and Egypt +25.')


def settlement_cleanup():
    s = phase2_country()
    for slug in FRONTS:
        # No state instances in this fixture. Retain the real country cleanup.
        cleanup = f'ffpa_cleanup_tur_front_{slug}_predecessor_tracking_v1'
        region = one(s.effects[cleanup], 'every_state_region')
        state = f'ffpa_cleanup_tur_front_{slug}_predecessor_state_v1'
        assert one(one(region, 'every_scope_state'), state) == 'yes'
        s.effects[cleanup] = without(s.effects[cleanup], 'every_state_region')
    for slug in FRONTS:
        prefix = 'ffpa_tur_front_' + slug
        saved = {f'ffpa_tur_front_{f}_completion_predecessor_ready_v1': 1 for f in FRONTS}
        for pending, journal, result, resolving in product((False, True), repeat=4):
            s.country['journals'] = {'je_' + prefix} if journal else set()
            expected = dict(saved)
            if result:
                expected[prefix + '_result_pending_v2'] = 1
            if resolving:
                expected[prefix + '_resolution_pending_v1'] = 1
            s.country['variables'] = dict(expected)
            if pending:
                s.country['variables'][prefix + '_settlement_pending_v2'] = 1
                if not (journal or result or resolving):
                    del expected[prefix + '_completion_predecessor_ready_v1']
            for _ in range(2):
                s.run('ffpa_migrate_tur_front_settlements_v3')
                assert s.country['variables'] == expected and not s.events and not s.country['modifiers']
    print('PASS: 160 combinations of front settlement, journal, result and resolution, twice each.')


def commonwealth():
    s = phase2_country(factory=TurJournalCountry)
    s.values.update(FORECAST)
    c = s.country
    c['journals'].add(CW)
    v = c['variables']
    v.update(ffpa_tur_state_project_v1=1, ffpa_tur_commonwealth_administration_v2=15,
             ffpa_tur_commonwealth_civic_v2=30, ffpa_tur_commonwealth_stability_v2=45)
    migrate(s, 'TUR')
    green, red = fields(JOURNALS[CW], 'scripted_progress_bar')
    assert green == 'ffpa_tur_commonwealth_consensus_bar_v3' and red == 'ffpa_tur_commonwealth_backlash_bar_v3'
    assert s.bars == {green: 50, red: 0} and v[CONSENSUS] == 50 and v[BACKLASH] == 0
    c['ig:ig_devout'] = c['ig:ig_landowners'] = s.scope(ig_approval=0)
    c['accepted'] = {'cu:greek', 'cu:albanian', 'cu:armenian', 'cu:kurdish'}
    c.update(country_has_monarchy_law='yes', has_law_or_variant={'law_type:law_multicultural', 'law_type:law_total_separation'})
    c['states'] = [s.scope(state_region=r, turmoil=.09, is_incorporated='yes', is_split_state='no')
                   for r in zones(s, 'ffpa_is_tur_commonwealth_core_state')]
    rate = s.value('ffpa_tur_cw_backlash_monthly_v3', c)
    assert rate == s.value(red + '_monthly_total', c) == -2.5
    v[BACKLASH] = 35
    s.run(one(one(JOURNALS[CW], 'on_monthly_pulse'), 'effect'))
    assert s.bars[red] == v[BACKLASH] == 35 + rate
    assert s.bars[green] == v[CONSENSUS] == 50 + s.value(green + '_monthly_total', c)
    buttons = read('scripted_buttons', 'ffpa_turkish_commonwealth_buttons')
    assert len(buttons) == 4 and set(buttons) == set(fields(JOURNALS[CW], 'scripted_button'))
    buffer = buttons['ffpa_tur_cw_social_buffer_button_v3']
    for pressure in (0, 1, 25, 35, 69, 70, 99):
        v[CONSENSUS], v[BACKLASH] = 63, pressure
        assert s.cond(one(buffer, 'possible')) == (pressure > 0)
        if pressure:
            s.run(one(buffer, 'effect'))
            assert s.bars[green] == v[CONSENSUS] == 63
            assert s.bars[red] == v[BACKLASH] == max(0, pressure - (40 if pressure >= 70 else 25))
    s.events.clear()
    v[BACKLASH] = 95
    s.run(['ffpa_tur_cw_change_v3', '=', ['CONSENSUS', '=', '0', 'BACKLASH', '=', '5']])
    assert s.events == ['ffpa_tur_flavor.180']
    s.run(one(EVENTS[s.events[0]], 'immediate'))
    assert s.bars == {green: 38, red: 40} and c['modifiers']['ffpa_tur_commonwealth_setback_v3'] == (60, 1)

    proof = s.triggers['ffpa_tur_cw_regional_proof_v3']
    complete = one(journal_outcome(JOURNALS[CW], 'complete'), 'trigger')
    assert any('ffpa_tur_cw_regional_proof_v3' in part for part in fields(complete, 'custom_tooltip'))
    for slug in ROUTES['porte'][1].split():
        key = f'ffpa_tur_front_{slug}'
        assert not s.cond(proof)
        v[key + '_complete_v1'] = 1
        assert s.cond(proof)
        del v[key + '_complete_v1']
        s.owned.update(fields(s.triggers[key + '_owned_v1'], 'owns_entire_state_region'))
        assert s.cond(proof)
        s.owned.clear()
    for i, region in enumerate(zones(s, 'ffpa_is_tur_cw_peripheral_state_v3')[:3]):
        c['states'].append(s.scope(state_region=region, is_split_state='no', is_incorporated='yes', turmoil=.149))
        assert s.cond(proof) == (i == 2)
    for key, bad in [('turmoil', .15), ('is_split_state', 'yes'), ('is_incorporated', 'no')]:
        last = c['states'][-1]
        old, last[key] = last[key], bad
        assert not s.cond(proof)
        last[key] = old
    v[CONSENSUS], v[BACKLASH] = 100, 69
    assert s.cond(complete)
    c['accepted'].remove('cu:kurdish')
    assert not s.cond(complete)
    c['accepted'].add('cu:kurdish')
    for v[CONSENSUS], v[BACKLASH] in [(99, 69), (100, 70)]:
        assert not s.cond(complete)
    print(f'PASS: legacy axes, backlash {rate}/month, buffer and setback, 7 front or 3-state proof.')


def republic():
    s = phase2_country(factory=TurJournalCountry)
    s.values.update(FORECAST)
    c = s.country
    c['journals'].add(MODERN)
    c['variables'].update(ffpa_tur_state_project_v1=2, ffpa_tur_republic_settlement_choice_v1=1,
                          ffpa_tur_republic_civil_military_choice_v1=1)
    laws = ('total_separation public_schools womens_suffrage worker_protections professional_army '
            'proportional_taxation presidential_republic universal_suffrage')
    c.update(has_law_or_variant={'law_type:law_' + law for law in laws.split()},
             army_size=100, literacy_rate=.65, institution_schools=3, institution_workplace_safety=2)
    c['"country_has_building_type_levels(bt:building_university)"'] = 15
    c['states'] = [s.scope(state_region=r, is_incorporated='yes', tax_capacity=20, tax_capacity_usage=10,
                           buildings=[s.scope(is_building_type='building_university', level=1)])
                   for r in zones(s, 'ffpa_is_tur_reconstruction_core_state_v1')[:6]]
    return s


def arrows(upstream):
    buttons = read('scripted_buttons', 'ffpa_turkish_route_pillar_buttons')
    pulse = 'ffpa_tur_monthly_modernization_v2'
    invalid = journal_outcome(PILLARS[MODERN], 'invalid')
    path = Path('common/scripted_effects/tff_country_laws.txt')
    laws = definitions(next(root / path for root in reversed(upstream) if (root / path).is_file()))
    profiles = [set(fields(laws[key], 'activate_law')) for key in ('tff_laws_00', 'tff_laws_05')]
    assert all(profiles)
    for profile in [*profiles, republic().country['has_law_or_variant']]:
        s = republic()
        s.country['has_law_or_variant'] = profile
        for _ in range(19):
            s.run(pulse)
        assert s.value('ffpa_tur_modernization_count_v2', s.country) == 0 and not s.events
        assert not any(key.startswith('ffpa_tur_reform_') for key in s.country['variables'])

    for i, arrow in enumerate(ARROWS):
        base = 'ffpa_tur_reform_' + arrow
        button = buttons[base + '_button_v2']
        strain = base + '_strain_v3'
        months = base + '_months_v2'
        s = republic()
        assert s.cond(one(button, 'possible')), arrow
        s.run(one(button, 'effect'))
        assert strain in s.country['modifiers']
        s.country['variables']['ffpa_tur_state_project_v1'] = 3
        assert s.cond(one(invalid, 'trigger'))
        s.run(one(invalid, 'effect'))
        # Invalidating the JE removes the burden but preserves work for a later return.
        s.run(pulse)
        assert strain not in s.country['modifiers'] and s.country['variables'][months] == 0
        s.country['variables']['ffpa_tur_state_project_v1'] = 2
        s.run(one(PILLARS[MODERN], 'immediate'))
        assert strain in s.country['modifiers'] and base + '_active_v2' in s.country['variables']

        s = republic()
        v = s.country['variables']
        s.run(one(button, 'effect'))
        s.country['in_default'] = 'yes'
        s.run(pulse)
        assert v[months] == 0
        s.country['in_default'] = 'no'
        laws = s.country['has_law_or_variant']
        s.country['has_law_or_variant'] = set()
        s.run(pulse)
        assert v[months] == 0
        s.country['has_law_or_variant'] = laws
        for month in range(1, 9):
            assert not s.events
            s.run(pulse)
            assert s.value(months + '_display', s.country) == month
            if month == 4:
                migrate(s, 'TUR')
                assert v[months] == 4 and strain in s.country['modifiers']
        incident = f'ffpa_tur_flavor.{181 + i}'
        s.run(pulse)
        assert s.events == [incident] and v[months] == 8
        s.run(one(EVENTS[incident], 'immediate'))
        s.run(fields(EVENTS[incident], 'option')[1])
        assert v[months] == 6
        for month in range(7, 19):
            assert s.events == [incident] and strain in s.country['modifiers']
            s.run(pulse)
            assert v[months] == month
        done = f'ffpa_tur_flavor.{110 + i if i < 5 else 127}'
        assert s.events == [incident, done] and s.cond(one(EVENTS[done], 'trigger'))
        s.run(one(EVENTS[done], 'option'))
        assert base + '_complete_v2' in v and months not in v and strain not in s.country['modifiers']
        assert s.value(months + '_display', s.country) == 0

    s = republic()
    for i, arrow in enumerate(ARROWS[:3]):
        button = buttons[f'ffpa_tur_reform_{arrow}_button_v2']
        assert s.cond(one(button, 'possible')) == (i < 2)
        s.run(one(button, 'effect'))
    assert s.value('ffpa_tur_modernization_active_count_v3', s.country) == 2
    assert set(s.country['modifiers']) == {f'ffpa_tur_reform_{a}_strain_v3' for a in ARROWS[:2]}
    # Two projects reach the same threshold together, in their original order.
    for _ in range(8):
        s.run(pulse)
    assert s.events == ['ffpa_tur_flavor.181', 'ffpa_tur_flavor.182']
    for _ in range(2):
        s.run(pulse)
        assert all(s.country['variables'][f'ffpa_tur_reform_{a}_months_v2'] == 8 for a in ARROWS[:2])
    for incident in s.events:
        s.run(one(EVENTS[incident], 'immediate'))
        s.run(fields(EVENTS[incident], 'option')[1])
    for _ in range(12):
        s.run(pulse)
    assert s.events == [f'ffpa_tur_flavor.{i}' for i in (181, 182, 110, 111)]
    print('PASS: two Firefall starts and all laws ready, 2-project cap, 6 midpoints, completions and cancellations.')


BLACKLIST = re.compile(
    r'维拉耶特|瓦克夫|坦志麦特|米勒特|钦差|御前|化武功为文治|帕夏|赫迪夫|诏书|奏报|廷议|皇室巡幸|'
    r'\b(?:vilayets?|waqfs?|tanzimat|millets?|imperial presence|khedives?|pashas?|firmans?|'
    r'privy (?:administrative )?council|imperial edicts?|imperial tour)\b', re.I)
EAST_FILES = ('ffpa', 'ffpa_turkish_flavor', 'ffpa_turkish_route_pillars', 'ffpa_permanent_governance',
              EAST + '_cmf', 'ffpa_journal_ui', 'ffpa_journal_forecasts', GENERATED)


def presentation():
    growth = ('ffpa_tur_rebuild_anatolia', 'ffpa_gre_islands_and_mainland')
    assert set(PILLARS) == {MODERN, 'je_ffpa_tur_republic_regional_pact_v2', 'je_ffpa_tur_directorate_landbridge_v2'}
    for journal in [*(JOURNALS['je_' + k] for k in growth), *PILLARS.values()]:
        assert not fields(journal, 'status_desc')
    gui = (ROOT / 'gui/ffpa_turkish_route_pillars.gui').read_text(encoding='utf-8-sig')
    checks = read('scripted_guis', 'ffpa_turkish_route_pillars')
    counters = {}
    for group, stages, limit, version in [('modernization', ARROWS, 18, 'v2'), ('landbridge', range(1, 5), 12, 'v3')]:
        for i, stage in enumerate(stages, 1):
            name = f'ffpa_tur_cmf_{group}_phases_{i}_running'
            prefix = f'ffpa_tur_reform_{stage}' if limit == 18 else f'ffpa_tur_landbridge_stage{i}'
            assert f"GetScriptedGui('{name}_visible')" in gui and f"'{name}'" in gui
            assert one(one(checks[name + '_visible'], 'is_valid'), 'has_variable') == prefix + '_active_' + version
            var = prefix + '_months_' + version
            guarded = one(FORECAST[var + '_display'], 'if')
            assert one(one(guarded, 'limit'), 'has_variable') == var and one(guarded, 'add') == 'var:' + var
            counters[name] = f"ScriptValue('{var}_display')|0]/{limit}"
    count = 0
    for lang in ('english', 'simp_chinese'):
        directory = ROOT / 'localization' / lang
        loc = {}
        for stem in (*EAST_FILES, 'ffpa_north_american_economy', 'ffpa_north_american_governance',
                     'ffpa_usa_journal_presentation'):
            path = directory / f'{stem}_l_{lang}.yml'
            rows = parse_loc(path.read_text(encoding='utf-8-sig'), lang)
            if stem in EAST_FILES:
                count += len(rows)
                for key, text in rows.items():
                    match = BLACKLIST.search(text)
                    assert not match, (path.name, key, match.group())
            loc.update(rows)
        for path in directory.rglob('*.yml'):
            text = path.read_text(encoding='utf-8-sig')
            assert not re.search(r'\[[^\]\n]*(?:gdp|weekly_grant|total_cost|expenses)[^\]\n]*\|0\]', text, re.I), path
            assert not re.search(r'完成[^\n]*ffpa_\w+_growth[\'"]', text), path
        for key, expr in counters.items():
            assert expr in loc[key], key
        for base in growth:
            assert '|0]%#!' in loc[base + '_growth_bar_caption']
            assert not re.search(r'完成.*ffpa_.*_growth|_growth.*%\s*complete', loc[base + '_growth_status'], re.I)
        money = {'ffpa_ui_gdp_growth_15_tt': 3, 'ffpa_ui_gdp_growth_20_tt': 3,
                 'ffpa_usa_grant_cost_hover_tt': 1, 'ffpa_usa_ui_grants': 1, 'ffpa_usa_gov_costs_v1': 1,
                 **{b + '_growth_status': 3 for b in growth}, **{b + '_growth_bar_caption': 2 for b in growth},
                 **{f'ffpa_usa_gov_{k}_effects_v1': 1 for k in ('conference', 'credit_line', 'relief')}}
        for key, size in money.items():
            amounts = re.findall(r'@money!\[([^\]]+)\]', loc[key])
            assert len(amounts) == size and all(x.endswith('|D') for x in amounts), (key, amounts)
        assert 'ffpa_byz_commonwealth_civic_bar_cmf_tooltip' not in loc
        lengths = []
        for n in (133, 134, 135):
            desc = loc[f'ffpa_tur_flavor.{n}.d']
            # Follow whole-key aliases to the actual CMF body. Leave vanilla state links intact.
            seen = set()
            while re.fullmatch(r'\$[\w.-]+\$', desc):
                assert desc not in seen, (n, desc)
                seen.add(desc)
                desc = loc[desc[1:-1]]
            assert len(desc) >= 80 and '#ffpa_gold_header' in desc, (n, desc)
            lengths.append(len(desc))
        print(f'{lang} .133–135.d CMF body lengths including markup: {lengths}')
    print(f'PASS: 5 headers, 10 guarded phase counters, 12 money keys per language, {count} eastern rows, no L1 hits.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-root', type=Path, required=True)
    parser.add_argument('--upstream', type=Path, action='append', required=True,
                        help='In load order, including Firefall and 1.15 compatibility definitions')
    args = parser.parse_args()
    generated(args.game_root, args.upstream)
    founding_reward()
    full_routes()
    culture_and_fronts()
    settlement_cleanup()
    commonwealth()
    arrows(args.upstream)
    presentation()
