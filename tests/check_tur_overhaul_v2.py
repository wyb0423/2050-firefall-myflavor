"""Read-only T1–T8 backend source and script-subset regression."""
import argparse
import json
from itertools import product
from pathlib import Path

from check_byz_overhaul_v2 import Country, JournalCountry
from check_usa_governance import without
from script_support import ROOT, definitions, entries, fields, journal_outcome, one

STEM = 'ffpa_turkish_flavor'
FRONTS = dict(western_pact=180, mosul=180, rumelia=240, aegean_cyprus=240,
              levant=240, mesopotamia=240, egypt=240, ifriqiya=240,
              caucasus_corridor=240, hejaz_red_sea=240)


def read(folder, filename):
    return definitions(ROOT / 'common' / folder / (filename + '.txt'))


class TurJournalCountry(JournalCountry):
    """Native company, institution and culture predicates used by the Turkish journals."""
    def cond(self, block, c=None, p=None):
        for key, op, value in entries(block):
            if key == 'any_company':
                threshold = next((int(v) for k, o, v in entries(value) if k == 'count'), 1)
                criteria = without(value, 'count')
                if sum(self.cond(criteria, obj) for obj in self.country['companies']) < threshold:
                    return False
            elif key == 'cultural_acceptance_base':
                assert ('value', '>=', 'acceptance_status_3') in entries(value)
                if one(value, 'target') not in self.country['accepted']:
                    return False
            elif key == 'institution_investment_level':
                institution = one(value, 'institution')
                if not self.cond(without(value, 'institution'), {'value': self.country[institution]}):
                    return False
            elif not super().cond([key, op, value], c, p):
                return False
        return True


def country(tag='TUR', factory=Country):
    s = factory(tag)
    s.triggers.update(read('scripted_triggers', STEM + '_triggers'))
    s.effects.update(read('scripted_effects', STEM + '_effects'))
    s.values.update(read('script_values', 'ffpa_fiscal_values'))
    s.country.update(is_at_war='no', is_diplomatic_play_committed_participant='no',
                     bureaucracy=250, government_legitimacy=75, gdp=52000000)
    return s


def check_midye(event, firefall):
    journals = read('journal_entries', 'ffpa_eastern_mediterranean_precursors')
    bars = read('scripted_progress_bars', 'ffpa_eastern_mediterranean_progress_bars')
    actions = read('on_actions', 'ffpa_eastern_mediterranean_on_actions')
    formations = definitions(firefall / 'common/country_formation/tff_major_formables.txt') if firefall else None
    ensure = 'ffpa_ensure_eastern_precursors_v2'
    startup = one(actions['ffpa_eastern_precursors_start_v2'], 'effect')
    monthly = actions['ffpa_pre_eastern_monthly_v2']
    assert ('c:ZZZEASTERNTHRACEWOOD', '?=', [ensure, '=', 'yes']) in entries(startup)
    assert one(monthly, 'effect') == [ensure, '=', 'yes']
    choice = 'ffpa_pre_midye_choice_v2'
    image = one(one(event, 'event_image'), 'texture')
    assert image == '"gfx/event_pictures/ffpa/ffpa_scene_council_debate_event.dds"'
    assert not fields(event, 'gui_window') and (ROOT / image.strip('"')).is_file()
    options = fields(event, 'option')
    assert [one(o, 'name') for o in options] == ['ffpa_tur_flavor.100.a', 'ffpa_tur_flavor.100.b']
    for index, (tag, size, old, cap) in enumerate([('tur', 11, 'anatolian', 8), ('gre', 9, 'aegean', 6)]):
        s = country('ZZZEASTERNTHRACEWOOD')
        c = s.country
        assert s.cond(one(monthly, 'trigger'))
        name = f'je_ffpa_pre_midye_{tag}_formation_v2'
        je = journals[name]
        bar = one(je, 'scripted_progress_bar')
        count = f'ffpa_pre_{tag}_owned_regions_v2'
        selected = s.triggers[f'ffpa_pre_midye_{tag}_selected_v2']
        assert list(entries(one(selected, 'hidden_trigger'))) == [('var:' + choice, '?=', str(index + 1))]
        s.run(ensure)
        s.run(ensure)
        assert not c['journals'] and choice not in c['variables'] and s.events == ['ffpa_tur_flavor.100']
        assert s.cond(one(event, 'trigger')) and not s.cond(one(je, 'possible'))
        s.run(options[index])
        assert c['journals'] == {name} and c['variables'][choice] == index + 1
        assert s.cond(one(je, 'possible')) and not s.cond(one(event, 'trigger'))
        s.run(options[1 - index])
        s.run(ensure)
        assert c['journals'] == {name} and c['variables'][choice] == index + 1
        assert not c['modifiers'] and s.events == ['ffpa_tur_flavor.100']
        # An inactive registration blocks restore. A missing one must recover the chosen JE.
        helper = s.effects[f'ffpa_ensure_midye_{tag}_journal_v2']
        limit = one(one(helper, 'if'), 'limit')
        assert not s.cond(limit)
        c['journals'].clear()
        c['has_inactive_journal_entry'] = name
        s.run(ensure)
        assert not c['journals']
        del c['has_inactive_journal_entry']
        s.run(ensure)
        assert c['journals'] == {name} and not c['modifiers']

        regions = [one(one(branch, 'limit'), 'owns_entire_state_region') for branch in fields(s.values[count], 'if')]
        assert len(regions) == len(set(regions)) == size == int(one(bars[bar], 'max_value'))
        if formations is not None:
            formation = formations[tag.upper()]
            assert set(regions) == set(one(formation, 'states'))
            assert float(one(formation, 'required_states_fraction')) == 0.7
        assert one(one(one(bars[bar], 'monthly_progress'), 'add'), 'value') == '0'
        initial = one(je, 'immediate')
        assert initial == one(one(je, 'on_monthly_pulse'), 'effect')
        assert initial == ['scope:journal_entry', '=', ['set_bar_progress', '=',
                           ['name', '=', bar, 'value', '=', 'root.' + count]]]
        complete, invalid = (journal_outcome(je, kind) for kind in ('complete', 'invalid'))
        assert all(not fields(outcome, 'effect') for outcome in (complete, invalid))
        for n in [*range(size + 1), 2, 0]:
            s.owned = set(regions[:n]) | {'STATE_NEW_YORK'}
            assert s.value('root.' + count, c) == n
            assert s.value(f'ffpa_pre_{old}_core_count_v2', c) == min(n, cap)
            assert not any(s.cond(one(o, 'trigger')) for o in (complete, invalid))
        c['journals'].clear()
        for formed in ('TUR', 'GRE', 'BYZ'):
            c['country_definition'] = 'cd:' + formed
            assert not s.cond(one(monthly, 'trigger'))
            assert s.cond(one(complete, 'trigger')) == (formed == tag.upper())
            assert s.cond(one(invalid, 'trigger')) == (formed != tag.upper())
            s.run(ensure)
            assert not c['journals'] and not c['modifiers'] and s.events == ['ffpa_tur_flavor.100']


def check_precursors(eastern_events, events, firefall):
    check_midye(events['ffpa_tur_flavor.100'], firefall)
    tags = ('ZZZEASTERNTHRACEWOOD', 'ZZZDIYARBAKIRCITY', 'ZZZATTICAPORT',
            'ZZZTHESSALIAWOOD', 'ZZZWESTERNTHRACECITY', 'TUR', 'GRE', 'BYZ')
    for tag, choice in product(tags, (0, 1, 2)):
        s = country(tag)
        if choice:
            s.country['variables']['ffpa_pre_midye_choice_v2'] = choice
        anatolian = s.cond(s.triggers['ffpa_pre_anatolian_eligible_v2'])
        aegean = s.cond(s.triggers['ffpa_pre_aegean_eligible_v2'])
        assert anatolian == (tag == tags[1]) and aegean == (tag in tags[2:5])
        east = anatolian or s.cond(s.triggers['ffpa_pre_midye_tur_selected_v2'])
        west = aegean or s.cond(s.triggers['ffpa_pre_midye_gre_selected_v2'])
        assert east == (tag == tags[1] or tag == tags[0] and choice == 1)
        assert west == (tag in tags[2:5] or tag == tags[0] and choice == 2)
        assert not (east and west)
    journals = read('journal_entries', 'ffpa_eastern_mediterranean_precursors')
    for tag in tags[1:5]:
        s = country(tag)
        route, stage = ('anatolian', 'ffpa_tur_flavor.101') if tag == tags[1] else ('aegean', 'ffpa_flavor.67')
        name = f'je_ffpa_pre_{route}_unification_v2'
        s.run('ffpa_ensure_eastern_precursors_v2')
        assert s.country['journals'] == {name}
        assert set(s.country['modifiers']) == ({'ffpa_pre_highland_v2'} if tag == tags[1] else set())
        pulse = one(one(journals[name], 'on_monthly_pulse'), 'effect')
        stage_check = without(pulse, 'scope:journal_entry')
        s.owned = {'STATE_ANKARA', 'STATE_KARS'} if tag == tags[1] else {'STATE_ATTICA', 'STATE_CRETE'}
        s.run(stage_check)
        assert not s.events
        s.owned.add('STATE_ADANA' if tag == tags[1] else 'STATE_THESSALIA')
        s.run(stage_check)
        s.run(stage_check)
        assert s.events == [stage]
    for legacy, origin in product((False, True), (0, 1, 2)):
        s = country()
        if legacy:
            s.country['variables']['ffpa_tur_rebuild_anatolia_complete'] = 1
        s.country['variables']['ffpa_tur_founder_origin_v2'] = origin
        s.run('ffpa_handle_tur_formation_v2')
        assert s.events.count('ffpa_tur_flavor.102') == (0 if legacy else 1)
        before = list(s.events)
        s.run('ffpa_handle_tur_formation_v2')
        assert s.events == before
    assert one(events['ffpa_tur_flavor.102'], 'gui_window') == 'event_window_superevent_modern'
    assert len(fields(eastern_events['ffpa_flavor.67'], 'option')) == 2
    assert not any(fields(o, 'trigger') for o in fields(eastern_events['ffpa_flavor.2'], 'option'))
    assert 'je_ffpa_tur_charter_of_the_porte' in str(fields(eastern_events['ffpa_flavor.2'], 'option')[0])

    # Both event selection and old-save recovery must respect an inactive registration.
    je = 'je_ffpa_tur_second_foundation_of_ankara'
    ensure = 'ffpa_ensure_tur_ankara_journal_v1'
    assert ensure in str(fields(eastern_events['ffpa_flavor.2'], 'option')[1])
    c = country()
    assert ensure in str(c.effects['ffpa_ensure_tur_flavor_v1'])
    branch = one(c.effects[ensure], 'if')
    assert one(one(branch, 'add_journal_entry'), 'type') == je
    for route, done, status in product((1, 2, 3), (False, True), ('missing', 'inactive', 'active')):
        scope = c.scope(country_definition='cd:TUR', has_inactive_journal_entry=je if status == 'inactive' else '')
        scope['variables']['ffpa_tur_state_project_v1'] = route
        if done:
            scope['variables']['ffpa_tur_second_foundation_complete_v1'] = 1
        if status == 'active':
            scope['journals'].add(je)
        assert c.cond(one(branch, 'limit'), scope) == (route == 2 and not done and status == 'missing')


