"""Exercise the BYZ state transitions and audit optional installed database inputs."""
import argparse
from copy import deepcopy
from itertools import product
from pathlib import Path
import re

from check_byz_reform_notification import ReformScript
from check_cmf_presentation import entries
from check_north_america_preflight import ROOT, definitions, fields, journal_outcome, one
from check_usa_governance import without

REGIONS = dict(balkans=180, anatolia=144, oriens=144, aegyptus=120,
               africa=144, italia=180, spania=120)
EAST = 'ffpa_eastern_mediterranean'
GOV = 'ffpa_permanent_governance'
ROUTE = 'ffpa_byz_polity_route_v2'


def read(folder, stem):
    return definitions(ROOT / 'common' / folder / (stem + '.txt'))


class Country(ReformScript):
    def __init__(self, tag='BYZ'):
        super().__init__(tag)
        self.effects.update(read('scripted_effects', EAST + '_effects'))
        self.triggers.update(read('scripted_triggers', EAST + '_triggers'))
        self.triggers.update(read('scripted_triggers', GOV + '_triggers'))
        self.values.update(read('script_values', EAST + '_values'))
        self.claims = set()
        self.owned = set()

    def cond(self, block, c=None, p=None):
        for key, op, value in entries(block):
            if key in ('has_claim', 'owns_entire_state_region'):
                if value not in (self.claims if key == 'has_claim' else self.owned):
                    return False
            elif key in ('has_law_or_variant', 'has_technology_researched'):
                if value not in self.country.get(key, set()):
                    return False
            elif key.startswith('ig:'):
                if not self.cond(value, self.country[key], self.country):
                    return False
            elif key == 'calc_true_if':
                count = sum(self.cond([k, o, v], c, p) for k, o, v in entries(value) if k != 'amount')
                if count < int(next(v for k, o, v in entries(value) if k == "amount")):
                    return False
            elif key == 'any_scope_state' and 'count' in value:
                states = (self.country if c is None else c)['states']
                count = sum(self.cond(without(value, 'count'), state) for state in states)
                if count < int(next(v for k, o, v in entries(value) if k == 'count')):
                    return False
            elif key == 'any_political_movement':
                country = self.country if c is None else c
                if not any(self.cond(value, movement, country) for movement in country.get('movements', [])):
                    return False
            elif key == 'radical_fraction':
                assert op == '=' and isinstance(value, list)
                (field, comparison, threshold), = entries(value)
                assert field == 'value'
                if not super().cond([key, comparison, threshold], c, p):
                    return False
            elif not super().cond([key, op, value], c, p):
                return False
        return True

    def calc(self, block, c, p=None, result=0):
        normalized = []
        for key, op, value in entries(block):
            if key in ('every_scope_state', 'every_scope_building') and not fields(value, 'limit'):
                value = ['limit', '=', ['always', '=', 'yes'], *value]
            normalized.extend((key, op, value))
        return super().calc(normalized, c, p, result)

    def run(self, block, c=None, p=None):
        if isinstance(block, str):
            block = self.effects[block]
        # Keep if/else chains together for the existing interpreter.
        if block == ['set_state_type', '=', 'incorporated']:
            c['is_incorporated'] = 'yes'
        elif len(block) == 3 and block[0].startswith('s:STATE_'):
            command, _, target = block[2]
            assert target == 'ROOT' and command in ('add_claim', 'remove_claim')
            (self.claims.add if command == 'add_claim' else self.claims.discard)(block[0])
        elif any(k.startswith('s:STATE_') for k, _, _ in entries(block)):
            for key, op, value in entries(block):
                self.run([key, op, value], c, p)
        elif fields(block, 'root'):
            # A root-scope statement must not split subsequent if/else chains.
            pending = []
            for key, op, value in entries(block):
                if key == 'root':
                    if pending:
                        self.run(pending, c, p)
                        pending = []
                    self.run(value, self.country, c)
                else:
                    pending.extend((key, op, value))
            if pending:
                self.run(pending, c, p)
        else:
            super().run(block, c, p)


