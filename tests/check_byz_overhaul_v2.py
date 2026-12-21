"""Exercise the BYZ state transitions and audit optional installed database inputs."""
import argparse
from copy import deepcopy
from decimal import Decimal
from itertools import product
from math import inf
from pathlib import Path
import re
from types import MappingProxyType

from check_byz_reform_notification import ReformScript
from script_support import ROOT, definitions, entries, fields, journal_outcome, one
from check_usa_governance import without

REGIONS = dict(balkans=180, anatolia=144, oriens=144, aegyptus=120,
               africa=144, italia=180, spania=120)
EAST = 'ffpa_eastern_mediterranean'
GOV = 'ffpa_permanent_governance'
ROUTE = 'ffpa_byz_polity_route_v2'
NEW_ROME = 'je_ffpa_byz_new_rome'
COMMONWEALTH = 'je_ffpa_byz_rhomaic_commonwealth_v2'
CONSOLIDATION = 'ffpa_byz_new_rome_consolidation_v3'
BAR = 'ffpa_byz_new_rome_consolidation_bar_v3'
HEGEMONY = 'ffpa_sync_byz_restoration_hegemony_v3'


def read(folder, stem):
    return definitions(ROOT / 'common' / folder / (stem + '.txt'))


# Parse these once. Expected combinations below are independent of the generator.
GENERATED = 'ffpa_consolidated_modifiers_gen'
SYNC_EFFECTS = read('scripted_effects', GENERATED)
MODS = {**read('static_modifiers', EAST + '_modifiers'),
        **read('static_modifiers', GOV + '_modifiers'),
        **read('static_modifiers', GENERATED)}


def totals(*names):
    result = {}
    for name in names:
        for key, op, value in entries(MODS[name]):
            if key != 'icon':
                assert op == '='
                result[key] = result.get(key, 0) + Decimal(value)
    return {key: value for key, value in result.items() if value}


def check_reward(s, group, suffix, sources):
    key = f'ffpa_cons_byz_{group}_{suffix}_v3'
    if group.startswith('western_'):
        names = set(sources)
    elif group == 'restoration_hegemony' and suffix != 'full':
        names = set()
        for section in (7, 24, 96):
            part = suffix & section
            if part and part & (part - 1):
                names.add(f'ffpa_cons_byz_restoration_hegemony_{part}_v3')
            elif part:
                names.add(f'ffpa_byz_{list(REGIONS)[part.bit_length() - 1]}_restored_v2')
    else:
        names = {key} if sources else set()
    expected = dict.fromkeys(names, (inf, 1))
    assert s.country['modifiers'] == expected, (key, s.country['modifiers'])
    assert totals(*names) == totals(*sources), (key, sources)
    # A healthy monthly ensure must not even temporarily remove the reward.
    ensure = f'ffpa_ensure_byz_{group}_v3'
    s.country['modifiers'] = MappingProxyType(expected)
    s.run(ensure)
    s.country['modifiers'] = {}
    s.run(ensure)
    assert s.country['modifiers'] == expected, ('missing reward', key)


class Country(ReformScript):
    def __init__(self, tag='BYZ'):
        super().__init__(tag)
        self.effects.update(read('scripted_effects', EAST + '_effects'))
        self.effects.update(SYNC_EFFECTS)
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


class JournalCountry(Country):
    """Only the active JE scopes and native bar operations used by the four buttons."""
    def __init__(self, tag='BYZ'):
        super().__init__(tag)
        self.values.update(read('script_values', 'ffpa_fiscal_values'))
        self.bars = {}
        self.country.update(gdp=52000000, capital=self.scope(state_region='s:STATE_EASTERN_THRACE'),
                            government_legitimacy=55, bureaucracy=0, is_at_war='no')

    def cond(self, block, c=None, p=None):
        for key, op, value in entries(block):
            if key == 'capital':
                if not self.cond(value, self.country['capital']):
                    return False
            elif key == 'scope:journal_entry':
                if not self.cond(value, self.bars):
                    return False
            elif not super().cond([key, op, value], c, p):
                return False
        return True

    def value(self, x, c, p=None):
        if x in (f'"scope:journal_entry.scripted_bar_progress({BAR})"',
                 f'"je:{NEW_ROME}.scripted_bar_progress({BAR})"'):
            return self.bars[BAR]
        if c is self.bars and x == f'"scripted_bar_progress({BAR})"':
            return self.bars[BAR]
        return super().value(x, c, p)

    def run(self, block, c=None, p=None):
        if isinstance(block, str):
            block = self.effects[block]
        # JE writes here coexist with standalone guards, never an if/else chain.
        if not any(k.startswith('je:') for k, _, _ in entries(block)):
            return super().run(block, c, p)
        for key, op, body in entries(block):
            if not key.startswith('je:'):
                assert key not in ('else_if', 'else')
                super().run([key, op, body], c, p)
                continue
            assert op == '?=' and key[3:] in self.country['journals']
            for action, _, args in entries(body):
                name = one(args, 'name')
                amount = self.value(one(args, 'value'), self.country)
                if action == 'add_progress':
                    assert name == BAR and key == 'je:' + NEW_ROME
                    amount = min(24, self.bars[name] + amount)
                else:
                    assert action == 'set_bar_progress'
                self.bars[name] = amount