def check_constitutions(events):
    for event, route in [(23, 'republic'), (33, 'directorate')]:
        after = one(events[f'ffpa_tur_flavor.{event}'], 'after')
        identity = 'ffpa_apply_tur_route_interest_group_identity_v1'
        assert after[:3] == [identity, '=', 'yes']
        for settled in (False, True):
            s = country()
            s.effects[identity] = ['set_variable', '=', 'observed_identity']
            flag = f'ffpa_tur_{route}_capstone_scheduled_v1'
            variables = s.country['variables']
            variables[flag] = 1
            if settled:
                variables[f'ffpa_tur_{route}_settlement_choice_v1'] = 1
            s.run(after)
            assert variables['observed_identity'] == 1 and (flag not in variables) == settled

    groups = (
        (1, 'porte_charter', ('porte_central_charter', 'porte_vilayet_commonwealth',
                              'porte_palace_bureaucracy')),
        (2, 'republic_settlement', ('republic_assembly_settlement', 'republic_developmental_settlement',
                                    'republic_guardian_settlement')),
        (3, 'directorate_settlement', ('directorate_etatist_settlement',
                                      'directorate_mixed_planning_settlement',
                                      'directorate_local_compacts_settlement')),
    )
    for route, choice, names in groups:
        for number, name in enumerate(names, 1):
            s = country()
            s.country['variables']['ffpa_tur_state_project_v1'] = route
            s.country['variables']['ffpa_tur_porte_fundamental_law_choice_v1'] = 1
            old, new = 'ffpa_tur_' + name + '_v1', 'ffpa_tur_' + name + '_v2'
            s.country['modifiers'][old] = (float('inf'), 1)
            s.run('ffpa_migrate_tur_overhaul_v2')
            assert old not in s.country['modifiers']
            assert s.country['variables']['ffpa_tur_' + choice + '_choice_v1'] == number
            # Supply the three preceding decisions so the chosen capstone is included.
            route_name = ('porte', 'republic', 'directorate')[route - 1]
            for debate in (('fundamental_law', 'provincial_councils', 'waqf'),
                           ('assembly', 'education', 'civil_military'),
                           ('cadastre', 'combines', 'technical_corps'))[route - 1]:
                s.country['variables'][f'ffpa_tur_{route_name}_{debate}_choice_v1'] = 1
            s.run('ffpa_ensure_tur_overhaul_country_rewards_v2')
            combined = f'ffpa_cons_tur_{route_name}_constitution_11_v3'
            third = ('porte_waqf_autonomy', 'rep_civilian_supremacy', 'dir_central_corps')[route - 1]
            assert set(s.country['modifiers']) == {combined, f'ffpa_tur_{third}_v2', new}, s.country['modifiers']
            assert new in str(s.effects[f'ffpa_clear_tur_{route_name}_constitution_v3'])
            before = dict(s.country['modifiers'])
            s.run('ffpa_migrate_tur_overhaul_v2')
            assert s.country['modifiers'] == before and not s.events
            assert all('transition' not in key for key in before)
    s = country()
    rate = 'ffpa_tur_commonwealth_administration_rate_v2'
    for bureaucracy, legitimacy, choice in product((0, 250), (50, 75), (0, 1, 2, 3)):
        s.country.update(bureaucracy=bureaucracy, government_legitimacy=legitimacy)
        s.country['variables']['ffpa_tur_porte_charter_choice_v1'] = choice
        assert s.value(rate, s.country) == (1.5 if (bureaucracy >= 250 and legitimacy >= 75) or choice in (1, 3) else 1)
    for number in (10, 11, 12, 20, 21, 22, 30, 31, 32):
        for option in fields(events[f'ffpa_tur_flavor.{number}'], 'option'):
            guard = one(option, 'if')
            mods = fields(guard, 'add_modifier')
            assert any('transition_v2' in str(mod) for mod in mods)
            for mod in mods:
                name = one(mod, 'name')
                assert name.endswith(('_transition_v2', '_expenses_v2'))
                assert one(mod, 'years') == ('3' if name == 'ffpa_tur_rep_civilian_supremacy_transition_v2' else '6')
            route = {1: 'porte', 2: 'republic', 3: 'directorate'}[number // 10]
            assert one(one(guard, 'hidden_effect'), f'ffpa_sync_tur_{route}_constitution_v3') == 'yes'
            assert fields(guard, 'custom_tooltip')


def check_frontiers(events, roots):
    journals = read('journal_entries', 'ffpa_turkish_frontier_recovery')
    bars = read('scripted_progress_bars', 'ffpa_eastern_mediterranean_progress_bars')
    buttons = read('scripted_buttons', 'ffpa_turkish_frontier_buttons')
    modifiers = read('static_modifiers', STEM + '_modifiers')
    s = country()
    targets = {}
    for index, (slug, deadline) in enumerate(FRONTS.items()):
        prefix = 'ffpa_tur_front_' + slug
        journal = journals['je_' + prefix]
        assert not fields(journal, 'timeout')
        assert one(journal, 'scripted_button') in buttons
        bar = bars[one(journal, 'scripted_progress_bar')]
        assert one(bar, 'default_bad') == 'yes'
        assert one(bar, 'max_value') == str(deadline)
        owned = s.triggers[prefix + '_owned_v1']
        target = set(fields(owned, 'owns_entire_state_region'))
        assert target
        targets[slug] = target
        prerequisite = s.triggers[f'ffpa_tur_front_prereq_{slug}_satisfied_v2']
        s.country['variables'].clear()
        s.owned = set()
        assert not s.cond(prerequisite)
        s.owned = target
        assert s.cond(prerequisite)
        s.owned = set()
        s.country['variables'][prefix + '_complete_v1'] = 1
        assert s.cond(prerequisite)
        s.country['variables'].clear()
        failure = one(journal_outcome(journal, 'fail'), 'trigger')
        for months, war, play, complete in product((deadline-1, deadline), (False, True), (False, True), (False, True)):
            s.country['variables'][prefix + '_months_v2'] = months
            s.country['is_at_war'] = 'yes' if war else 'no'
            s.country['is_diplomatic_play_committed_participant'] = 'yes' if play else 'no'
            s.owned = target if complete else set()
            assert s.cond(failure) == (months == deadline and not war and not play and not complete)
        assert prefix + '_state_v2' in modifiers and prefix + '_country_v2' in modifiers
        result = events[f'ffpa_tur_flavor.{61 + index if index < 8 else 153 + index}']
        options = fields(result, 'option')
        assert len(options) >= 2 and all(prefix + '_result_pending_v2' in str(o) for o in options)
        assert all(prefix + '_result_pending_v2' in [v for k, v in walk_assignments(o) if k == 'remove_variable']
                   for o in options)
        assert not any(k == 'trigger_event' and one(v, 'id').startswith('ffpa_tur_flavor.17')
                       for k, v in walk_assignments(result))
        assert len(fields(events[f'ffpa_tur_flavor.{170 + index}'], 'option')) == 4
        assert prefix + '_settlement_pending_v2' in str(events[f'ffpa_tur_flavor.{170 + index}'])
        for tier, rate in ((1, .0025), (2, .005), (3, .0075)):
            cost = prefix + f'_postwar_cost_{tier}_v2'
            s.country['variables'].clear()
            assert s.value(cost, s.country) == 52000000 * rate / 52
            s.country['variables'].update({
                'ffpa_tur_porte_charter_choice_v1': 1,
                'ffpa_tur_porte_provincial_councils_choice_v1': 1,
                prefix + '_settlement_choice_v2': 1,
            })
            assert abs(s.value(cost, s.country) - 52000000 * rate / 52 * .8 * .75) < 1e-8
    assert targets['caucasus_corridor'] == {'STATE_ARMENIA', 'STATE_AZERBAIJAN', 'STATE_GREATER_CAUCASUS'}
    assert targets['hejaz_red_sea'] == {'STATE_HEDJAZ', 'STATE_YEMEN'}
    slot = s.triggers['ffpa_tur_frontier_slot_available_v1']
    journal_keys = list(journals)
    for mask in range(1 << len(journal_keys)):
        s.country['journals'] = {key for i, key in enumerate(journal_keys) if mask & (1 << i)}
        assert s.cond(slot) == (len(s.country['journals']) < 2)
    for root in roots:
        available = set()
        for file in (root / 'map_data/state_regions').glob('*.txt'):
            available.update(definitions(file))
        assert set.union(*targets.values()) <= available, root
    # Exact route restrictions and the pre-owned prerequisite are checked using the source triggers.
    for route in (1, 2, 3):
        s = country()
        s.country['variables'].update(ffpa_tur_state_project_v1=route,
                                      ffpa_tur_porte_charter_choice_v1=1,
                                      ffpa_tur_republic_settlement_choice_v1=1,
                                      ffpa_tur_directorate_settlement_choice_v1=1)
        s.owned = targets['rumelia'] | targets['egypt'] | targets['levant']
        assert s.cond(s.triggers['ffpa_tur_front_caucasus_corridor_available_v1']) == (route == 3)
        assert s.cond(s.triggers['ffpa_tur_front_hejaz_red_sea_available_v1']) == (route == 1)



def check_front_funding(events):
    """Exercise the current single-window options independently of the dormant three-tier costs."""
    direct = {63, 64, 66, 68}
    paid = {61: 'a', 63: 'a', 64: 'a', 66: 'a', 68: 'a', 161: 'a', 162: 'b'}
    routes = {61: (2,), 63: (1, 3), 64: (1,), 66: (1, 3), 68: (1,), 161: (3,), 162: (1,)}
    governor = 'ffpa_tur_porte_provincial_councils_choice_v1'
    charter = 'ffpa_tur_porte_charter_choice_v1'
    tooltip = 'ffpa_tur_porte_direct_front_cost_v3_tt'
    factor = 'ffpa_tur_porte_direct_front_cost_factor_v3'
    s = country()
    for tag, route in [('GRE', 1), ('TUR', None), ('TUR', 2), ('TUR', 3)]:
        c = s.country = s.scope(country_definition='cd:' + tag)
        c['variables'].update({governor: 1, charter: 1})
        if route is not None:
            c['variables']['ffpa_tur_state_project_v1'] = route
        assert s.value(factor, c) == 1
    seen = set()
    # The fixture has no state instances. Keep country cleanup and the normal result guard.
    for slug in FRONTS:
        cleanup = f'ffpa_cleanup_tur_front_{slug}_predecessor_tracking_v1'
        s.effects[cleanup] = without(s.effects[cleanup], 'every_state_region')
    for number, slug in zip((*range(61, 69), 161, 162), FRONTS):
        event = events[f'ffpa_tur_flavor.{number}']
        prefix = 'ffpa_tur_front_' + slug
        bill = prefix + '_postwar_expenses_v2'
        pending = prefix + '_result_pending_v2'
        for option in fields(event, 'option'):
            name = one(option, 'name')
            charges = [v for k, v in walk_assignments(option) if k == 'add_modifier' and
                       isinstance(v, list) and one(v, 'name').endswith('_postwar_expenses_v2')]
            if name != f'ffpa_tur_flavor.{number}.{paid.get(number)}':
                assert not charges and tooltip not in str(option), name
                continue
            charge, = charges
            seen.add(number)
            assert one(charge, 'name') == bill and one(charge, 'years') == '5'
            scale = one(charge, 'multiplier')
            hints = [one(b, 'limit') for b in fields(one(option, 'if'), 'if')
                     if tooltip in fields(b, 'custom_tooltip')]
            for route in routes[number]:
                for gov, law, weekly in [(1, 1, 1500), (1, 2, 2000), (2, 1, 1875), (3, 3, 2500),
                                         (None, None, 2500), (None, 1, 1875), (1, None, 2000)]:
                    s.now = 0
                    c = s.country = s.scope(country_definition='cd:TUR', gdp=52000000, states=[])
                    v = c['variables']
                    v.update(ffpa_tur_state_project_v1=route, ffpa_tur_center_reform_complete_v2=1)
                    v[pending] = 1
                    if gov is not None:
                        v[governor] = gov
                    if law is not None:
                        v[charter] = law
                    expected = weekly if route == 1 and number in direct else 2500
                    # The event country alone sets both GDP and the two policy multipliers.
                    other = s.scope(country_definition='cd:TUR', gdp=1)
                    other['variables'].update({governor: 1, charter: 1, 'ffpa_tur_state_project_v1': 1})
                    for current in (c, s.scope(), other):
                        assert abs(s.value(scale, current) - expected) < 1e-8, (name, route, gov, law)
                    if number in direct:
                        assert abs(s.value(factor, c) * 2500 - expected) < 1e-8
                    assert len(hints) == int(number in direct)
                    assert any(s.cond(h) for h in hints) == (expected < 2500)
                    s.run(option)
                    expense = c['modifiers'][bill]
                    assert pending not in v and expense[0] == 60 and abs(expense[1] - expected) < 1e-8
                    if number in (63, 66):
                        assert c['modifiers'][prefix + '_staff_v3'] == (60, 1)
                    if number == 162:
                        assert ('ffpa_tur_vilayet_autonomy_bonus_v2' in c['modifiers']) == (law == 2)
                    # A stale window cannot reprice the running five-year expense.
                    c['gdp'] *= 2
                    s.tick(59)
                    s.run(option)
                    assert c['modifiers'][bill] == expense
                    s.tick()
                    assert bill not in c['modifiers']
    assert seen == set(paid)
    from validate_localization import parse as parse_loc
    for lang in ('english', 'simp_chinese'):
        loc = {}
        for stem in (STEM, 'ffpa_turkish_route_pillars', 'ffpa_eastern_mediterranean_cmf'):
            file = ROOT / 'localization' / lang / f'{stem}_l_{lang}.yml'
            loc.update(parse_loc(file.read_text(encoding='utf-8-sig'), lang))
        assert f"ROOT.GetCountry.MakeScope.ScriptValue('{factor}')|%0" in loc[tooltip]
        for number, policy, key, rates in [(11, governor, 'direct_vali', ('20%',)),
                                           (13, charter, 'central_charter', ('25%', '40%'))]:
            option = fields(events[f'ffpa_tur_flavor.{number}'], 'option')[0]
            writes = [v for k, v in walk_assignments(option) if k == 'set_variable' and
                      isinstance(v, list) and fields(v, 'name') == [policy]]
            assert len(writes) == 1 and one(writes[0], 'value') == '1'
            preview = f'ffpa_tur_porte_{key}_change_v3_tt'
            funding = f'ffpa_tur_porte_{key}_funding_v3_tt'
            assert ('custom_tooltip', preview) in walk_assignments(option)
            assert f'${funding}$' in loc[preview] and all(r in loc[funding] for r in rates)
            assert '$ffpa_tur_porte_direct_fronts_v3$' in loc[funding]
        assert '$ffpa_tur_porte_central_charter_funding_v3_tt$' in loc['ffpa_tur_porte_charter_cmf_body']
    print('PASS: ten front settlements, four Porte discounts, shared routes, local funds and five-year expiry.')


def walk_assignments(block):
    """Include native treaty's anonymous article lists."""
    if block and isinstance(block[0], list):
        for child in block:
            yield from walk_assignments(child)
        return
    for key, op, value in entries(block):
        yield key, value
        if isinstance(value, list):
            yield from walk_assignments(value)


def phase2_country(tag='TUR', factory=Country):
    s = country(tag, factory)
    for folder, catalog in (('scripted_triggers', s.triggers),
                            ('scripted_effects', s.effects),
                            ('script_values', s.values)):
        catalog.update(read(folder, 'ffpa_turkish_route_pillars'))
    s.values.update(read('script_values', 'ffpa_permanent_governance_values'))
    s.country.update(in_default='no', radical_fraction=.10, gold_reserves=100000,
                     has_technology_researched={'central_archives'},
                     has_law_or_variant=set(), country_rank=3)
    return s


def assert_icon(body, path):
    assert one(body, 'icon') == f'"{path}"' and (ROOT / path).is_file(), path


def check_optional_industry_choices(companies, restore):
    # Old saves and pending conference choices must not grant awards or require a synthetic choice.
    attainable = one(companies['company_ffpa_sumer_eti_combines'], 'attainable')
    congress = 'ffpa_tur_anatolian_plan_congress_choice_v1'
    assert ('var:' + congress, '?=', '1') in list(entries(one(phase2_country().triggers['ffpa_tur_sumer_charter_v2'], 'OR')))
    for stage, option in product((False, True), (None, 1, 2, 3)):
        c = phase2_country()
        if stage:
            c.country['variables']['ffpa_tur_landbridge_stage1_v2'] = 1
        if option is not None:
            c.country['variables'][congress] = option
        assert c.cond(attainable) == (stage or option == 1)
        assert c.country['variables'].get(congress) == option
    third = 'ffpa_tur_landbridge_stage3_choice_v2'
    for action in ('sync', 'ensure'):
        effects = phase2_country().effects
        effect = effects[f'ffpa_{action}_tur_landbridge_master_v3']
        if action == 'ensure':
            assert effect == ['ffpa_sync_tur_landbridge_master_v3', '=', 'yes']
            effect = effects[effect[0]]
        limits = [body for k, body in walk_assignments(effect) if k == 'limit' and 'var:' + third in body]
        assert sorted((op, v) for b in limits for k, op, v in entries(b) if k == 'var:' + third) == [('?=', '1'), ('?=', '2')]
        assert all(third in fields(b, 'has_variable') for b in limits)
    for stage, option in product((False, True), (None, 1, 2)):
        c = phase2_country()
        c.country['variables'].update(ffpa_tur_state_project_v1=3, ffpa_tur_landbridge_stage1_v2=1,
                                      ffpa_tur_landbridge_stage2_v2=1)
        assert 'ffpa_ensure_tur_landbridge_master_v3' in c.effects[restore]
        if stage:
            c.country['variables']['ffpa_tur_landbridge_stage3_v2'] = 1
        if option is not None:
            c.country['variables'][third] = option
        c.run(restore)
        c.run(restore)
        suffix = f'3_{option}' if stage and option else '2'
        assert set(c.country['modifiers']) == {f'ffpa_cons_tur_landbridge_master_{suffix}_v3'}
        assert c.country['variables'].get(third) == option


def check_route_pillars(events, game_root, firefall_root):
    """Installed assets and keys, direct bloc consent, terminal single award."""
    companies = read('company_types', 'ffpa_turkish_companies')
    goods = {}
    assert not (ROOT / 'common/prestige_goods/ffpa_turkish_prestige_goods.txt').exists()
    from validate_localization import parse as parse_loc
    expected = {
        'company_ffpa_sumer_eti_combines': ('sumer_eti', (
            ('generic_steel', 'steel', 'building_steel_mill'),
            ('generic_tools', 'tools', 'building_tooling_workshop'))),
        'company_ffpa_eurasian_corridor_power': ('eurasian_corridor', (
            ('oerlikon_engines', 'engines', 'building_motor_industry'),
            ('baku_oil', 'oil', 'building_oil_rig'))),
    }
    assert set(companies) == set(expected)
    industry = one(companies['company_ffpa_sumer_eti_combines'], 'building_types')
    assert 'building_alloys_plant' in industry and 'building_motor_industry' not in industry
    for lang in ('english', 'simp_chinese'):
        loc = ROOT / 'localization' / lang / f'ffpa_turkish_route_pillars_l_{lang}.yml'
        assert loc.read_bytes().startswith(bytes.fromhex('efbbbf'))
        keys = parse_loc(loc.read_text(encoding='utf-8-sig'), lang)
        assert not any(key.startswith('prestige_good_ffpa_') for key in keys)
        assert set(companies) | {c + '_desc' for c in companies} <= set(keys)
    if game_root:
        building_ids, modifier_ids = set(), set()
        for path in (game_root / 'common/prestige_goods').glob('*.txt'):
            goods.update(definitions(path, allow_duplicates=True))
        if firefall_root:
            for path in (firefall_root / 'common/buildings').glob('*.txt'):
                building_ids.update(definitions(path, allow_duplicates=True))
        for path in (game_root / 'common/buildings').glob('*.txt'):
            building_ids.update(definitions(path, allow_duplicates=True))
        for path in (game_root / 'common/modifier_type_definitions').glob('*.txt'):
            modifier_ids.update(definitions(path, allow_duplicates=True))
    for company, (logo, products) in expected.items():
        body = companies[company]
        assert one(body, 'possible_prestige_goods') == ['prestige_good_' + slug for slug, _, _ in products]
        assert one(one(body, 'potential'), 'country_definition') == 'cd:TUR'
        assert fields(one(body, 'attainable'), 'custom_tooltip') and 'hidden_trigger' not in str(body)
        assert fields(body, 'ai_construction_targets') and fields(body, 'prosperity_modifier')
        assert_icon(body, f'gfx/interface/icons/company_icons/ffpa_company_{logo}.dds')
        background = {'company_ffpa_sumer_eti_combines': 'heavy_assembly',
                      'company_ffpa_eurasian_corridor_power': 'electric_freight'}[company]
        path = f'gfx/interface/icons/company_icons/company_backgrounds/ffpa_bg_{background}.dds'
        assert one(body, 'background').strip('"') == path and (ROOT / path).is_file(), company
        buildings = set(one(body, 'building_types') + one(body, 'extension_building_types'))
        for slug, base, building in products:
            assert building in buildings
            if game_root:
                assert one(goods['prestige_good_' + slug], 'base_good') == base
        if game_root:
            assert buildings - building_ids <= (set() if firefall_root else {'building_alloys_plant'})
            assert all(k in modifier_ids for k, _, _ in entries(one(body, 'prosperity_modifier')))
    assert 'building_tooling_workshop' in one(companies['company_ffpa_sumer_eti_combines'], 'extension_building_types')
    assert 'building_motor_industry' in one(companies['company_ffpa_eurasian_corridor_power'], 'extension_building_types')
    assert 'building_oil_rig' in one(companies['company_ffpa_eurasian_corridor_power'], 'building_types')
    mods = read('static_modifiers', STEM + '_modifiers')
    legacy = mods['ffpa_tur_directorate_landbridge_legacy_v2']
    assert [one(legacy, key) for key in ('country_max_companies_add', 'country_company_throughput_bonus_add',
                                         'country_company_construction_efficiency_bonus_add')] == ['1','0.10','0.10']
    if game_root:
        for name, body in mods.items():
            if name.startswith(('ffpa_tur_reform_', 'ffpa_tur_dir_stage', 'ffpa_tur_pact_', 'ffpa_tur_ankara_pact_',
                                'ffpa_tur_directorate_landbridge_legacy', 'ffpa_tur_republic_golden_order',
                                'ffpa_tur_porte_two_seas_sovereign', 'ffpa_tur_straits_', 'ffpa_tur_federal_reunion_',
                                'ffpa_tur_modernization_', 'ffpa_tur_landbridge_')):
                for k, _, val in entries(body):
                    assert k == 'icon' or k in modifier_ids, (name, k)
                    if k == 'icon':
                        assert (game_root / val.strip('"')).exists(), val
    options = fields(events['ffpa_tur_flavor.115'], 'option')
    assert len(options) == 2
    identities = []
    for option in options:
        writes = list(walk_assignments(option))
        create = [v for k,v in writes if k == 'create_power_bloc']
        assert len(create) == 1
        identities.append(one(create[0], 'identity'))
        guarded = [b for k,b in writes if k == 'if' and fields(b,'create_power_bloc')]
        assert len(guarded) == 1
        limit = one(guarded[0], 'limit')
        assert one(limit,'is_power_bloc_leader') == one(limit,'is_in_power_bloc') == 'no'
        assert any(k=='can_leave_power_bloc' for k,v in writes)
        assert any(k=='has_dlc_feature' and v=='power_bloc_features' for k,v in writes)
        assert 'ffpa_tur_ankara_pact_bloc_modifier_v2' in str(option)
    assert identities == ['identity_military_treaty_organization','identity_trade_league']
    response = list(walk_assignments(events['ffpa_tur_flavor.118']))
    assert {value for key, value in response if key == 'article'} == {'state_transfer', 'trade_privilege', 'foreign_investment_rights'}
    assert {one(value, 'id') for key, value in response if key == 'trigger_event'} == {
        'ffpa_tur_flavor.' + str(number) for number in (123, 124, 125, 126)}
    s = phase2_country()
    advisers = read('scripted_buttons', 'ffpa_turkish_route_pillar_buttons')['ffpa_tur_pact_advisers_button_v2']
    contracts = [value for body in (events['ffpa_tur_flavor.117'], advisers, events['ffpa_tur_flavor.118'])
                 for key, value in walk_assignments(body) if key == 'create_treaty']
    assert len(contracts) == 6
    for contract in contracts:
        assert one(one(contract, 'binding_period'), 'years') == '10' and one(contract, 'is_draft') == 'no'
        articles = one(contract, 'articles_to_create')
        for kind in {one(article, 'article') for article in articles} - {'defensive_pact', 'state_transfer'}:
            directions = [(one(article, 'source_country'), one(article, 'target_country'))
                          for article in articles if one(article, 'article') == kind]
            assert len(directions) == 2 and directions[0] == directions[1][::-1] and directions[0][0] != directions[0][1]
    for slug in ('invest', 'transit', 'trade', 'defense', 'transfer_legal', 'joint_legal'):
        prefix = '' if slug.endswith('_legal') else 'can_'
        assert fields(s.triggers[f'ffpa_tur_pact_{prefix}{slug}_v2'], 'can_create_treaty')
    for key in ('balkans', 'black_sea', 'levant'):
        b = s.triggers[f'ffpa_tur_pact_{key}_ready_v2']
        assert any(k=='any_country' and ('count','>=','2') in list(entries(v)) for k,v in walk_assignments(b))
        assert any(k=='owns_entire_state_region' for k,v in walk_assignments(b))
    partner = dict(walk_assignments(s.triggers['ffpa_tur_pact_partner_v2']))
    assert {'is_in_same_power_bloc','is_subject_of','has_treaty_alliance_with',
            'has_treaty_defensive_pact_with','has_treaty_foreign_investment_rights_with','has_treaty_trade_privilege_with'} <= set(partner)
    assert partner['relations:root'] == '50'
    for route in (1,2,3):
        c = phase2_country()
        var = c.country['variables']
        var.update(ffpa_tur_state_project_v1=route, ffpa_tur_porte_charter_choice_v1=1,
                   ffpa_tur_republic_settlement_choice_v1=1, ffpa_tur_directorate_settlement_choice_v1=1,
                   ffpa_tur_ottoman_commonwealth_complete=1, ffpa_tur_pact_complete_v2=1,
                   ffpa_tur_landbridge_stage4_v2=1, ffpa_tur_landbridge_stage3_choice_v2=1)
        for slug in FRONTS:
            var[f'ffpa_tur_front_{slug}_complete_v1']=1
        for slug in ('civil_code','literacy','equality','defense','tax','republicanism'):
            var[f'ffpa_tur_reform_{slug}_complete_v2']=1
        event = {1:139,2:119,3:129}[route]
        c.run('ffpa_tur_check_route_terminal_v2')
        assert var['ffpa_tur_route_terminal_v2'] == route and c.events == [f'ffpa_tur_flavor.{event}']
        assert one(events[f'ffpa_tur_flavor.{event}'],'gui_window')=='event_window_superevent_modern'
        for next_route in (1,2,3):
            var['ffpa_tur_state_project_v1']=next_route
            c.run('ffpa_tur_check_route_terminal_v2')
        assert c.events == [f'ffpa_tur_flavor.{event}']
    restore = 'ffpa_tur_restore_route_pillar_rewards_v2'
    terminal = 'ffpa_tur_route_terminal_v2'
    effect = phase2_country().effects['ffpa_sync_tur_frontier_hegemony_v3']
    limits = [body for k, body in walk_assignments(effect) if k == 'limit' and 'var:' + terminal in body]
    # Both the full result and the partial slot must check the real terminal.
    assert sorted((op, v) for b in limits for k, op, v in entries(b) if k == 'var:' + terminal) == [
        ('?=', '1'), ('?=', '1'), ('?=', '2'), ('?=', '2')]
    assert all(terminal in fields(b, 'has_variable') for b in limits)
    rewards = {1: 'ffpa_tur_porte_two_seas_sovereign_v2',
               2: 'ffpa_cons_tur_frontier_hegemony_republic_12_v3',
               3: 'ffpa_cons_tur_landbridge_master_4_1_v3'}
    for route in (None, 1, 2, 3):
        c = phase2_country()
        if route is not None:
            c.country['variables'].update({terminal: route, 'ffpa_tur_state_project_v1': route})
        if route == 2:
            c.country['variables']['ffpa_tur_pact_complete_v2'] = 1
        if route == 3:
            c.country['variables'].update({f'ffpa_tur_landbridge_stage{i}_v2': 1 for i in range(1, 5)})
            c.country['variables']['ffpa_tur_landbridge_stage3_choice_v2'] = 1
        for _ in range(2):
            c.run('ffpa_ensure_tur_frontier_hegemony_v3')
            c.run(restore)
            assert set(c.country['modifiers']) == ({rewards[route]} if route else set())
            assert not c.events and c.country['variables'].get(terminal) == route
    check_optional_industry_choices(companies, restore)
    s = phase2_country()
    v = s.country['variables']
    s.country['journals'].add('je_ffpa_tur_republic_modernization_v2')
    s.country['has_law_or_variant'].add('law_type:law_total_separation')
    v.update(ffpa_tur_state_project_v1=2, ffpa_tur_republic_settlement_choice_v1=1,
             ffpa_tur_reform_civil_code_active_v2=1, ffpa_tur_reform_civil_code_months_v2=0)
    pulse = 'ffpa_tur_monthly_modernization_v2'
    for _ in range(8):
        s.run(pulse)
    assert s.events == ['ffpa_tur_flavor.181']
    s.run(pulse)
    assert v['ffpa_tur_reform_civil_code_months_v2'] == 8
    s.run(one(events[s.events[0]], 'immediate'))
    s.run(fields(events[s.events[0]], 'option')[1])
    before = v['ffpa_tur_reform_civil_code_months_v2']
    s.country['in_default'] = 'yes'
    s.run(pulse)
    assert v['ffpa_tur_reform_civil_code_months_v2'] == before
    s.country['in_default'] = 'no'
    for _ in range(18 - int(before)):
        s.run(pulse)
    assert s.events == ['ffpa_tur_flavor.181', 'ffpa_tur_flavor.110']
    s.run(one(events[s.events[-1]], 'option'))
    assert v['ffpa_tur_reform_civil_code_complete_v2'] == 1
    assert 'ffpa_tur_reform_civil_code_strain_v3' not in s.country['modifiers']
    s.run(pulse)
    assert s.events == ['ffpa_tur_flavor.181', 'ffpa_tur_flavor.110']
    print('PASS: two companies with four prestige goods, bilingual keys, industry/installed art and modifier fields, bloc leadership/DLC guards, three partner directions, timer pause, sovereign treaty response and three mutually exclusive route finales.')


def check_landbridge_clock(events):
    s = phase2_country(factory=TurJournalCountry)
    s.country['journals'].add('je_ffpa_tur_directorate_landbridge_v2')
    v = s.country['variables']
    v.update(ffpa_tur_state_project_v1=3, ffpa_tur_directorate_settlement_choice_v1=1,
             ffpa_tur_black_sea_lifeline_complete_v1=1, ffpa_tur_eastern_highlands_survey_complete_v1=1,
             ffpa_tur_cukurova_euphrates_works_complete_v1=1, ffpa_tur_gate_of_two_continents_complete=1,
             ffpa_tur_new_straits_convention_complete_v1=1, ffpa_tur_front_rumelia_complete_v1=1,
             ffpa_tur_front_mesopotamia_complete_v1=1, ffpa_tur_front_caucasus_corridor_complete_v1=1)
    s.country['companies'] = [s.scope(prosperity=100, is_company_type='company_type:company_ffpa_' + name)
                              for name in ('sumer_eti_combines', 'eurasian_corridor_power')]
    for building, levels in [('steel_mill', 10), ('motor_industry', 5), ('railway', 12)]:
        s.country[f'"country_has_building_type_levels(bt:building_{building})"'] = levels
    buttons = read('scripted_buttons', 'ffpa_turkish_route_pillar_buttons')
    pulse = 'ffpa_tur_monthly_landbridge_v3'
    works = 'ffpa_tur_landbridge_stage_works_v3'
    for i in range(1, 5):
        stage = f'ffpa_tur_landbridge_stage{i}'
        button = buttons[stage + '_button_v2']
        assert s.cond(one(button, 'possible')), stage
        s.run(one(button, 'effect'))
        assert works in s.country['modifiers'] and not s.cond(one(button, 'possible'))
        s.country['in_default'] = 'yes'
        s.run(pulse)
        assert v[stage + '_months_v3'] == 0
        s.country['in_default'] = 'no'
        for month in range(1, 13):
            assert stage + '_v2' not in v and v[stage + '_months_v3'] == month - 1
            s.run(pulse)
            if month == 6 and i in (2, 3):
                incident = f'ffpa_tur_flavor.{185 + i}'
                assert s.events[-1] == incident
                s.run(pulse)
                assert v[stage + '_months_v3'] == 6 and s.events.count(incident) == 1
                s.run(one(events[incident], 'immediate'))
                s.run(fields(events[incident], 'option')[0])
        assert stage + '_v2' in v and stage + '_active_v3' not in v and stage + '_months_v3' not in v
        assert works not in s.country['modifiers']
        if i == 3:
            assert s.events[-1] == 'ffpa_tur_flavor.121'
            assert not s.cond(one(buttons['ffpa_tur_landbridge_stage4_button_v2'], 'possible'))
            s.run(fields(events['ffpa_tur_flavor.121'], 'option')[0])
        suffix = str(i) if i < 3 else f'{i}_1'
        aggregate = f'ffpa_cons_tur_landbridge_master_{suffix}_v3'
        assert {k for k in s.country['modifiers'] if 'landbridge_master' in k} == {aggregate}
    print('PASS: four 12-month landbridge stages, default pauses, two midpoints and standards choice.')


def check_pillar_transitions(events):
    check_landbridge_clock(events)
    for slug, percent in [('tur_rebuild_anatolia', 20), ('gre_islands_and_mainland', 20)]:
        script = country()
        base = 'ffpa_' + slug
        script.country['gdp'] = 1000000
        assert script.value(base + '_progress', script.country) == 0
        script.country['variables'][base + '_start_gdp'] = 1000000
        assert abs(script.value(base + '_target', script.country) - (1000000 + 10000 * percent)) < .01
        for ratio, expected in [(-1, 0), (.5, 50), (1, 100), (2, 100)]:
            script.country['gdp'] = 1000000 + ratio * 10000 * percent
            assert abs(script.value(base + '_progress', script.country) - expected) < .01

    script = phase2_country()
    variables = script.country['variables']
    variables.update(ffpa_tur_state_project_v1=2, ffpa_tur_republic_settlement_choice_v1=1)
    for reform in ('civil_code', 'literacy', 'equality', 'defense', 'tax'):
        variables[f'ffpa_tur_reform_{reform}_complete_v2'] = 1
    script.country.update(government_legitimacy=50, bureaucracy=0)
    buttons = read('scripted_buttons', 'ffpa_turkish_route_pillar_buttons')
    button = buttons['ffpa_tur_reform_republicanism_button_v2']
    assert not script.cond(one(button, 'possible'))
    script.country['has_law_or_variant'] = {'law_type:law_presidential_republic', 'law_type:law_census_voting'}
    script.country['journals'].add('je_ffpa_tur_republic_modernization_v2')
    variables['ffpa_tur_republic_civil_military_choice_v1'] = 1
    assert not script.cond(one(button, 'possible'))
    script.country['government_legitimacy'] = 70
    assert script.cond(one(button, 'possible'))
    script.run(one(button, 'effect'))
    for _ in range(8):
        script.run('ffpa_tur_monthly_modernization_v2')
    assert script.events == ['ffpa_tur_flavor.186']
    script.run(one(events[script.events[0]], 'immediate'))
    script.run(fields(events[script.events[0]], 'option')[1])
    for _ in range(18 - int(variables['ffpa_tur_reform_republicanism_months_v2'])):
        script.run('ffpa_tur_monthly_modernization_v2')
    assert script.events == ['ffpa_tur_flavor.186', 'ffpa_tur_flavor.127']
    script.run(one(events[script.events[-1]], 'option'))
    assert script.value('ffpa_tur_modernization_count_v2', script.country) == 6
    assert set(k for k in script.country['modifiers'] if k.startswith('ffpa_cons_')) == {'ffpa_cons_tur_six_arrows_codex_63_v3'}
    assert 'ffpa_tur_reform_momentum_v2' not in script.country['modifiers']
    del variables['ffpa_tur_reform_republicanism_complete_v2']
    variables['ffpa_tur_modernization_complete_v2'] = 1
    for _ in range(2):
        script.run('ffpa_migrate_tur_projects_v3')
        assert script.value('ffpa_tur_modernization_count_v2', script.country) == 6
        assert script.events == ['ffpa_tur_flavor.186', 'ffpa_tur_flavor.127']

    script = phase2_country()
    script.country['variables'].update(ffpa_tur_state_project_v1=1, ffpa_tur_porte_charter_choice_v1=1,
                                       ffpa_tur_ottoman_commonwealth_complete=1)
    for region in ('rumelia', 'aegean_cyprus', 'levant', 'mesopotamia', 'egypt', 'ifriqiya', 'hejaz_red_sea'):
        script.owned.update(fields(script.triggers[f'ffpa_tur_front_{region}_owned_v1'], 'owns_entire_state_region'))
    script.owned.remove('STATE_YEMEN')
    script.run('ffpa_tur_check_route_terminal_v2')
    assert not script.events
    script.owned.add('STATE_YEMEN')
    script.run('ffpa_tur_check_route_terminal_v2')
    script.run('ffpa_tur_check_route_terminal_v2')
    assert script.events == ['ffpa_tur_flavor.139']

    for flag in ('ffpa_mesopotamian_waterworks_complete', 'ffpa_tur_front_caucasus_corridor_complete_v1'):
        script = phase2_country()
        script.country['variables'].update(ffpa_tur_anatolian_plan_congress_choice_v1=1, ffpa_tur_gate_of_two_continents_complete=1)
        script.run('ffpa_tur_check_charters_v2')
        assert script.events == ['ffpa_tur_flavor.120']
        script.country['variables'][flag] = 1
        script.run('ffpa_tur_check_charters_v2')
        script.country['variables'].update(ffpa_tur_landbridge_stage1_v2=1, ffpa_tur_landbridge_stage2_v2=1)
        script.run('ffpa_tur_check_charters_v2')
        assert script.events == ['ffpa_tur_flavor.120', 'ffpa_tur_flavor.122']
    for region, first in product(('cyprus', 'aleppo'), ('pact', 'front', 'external')):
        script = phase2_country()
        claim = 's:STATE_' + region.upper()
        expiry = f'ffpa_tur_pact_{region}_claim_expiry_v2'
        if first == 'external':
            script.claims.add(claim)
        if first == 'front':
            script.run(f'ffpa_add_tur_temporary_claim_{region}_v1')
        script.run(f'ffpa_tur_pact_claim_{region}_v2')
        if first != 'external':
            assert script.country['expiry'][expiry] == 60
        if first == 'pact':
            script.run(f'ffpa_add_tur_temporary_claim_{region}_v1')
        else:
            script.run(f'ffpa_cleanup_tur_temporary_claim_{region}_v1')
        assert claim in script.claims
        script.country['variables'].pop(expiry, None)
        script.run(f'ffpa_tur_pact_maintain_{region}_claim_v2')
        assert (claim in script.claims) == (first != 'front')
        script.run(f'ffpa_cleanup_tur_temporary_claim_{region}_v1')
        assert (claim in script.claims) == (first == 'external')
    for number in (1, 40, 41):
        body = events[f'ffpa_tur_flavor.{number}']
        lock = one(one(body, 'immediate'), 'set_variable')
        assert ['has_variable', '=', lock] in fields(one(body, 'trigger'), 'NOT')
    for slug, number in (('modernization', 130), ('pact', 131), ('landbridge', 132)):
        journals = read('journal_entries', 'ffpa_turkish_route_pillars')
        journal, = [body for body in journals.values() if f'ffpa_tur_{slug}_active_v2' in one(body, 'modifiers_while_active')]
        outcome = journal_outcome(journal, 'complete')
        assert fields(outcome, 'event_outcome_desc')
        script = phase2_country()
        script.run(one(outcome, 'effect'))
        assert script.events == [f'ffpa_tur_flavor.{number}']
        assert f'ffpa_tur_{slug}_legacy_v2' not in script.country['modifiers']
        group = {'modernization': 'six_arrows_codex', 'pact': 'frontier_hegemony', 'landbridge': 'landbridge_master'}[slug]
        action = 'ensure' if slug == 'landbridge' else 'sync'
        assert f'ffpa_{action}_tur_{group}_v3' in one(outcome, 'effect')
    print('PASS: GDP clamps, sixth reform and save migration, full-ownership Porte, charter deduplication, locks and three consolidated outcomes.')


def check_tier_refresh(effects):
    # The normal script interpreter tolerates removal of absent entries. The game logs it.
    class Held(dict):
        def pop(self, key, *fallback):
            assert key in self, ('absent modifier', key)
            return super().pop(key)

        def __setitem__(self, key, value):
            assert key not in self, ('unexpected reapplication', key)
            super().__setitem__(key, value)

    sim = phase2_country()
    sim.triggers.update(read('scripted_triggers', 'ffpa_permanent_governance_triggers'))
    country = sim.country
    country['modifiers'] = Held()
    city = sim.scope()
    city['modifiers'] = Held()
    tier = one(effects['ffpa_refresh_tur_supply_tier_modifier_v1'], 'capital')
    for reserve in (0, 14, 15, 39, 40, 79, 80, 100, 40, 0):
        country['variables']['ffpa_tur_capital_reserve_v1'] = reserve
        for _ in range(2):
            sim.run(effects['ffpa_tur_refresh_capital_country_tiers_v2'])
            sim.run(tier, city, country)
        level = 'secure' if reserve >= 80 else 'stable' if reserve >= 40 else 'rationed' if reserve >= 15 else 'crisis'
        assert set(city['modifiers']) == {f'ffpa_tur_capital_city_{level}_v2'}
        expected = ({'ffpa_tur_capital_supply_secure_v1'}
                    if reserve >= 80 else {'ffpa_tur_capital_supply_serviceable_v1'} if reserve >= 40 else set())
        assert set(country['modifiers']) == expected
    for _ in range(2):
        sim.run(effects['ffpa_tur_clear_capital_city_tiers_v2'], city, country)
    assert not city['modifiers']
    for terminal, stage, balance in product((None, 1, 2, 3), range(4),
                                            (9, 10, 11, 14, 15, 16, 34, 35, 65, 66, 84, 85, 86, 89, 90, 91)):
        if terminal is not None:
            country['variables']['ffpa_tur_route_terminal_v2'] = terminal
        country['variables'].update(ffpa_tur_center_reform_stage_v2=stage, ffpa_tur_register_balance_v1=balance)
        for _ in range(2):
            sim.run(effects['ffpa_refresh_tur_register_tier_modifier_v1'])
        low, high = (10, 90) if stage >= 2 or terminal == 2 else (15, 85)
        expected = ('ffpa_tur_center_local_crisis_v2' if balance < low else
                    'ffpa_tur_register_provincial_balance_v1' if balance < 35 else
                    'ffpa_tur_register_mediated_equilibrium_v1' if balance <= 65 else
                    'ffpa_tur_register_direct_admin_v1' if balance <= high else 'ffpa_tur_center_central_crisis_v2')
        assert set(country['modifiers']) == {expected}, (stage, balance)
    for _ in range(2):
        sim.run(effects['ffpa_clear_tur_register_tier_modifiers_v1'])
    assert not country['modifiers']


def check_governance_phase2(game_root):
    gov = 'ffpa_permanent_governance'
    journals = read('journal_entries', gov+'_journals')
    effects = read('scripted_effects', gov+'_effects')
    check_tier_refresh(effects)
    buttons = read('scripted_buttons', gov+'_buttons')
    values = read('script_values', gov+'_values')
    events = definitions(ROOT/'events/ffpa_turkish_permanent_governance_events.txt')
    reg = 'je_ffpa_tur_imperial_registers_v1'
    stage = 'ffpa_tur_center_reform_stage_v2'
    complete = 'ffpa_tur_center_reform_complete_v2'
    assert len(fields(values['ffpa_tur_center_target_v2'],'add'))==7
    charter = values['ffpa_tur_center_factor_charter_v2']
    choices = ('porte_charter', 'republic_settlement', 'directorate_settlement',
               'porte_provincial_councils', 'directorate_cadastre')
    comparisons = [(k, op) for branch in fields(charter, 'if')
                   for k, op, _ in entries(one(one(branch, 'limit'), 'OR'))]
    assert len(comparisons) == 9 and all(op == '?=' for _, op in comparisons)
    sim = phase2_country()
    for choices_set in product((None, 1, 2, 3), repeat=5):
        a, b, c, d, e = choices_set
        held = {f'ffpa_tur_{key}_choice_v1': value for key, value in zip(choices, choices_set) if value is not None}
        sim.country['variables'] = held.copy()
        expected = 8 * (a in (1, 3) or b == 3 or c == 1) + 6 * (d == 1 or e == 1)
        expected -= 8 * (a == 2 or d == 2 or c == 3)
        assert sim.calc(charter, sim.country) == expected and sim.country['variables'] == held
    for fraction, penalty in ((.1499, 0), (.15, -6), (.2499, -6), (.25, -14), (.3499, -14), (.35, -22)):
        s = phase2_country()
        s.country['radical_fraction'] = fraction
        s.country['variables'].update(ffpa_tur_register_balance_v1=50, ffpa_tur_center_incorporated_states_v2=12)
        assert s.calc(values['ffpa_tur_center_factor_radicals_v2'], s.country) == penalty
        assert s.cond(s.triggers['ffpa_tur_center_reform_stage2_ready_v2']) == (fraction < .25)
        s.run(effects['ffpa_tur_center_events_v2'])
        assert s.events == (['ffpa_tur_flavor.142'] if fraction >= .25 else [])
    scan = effects['ffpa_tur_scan_center_states_v2']
    assert sum(k=='every_scope_state' for k,v in walk_assignments(scan))==1
    assert {'tax_capacity','is_incorporated'} <= {k for k,v in walk_assignments(scan)}
    assert not any(k in ('every_scope_pop','every_scope_building','every_pop') for k,v in walk_assignments(scan))
    s = phase2_country()
    s.country['states'] = [s.scope(is_incorporated='yes',tax_capacity=5,tax_capacity_usage=10),
                           s.scope(is_incorporated='yes',tax_capacity=10,tax_capacity_usage=5),
                           s.scope(is_incorporated='no',tax_capacity=0,tax_capacity_usage=1)]
    s.run('ffpa_tur_scan_center_states_v2')
    v = s.country['variables']
    assert v['ffpa_tur_center_incorporated_states_v2']==2
    assert abs(v['ffpa_tur_center_tax_waste_fraction_v2']-1/3)<1e-8
    assert abs(v['ffpa_tur_center_unincorporated_fraction_v2']-1/3)<1e-8
    for route in (1,2,3):
        s = phase2_country()
        v=s.country['variables']
        v.update({stage:0,'ffpa_tur_state_project_v1':route,'ffpa_tur_register_balance_v1':50,
                  'ffpa_tur_center_tax_waste_fraction_v2':.05,'ffpa_tur_center_incorporated_states_v2':12,
                  'ffpa_tur_ottoman_commonwealth_complete':1,'ffpa_tur_pact_complete_v2':1,
                  'ffpa_tur_landbridge_stage2_v2':1})
        s.country['journals'].add(reg)
        for i in range(1,4):
            b=buttons[f'ffpa_tur_center_reform_stage{i}_button_v2']
            assert s.cond(one(b,'possible'))
            s.run(one(b,'effect'))
            for _ in range(11):
                s.run('ffpa_tur_monthly_center_reform_v2')
            assert v[stage]==i-1 and v['ffpa_tur_center_reform_months_v2']==11
            s.country['in_default']='yes'
            s.run('ffpa_tur_monthly_center_reform_v2')
            assert v[stage]==i-1
            s.country['in_default']='no'
            s.run('ffpa_tur_monthly_center_reform_v2')
            assert v[stage]==i
        assert s.events==['ffpa_tur_flavor.145']
        options=fields(events['ffpa_tur_flavor.145'],'option')
        eligible=[o for o in options if s.cond(one(o,'trigger'))]
        assert len(eligible)==2
        s.run(eligible[0])
        assert v[complete]==1 and s.cond(one(journal_outcome(journals[reg],'complete'),'trigger'))
        s.run('ffpa_tur_monthly_center_reform_v2')
        assert s.events==['ffpa_tur_flavor.145']
    # Test all actual cooldown/benefit branches, not old top-level only.
    actions=(('register_audit','register_audit',(30,)),('register_provincial_roll','register_provincial',(30,)),
             ('register_dual_ledgers','register_dual',(36,)),('capital_open_granaries','capital_granary',(24,)),
             ('capital_emergency_rationing','capital_ration',(30,)),('capital_purchase','capital_purchase',(24,30)))
    for action, lock, expected in actions:
        body=effects['ffpa_tur_'+action+'_v1']; pairs=list(walk_assignments(body))
        holds=[int(one(v,'months')) for k,v in pairs if k=='set_variable' and isinstance(v,list) and
               fields(v,'name')==['ffpa_tur_'+lock+'_cooldown_v1']]
        durations=[int(one(v,'months')) for k,v in pairs if k=='add_modifier' and isinstance(v,list) and fields(v,'months')]
        assert tuple(sorted(set(holds)))==expected,(action,holds)
        assert durations and min(holds)>max(durations),(action,holds,durations)
    for side, ids in [('center',(140,141,142,143)),('capital',(146,147,148))]:
        body=effects[f'ffpa_tur_{side}_events_v2']
        assert any(k=='set_variable' and isinstance(v,list) and fields(v,'months')==['48'] for k,v in walk_assignments(body))
        for n in ids:
            assert len(fields(events[f'ffpa_tur_flavor.{n}'],'option'))==2
    s=phase2_country()
    s.country['variables'].update(ffpa_tur_overhaul_migrated_v2=1,ffpa_tur_register_balance_v1=37,
                                  ffpa_tur_capital_reserve_v1=63,ffpa_tur_capital_granary_cooldown_v1=1)
    s.run('ffpa_tur_migrate_governance_v2')
    assert s.country['variables'][stage]==0
    assert s.country['variables']['ffpa_tur_register_balance_v1']==37
    assert s.country['variables']['ffpa_tur_capital_reserve_v1']==63
    before=dict(s.country['variables'])
    s.run('ffpa_tur_migrate_governance_v2')
    assert s.country['variables']==before and not s.events
    if game_root:
        keys=set()
        for path in (game_root/'common/modifier_type_definitions').glob('*.txt'):
            keys.update(definitions(path,allow_duplicates=True))
        for name,body in read('static_modifiers',gov+'_modifiers').items():
            if name.startswith('ffpa_tur_'):
                assert all(k=='icon' or k in keys for k,_,_ in entries(body)),name
    # Localization blacklist is deliberately scoped to TUR's own rows; T6–T8
    # owns the remaining shared prose audit.
    import re
    for path in (ROOT/'localization/simp_chinese').glob('*.yml'):
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            if line.startswith((' ffpa_tur_', ' je_ffpa_tur_', ' ig_trait_ffpa_tur_', ' ffpa_ottoman_')):
                assert not any(word in line for word in ('簿册','契约','地契')), (path,line)
                if re.match(r' (?:ffpa_tur_flavor\.\d+\.[a-e]|ffpa_tur_\w+_button_v[12]):',line):
                    assert '——' not in line, (path,line)
    print('PASS: seven-factor equilibrium, one cached state scan, three 12-month reform projects with default pause and six route options, cooldowns longer than rewards, two shared event cooldowns, old-save preservation and scoped text blacklist.')


def check_projects_and_identity(events, eastern_events, game_root):
    from validate_localization import parse as parse_loc

    projects = read('journal_entries', 'ffpa_turkish_reconstruction_programs')
    project_requirements = {
        'black_sea_lifeline': {
            'STATE_TRABZON': {'port': 4, 'railway': 3, 'power_plant': 2},
            'STATE_KASTAMONU': {'port': 2, 'railway': 2}},
        'eastern_highlands_survey': {
            'STATE_ERZURUM': {'railway': 3, 'power_plant': 2, 'government_administration': 3},
            'STATE_KARS': {'railway': 2, 'government_administration': 2}},
        'cukurova_euphrates_works': {
            'STATE_ADANA': {'railway': 3, 'power_plant': 2, 'food_industry': 3},
            'STATE_DIYARBAKIR': {'railway': 2, 'government_administration': 2}},
        'new_straits_convention': {
            'STATE_EASTERN_THRACE': {'port': 6, 'railway': 6, 'government_administration': 5,
                                     'naval_administration': 2, 'naval_fortification': 1}},
    }
    mods = read('static_modifiers', STEM + '_modifiers')
    new_keys = set()
    for slug, required in project_requirements.items():
        outcome = journal_outcome(projects['je_ffpa_tur_' + slug], 'complete')
        effect = one(outcome, 'effect')
        assert f'ffpa_tur_{slug}_complete_v1' in fields(effect, 'set_variable')
        states = {}
        for state in fields(one(outcome, 'trigger'), 'any_scope_state'):
            tag = one(state, 'state_region').removeprefix('s:')
            thresholds = {k: (op, value) for k, op, value in entries(state) if k in ('market_access', 'turmoil')}
            assert thresholds == {
                'market_access': ('>=', '0.95' if slug == 'new_straits_convention' else
                                  '0.80' if tag in ('STATE_ERZURUM', 'STATE_KARS', 'STATE_DIYARBAKIR') else '0.85'),
                'turmoil': ('<', '0.12' if slug == 'new_straits_convention' else '0.20')}
            states[tag] = {one(b, 'is_building_type').removeprefix('building_'):
                           int(next(v for k, _, v in entries(b) if k == 'level'))
                           for b in fields(state, 'any_scope_building')}
        assert states == required, (slug, states)
        if slug != 'new_straits_convention':
            assert one(one(effect, 'every_scope_state'), 'add_modifier') == f'ffpa_tur_{slug}_state_v1'
            new_keys.add(f'ffpa_tur_{slug}_state_v1')
    assert one(mods['ffpa_tur_black_sea_lifeline_state_v1'], 'state_trade_capacity_mult') == '0.2'
    assert one(mods['ffpa_tur_eastern_highlands_survey_state_v1'], 'state_pop_qualifications_mult') == '0.18'
    assert one(mods['ffpa_tur_cukurova_euphrates_works_state_v1'], 'building_group_bg_agriculture_throughput_add') == '0.2'
    gate = fields(eastern_events['ffpa_flavor.4'], 'option')
    assert len(gate) == 3 and not fields(gate[2], 'set_capital')
    assert one(one(gate[2], 'every_scope_state'), 'add_modifier') == 'ffpa_tur_straits_industrial_metropolis_v2'
    assert one(mods['ffpa_tur_straits_fortified_narrows_state_v2'], 'state_trade_capacity_mult') == '-0.05'
    assert one(mods['ffpa_tur_straits_fortified_narrows_country_v2'], 'ship_suffered_hull_damage_mult') == '-0.08'
    assert 'ffpa_tur_straits_fortified_narrows_state_v1' in mods
    new_keys.update(('ffpa_tur_straits_fortified_narrows_state_v2', 'ffpa_tur_straits_fortified_narrows_country_v2'))
    effects = read('scripted_effects', STEM + '_effects')
    ensure = effects['ffpa_ensure_tur_permanent_flavor_rewards_v1']
    assert 'ffpa_tur_straits_fortified_narrows_state_v2' in str(ensure)
    assert 'ffpa_tur_straits_fortified_narrows_state_v1' in str(effects['ffpa_clear_tur_straits_doctrines_state_v1'])
    country_branch = 'ffpa_ensure_tur_anatolia_straits_policy_v3'
    assert one(ensure, country_branch) == 'yes'
    s = country()
    s.country['variables']['ffpa_tur_straits_convention_choice_v1'] = 3
    s.run(country_branch)
    before = dict(s.country['modifiers'])
    s.run(country_branch)
    assert s.country['modifiers'] == before and set(before) == {'ffpa_tur_straits_fortified_narrows_country_v2'}

    shared = read('journal_entries', 'ffpa_imperial_regional_development')
    tur_shared = {'via_egnatia', 'danube_thrace_corridor', 'aegean_maritime_network', 'nile_works',
                  'ifriqiya_coastal_network', 'anatolian_trunk_lines', 'levant_trade_corridor',
                  'mesopotamian_waterworks', 'mauretanian_coastal_road', 'alexandria_sinai_axis'}
    for key, journal in shared.items():
        reward = one(journal_outcome(journal, 'complete'), 'effect')
        hooks = [b for b in fields(reward, 'if') if 'ffpa_check_tur_post_reconstruction_events_v1' in b]
        assert len(hooks) == (key.removeprefix('je_ffpa_') in tur_shared), key
        if hooks:
            assert one(hooks[0], 'limit') == ['country_definition', '=', 'cd:TUR']
    conference_mods = set()
    for n, region in [(50, 'rumelian'), (51, 'eastern'), (52, 'african')]:
        options = fields(events[f'ffpa_tur_flavor.{n}'], 'option')
        assert len(options) == 9
        for idx, opt in enumerate(options):
            s = country()
            for route in range(1, 4):
                s.country['variables']['ffpa_tur_state_project_v1'] = route
                assert s.cond(one(opt, 'trigger')) == (route == idx // 3 + 1)
            choice = f'ffpa_tur_{region}_settlement_model_v1'
            s.country['variables'][choice] = 1
            assert not s.cond(one(opt, 'trigger'))
            state_effect = one(opt, 'every_scope_state')
            assert all(m.startswith('ffpa_region_') for m in fields(one(one(state_effect, 'limit'), 'OR'), 'has_modifier'))
            reward = one(state_effect, 'add_modifier')
            name = one(reward, 'name')
            assert one(reward, 'years') == '15' and name.startswith(f'ffpa_tur_{region}_')
            assert name not in conference_mods and name in mods
            conference_mods.add(name)
            marker = one(one(state_effect, 'limit'), 'OR')
            state = s.scope()
            state['modifiers'][fields(marker, 'has_modifier')[0]] = (float('inf'), 1)
            unrelated = s.scope()
            s.country['states'] = [state, unrelated]
            s.run(['every_scope_state', '=', state_effect])
            assert name in state['modifiers'] and state['modifiers'][name][0] == s.now + 180
            assert name not in unrelated['modifiers'] and name not in s.country['modifiers']
            assert one(one(opt, 'set_variable'), 'value') == str(idx % 3 + 1)
        assert not any('ffpa_apply_tur_settlement_' in str(opt) for opt in options)
    assert len(conference_mods) == 27
    assert 'ffpa_tur_capital_reserve_v1' in str(fields(events['ffpa_tur_flavor.52'], 'option')[4])
    new_keys.update(conference_mods)

    for number, image in [(40, 'engineering_works'), (41, 'straits_passage')]:
        b = events[f'ffpa_tur_flavor.{number}']
        assert one(b, 'gui_window') == 'event_window_widescreen_classic'
        assert one(one(b, 'event_image'), 'texture').endswith(f'ffpa_scene_{image}_wide.dds"')
    gov_events = definitions(ROOT / 'events/ffpa_turkish_permanent_governance_events.txt')
    for ids, image, source in [
        ((21,), 'village_school_balanced', events),
        ((111, 182), 'village_school', events),
        ((1,), 'archive_registry_long', events),
        ((145,), 'archive_registry', gov_events),
        ((51,), 'waterworks_long', events),
        ((52,), 'port_and_trade_long', events),
        ((*range(77, 85), 165, 166), 'mandate_revoked', events),
    ]:
        for n in ids:
            path = one(one(source[f'ffpa_tur_flavor.{n}'], 'event_image'), 'texture').strip('"')
            assert path == f'gfx/event_pictures/ffpa/ffpa_scene_{image}_event.dds', n
            assert (ROOT / path).is_file(), n

    # Current unlocked landbridge milestone and completed decision must not overlap.
    sguis = read('scripted_guis', 'ffpa_turkish_route_pillars')
    for done in range(5):
        for choice in (False, True):
            s = phase2_country()
            s.country['variables'].update(ffpa_tur_state_project_v1=3, ffpa_tur_directorate_settlement_choice_v1=1)
            for i in range(1, done + 1):
                s.country['variables'][f'ffpa_tur_landbridge_stage{i}_v2'] = 1
            if choice:
                s.country['variables']['ffpa_tur_landbridge_stage3_choice_v2'] = 1
            if choice and done < 3 or done == 4 and not choice:
                continue
            for i in range(1, 5):
                active = one(sguis[f'ffpa_tur_landbridge_stage{i}_in_progress'], 'is_valid')
                complete = one(sguis[f'ffpa_tur_landbridge_stage{i}_v2_visible'], 'is_valid')
                assert not fields(sguis[f'ffpa_tur_landbridge_stage{i}_in_progress'], 'effect')
                finished = i <= done and (i != 3 or choice)
                current = i == (min(done+1, 3) if not choice else done+1)
                assert s.cond(complete) == finished
                assert s.cond(active) == current
    center = read('scripted_guis', 'ffpa_permanent_governance_cmf')
    for stage, active in product(range(4), (False, True)):
        s = country()
        s.country['variables']['ffpa_tur_center_reform_stage_v2'] = stage
        if active:
            s.country['variables']['ffpa_tur_center_reform_active_v2'] = 1
        for i in range(1, 4):
            for suffix, expected in [('in_progress', active and stage == i-1), ('complete', stage >= i)]:
                gui = center[f'ffpa_tur_center_reform_stage{i}_{suffix}']
                assert not fields(gui, 'effect')
                assert s.cond(one(gui, 'is_valid')) == expected

    names = read('dynamic_country_names', 'ffpa_turkish_dynamic_names')
    assert set(names) == {'REPLACE_OR_CREATE:TUR'}
    variants = fields(names['REPLACE_OR_CREATE:TUR'], 'dynamic_country_name')
    assert len(variants) == 9
    assert one(variants[0], 'name') == 'dyn_c_ottoman_empire'
    if game_root:
        baseline = definitions(game_root / 'common/dynamic_country_names/00_dynamic_country_names.txt')['TUR']
        original = one(baseline, 'dynamic_country_name')
        assert {k: v for k, _, v in entries(variants[0])} == {k: v for k, _, v in entries(original)}
        installed = set()
        for path in (game_root / 'common/modifier_type_definitions').glob('*.txt'):
            installed.update(definitions(path, allow_duplicates=True))
        for key in new_keys:
            assert all(k == 'icon' or k in installed for k, _, _ in entries(mods[key])), key

    loc = {}
    for lang in ('english', 'simp_chinese'):
        loc[lang] = {}
        for path in (ROOT / 'localization' / lang).glob('*.yml'):
            rows = parse_loc(path.read_text(encoding='utf-8-sig'), lang)
            assert not set(rows) & set(loc[lang]), path
            loc[lang].update(rows)
    for b in variants[1:]:
        assert one(b, 'is_main_tag_only') == 'yes' and int(one(b, 'priority')) > 0
        for key in (one(b, 'name'), one(b, 'adjective')):
            assert key in loc['english'] and key in loc['simp_chinese']
    culture_types = read('modifier_type_definitions', 'ffpa_cultural_acceptance_modifier_types')
    static = read('static_modifiers', 'ffpa_imperial_cultures')
    for culture in ('ffpa_ottoman', 'ffpa_rhomaic'):
        for kind, name in (('standard_of_living', f'state_{culture}_standard_of_living_add'),
                           ('cultural_acceptance', f'country_{culture}_cultural_acceptance_add'),
                           ('fervor_target', f'country_fervor_target_{culture}_add')):
            assert name in culture_types
            for sign in ('positive', 'negative'):
                assert one(static[f'{culture}_{kind}_modifier_{sign}'], name) == '1'
    parties = read('scripted_guis', 'ffpa_byzantium_party_names')
    assert len(parties) == 13
    for key, b in parties.items():
        effect = one(b, 'effect')
        assert one(one(effect, 'if'), 'limit') == ['country_definition', '=', 'cd:BYZ']
        tur, usa = fields(effect, 'else_if')
        for branch, tag in ((one(effect, 'if'), 'BYZ'), (tur, 'TUR'), (usa, 'USA')):
            assert one(branch, 'limit') == ['country_definition', '=', 'cd:' + tag]
            labels = [v for k, v in walk_assignments(branch) if k == 'custom_tooltip_no_bullet']
            assert labels and all(label.startswith('ffpa_party_' + tag.lower() + '_') for label in labels)
        assert one(one(effect, 'else'), 'custom_tooltip_no_bullet').endswith('_fallback')
        for name, value in walk_assignments(effect):
            if name == 'custom_tooltip_no_bullet':
                assert value in loc['english'] and value in loc['simp_chinese']
    assert set(loc['english']) == set(loc['simp_chinese'])
    print('PASS: four engineering requirements, 10 strict TUR project completion hooks, 27 distinct 15-year regional institutions, 3 reserve/straits choices, existing picture references, read-only stage states, 8 new dynamic names plus original, 13 shared party adapters.')


def check_tur_art(events):
    journals = read('journal_entries', 'ffpa_eastern_mediterranean_precursors')
    journals.update(read('journal_entries', 'ffpa_turkish_route_pillars'))
    for journal, icon in (
        ('je_ffpa_pre_anatolian_unification_v2', 'anatolian_precursor'),
        ('je_ffpa_tur_republic_modernization_v2', 'six_arrows_reform'),
        ('je_ffpa_tur_republic_regional_pact_v2', 'ankara_pact'),
        ('je_ffpa_tur_directorate_landbridge_v2', 'eurasian_bridge'),
    ):
        assert_icon(journals[journal], f'gfx/interface/icons/ffpa_icons/ffpa_icon_{icon}.dds')
    for n, slug in ((102, 'formation'), (119, 'republic_peace'),
                    (129, 'directorate_bridge'), (139, 'porte_sovereign')):
        b = events[f'ffpa_tur_flavor.{n}']
        path = f'gfx/event_pictures/ffpa/ffpa_milestone_tur_{slug}.dds'
        assert one(b, 'gui_window') == 'event_window_superevent_modern'
        assert one(one(b, 'event_image'), 'texture') == f'"{path}"' and (ROOT / path).is_file()
    gov_events = definitions(ROOT / 'events/ffpa_turkish_permanent_governance_events.txt')
    crops = json.loads((ROOT / 'tools/ffpa_art_crops.json').read_text(encoding='utf-8'))['scenes']
    for ids, image, source in [
        ((115, 117, 118), 'ankara_summit', events),
        ((161, 178), 'caucasus_pipeline', events),
        ((162, 179), 'red_sea_port', events),
        ((140, 141, 142, 143), 'center_provinces_hall', gov_events),
    ]:
        stem = f'gfx/event_pictures/ffpa/ffpa_scene_{image}'
        assert crops[f'ffpa_scene_{image}']['wide'] is False, image
        assert not (ROOT / (stem + '_wide.dds')).exists(), image
        assert (ROOT / (stem + '_event.dds')).is_file()
        for n in ids:
            b = source[f'ffpa_tur_flavor.{n}']
            assert not fields(b, 'gui_window'), n
            suffix = 'long_event' if n == 178 else 'event'
            assert suffix in crops[f'ffpa_scene_{image}'], n
            assert (ROOT / f'{stem}_{suffix}.dds').is_file(), n
            assert one(one(b, 'event_image'), 'texture') == f'"{stem}_{suffix}.dds"', n
    # USA has an approved set of temporary, installed assets. All other
    # runtime files, including every TUR file, retain the no-placeholder rule.
    approved = {'common/company_types/ffpa_usa_companies.txt': 3,
                'common/journal_entries/ffpa_usa_regional_works.txt': 8,
                'common/journal_entry_groups/ffpa_usa_regional_works_group.txt': 1,
                'common/prestige_goods/ffpa_usa_prestige_goods.txt': 5}
    for folder in ('common', 'events', 'gui', 'music'):
        for path in (ROOT / folder).rglob('*'):
            if path.suffix in ('.txt', '.gui'):
                text = path.read_text(encoding='utf-8-sig')
                if '# TODO(art)' in text:
                    assert text.count('# TODO(art)') == 1, path
                    assert len(definitions(path)) == approved[path.relative_to(ROOT).as_posix()], path
    print('PASS: four journal icons, four milestone pictures, four standard-window scenes without spare wide exports and 11 event references; no unregistered art placeholders. USA assets checked by check_usa_overhaul_v2.')


def check_tur_style_and_audio():
    import re
    from validate_localization import parse as parse_loc
    dedicated = {'ffpa_turkish_flavor', 'ffpa_turkish_route_pillars', 'ffpa_superevent_cues'}
    option_keys = {
        one(option, 'name')
        for path in (ROOT / 'events').glob('*.txt')
        for event, body in definitions(path).items()
        if event.startswith('ffpa_tur_flavor.') or event in ('ffpa_flavor.2', 'ffpa_flavor.3', 'ffpa_flavor.4')
        for option in fields(body, 'option')
    }
    count = 0
    for lang in ('english', 'simp_chinese'):
        for path in (ROOT / 'localization' / lang).glob('*.yml'):
            stem = path.name.removesuffix(f'_l_{lang}.yml')
            for key, value in parse_loc(path.read_text(encoding='utf-8-sig'), lang).items():
                tur = (stem in dedicated or
                       re.search(r'(?:^|_)(?:tur|turkish|ottoman|anatolian|ankara|porte)(?:_|\.|$)', key) or
                       key.startswith(('ffpa_pre_', 'ideology_ffpa_provincial_compact')) or
                       re.match(r'ffpa_flavor\.[234]\.\w+$', key))
                if not tur:
                    continue
                count += 1
                if lang == 'simp_chinese':
                    assert not re.search('核浩劫|铁血|殿堂|衙署|复归|大火|烈火|天火|地契|簿册|契约', value), (key, value)
                else:
                    assert not re.search(r'nuclear catastrophe|blood and iron|iron-blooded|from the ashes', value, re.I), (key, value)
                if key in option_keys:
                    assert '——' not in value and '—' not in value, (key, value)
    cues = {
        'ffpa_tur_flavor.102': 'ffpa_tur_cue_formation',
        'ffpa_tur_flavor.119': 'ffpa_tur_cue_republic_finale',
        'ffpa_tur_flavor.129': 'ffpa_tur_cue_directorate_finale',
        'ffpa_tur_flavor.139': 'ffpa_tur_cue_porte_finale',
        'formation.3': 'ffpa_byz_cue_formation',
        'ffpa_flavor.65': 'ffpa_byz_cue_renovatio',
    }
    music = ROOT / 'music'
    template = music / 'ffpa_superevent_cues.txt'
    assert set(music.rglob('*.txt')) == {template}, 'Only the consolidated cue definitions may remain'
    assert not (music / 'music_player_categories').exists()
    tracks = definitions(template)
    assert set(tracks) == set(cues.values()), tracks.keys()
    assert set(music.glob('*.ogg')) == {music / f'{cue}.ogg' for cue in cues.values()}
    for cue, track in tracks.items():
        assert one(track, 'music') == f'"file:/music/{cue}.ogg"', cue
        assert one(track, 'mood') == 'no', cue
        with (music / f'{cue}.ogg').open('rb') as ogg:
            assert ogg.read(4) == b'OggS', cue
            assert ogg.read(1), cue
    for lang in ('english', 'simp_chinese'):
        path = ROOT / 'localization' / lang / f'ffpa_superevent_cues_l_{lang}.yml'
        raw = path.read_bytes()
        assert raw.startswith(b'\xef\xbb\xbf'), path
        assert set(parse_loc(raw.decode('utf-8-sig'), lang)) == set(cues.values()), path
    hooks = []
    cue_pattern = r'\bplay_music_cue\s*=\s*"?(ffpa_(?:tur|byz)_\w+)'
    for path in (ROOT/'events').glob('*.txt'):
        content = path.read_text(encoding='utf-8-sig')
        active = '\n'.join(line.partition('#')[0] for line in content.splitlines())
        for block in re.split(r'(?m)^(?=[\w.]+\s*=\s*\{)', active):
            for cue in re.findall(cue_pattern, block):
                event = block.split('=', 1)[0].strip()
                body = definitions(path)[event]
                assert one(body, 'gui_window') == 'event_window_superevent_modern', event
                assert one(one(body, 'immediate'), 'play_music_cue') == cue, event
                hooks.append((event, cue))
    assert sorted(hooks) == sorted(cues.items()), hooks
    print(f'PASS: {count} TUR/cue bilingual rows scanned; zero prohibited terms or em-dashes in {len(option_keys)} event options, six active superevent cues with Ogg headers and matching immediate hooks, no music player category.')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--game-root', type=Path)
    ap.add_argument('--firefall-root', type=Path)
    args = ap.parse_args()
    events = definitions(ROOT / 'events/ffpa_turkish_flavor_events.txt')
    eastern_events = definitions(ROOT / 'events/ffpa_eastern_mediterranean_events.txt')
    check_precursors(eastern_events, events, args.firefall_root)
    check_constitutions(events)
    check_front_funding(events)
    check_frontiers(events, [p for p in (args.game_root, args.firefall_root) if p])
    print('PASS: five mutually exclusive precursors, formation protection, free route choice, 9 capstone migrations, 16 administration acceleration cases, substantive debate options, ten frontiers, 160 deadline cases, 1,024 slot combinations, regional prerequisites and 30 GDP-scaled settlement costs.')
    check_route_pillars(events, args.game_root, args.firefall_root)
    check_pillar_transitions(events)
    check_governance_phase2(args.game_root)
    check_projects_and_identity(events, eastern_events, args.game_root)
    check_tur_art(events)
    check_tur_style_and_audio()
    print('NOT TESTED: native JE activation/timing, actual state splits, law reactions, engine-persisted save data, company prestige production or event rendering.')


if __name__ == '__main__':
    main()