def formation_territory_and_names():
    s = Country()
    effect = s.effects['ffpa_ensure_byzantine_formation_effects']
    branch, = (item for item in fields(effect, 'if') if fields(item, 'every_scope_state'))
    loop = one(branch, 'every_scope_state')
    regions = fields(one(one(loop, 'limit'), 'OR'), 'state_region')
    assert len(set(regions)) == 12 and 's:STATE_ATTICA' in regions
    owned = [s.scope(state_region=r, is_incorporated='no') for r in regions]
    outside = s.scope(state_region='s:STATE_BAVARIA', is_incorporated='no')
    neighbor = Country('GRE')
    foreign = neighbor.scope(state_region='s:STATE_ATTICA', is_incorporated='no')
    neighbor.country['states'].append(foreign)
    s.country['states'] = owned + [outside]
    s.run(['if', '=', branch])
    assert all(state['is_incorporated'] == 'yes' for state in owned)
    assert outside['is_incorporated'] == foreign['is_incorporated'] == 'no'
    assert s.country['variables']['ffpa_byzantine_formation_incorporation_v2'] == 1

    names = fields(read('dynamic_country_names', 'ffpa_byzantium_dynamic_names')['REPLACE:BYZ'], 'dynamic_country_name')
    for monarchy, laws, expected in [
        ('yes', (), 'byzantine_empire'),
        ('no', ('law_parliamentary_republic',), 'eastern_roman_republic'),
        ('no', ('law_council_republic',), 'roman_peoples_commonwealth'),
        ('no', ('law_council_republic', 'law_anarchy'), 'free_roman_communes')]:
        s.country.update(country_has_monarchy_law=monarchy, has_law_or_variant={'law_type:' + law for law in laws})
        s.country['variables']['empire_of_the_hellenes_var'] = 1
        matching = []
        for name in names:
            actor, = (v for k, op, v in entries(one(name, 'trigger')) if k == 'scope:actor' and op == '?=')
            if s.cond(actor):
                matching.append((int(one(name, 'priority')), one(name, 'name')))
        assert max(matching)[1] == 'dyn_c_ffpa_' + expected
        if monarchy == 'yes':
            assert (1, 'dyn_c_empire_of_the_hellenes') in matching


def foundation_and_routes(events):
    formation_territory_and_names()
    old = read('journal_entries', '00_greek_nationalism')['je_greek_nationalism']
    assert all(one(one(old, key), 'always') == 'no'
               for key in ('possible', 'is_shown_in_lobby', 'is_shown_when_inactive'))
    assert one(one(journal_outcome(old, 'invalid'), 'trigger'), 'always') == 'yes'
    assert 'greece.' not in str(old)
    offer = events['ffpa_flavor.60']
    for index, option in enumerate(fields(offer, 'option'), 1):
        s = Country('GRE')
        s.country.update(is_subject='no')
        s.run(option)
        assert s.country['variables']['ffpa_gre_path_v1'] == index
        assert s.cond(s.triggers['ffpa_gre_has_roman_ambition_v2']) == (index == 2)
        s.run(fields(offer, 'option')[2-index])
        assert s.country['variables']['ffpa_gre_path_v1'] == index
    s = Country()
    legacy = s.effects['ffpa_ensure_eastern_mediterranean_v2']
    byz = next(v for v in fields(legacy, 'if') if 'ffpa_migrate_byz_restoration_predecessor_tracking_v1' in v)
    migration = next(v for v in fields(byz, 'if') if ROUTE in str(one(v, 'limit')))
    choices = fields(events['ffpa_flavor.6'], 'option')
    assert len(choices) == 3
    modifiers = ['ffpa_byz_route_' + x + '_v2' for x in
                 ('purple_patriarchate', 'senate_public_law', 'strategoi_themes')]
    for i, option in enumerate(choices, 1):
        s = Country()
        s.country['variables']['ffpa_byz_imperial_symphonia_global_ig_bridge_v1'] = 1
        s.country['variables']['ffpa_byz_imperial_symphonia_v1'] = 1
        s.run(option)
        for stale in choices:
            s.run(stale)
        assert s.country['variables'][ROUTE] == i
        assert set(s.country['modifiers']).intersection(modifiers) == {modifiers[i-1]}
        assert 'je_ffpa_byz_rhomaic_commonwealth_v2' in s.country['journals']
    for old_modifier, expected in [('ffpa_byz_church_and_crown', 1), ('ffpa_byz_civic_settlement', 2)]:
        s = Country()
        s.country['variables']['ffpa_byz_new_rome_complete'] = 1
        s.country['modifiers'][old_modifier] = (20, 1)
        s.run(['if', '=', migration]); s.run(['if', '=', migration])
        assert s.country['variables'][ROUTE] == expected and not s.events
        assert set(s.country['modifiers']) == {modifiers[expected-1]}