def active_costs(journals):
    works = journals['je_ffpa_byz_restore_new_rome']
    for journal, modifier, costs in (
        (journals[NEW_ROME], 'ffpa_byz_new_rome_consolidation_strain_v3',
         dict(country_bureaucracy_mult=-.10, state_tax_capacity_mult=-.08, country_infamy_decay_mult=-.15)),
        (works, 'ffpa_byz_new_rome_works_burden_v3',
         dict(country_bureaucracy_mult=-.08, country_government_wages_mult=.10, country_authority_add=-50)),
        (journals[COMMONWEALTH], 'ffpa_byz_commonwealth_admin_cost_v3',
         dict(country_bureaucracy_mult=-.08, country_authority_add=-75)),
    ):
        assert one(journal, 'modifiers_while_active') == [modifier]
        assert totals(modifier) == {k: Decimal(str(v)) for k, v in costs.items()}
    drive = one(one(works, 'immediate'), 'every_scope_state')
    assert one(drive, 'limit') == ['state_region', '=', 's:STATE_EASTERN_THRACE']
    assert one(drive, 'add_modifier') == 'ffpa_byz_new_rome_construction_drive'
    assert totals(one(drive, 'add_modifier'))['state_construction_mult'] == Decimal('0.20')


def consolidation(new):
    assert one(new, 'scripted_progress_bar') == BAR
    bar = read('scripted_progress_bars', EAST + '_progress_bars')[BAR]
    assert [one(bar, k) for k in ('default_green', 'start_value', 'min_value', 'max_value')] == ['yes', '0', '0', '24']
    assert not any(fields(bar, k) for k in ('marker', 'progress_texture', 'background_texture',
                                           'weekly_progress', 'yearly_progress'))
    monthly = one(bar, 'monthly_progress')
    assert [k for k, _, _ in entries(monthly)] == ['progress_condition'] * 3
    pulse = one(one(new, 'on_monthly_pulse'), 'effect')
    complete = one(journal_outcome(new, 'complete'), 'trigger')
    s = JournalCountry()
    s.values.update(read('script_values', 'ffpa_journal_forecasts'))
    s.country['journals'].add(NEW_ROME)
    variables = s.country['variables']
    regions = fields(one(s.triggers['ffpa_is_byz_commonwealth_core_state'], 'OR'), 'state_region')
    states = [s.scope(state_region=r, market_access=.80, turmoil=.149, devastation=.099) for r in regions[:6]]
    s.country['states'] = states

    def rate():
        delta = 0
        for i, part in enumerate(fields(monthly, 'progress_condition'), 1):
            change = without(part, 'limit', 'else') if s.cond(one(part, 'limit')) else one(part, 'else')
            amount = s.calc(change, s.country)
            assert s.value(f'{BAR}_delta_{i}', s.country) == amount
            delta += amount
        assert s.value(BAR + '_monthly_total', s.country) == delta
        return delta

    # A pre-bar save must restart the JE once. A later reload retains fractional progress.
    repair = 'ffpa_ensure_byz_new_rome_consolidation_v3'
    invalid = journal_outcome(new, 'invalid')
    s.run(one(new, 'immediate'))
    assert variables[CONSOLIDATION] == s.bars[BAR] == 0
    variables.clear()
    s.bars.clear()
    s.run(repair)
    assert variables[CONSOLIDATION] == 0 and s.cond(one(invalid, 'trigger'))
    s.run(one(invalid, 'effect'))
    s.run(one(new, 'immediate'))
    assert s.bars == {BAR: 0} and not s.cond(one(invalid, 'trigger'))
    variables[CONSOLIDATION] = 8.5
    s.run(repair)
    s.run(one(new, 'immediate'))
    assert s.bars[BAR] == 8.5 and not s.cond(one(invalid, 'trigger'))
    for legitimacy, war, months in ((55, 'no', 24), (74, 'no', 24), (75, 'yes', 24), (75, 'no', 16)):
        s.country.update(government_legitimacy=legitimacy, is_at_war=war)
        s.bars[BAR] = variables[CONSOLIDATION] = 0
        for month in range(1, months + 1):
            assert not s.cond(complete)
            delta = rate()
            assert delta == 24 / months
            s.bars[BAR] += delta  # Native monthly progress precedes the JE pulse.
            s.run(pulse)
            assert variables[CONSOLIDATION] == s.bars[BAR] == month * 24 / months
        assert s.cond(complete)
    s.bars[BAR] = 23.5
    assert not s.cond(complete)  # Snapshot is 24 but the native bar is not full.
    s.bars[BAR] = 24
    for scope, key, bad in (
        (s.country, 'country_definition', 'cd:GRE'), (s.country, 'government_legitimacy', 54),
        (s.country, 'bureaucracy', -1), (s.country, 'in_default', 'yes'),
        (s.country, 'movements', [s.scope(is_insurrectionary='yes')]),
        (s.country['capital'], 'state_region', 's:STATE_ATTICA'),
        (states[0], 'state_region', 's:STATE_BAVARIA'), (states[0], 'market_access', .799),
        (states[0], 'turmoil', .15), (states[0], 'devastation', .10),
    ):
        old = scope.get(key, [])
        scope[key] = bad
        assert rate() == -.5 and not s.cond(complete), key
        scope[key] = old

    s.run(one(journal_outcome(new, 'complete'), 'effect'))
    assert CONSOLIDATION not in variables and s.events == ['ffpa_flavor.6']


def paid_buttons(journals):
    buttons = read('scripted_buttons', 'ffpa_byzantine_commonwealth_buttons')
    actions = {
        'new_rome_inspection': (None, 'country_authority_add', -50),
        'cw_admin_code': ('administration', 'country_bureaucracy_mult', -.05),
        'cw_civic_naturalization': ('civic', 'country_authority_add', -75),
        'cw_regional_fund': ('stability', 'state_turmoil_effects_mult', -.10),
    }
    assert one(journals[NEW_ROME], 'scripted_button') == 'ffpa_byz_new_rome_inspection_button_v3'
    assert sorted(fields(journals[COMMONWEALTH], 'scripted_button')) == sorted(
        f'ffpa_byz_{a}_button_v3' for a in actions if a.startswith('cw_'))
    axes = {f'ffpa_byz_commonwealth_{a}_v2': f'ffpa_byz_commonwealth_{a}_bar'
            for a in ('administration', 'civic', 'stability')}
    s = JournalCountry()
    variables = s.country['variables']
    core = s.scope(state_region='s:STATE_EASTERN_THRACE')
    outside = s.scope(state_region='s:STATE_BAVARIA')
    s.country['states'] = [core, outside]
    for action, (axis, cost, amount) in actions.items():
        base = 'ffpa_byz_' + action
        button = buttons[base + '_button_v3']
        assert one(one(button, 'visible'), 'country_definition') == 'cd:BYZ'
        assert one(one(button, 'cooldown'), 'months') == ('24' if axis else '18')
        possible, effect = one(button, 'possible'), one(button, 'effect')
        assert one(effect, base + '_apply_v3') == 'yes'
        journal = COMMONWEALTH if axis else NEW_ROME
        counter = f'ffpa_byz_commonwealth_{axis}_v2' if axis else CONSOLIDATION
        cap, gain = (60, 6) if axis else (24, 4)
        assert totals(base + '_expenses_v3') == {'country_expenses_add': 1}
        assert totals(base + '_v3') == {cost: Decimal(str(amount))}
        costs = fields(one(s.effects[base + '_apply_v3'], 'if'), 'add_modifier')
        assert [one(cost, 'multiplier') for cost in costs if one(cost, 'name') == base + '_expenses_v3'] == [
            'ffpa_fiscal_weekly_small_v1']
        for case in ('inactive', 'foreign', 'missing', 'full', 'default' if axis else 'rebuild', 'gain', 'cap'):
            s.country['country_definition'] = 'cd:GRE' if case == 'foreign' else 'cd:BYZ'
            s.country['journals'] = set() if case == 'inactive' else {journal}
            s.country['in_default'] = 'yes' if case == 'default' else 'no'
            start = {'full': cap, 'cap': cap - 1}.get(case, 10)
            variables.clear()
            variables.update(dict.fromkeys(axes, 20))
            variables[counter] = start
            if case == 'missing':
                del variables[counter]
            if case == 'rebuild':
                variables['ffpa_byz_new_rome_rebuild_v3'] = 1
            s.bars = {} if axis else {BAR: start}
            allowed = case in ('gain', 'cap')
            assert s.cond(possible) == allowed, (action, case)
            before = deepcopy((s.country, s.bars))
            s.run(effect)
            if not allowed:
                assert (s.country, s.bars) == before, (action, case)
                continue
            expected = before[0]['variables']
            expected[counter] = min(cap, start + gain)
            assert variables == expected
            assert s.bars == ({bar: expected[var] for var, bar in axes.items()} if axis else {BAR: expected[counter]})
            assert s.country['modifiers'] == {base + '_expenses_v3': (s.now + 12, 2500),
                                              base + '_v3': (s.now + 12, 1)}
            if not axis:
                relief = base + '_relief_v3'
                assert totals(relief) == {'state_turmoil_effects_mult': Decimal('-.10')}
                assert core['modifiers'] == {relief: (s.now + 12, 1)}
            assert not outside['modifiers']
            s.tick(12)
            assert not core['modifiers'] and not s.country['modifiers']
    print('PASS: New Rome 0–24, stable/accelerated/declining progress, three active costs and four paid buttons.')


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