def journal_recovery(events):
    s = Country()
    new_rome = 'je_ffpa_byz_new_rome'
    complete = 'ffpa_byz_new_rome_complete'
    formation = 'ffpa_ensure_byzantine_formation_effects'
    monthly = 'ffpa_ensure_eastern_mediterranean_v2'
    governance = 'ffpa_ensure_permanent_governance_journals_v1'
    households = 'je_ffpa_byz_military_households_v1'

    hooks = read('on_actions', EAST + '_on_actions')
    for hook, wrapper, effect in (
        ('on_country_formed', 'ffpa_on_eastern_mediterranean_country_formed', formation),
        ('on_monthly_pulse_country', 'ffpa_monthly_ensure_byzantine_formation_effects', monthly),
    ):
        assert wrapper in one(hooks[hook], 'on_actions')
        assert any(s.cond(one(branch, 'limit'))
                   for branch in fields(one(hooks[wrapper], 'effect'), 'if') if effect in branch)
    assert any(s.cond(one(branch, 'limit'))
               for branch in fields(s.effects[monthly], 'if') if formation in branch)
    assert one(s.effects[monthly], governance) == 'yes'

    repair = [branch for branch in fields(s.effects[formation], 'if')
              if ['type', '=', new_rome] in fields(branch, 'add_journal_entry')]
    assert len(repair) == 1, 'Missing guarded New Rome journal repair'
    for (tag, migrated), finished, active in product(
        (('BYZ', False), ('BYZ', True), ('GRE', False)), (False, True), (False, True)
    ):
        s = Country(tag)
        if migrated:
            s.country['variables']['ffpa_byzantine_formation_effects_v1'] = 1
            s.country['variables']['ffpa_byzantine_formation_incorporation_v2'] = 1
        if finished:
            s.country['variables'][complete] = 1
        if active:
            s.country['journals'].add(new_rome)
        eligible = tag == 'BYZ' and not finished and not active
        expected = deepcopy(s.country)
        if eligible:
            expected['journals'].add(new_rome)
        assert s.cond(one(repair[0], 'limit')) == eligible
        for _ in range(2):
            s.run(['if', '=', repair[0]])
            assert not s.cond(one(repair[0], 'limit'))
            assert s.country == expected and not s.events

    s = Country()
    coronation = read('journal_entries', EAST + '_journal_entries')[new_rome]
    s.run(one(journal_outcome(coronation, 'complete'), 'effect'))
    assert complete in s.country['variables'] and not s.cond(one(repair[0], 'limit'))
    assert s.events == ['ffpa_flavor.6'] and s.country['journals'] == {'je_ffpa_byz_restore_new_rome'}

    options = {one(option, 'name'): option for option in fields(events['ffpa_flavor.39'], 'option')}
    possible = one(read('journal_entries', GOV + '_journals')[households], 'possible')
    for region in REGIONS:
        campaign = 'je_ffpa_byz_restore_' + region
        option = options['ffpa_byz_restoration_council_' + region + '_option']
        s = Country()
        available = s.triggers['ffpa_byz_' + region + '_restoration_campaign_available']
        s.country['variables'].update(dict.fromkeys(fields(available, 'has_variable'), 1))
        s.country['is_at_war'] = 'yes'
        s.run(option)
        assert not s.country['journals']
        s.country['is_at_war'] = 'no'
        s.run(option)
        assert s.country['journals'] == {campaign, households}, region

        # An old save after a short campaign has only its completion flag.
        s = Country()
        assert not s.cond(possible)
        s.country['variables'][f'ffpa_byz_{region}_restored_complete_v1'] = 1
        assert s.cond(possible), region
        s.run(options['ffpa_byz_restoration_council_cancel_option'])
        assert not s.country['journals']
        s.run(governance)
        assert s.country['journals'] == {households} and not s.events