def axis_month(pulse, base):
    base_condition = base + '_conditions'
    branch = next(v for v in fields(pulse, 'if') if base_condition in one(v, 'limit'))
    steps = list(entries(pulse))
    i = steps.index(('if', '=', branch))
    run = [item for step in steps[i:i+3] for item in step]
    assert [step[0] for step in steps[i:i+3]] == ['if', 'else', 'clamp_variable']
    return run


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
        run = axis_month(pulse, base)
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


def political_radicalism():
    """Use real movement scopes for both journals, including their monthly forecasts."""
    s = Country()
    s.values.update(read('script_values', GOV + '_values'))
    s.values.update(read('script_values', 'ffpa_journal_forecasts'))
    s.effects.update(read('scripted_effects', GOV + '_effects'))
    c = s.country
    v = c['variables']
    base = 'ffpa_byz_commonwealth_stability'
    journal = read('journal_entries', EAST + '_journal_entries')[COMMONWEALTH]
    step = axis_month(one(one(journal, 'on_monthly_pulse'), 'effect'), base)
    core = fields(one(s.triggers['ffpa_is_byz_commonwealth_core_state'], 'OR'), 'state_region')
    c['states'] = [s.scope(state_region=region, turmoil=0.10) for region in core[:7]]
    for levels, calm in [((), True), ((0.649,), True), ((0.65,), False), ((0.651,), False),
                         ((0.2, 0.7), False), ((1.0,), False)]:
        for route, legitimacy in [(1, 74), (1, 75), (2, 75), (3, 75)]:
            c.update(is_at_war='no', government_legitimacy=legitimacy,
                     movements=[s.scope(political_movement_radicalism=r, is_insurrectionary='no')
                                for r in levels])
            v[ROUTE] = route
            v[base + '_v2'] = 0
            expected = 1.5 if calm or (route == 1 and legitimacy >= 75) else 1
            assert s.value(base + '_bar_monthly_total', c) == expected, (levels, route, legitimacy)
            s.run(step)
            assert v[base + '_v2'] == expected
    for war, insurrection in [('yes', 'no'), ('no', 'yes')]:
        c.update(is_at_war=war, movements=[s.scope(political_movement_radicalism=0.7,
                                                  is_insurrectionary=insurrection)])
        v[ROUTE] = 1
        v[base + '_v2'] = 10
        assert s.value(base + '_bar_monthly_total', c) == -1
        s.run(step)
        assert v[base + '_v2'] == 9

    pillar = 'ffpa_byz_public_recognition'
    forecast = one(read('scripted_progress_bars', GOV + '_progress_bars')[pillar + '_pillar_bar_v1'],
                   'monthly_progress')
    state, decay, repair = (pillar + suffix + '_v1' for suffix in ('_state', '_deterioration', '_repair_months'))
    v.update(ffpa_byz_polity_route_v2=2, ffpa_byz_public_incorporated_states_v1=10)
    c.update(is_at_war='no', is_not_in_civil_war='yes')

    def month():
        predicted = s.value(pillar + '_solidity', c) + s.calc(forecast, c)
        s.run('ffpa_monthly_byz_public_recognition_pillar_v1')
        assert abs(predicted - s.value(pillar + '_solidity', c)) < 1e-8

    for radicalism, insurrection, turmoil in product((0.649, 0.65, 0.70), ('no', 'yes'), (1, 2)):
        c['movements'] = [s.scope(political_movement_radicalism=radicalism, is_insurrectionary=insurrection)]
        v['ffpa_byz_public_turmoil_states_v1'] = turmoil
        v[state] = v[decay] = v[repair] = 0
        failures = sum((radicalism >= 0.65, insurrection == 'yes', turmoil == 2))
        assert s.cond(s.triggers[pillar + '_healthy_v1_factor_3']) == (radicalism < 0.65)
        for m in range(1, 13):
            month()
            points = max(0, failures - 1) * m
            assert v[state] == (2 if points >= 12 else int(failures > 0))
            assert v[decay] == (0 if points >= 12 else points)
    # Protection takes priority even with all three failures. An unprotected repair needs six calm months.
    v[pillar + '_protection_v1'] = 1
    month()
    assert v[state] == v[decay] == 0
    del v[pillar + '_protection_v1']
    v['ffpa_byz_public_turmoil_states_v1'] = 0
    c['movements'] = [s.scope(political_movement_radicalism=0.65, is_insurrectionary='no')]
    v[state], v[repair] = 3, 5
    month()
    assert (v[state], v[repair]) == (3, 0)
    c['movements'] = []
    for m in range(1, 7):
        month()
        assert (v[state], v[repair]) == ((3, m) if m < 6 else (0, 0))
    # The dormant Turkish axis still reads 65%. The active, type-specific check starts at 50%.
    tur = Country('TUR')
    core = fields(one(tur.triggers['ffpa_is_tur_commonwealth_core_state'], 'OR'), 'state_region')
    tur.country.update(is_at_war='no', states=[tur.scope(state_region=r, turmoil=0.05) for r in core[:6]])
    for level, speed, backlash in [(0.499, 1.5, False), (0.50, 1.5, True), (0.65, 1, True)]:
        tur.country['movements'] = [tur.scope(political_movement_radicalism=level,
                                              is_political_movement_type='movement_reactionary')]
        assert tur.value('ffpa_tur_commonwealth_stability_rate_v2', tur.country) == speed
        assert tur.cond(tur.triggers['ffpa_tur_cw_radical_movement_v3']) == backlash
    print('PASS: movement radicalism, stability acceleration, recognition decay, protection and repair.')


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
        for key in ('ffpa_byz_commonwealth_stability_accelerate_peace',
                    'ffpa_byz_commonwealth_stability_bar_cmf_tooltip',
                    'ffpa_byz_public_recognition_healthy_v1_factor_3_status_yes',
                    'ffpa_byz_public_recognition_healthy_v1_factor_3_status_no'):
            assert '65%' in catalogs[lang][key], (lang, key)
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
                                 movements=[s.scope(political_movement_radicalism=0.64 if secondary else 0.65)])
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


def postwar_dispatches(events):
    """Keep each vignette with its theater and all four choices with the common rules."""
    keys = []
    for number, region in enumerate(REGIONS, 100):
        event = events[f'ffpa_flavor.{number}']
        prefix = 'ffpa_byz_restoration_postwar_'
        key = prefix + ('event' if region == 'balkans' else region) + '_f'
        assert fields(event, 'flavor') == [key], region
        keys.append(key)
        assert one(event, 'title') == prefix + 'event_t'
        assert one(event, 'desc') == prefix + 'event_d'
        options = fields(event, 'option')
        assert [one(o, 'name') for o in options] == [
            prefix + tier + '_option' for tier in ('weak', 'medium', 'strong', 'decline')
        ], region
        apply = f'ffpa_apply_byz_{region}_postwar_program_v1'
        assert [fields(o, apply) for o in options] == [['yes'], ['yes'], ['yes'], []], region
    for lang in ('simp_chinese', 'english'):
        path = ROOT / 'localization' / lang / f'ffpa_l_{lang}.yml'
        loc = path.read_text(encoding='utf-8-sig')
        texts = set()
        for key in keys:
            matches = re.findall(rf'^\s*{key}:\d*\s+"(.+)"', loc, re.MULTILINE)
            assert len(matches) == 1 and matches[0].strip(), (lang, key)
            texts.add(matches[0].strip())
        assert len(texts) == len(REGIONS), lang


def settlement_expiry(events):
    council = events['ffpa_flavor.39']
    options = {one(o, 'name'): o for o in fields(council, 'option')}
    cancel = options['ffpa_byz_restoration_council_cancel_option']
    decision = read('decisions', EAST + '_decisions')['ffpa_byz_convene_restoration_council']
    from validate_localization import parse as parse_loc
    for lang in ('english', 'simp_chinese'):
        file = ROOT / 'localization' / lang / f'ffpa_l_{lang}.yml'
        loc = parse_loc(file.read_text(encoding='utf-8-sig'), lang)
        for key in ('ffpa_byz_convene_restoration_council_desc', 'ffpa_flavor.39.d',
                    'ffpa_byz_restoration_success_settlement_tt', 'ffpa_byz_restoration_settlement_v2_desc'):
            assert '$ffpa_byz_restoration_settlement_end_tt$' in loc[key], (lang, key)
    assert not fields(council, 'immediate') and not fields(council, 'after')
    legacy, current = ('ffpa_byz_restoration_settlement_v' + v for v in ('1', '2'))
    triumph = 'ffpa_byz_restoration_triumph_v2'
    pressure = 'ffpa_byz_dynatoi_pressure_v1'
    for idx, region in enumerate(REGIONS):
        s = JournalCountry()
        c = s.country
        c['journals'].add('je_ffpa_byz_military_households_v1')
        c['variables'].update({ROUTE: 2, pressure: 50})
        availability = s.triggers[f'ffpa_byz_{region}_restoration_campaign_available']
        c['variables'].update(dict.fromkeys(fields(availability, 'has_variable'), 1))
        authorize = options[f'ffpa_byz_restoration_council_{region}_option']
        target = 'je_ffpa_byz_restore_' + region
        others = ['je_ffpa_byz_restore_' + r for r in REGIONS if r != region]
        settle, celebrate = fields(events[f'ffpa_flavor.{40 + idx}'], 'option')
        c['modifiers'][triumph] = (30, 1)
        s.run(settle)
        assert c['modifiers'][current] == (60, 1) and triumph not in c['modifiers']
        assert s.bars['ffpa_byz_dynatoi_pressure_bar_v1'] == c['variables'][pressure] == 42
        assert s.cond(one(decision, 'possible'))
        before = deepcopy(c)
        s.run(one(decision, 'when_taken'))
        assert s.events == ['ffpa_flavor.39'] and c == before
        assert s.cond(one(council, 'trigger')) and s.cond(one(authorize, 'trigger'))
        # Recheck the selection after the council opens, including a stale or full council.
        for mode in ('first', 'second', 'cancel', 'war', 'full', 'cooldown', 'already_active'):
            for held in [(), (legacy,), (current,), (legacy, current)]:
                s.country = case = deepcopy(c)
                mods = case['modifiers']
                del mods[current]
                mods.update({key: (20, 1) for key in held})
                if mode == 'war':
                    case['is_at_war'] = 'yes'
                if mode == 'cooldown':
                    case['variables'][f'ffpa_byz_{region}_restoration_retry_cooldown_v1'] = 1
                if mode == 'already_active':
                    case['journals'].add(target)
                if mode in ('second', 'full'):
                    case['journals'].update(others[:1 if mode == 'second' else 2])
                before = deepcopy(case)
                s.run(cancel if mode == 'cancel' else authorize)
                if mode in ('first', 'second'):
                    assert case['journals'] == before['journals'] | {target}
                    assert not {legacy, current}.intersection(mods), (region, mode, held)
                    assert case['variables'][pressure] == 42
                else:
                    assert case == before, (region, mode, held)
        s.country = c
        c['modifiers'][legacy] = (12, 1)
        s.run(celebrate)
        assert not {legacy, current}.intersection(c['modifiers'])
        assert c['modifiers'][triumph] == (60, 1) and c['variables'][pressure] == 54
        assert c['modifiers']['ffpa_byz_restoration_senate_opposition_v2'] == (36, 1)
    print('PASS: 196 council selections, seven settlements and triumphs, pressure and Senate opposition.')