def commonwealth():
    journal = read('journal_entries', EAST+'_journal_entries')['je_ffpa_byz_rhomaic_commonwealth_v2']
    pulse = one(one(journal, 'on_monthly_pulse'), 'effect')
    for axis in ('administration', 'civic', 'stability'):
        s = Country()
        s.country.update(bureaucracy=0, government_legitimacy=50, is_at_war='yes')
        s.country['variables'][ROUTE] = 3
        base = 'ffpa_byz_commonwealth_' + axis
        rate = base + '_rate_v2'
        assert s.value(rate, s.country) == 1
        s.country['variables'][ROUTE] = 2 if axis != 'stability' else 1
        s.country['government_legitimacy'] = 75
        assert s.value(rate, s.country) == 1.5
        base_condition = base + '_conditions'
        branch = next(v for v in fields(pulse, 'if') if base_condition in one(v, 'limit'))
        steps = list(entries(pulse))
        i = steps.index(('if', '=', branch))
        run = [item for step in steps[i:i+3] for item in step]
        assert [step[0] for step in steps[i:i+3]] == ['if', 'else', 'clamp_variable']
        s.country['variables'][base+'_v2'] = 0
        s.triggers[base_condition] = ['always', '=', 'yes']
        for _ in range(39):
            s.run(run)
        assert s.country['variables'][base+'_v2'] == 58.5
        s.run(run); s.run(run)
        assert s.country['variables'][base+'_v2'] == 60
        s.triggers[base_condition] = ['always', '=', 'no']
        s.run(run)
        assert s.country['variables'][base+'_v2'] == 59


def commonwealth_breakdowns():
    """Check native nonzero reasons and generated forecasts against the real rate."""
    from validate_localization import parse as parse_loc
    bars = read('scripted_progress_bars', EAST + '_progress_bars')
    forecast_values = read('script_values', 'ffpa_journal_forecasts')
    catalogs = {}
    for lang in ('english', 'simp_chinese'):
        folder = ROOT / 'localization' / lang
        catalogs[lang] = {}
        for stem in ('ffpa_eastern_mediterranean_cmf', 'ffpa_journal_forecasts'):
            catalogs[lang].update(parse_loc((folder / f'{stem}_l_{lang}.yml').read_text(encoding='utf-8-sig'), lang))
    for axis, route, first, second in (
        ('administration', 2, 'senate', 'capacity'),
        ('civic', 2, 'senate', 'multicultural'),
        ('stability', 1, 'purple', 'peace'),
    ):
        s = Country()
        s.values.update(forecast_values)
        base = 'ffpa_byz_commonwealth_' + axis
        bar = base + '_bar'
        contributions = []
        for i, (kind, _, body) in enumerate(entries(one(bars[bar], 'monthly_progress')), 1):
            if kind != 'progress_condition':
                continue
            op, change = next((op, val) for op, _, val in entries(body) if op in ('add', 'subtract'))
            label = one(change, 'desc')
            assert label.startswith(base + '_')
            delta = f'{bar}_delta_{i}'
            for catalog in catalogs.values():
                assert label in catalog
                for suffix, color in (('_pos', '#P '), ('_neg', '#N '), ('_off', '#grey ')):
                    text = catalog[delta + suffix]
                    assert f'${label}$' in text and color in text, (delta, suffix, text)
            contributions.append((one(body, 'limit'), label, float(one(change, 'value')) * (-1 if op == 'subtract' else 1), delta))
        assert len(contributions) == 7
        for factors in product((False, True), repeat=4):
            for i, met in enumerate(factors, 1):
                s.triggers[f'{base}_conditions_factor_{i}'] = ['always', '=', 'yes' if met else 'no']
            for primary, secondary in product((False, True), repeat=2):
                s.country['variables'][ROUTE] = route if primary else 3
                s.country.update(government_legitimacy=75 if primary or secondary else 50,
                                 bureaucracy=250 if secondary else 249, is_at_war='no',
                                 has_law_or_variant={'law_type:law_multicultural'} if secondary else set(),
                                 movements=[s.scope(political_movement_radicalism=64 if secondary else 65)])
                rate = s.value(base + '_rate_v2', s.country)
                assert rate == (1.5 if primary or secondary else 1)
                active = {}
                for guard, label, amount, delta in contributions:
                    actual = amount if s.cond(guard) else 0
                    assert s.value(delta, s.country) == actual
                    if actual:
                        active[label] = actual
                if all(factors):
                    expected = {base + '_advance': 1}
                    if primary or secondary:
                        expected[base + '_accelerate_' + (first if primary else second)] = 0.5
                else:
                    expected = {base + f'_blocked_{factors.index(False) + 1}': -1}
                assert active == expected, (axis, factors, primary, secondary, active)
                assert s.value(bar + '_monthly_total', s.country) == sum(active.values()) == (rate if all(factors) else -1)
    print('PASS: 192 commonwealth gate/acceleration cases; native reasons and generated forecast totals agree.')