def campaigns(events):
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
        assert not fields(reward, 'add_modifier')
        finish = one(journal_outcome(journal, 'complete'), 'effect')
        assert one(finish, 'set_variable') == base + '_restored_complete_v1'
        assert one(finish, base + '_restore_provinces_v2') == 'yes'
        assert one(finish, 'custom_tooltip') == base + '_hegemony_v3_tt'
        assert one(one(finish, 'hidden_effect'), 'ffpa_byz_settle_campaign_reward_v3') == 'yes'
        assert not fields(finish, 'add_modifier')
        s.country['states'] = [s.scope(state_region='s:' + r) for r in sorted(recovered)]
        s.run(finish)
        assert all(st['modifiers'] == {base + '_restored_state_v2': (inf, 1)} for st in s.country['states'])
        check_reward(s, 'restoration_hegemony', 1 << idx, [base + '_restored_v2'])
    core = s.effects['ffpa_grant_byzantine_core_claims_v3']
    actual = one(one(one(one(core, 'if'), 'every_state_region'), 'limit'), 'OR')
    assert set(fields(actual, 'this')) == expected_core
    formation = definitions(ROOT / 'events/ffpa_formation_overrides.txt')['formation.3']
    assert 'ffpa_grant_byzantine_core_claims_v3' in one(formation, 'option')
    settle = s.effects['ffpa_byz_settle_campaign_reward_v3']
    assert one(one(settle, 'if'), HEGEMONY) == 'yes'
    finale = one(s.effects['ffpa_byz_check_renovatio_v2'], 'if')
    assert one(one(finale, 'hidden_effect'), HEGEMONY) == 'yes'
    option = one(events['ffpa_flavor.65'], 'option')
    assert one(option, 'custom_tooltip') == 'ffpa_byz_renovatio_hegemony_v3_tt'
    assert not fields(option, 'add_modifier')
    s = Country()
    for flags in product((False, True), repeat=7):
        s.country = s.scope(country_definition='cd:BYZ', states=[])
        s.events.clear()
        sources = []
        for region, flag in zip(REGIONS, flags):
            if flag:
                s.country['variables'][f'ffpa_byz_{region}_restored_complete_v1'] = 1
                sources.append(f'ffpa_byz_{region}_restored_v2')
        mask = sum(1 << i for i, flag in enumerate(flags) if flag)
        s.country['modifiers'].update(dict.fromkeys(sources, (inf, 1)))
        s.run(HEGEMONY)
        check_reward(s, 'restoration_hegemony', mask, sources)
        s.run('ffpa_byz_settle_campaign_reward_v3')
        s.run('ffpa_byz_check_renovatio_v2')
        if all(flags):
            sources.append('ffpa_byz_renovatio_imperii_v1')
        check_reward(s, 'restoration_hegemony', 'full' if all(flags) else mask, sources)
        assert s.cond(one(events['ffpa_flavor.65'], 'trigger')) == all(flags)
        assert s.events == (['ffpa_flavor.65'] if all(flags) else [])


def western_rewards(events):
    # Run the actual options in review mode to exclude the one-time IG reactions.
    s = Country()
    choices = (
        ('investment', 'mediterranean_congress', ('mediterranean_industrial_credit',
         'mediterranean_concessions', 'mediterranean_banking_compact')),
        ('cadastre', 'western_cadastre', ('western_uniform_cadastre_burden',
         'western_municipal_vetoes', 'western_military_survey_corps')),
        ('citizenship', 'western_civic_extension', ('western_universal_citizenship',
         'western_provincial_civic_compact', 'western_service_citizenship')),
        ('representation', 'western_representation', ('western_common_electoral_roll',
         'western_provincial_delegations', 'western_crown_senate', 'western_notables_senate')),
    )
    for offset, group, sync in ((0, 'western_fiscal', 'ffpa_sync_byz_western_fiscal_v3'),
                                (2, 'western_civic', 'ffpa_sync_byz_western_civic_v3')):
        pair = choices[offset:offset + 2]
        for left, right in product(range(4), range(len(pair[1][2]) + 1)):
            s.country = s.scope(country_definition='cd:BYZ', states=[])
            variables = s.country['variables']
            sources = []
            for event, ((choice, review, rewards), index) in enumerate(zip(pair, (left, right)), 30 + offset):
                options = fields(events[f'ffpa_flavor.{event}'], 'option')
                assert len(options) == len(rewards)
                if not index:
                    continue
                option = options[index - 1]
                base = 'ffpa_byz_' + rewards[index - 1]
                sources.append(base + '_v2')
                assert base + '_v3_tt' in fields(option, 'custom_tooltip')
                assert [v for b in fields(option, 'hidden_effect') for v in fields(b, sync)] == ['yes']
                assert not fields(option, 'add_modifier')
                variables[f'ffpa_byz_{review}_review_v2'] = 1
                s.run(option)
                assert variables[f'ffpa_byz_western_{choice}_choice_v2'] == min(index, 3)
                if event == 33 and index >= 3:
                    assert variables[base + '_variant_v2'] == 1
                    for monarchy in ('yes', 'no'):
                        s.country['country_has_monarchy_law'] = monarchy
                        eligible = (monarchy == 'yes') == (index == 3)
                        assert s.cond(one(option, 'trigger')) == eligible
            check_reward(s, group, f'{left}_{right}', sources)


def public_rewards():
    s = Country()
    refresh = 'ffpa_refresh_byz_public_polity_tier_modifier_v1'
    journal = 'je_ffpa_byz_public_polity_v1'
    active = one(s.effects[refresh], 'if')
    assert one(one(active, 'hidden_effect'), 'ffpa_ensure_byz_public_polity_intact_v3') == 'yes'
    assert one(one(s.effects[refresh], 'else'), 'ffpa_clear_byz_public_polity_intact_v3') == 'yes'
    for effect in ('monthly_byz_public_polity', 'byz_public_new_decree', 'byz_public_benefaction',
                   'byz_public_representation'):
        assert one(s.effects[f'ffpa_{effect}_v1'], refresh) == 'yes'
    s.country['journals'].add(journal)
    pillars = ('law', 'welfare', 'recognition')
    for states in product((None, 0, 1, 2, 3), repeat=3):
        s.country['variables'] = {f'ffpa_byz_public_{p}_state_v1': v for p, v in zip(pillars, states)
                                  if v is not None}
        mask = sum(1 << i for i, state in enumerate(states) if state == 0)
        sources = [f'ffpa_byz_public_{p}_intact_v1' for p, v in zip(pillars, states) if v == 0]
        s.run(refresh)
        check_reward(s, 'public_polity_intact', mask, sources)
    for case in ('inactive', 'failed', 'foreign'):
        s.country['country_definition'] = 'cd:GRE' if case == 'foreign' else 'cd:BYZ'
        s.country['journals'] = set() if case == 'inactive' else {journal}
        s.country['variables'] = {f'ffpa_byz_public_{p}_state_v1': 0 for p in pillars}
        if case == 'failed':
            s.country['variables']['ffpa_byz_public_polity_failure_cooldown_v1'] = 1
        s.country['modifiers']['ffpa_cons_byz_public_polity_intact_7_v3'] = (inf, 1)
        s.run(refresh)
        assert not s.country['modifiers'], case