def campaigns():
    journals = read('journal_entries', 'ffpa_byzantine_restoration_campaigns')
    buttons = read('scripted_buttons', 'ffpa_byzantine_restoration_buttons')
    s = Country()
    expected_core = set()
    for idx, (region, duration) in enumerate(REGIONS.items()):
        base = 'ffpa_byz_' + region
        journal_id = 'je_ffpa_byz_restore_' + region
        journal = journals[journal_id]
        s = Country()
        recovered = set(fields(s.triggers[base + '_recovered_v2'], 'owns_entire_state_region'))
        if idx < 2:
            expected_core.update('s:' + state for state in recovered)
        else:
            grant = base + '_grant_campaign_claims_v2'
            cleanup = base + '_release_campaign_claims_v2'
            arguments = fields(s.effects[grant], 'ffpa_byz_claim_campaign_region_v2')
            assert {one(args, 'STATE') for args in arguments} == recovered
            assert fields(s.effects[cleanup], 'ffpa_byz_release_campaign_region_v2') == arguments
            assert grant in one(journal, 'immediate')
            existing, conquered = sorted(recovered)[:2]
            s.claims.add('s:' + existing)
            s.run(grant); s.run(grant)
            s.owned.add(conquered)
            s.run(cleanup); s.run(cleanup)
            assert s.claims == {'s:' + existing, 's:' + conquered}
            assert not s.country['variables']
            for kind in ('complete', 'invalid', 'fail'):
                assert cleanup in one(journal_outcome(journal, kind), 'effect')
        button = buttons[one(journal, 'scripted_button')]
        dead = one(journal_outcome(journal, 'fail'), 'trigger')
        months = base + '_campaign_months_v2'
        assert not fields(journal, 'timeout') and months in str(one(journal, 'on_monthly_pulse'))
        bar = base + '_campaign_elapsed_bar'
        assert one(journal, 'scripted_progress_bar') == bar
        status = one(one(one(journal, 'status_desc'), 'first_valid'), 'triggered_desc')
        assert one(status, 'desc') == 'ffpa_byz_campaign_deferred_v2'
        for branch in ('immediate', 'on_monthly_pulse'):
            assert str(['set_bar_progress', '=', ['name', '=', bar, 'value', '=', 'root.var:' + months]]) in str(one(journal, branch))
        s.country['journals'].add(journal_id)
        for age, war, play in product((duration-1, duration), ('no', 'yes'), ('no', 'yes')):
            s.country['variables'][months] = age
            s.country.update(is_at_war=war, is_diplomatic_play_committed_participant=play)
            assert s.cond(dead) == (age == duration and war == play == 'no')
            assert s.cond(one(button, 'possible')) == (war == play == 'no')
        s.owned.update(recovered)
        assert s.cond(one(journal_outcome(journal, 'complete'), 'trigger'))
        assert not s.cond(dead) and not s.cond(one(button, 'possible'))
        reward = s.effects[base + '_restore_provinces_v2']
        states = one(reward, 'every_scope_state')
        assert {x[2:] for x in fields(one(one(states, 'limit'), 'OR'), 'state_region')} == recovered
        assert one(states, 'add_modifier') == base + '_restored_state_v2'
        assert one(reward, 'add_modifier') == base + '_restored_v2'
    core = s.effects['ffpa_grant_byzantine_core_claims_v3']
    actual = one(one(one(one(core, 'if'), 'every_state_region'), 'limit'), 'OR')
    assert set(fields(actual, 'this')) == expected_core
    formation = definitions(ROOT / 'events/ffpa_formation_overrides.txt')['formation.3']
    assert 'ffpa_grant_byzantine_core_claims_v3' in one(formation, 'option')
    for flags in product((False, True), repeat=7):
        s = Country()
        for region, flag in zip(REGIONS, flags):
            if flag:
                s.country['variables'][f'ffpa_byz_{region}_restored_complete_v1'] = 1
        s.run('ffpa_byz_check_renovatio_v2'); s.run('ffpa_byz_check_renovatio_v2')
        assert s.events == (['ffpa_flavor.65'] if all(flags) else [])


def governance():
    s = Country()
    # Ignore unincorporated conquests, weight remaining states by current population.
    for incorporated, population, sol in [('yes', 100, 24), ('yes', 300, 20), ('no', 4000, 5)]:
        s.country['states'].append(s.scope(is_incorporated=incorporated, state_population=population,
                                          average_sol=sol, market_access=.95, has_famine='no', turmoil=.05))
    s.run('ffpa_scan_byz_public_polity_states_v1')
    variables = s.country['variables']
    assert variables['ffpa_byz_public_incorporated_sol_v2'] == 21
    assert variables['ffpa_byz_public_sol_baseline_v1'] == 18
    values = read('script_values', GOV + '_values')
    s.values.update(values)
    gates = ['ffpa_byz_military_register_reform_ready_v1', 'ffpa_byz_land_tenure_ready_v2',
             'ffpa_byz_general_staff_ready_v2']
    for n, key in enumerate(gates, 1):
        assert f'ffpa_byz_restored_at_least_{n}_v2' in str(s.triggers[key])
        count = one(s.triggers[f'ffpa_byz_restored_at_least_{n}_v2'], 'calc_true_if')
        assert next(entries(count)) == ('amount', '>=', str(n))
        assert {one(tip, 'has_variable') for tip in fields(count, 'custom_tooltip')} == {f'ffpa_byz_{r}_restored_complete_v1' for r in REGIONS}
    assert 'trench_works' in s.triggers[gates[2]]
    assert 'ffpa_byz_armament_levels_v2' in str(s.triggers[gates[2]])
    s.country['journals'].add('je_ffpa_byz_public_polity_v1')
    buttons = read('scripted_buttons', GOV + '_buttons')
    for axis, action in [('law','new_decree'), ('welfare','benefaction'), ('recognition','representation')]:
        base = 'ffpa_byz_public_' + axis
        action = 'ffpa_byz_public_' + action
        pillar = s.effects['ffpa_monthly_byz_public_' + axis + '_pillar_v1']
        assert 'ffpa_byz_public_all_pillars_healthy_v1' not in str(pillar)
        repair = fields(pillar, 'else_if')[0]
        repair_check = fields(repair, 'if')[0]
        assert one(one(repair_check, 'limit'), base+'_healthy_v1') == 'yes'
        button = buttons[action+'_button_v1']
        for state, cooling, used in product(range(4), (False, True), (False, True)):
            variables[base+'_state_v1'] = state
            for key, present in [(base+'_button_cooldown_v1',cooling), (base+'_emergency_used_v1',used)]:
                if present:
                    variables[key] = 1
                else:
                    variables.pop(key,None)
            assert s.cond(one(button,'possible')) == (state < 3 and (not cooling or state == 2 and not used))
        assert base+'_proactive_v2' in str(s.effects[action+'_v1'])
        cooldown = [b for b in fields(s.effects[action+'_v1'], 'set_variable') if one(b, 'name') == base+'_button_cooldown_v1']
        assert len(cooldown) == 1 and one(cooldown[0], 'months') == '24'
        proactive = fields(one(s.effects[action+'_v1'], 'if'), 'add_modifier')[0]
        assert one(proactive, 'months') == '12'
        display_country = s.scope()
        for route, state, elapsed in product((1, 2, 3), range(4), (0, 3, 6, 11)):
            display_country['variables'].update({ROUTE: route, base+'_state_v1': state,
                              base+'_deterioration_v1': elapsed, base+'_repair_months_v1': min(elapsed, 6)})
            limit = 15 if axis == 'law' and route == 1 else 12
            expected = (100, 100 * (limit-elapsed) / limit, 0, 100 * min(elapsed, 6) / 6)[state]
            assert abs(s.value(base+'_solidity', display_country) - expected) < 1e-8
        # Compare the bar's predicted percentage change to an actual one-month pillar transition.
        forecast = one(read('scripted_progress_bars', GOV+'_progress_bars')[base+'_pillar_bar_v1'], 'monthly_progress')
        model = Country()
        model.values.update(values)
        for condition in tuple(model.triggers):
            if condition.startswith(base+'_healthy_v1_factor_'):
                model.triggers[condition] = ['always', '=', 'yes']
        # An inactive entry can be evaluated for a country without a cached scan.
        if axis in ('welfare', 'recognition'):
            empty = model.scope()
            empty['variables'][base+'_state_v1'] = 3
            assert model.calc(forecast, empty) == 0
            assert not model.value('ffpa_byz_polity_route_v2_display', empty)
            assert not model.value('ffpa_byz_military_reform_stage_v1_display', empty)
            assert not model.value('ffpa_byz_western_cadastre_choice_v2_display', empty)
        for state, route, health, protected in product(range(4), (1, 2), range(4), (True, False)):
            for suffix, enabled in (('healthy', health == 0), ('two_or_more_bad', health >= 2), ('all_bad', health == 3)):
                model.triggers[base+'_'+suffix+'_v1'] = ['always', '=', 'yes' if enabled else 'no']
            c = model.scope()
            c['variables'].update(variables)  # Reuse the actual incorporated-state scan above.
            c['variables'].update({ROUTE: route, base+'_state_v1': state,
                                   base+'_deterioration_v1': 11 if state == 1 else 0,
                                   base+'_repair_months_v1': 5 if state == 3 else 0})
            if protected:
                c['variables'][base+'_protection_v1'] = 1
            before = model.value(base+'_solidity', c)
            predicted = model.calc(forecast, c)
            model.run(pillar, c)
            assert abs(before + predicted - model.value(base+'_solidity', c)) < 1e-8

    for action, cooldown, months in (
        ('byz_dynatoi_court_audit', 'byz_dynatoi_audit', 24),
        ('byz_dynatoi_village_redemption', 'byz_dynatoi_redemption', 24),
        ('byz_dynatoi_allelengyon', 'byz_dynatoi_allelengyon', 36),
    ):
        setters = fields(s.effects['ffpa_'+action+'_v1'], 'set_variable')
        lock = [b for b in setters if fields(b, 'name') == ['ffpa_'+cooldown+'_cooldown_v1']]
        assert len(lock) == 1 and one(lock[0], 'months') == str(months)
    # Each hard gate is tested through the shared trigger used by its button.
    s.country.update(government_legitimacy=60, bureaucracy=0, in_default='no', is_not_in_civil_war='yes',
                     enacting_any_law='no', gold_reserves=1, army_size=60, has_law_or_variant=set(),
                     has_technology_researched={'military_drill','enlistment_offices','trench_works'})
    s.country['ig:ig_landowners'] = s.scope(is_powerful='no')
    s.country['journals'].add('je_ffpa_byz_military_households_v1')
    s.country['states'] = [s.scope(is_incorporated='yes', buildings=[]) for _ in range(15)]
    s.triggers['ffpa_has_no_insurrectionary_movement'] = ['always', '=', 'yes']
    stage = 'ffpa_byz_military_reform_stage_v1'
    pressure = 'ffpa_byz_dynatoi_pressure_v1'
    variables.update({stage: 0, pressure: 44})
    assert s.cond(s.triggers[gates[0]])
    s.country['army_size'] = 59
    assert not s.cond(s.triggers[gates[0]])
    variables[stage] = 1
    assert s.cond(s.triggers[gates[1]])
    variables[pressure] = 60
    assert not s.cond(s.triggers[gates[1]])
    variables.update({stage: 2, pressure: 44})
    for region in ('balkans', 'anatolia', 'oriens'):
        variables[f'ffpa_byz_{region}_restored_complete_v1'] = 1
    s.country['army_size'] = 120
    assert s.cond(s.triggers[gates[2]])
    s.country['army_size'] = 119
    assert not s.cond(s.triggers[gates[2]])
    for state, level in zip(s.country['states'], (8, 7)):
        state['buildings'] = [s.scope(is_building_type='building_artillery_foundry', level=level)]
    assert s.cond(s.triggers[gates[2]])
    variables[pressure] = 45
    assert not s.cond(s.triggers[gates[2]])
    journal = read('journal_entries', GOV + '_journals')['je_ffpa_byz_military_households_v1']
    assert one(one(one(journal_outcome(journal, 'complete'), 'trigger'), 'custom_tooltip'), 'has_variable') == 'ffpa_byz_military_reform_complete_v2'