def refinement_recovery():
    s = Country()
    ensure = 'ffpa_ensure_byz_refinement_v3'
    migration = one(s.effects['ffpa_migrate_byz_refinement_v3'], 'if')
    sync = one(migration, 'hidden_effect')
    assert one(one(sync, 'if'), 'ffpa_sync_byz_public_polity_intact_v3') == 'yes'
    assert one(one(sync, 'else'), 'ffpa_clear_byz_public_polity_intact_v3') == 'yes'
    monthly = one(one(s.effects[ensure], 'if'), 'else')
    for group in ('restoration_hegemony', 'western_fiscal', 'western_civic'):
        assert one(sync, f'ffpa_sync_byz_{group}_v3') == 'yes'
        assert one(monthly, f'ffpa_ensure_byz_{group}_v3') == 'yes'
    formation = one(read('on_actions', EAST + '_on_actions')['ffpa_on_eastern_mediterranean_country_formed'], 'effect')
    for entry in (formation, s.effects['ffpa_ensure_eastern_mediterranean_v2']):
        branch, = (b for b in fields(entry, 'if') if fields(b, ensure))
        assert one(branch, ensure) == 'yes' and s.cond(one(branch, 'limit'))
    for i, senate in enumerate(('crown', 'notables'), 1):
        s.country = s.scope(country_definition='cd:BYZ', states=[])
        s.country['journals'].add('je_ffpa_byz_public_polity_v1')
        s.country['variables'].update(ffpa_byz_balkans_restored_complete_v1=1, ffpa_byz_public_law_state_v1=0,
                                      ffpa_byz_western_civic_extension_fired_v1=1,
                                      ffpa_byz_western_investment_choice_v2=1,
                                      ffpa_byz_western_representation_choice_v2=3)
        legacy = ('ffpa_byz_balkans_restored_v2', 'ffpa_byz_public_law_intact_v1',
                  'ffpa_byz_mediterranean_industrial_credit_v2', f'ffpa_byz_western_{senate}_senate_v2',
                  'ffpa_byz_western_universal_citizenship' if i == 1 else 'ffpa_byz_western_provincial_civic_compact')
        s.country['modifiers'].update(dict.fromkeys(legacy, (inf, 1)))
        s.run(ensure)
        assert s.country['variables']['ffpa_byz_refinement_migrated_v3'] == 1
        assert s.country['variables']['ffpa_byz_western_citizenship_choice_v2'] == i
        assert s.country['variables'][f'ffpa_byz_western_{senate}_senate_variant_v2'] == 1
        assert set(s.country['modifiers']) == {'ffpa_byz_balkans_restored_v2',
            'ffpa_cons_byz_public_polity_intact_1_v3', 'ffpa_byz_mediterranean_industrial_credit_v2',
            f'ffpa_byz_western_{senate}_senate_v2', legacy[-1] + '_v2'}
        before = deepcopy(s.country)
        s.country['modifiers'] = MappingProxyType(s.country['modifiers'])
        s.run('ffpa_migrate_byz_refinement_v3')
        s.run(ensure)
        assert s.country == before and not s.events
        s.country['modifiers'] = dict(s.country['modifiers'])
        s.country['country_definition'] = 'cd:GRE'
        exit_branch, = (b for b in fields(formation, 'else_if') if fields(b, 'ffpa_clear_byz_western_civic_v3'))
        s.run(['if', '=', exit_branch])
        assert not s.country['modifiers'] and s.country['variables'] == before['variables']
    print('PASS: 169 BYZ non-empty reward states, 13 western options, 125 public states, legacy recovery and tag exit.')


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


def installed_keys(roots, folder):
    # Later files at the same relative path replace earlier sources before key overrides.
    merged = {}
    for root in roots:
        assert (root/'common').exists(), root
        for f in (root/'common'/folder).rglob('*.txt'):
            merged[f.relative_to(root)] = f
    return {k for f in merged.values() for k in re.findall(
        r'^(?:(?:REPLACE|INJECT|REPLACE_OR_CREATE):)?([\w-]+)\s*=\s*\{',
        f.read_text(encoding='utf-8-sig'), re.M)}


def installed_types(roots):
    types = installed_keys(roots, 'modifier_type_definitions')
    checked = {k for name, block in MODS.items() if name.startswith(('ffpa_region_', 'ffpa_byz_', 'ffpa_gre_modern', 'ffpa_cons_byz_'))
               for k, _, _ in entries(block) if k != 'icon' and (name.endswith(('_v2', '_v3')) or
               name.startswith(('ffpa_region_', 'ffpa_byz_dynatoi_tier', 'ffpa_gre_modern', 'ffpa_byz_renovatio'))
               or name.endswith('_intact_v1'))}
    assert not checked-types, sorted(checked-types)
    assert {'military_drill','enlistment_offices','trench_works','general_staff'} <= installed_keys(roots, 'technology/technologies')
    assert {'building_arms_industry','building_munition_plant','building_artillery_foundry'} <= installed_keys(roots, 'buildings')
    print(f'PASS: {len(checked)} installed modifier types, four military technologies and three armament buildings.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-root', type=Path)
    parser.add_argument('--upstream', type=Path, action='append', default=[])
    args = parser.parse_args()
    events = definitions(ROOT / 'events/ffpa_eastern_mediterranean_events.txt')
    foundation_and_routes(events)
    journal_recovery(events)
    journals = read('journal_entries', EAST + '_journal_entries')
    active_costs(journals)
    consolidation(journals[NEW_ROME])
    paid_buttons(journals)
    commonwealth()
    political_radicalism()
    commonwealth_breakdowns()
    settlement_expiry(events)
    campaigns(events)
    postwar_dispatches(events)
    western_rewards(events)
    public_rewards()
    refinement_recovery()
    governance()
    western_and_construction()
    if args.game_root:
        installed_types([args.game_root, *args.upstream, ROOT])
    print('PASS: Greek choices, legacy routes, journal recovery, seven campaigns, 128 victory combinations, reform gates, public pillars and 15 projects.')