def western_and_construction():
    s = Country()
    west = 'ffpa_is_byzantine_western_integration_state'
    for key, n in [('ffpa_byz_western_investment_ready_v2',5),('ffpa_western_tax_settlement_ready',8),
                   ('ffpa_western_civic_extension_ready',3)]:
        tr = s.triggers[key]
        part = one(tr,'OR') if fields(tr,'OR') else tr
        state = one(part,'any_scope_state')
        assert list(entries(state)) == [('count','>=',str(n)),(west,'=','yes')]
    assert 'cu:ffpa_rhomaic' in s.triggers['ffpa_western_civic_extension_ready']
    assert set(fields(one(s.triggers['ffpa_byz_western_representation_ready_v2'],'OR'),'has_variable')) == {
        'ffpa_byz_italia_restored_complete_v1','ffpa_byz_africa_restored_complete_v1'}
    mods = read('static_modifiers', EAST+'_modifiers')
    projects = read('journal_entries','ffpa_imperial_regional_development')
    assert len(projects) == 15
    for k, journal in projects.items():
        outcome = journal_outcome(journal,'complete')
        conditions = fields(one(outcome,'trigger'),'any_scope_state')
        feeder = [state for state in conditions if ('market_access','>=','0.85') in list(entries(state))
                  and ('turmoil','<','0.20') in list(entries(state)) and len(fields(state,'any_scope_building')) == 1]
        assert len(feeder) >= len(conditions)-1 and feeder
        reward = one(outcome,'effect')
        assert one(reward,'set_variable') == k.removeprefix('je_')+'_complete'
        mod = one(one(reward,'every_scope_state'),'add_modifier')
        assert len(list(entries(mods[mod]))) >= 4
    assert one(mods['ffpa_region_via_egnatia'],'state_market_access_price_impact') == '0.05'
    assert one(mods['ffpa_region_adriatic_arsenals'],'building_naval_administration_throughput_add') == '0.15'


def installed_types(roots):
    # Later files at the same relative path replace earlier sources before key overrides.
    def keys(folder):
        merged = {}
        for root in roots:
            assert (root/'common').exists(), root
            for f in (root/'common'/folder).rglob('*.txt'):
                merged[f.relative_to(root)] = f
        return {k for f in merged.values() for k in re.findall(
            r'^(?:(?:REPLACE|INJECT|REPLACE_OR_CREATE):)?([\w-]+)\s*=\s*\{',
            f.read_text(encoding='utf-8-sig'), re.M)}
    types = keys('modifier_type_definitions')
    mods = {**read('static_modifiers', EAST+'_modifiers'), **read('static_modifiers', GOV+'_modifiers')}
    checked = {k for name, block in mods.items() if name.startswith(('ffpa_region_', 'ffpa_byz_', 'ffpa_gre_modern'))
               for k, _, _ in entries(block) if k != 'icon' and (name.endswith('_v2') or
               name.startswith(('ffpa_region_', 'ffpa_byz_dynatoi_tier', 'ffpa_gre_modern', 'ffpa_byz_renovatio'))
               or name.endswith('_intact_v1'))}
    assert not checked-types, sorted(checked-types)
    assert {'military_drill','enlistment_offices','trench_works','general_staff'} <= keys('technology/technologies')
    assert {'building_arms_industry','building_munition_plant','building_artillery_foundry'} <= keys('buildings')
    print(f'PASS: {len(checked)} installed modifier types, four military technologies and three armament buildings.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-root', type=Path)
    parser.add_argument('--upstream', type=Path, action='append', default=[])
    args = parser.parse_args()
    events = definitions(ROOT / 'events/ffpa_eastern_mediterranean_events.txt')
    foundation_and_routes(events)
    journal_recovery(events)
    commonwealth()
    commonwealth_breakdowns()
    campaigns()
    governance()
    western_and_construction()
    if args.game_root:
        installed_types([args.game_root, *args.upstream, ROOT])
    print('PASS: Greek choices, legacy routes, journal recovery, seven campaigns, 128 victory combinations, reform gates, public pillars and 15 projects.')
