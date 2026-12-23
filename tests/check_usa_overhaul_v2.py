"""USA v2 integration. Interpret the recovery subset only, without launching the game."""
import argparse
from collections import Counter
from copy import deepcopy
from itertools import product
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

from script_support import ROOT, definitions, entries, fields, journal_outcome, one, parse
from check_north_america_preflight import EXPECTED_TAGS
from check_playset_guardrails import nested, slots, source_files
from check_usa_governance import Script
from generate_usa_charter_rules import CHOICES_V2
from validate_localization import parse as parse_loc


def read(folder, stem):
    return definitions(ROOT / 'common' / folder / (stem + '.txt'))


ZONES = 'ffpa_na_zones_v2'
LANES = ['ffpa_usa_politics_v2',
         'ffpa_usa_economy_tech_v2', 'ffpa_usa_union_mandate_v2']


def catalog(folder, *extra):
    result = {}
    for stem in [*LANES, *extra]:
        data = read(folder, stem)
        assert not data.keys() & result.keys(), (folder, stem)
        result.update(data)
    return result


JOURNALS = catalog('journal_entries')
BUTTONS = catalog('scripted_buttons')
TRIGGERS = catalog('scripted_triggers', ZONES, 'ffpa_usa_v2_common_triggers')
EFFECTS = catalog('scripted_effects', ZONES, 'ffpa_usa_v2_common_effects', 'ffpa_usa_v2_dispatch',
                  'ffpa_usa_consolidated_gen', 'ffpa_north_american_identity')
ACTIONS = read('on_actions', 'ffpa_north_american_on_actions')
EVENTS = {key: block for stem in [ZONES, *LANES] for key, block in
          definitions(ROOT / 'events' / (stem + '_events.txt')).items()}


def check_dispatch():
    hooks = dict(on_country_formed='ffpa_na_formed_v2', on_monthly_pulse_country='ffpa_na_country_monthly_v2',
                 on_law_enactment_started='ffpa_usa_law_started_v2', on_law_enactment_ended='ffpa_usa_law_ended_v2')
    assert set(ACTIONS) == set(hooks) | set(hooks.values())
    for hook, wrapper in hooks.items():
        assert ACTIONS[hook] == ['on_actions', '=', [wrapper]]
    formed = one(ACTIONS[hooks['on_country_formed']], 'effect')
    pulse = one(ACTIONS[hooks['on_monthly_pulse_country']], 'effect')
    assert [k for k, _, _ in entries(formed)] == ['if', 'else']
    assert one(one(formed, 'else'), 'ffpa_usa_suspend_all_v2') == 'yes'
    for block, prefix, suffix in [
        (one(formed, 'if'), ['ffpa_usa_ensure_identity_v2', 'ffpa_usa_sync_opening_strains_v2'], '_on_formed'),
        (fields(pulse, 'if')[0], ['ffpa_usa_ensure_all_v2'], '_monthly')
    ]:
        assert one(block, 'limit') == parse('country_definition = cd:USA is_revolutionary = no')
        assert [k for k, _, v in entries(block) if v == 'yes'] == prefix + [n + suffix for n in LANES]
    assert list(nested(pulse, 'ffpa_na_v2_monthly_zones')) == ['yes']
    assert not re.search(r'_v1\b|every_|history_|sol_month|union_p_\d+', str(ACTIONS))
    for key, block in JOURNALS.items():
        assert one(block, 'group') == 'je_group_ffpa_north_america'
        assert key.startswith('je_ffpa_usa_') and not fields(block, 'on_monthly_pulse')
    assert len(JOURNALS) == 7
    legacy = [b for p in (ROOT/'common/journal_entries').glob('ffpa_north_american*.txt')
              for b in definitions(p).values()]
    assert len(legacy) == 6 and all(one(one(b, 'possible'), 'always') == 'no' for b in legacy)
    assert not re.search(r'ffpa_usa_gov_|ffpa_na_union_p_|every_country|every_pop\b', str(EFFECTS))
    assert not any('state_colony_growth_speed_mult' in p.read_text()
                   for p in (ROOT / 'common/static_modifiers').glob('ffpa*.txt')
                   if p.name.startswith(('ffpa_na_', 'ffpa_usa_', 'ffpa_north_american')))
    for field in ('desc', 'flavor'):
        for key, event in EVENTS.items():
            assert one(event, field) not in [one(o, 'name') for o in fields(event, 'option')], key
    print('PASS: four native hooks, exclusive formation/monthly order, seven journals and retired dispatch.')


def expect_art(block, path, field='icon'):
    expected = 'gfx/interface/icons/' + path + '.dds'
    actual = one(block, field).strip('"')
    assert actual == expected and (ROOT / expected).is_file(), (actual, expected)


def regions(firefall):
    founders = TRIGGERS['ffpa_na_is_predecessor_v2']
    tags = fields(one(founders, 'OR'), 'country_definition')
    assert len(tags) == 15 and set(tags) == {'cd:' + t for t in EXPECTED_TAGS}
    assert one(founders, 'is_revolutionary') == 'no' and not {'cd:WHY','cd:WAK'} & set(tags)
    form = definitions(firefall/'common/country_formation/tff_major_formables.txt')['USA']
    mainland = set(one(form, 'states')) - {'STATE_PUERTO_RICO'}
    assert len(mainland) == 49 and not {'STATE_HAWAII','STATE_ALASKA'} & mainland
    assert set(fields(TRIGGERS['ffpa_usa_owns_all_49_mainland_v2'],'owns_entire_state_region')) == mainland
    zones = [b for k,b in TRIGGERS.items() if k.startswith('ffpa_na_owns_zone_')]
    assert len(zones) == 6 and all(set(fields(b,'owns_entire_state_region')) <= mainland for b in zones)
    projects = read('journal_entries', 'ffpa_usa_regional_works')
    gui = (ROOT/'gui/ffpa_north_american_cmf.gui').read_text()
    rewards = read('static_modifiers', 'ffpa_usa_regional_works_modifiers')
    all_regions, details = [], 0
    for key, block in projects.items():
        region = key.removeprefix('je_ffpa_usa_region_')
        art = 'ffpa_icons/ffpa_icon_usa_region_' + region
        expect_art(block, art)
        expect_art(rewards['ffpa_usa_reg_' + region], art)
        assert one(block,'group') == 'je_group_ffpa_usa_regional_works'
        name = key[3:] + '_cmf_project'
        widget = one(block,'widget')
        assert one(widget,'name') == f'"{name}"' and one(widget,'container') == '"custom_widget_container_4"'
        body = gui.split('type ' + name + ' =', 1)[1].split(' type ', 1)[0]
        assert 'Country.AccessStates' in body and 'State.ZoomToCapital' in body and '.Execute(' not in body
        required = fields(one(block,'possible'),'owns_entire_state_region')
        outcome = journal_outcome(block,'complete')
        states = fields(one(outcome,'trigger'),'any_scope_state')
        assert sorted(one(s,'state_region')[2:] for s in states) == sorted(required)
        for region in required:
            assert region in mainland and f'{name}_entry_{region.lower()}' in body
        assert fields(one(outcome,'effect'),'every_scope_state')
        all_regions.extend(required)
        details += sum(len(list(entries(s))) - 1 for s in states)
    assert len(projects) == 8 and len(all_regions) == len(set(all_regions)) == 38
    assert details == 148, details
    print('PASS: 15 founders and six independent zones, 49 mainland regions, 8 projects / 38 states / 148 details.')


def companies(game, tech, firefall):
    products = read('prestige_goods','ffpa_usa_prestige_goods')
    firms = read('company_types','ffpa_usa_companies')
    goods = dict(grid_electricity='electricity', continental_transit='transportation', industrial_robotics='robotics',
                 frontier_ai='ai_systems', microchips='electroniccomponents')
    prefix = 'prestige_good_ffpa_usa_'
    assert set(products) == {prefix + k for k in goods}
    roots = [game, tech, firefall, ROOT]
    playset = Path(os.environ.get('CONTENT_LOAD', Path.home()/'Documents/Paradox Interactive/Victoria 3/content_load.json'))
    if Path(playset).is_file():
        paths = [Path(m['path']) for m in json.loads(Path(playset).read_text(encoding='utf-8-sig'))['enabledMods']]
        assert sum(p.name == ROOT.name for p in paths) == 1
        roots = [game] + [ROOT if p.name == ROOT.name else p for p in paths]
    inventory = slots(source_files(roots))
    before = slots(source_files([p for p in roots if p != ROOT]))
    for name, base in goods.items():
        item = products[prefix + name]
        expect_art(item, f'goods_icons/prestige_goods/ffpa_usa_{name}_prestige', 'texture')
        assert one(item,'base_good') == base and one(item,'possible') == ['has_dlc_feature','=','mp1_content']
        assert inventory[base] == before[base] + [prefix + name] and len(inventory[base]) <= 3
    ford = 'prestige_good_ford_automobiles'
    assert inventory['automobiles'] == before['automobiles'] and inventory['automobiles'][0] == ford
    expected = [
        ('continental_grid', 'grid', 'power_plant power_grid_station hydroelectric_power_plant geothermal_power_plant railway',
         [prefix+'grid_electricity',prefix+'continental_transit']),
        ('advanced_mobility','mobility','automotive_industry robotics_industry motor_industry alloys_plant',
         [ford,prefix+'industrial_robotics']),
        ('frontier_computing','computing','computer_assembly_plant datacenter_industry software_industry electronics_industry',
         [prefix+'frontier_ai',prefix+'microchips'])]
    buildings = {k.split(':')[-1] for root in (game,tech,firefall) for path in (root/'common/buildings').glob('*.txt')
                 for k in definitions(path, allow_duplicates=True)}
    assert len(firms) == 3
    for firm, charter, types, output in expected:
        b = firms['company_ffpa_usa_'+firm]
        expect_art(b, 'company_icons/ffpa_company_usa_' + charter)
        background = {'grid': 'electric_freight', 'mobility': 'heavy_assembly', 'computing': 'cleanroom'}[charter]
        expect_art(b, 'company_icons/company_backgrounds/ffpa_bg_' + background, 'background')
        assert one(b,'potential') == ['country_definition','=','cd:USA']
        assert one(b,'attainable') == [f'ffpa_usa_{charter}_charter_v2','=','yes']
        assert set(one(b,'building_types')) == {'building_'+t for t in types.split()} <= buildings
        assert one(b,'possible_prestige_goods') == output
    print('PASS: five prestige goods and Ford slot 0, three company whitelists.', len(roots)-1, 'content roots.')


def charter():
    button = 'ffpa_usa_charter_launch_button_v2'
    assert fields(JOURNALS['je_ffpa_usa_charter_v2'], 'scripted_button') == [button]
    for gate in (one(BUTTONS[button], 'possible'), TRIGGERS['ffpa_usa_charter_mandate_v2']):
        assert one(gate, 'loyalist_fraction') == parse('value >= 0.30')
        assert one(gate, 'radical_fraction') == parse('value < 0.15')
        assert ('government_legitimacy','>=','65') in entries(gate) and one(gate,'is_at_war') == 'no'
        assert one(one(gate, 'custom_tooltip'), 'NOT') == parse('exists = currently_enacting_law')
    sign = EFFECTS['ffpa_usa_charter_sign_v2']
    order = ['economic_system','basic_law','distribution_of_power','governance_principles']
    choices = list(nested(sign,'ffpa_usa_charter_apply_law_v2'))
    assert [(one(c,'CHAPTER'),one(c,'CHOICE'),one(c,'LAW')) for c in choices] == [
        ('ffpa_usa_charter_'+k+'_v2', str(i), law) for k in order for i,law in enumerate(CHOICES_V2[k],1)]
    assert list(nested(sign,'ffpa_usa_charter_structure_valid_v2')) == ['yes']
    assert list(nested(TRIGGERS['ffpa_usa_charter_can_sign_v2'],'ffpa_usa_charter_structure_valid_v2')) == ['yes']
    assert len(choices) == 16
    print('PASS: one manual charter button, exact thresholds and enactment exclusion, 16 ordered laws and both checks.')


def identity():
    traits = read('interest_group_traits', 'ffpa_usa_interest_group_traits')
    initial = EFFECTS['ffpa_usa_ensure_identity_v2']
    assert len(set(nested(initial, 'set_interest_group_name'))) == 8
    assert set(nested(initial, 'add_ideology')) == {'ideology_ffpa_usa_'+n+'_v2' for n in (
        'defense_baseline', 'commerce_recovery', 'constitutional_republic', 'cautious_liberal',
        'local_autonomy', 'civic_order', 'states_rights', 'agrarian_protection',
        'denominational_tradition', 'labor_defensive')}
    paired = {}
    for branch in fields(one(initial,'if'),'if'):
        for ig, op, block in entries(branch):
            if ig.startswith('ig:') and fields(block, 'if'):
                pair = list(nested(block, 'set_ig_trait'))
                if pair:
                    assert op == '?=' and len(pair) == 2 and ig not in paired
                    neg, pos = (n.split(':')[1] for n in pair)
                    assert one(traits[neg],'max_approval') == 'unhappy'
                    assert one(traits[pos],'min_approval') == ('loyal' if ig == 'ig:ig_intelligentsia' else 'happy')
                    paired[ig] = [neg, pos]
    assert len(paired) == 8 and Counter(sum(paired.values(),[])) == Counter(traits.keys())
    upgrades = [k for k in EFFECTS if k.startswith('ffpa_usa_evolve_ig_')]
    assert len(upgrades) == 7
    for k in upgrades:
        assert any('yes' in nested(b,k) for b in [*EVENTS.values(), *EFFECTS.values()]), k
    aliases = read('scripted_guis','ffpa_usa_party_names_v2')
    assert len(aliases) == 16
    for key, script in aliases.items():
        effect = one(script,'effect')
        branch = one(effect,'if')
        assert one(branch,'limit') == parse('country_definition = cd:USA')
        assert one(branch,'custom_tooltip_no_bullet').startswith('ffpa_party_usa_')
        assert one(one(effect,'else'),'custom_tooltip_no_bullet') == 'ffpa_'+key[9:-3]+'_original_v2'
    print('PASS: eight IGs, ten baseline ideologies, seven evolution hooks, eight trait pairs, 16 party adapters.')


def mandate():
    advance = EFFECTS['ffpa_usa_mandate_advance_v2']
    limits = list(nested(advance, 'limit'))
    for threshold in ('ffpa_usa_mandate_strain_value_v2 >= 12', 'ffpa_usa_mandate_cycle_value_v2 >= 48',
                      'var:ffpa_usa_mandate_cycle_v2 ?= 24'):
        assert parse(threshold) in limits
    for act, cooldown in [('budget',24), ('audit',30), ('relief',36)]:
        stem = 'ffpa_usa_mandate_'+act
        button = BUTTONS[stem+'_button_v2']
        lock = stem+'_cooldown_v2'
        assert parse(f'name = {lock} months = {cooldown}') in nested(button,'set_variable')
        assert lock in nested(TRIGGERS['ffpa_usa_mandate_can_'+act+'_v2'],'has_variable')
        durations = [int(one(m,'months')) for m in nested(button,'add_modifier')]
        assert durations and all(cooldown > n == 12 for n in durations)
    blocks = [*BUTTONS.values(), *EFFECTS.values(), *EVENTS.values()]
    writes = Counter(one(w,'name') if isinstance(w,list) else w for b in blocks for w in nested(b,'set_variable'))
    for i, clause in enumerate(('commerce','fiscal','science','rights'),161):
        stem = 'ffpa_usa_amendment_'+clause
        b = BUTTONS[stem+'_button_v2']
        assert list(nested(b,'ffpa_usa_can_ratify_v2')) == [parse('CLAUSE = '+clause)] * 2
        assert writes[stem+'_v2'] == 1 and list(nested(b,'set_variable')) == [stem+'_v2']
        assert list(nested(b,'change_variable')) == [parse('name = ffpa_usa_mandate_capital_v2 add = -1')]
        assert list(nested(b,'ffpa_sync_usa_amendments_v2')) == ['yes']
        assert list(nested(b,'id')) == ['ffpa_usa_flavor.'+str(i)]
    print('PASS: month 24/48, shutdown at 12, three timed actions and four unique ratifications.')


def check_theme_icons():
    prefix = 'ffpa_icons/ffpa_icon_usa_'
    for journal, art in [('continental_grid', 'interstate_compact'),
                         ('science_frontier', 'science_frontier'),
                         ('federal_mandate', 'mandate_cycle')]:
        expect_art(JOURNALS[f'je_ffpa_usa_{journal}_v2'], prefix + art)
    for art, numbers in {
        'regional_works': [102],
        'interstate_compact': [120, 121, 122, 128],
        'science_frontier': [130, 131, 132, 133, 135, 138],
        'mandate_cycle': [150, 160, 165, 166, 167],
        'amendment_seal': [161, 162, 163, 164],
    }.items():
        for number in numbers:
            expect_art(EVENTS[f'ffpa_usa_flavor.{number}'], prefix + art)
    modifiers = read('static_modifiers', 'ffpa_usa_consolidated_gen')
    for slot, art in [('science_frontier', 'science_frontier'), ('amendments', 'amendment_seal')]:
        variants = [block for key, block in modifiers.items() if key.startswith(f'ffpa_usa_cons_{slot}_')]
        assert variants, slot
        for variant in variants:
            expect_art(variant, prefix + art)


def check_region_and_event_pictures():
    group = read('journal_entry_groups', 'ffpa_usa_regional_works_group')['je_group_ffpa_usa_regional_works']
    banner = 'gfx/interface/illustrations/journal/ffpa_je_group_illu_usa_regional_works.dds'
    assert one(group, 'illustration').strip('"') == banner and (ROOT / banner).is_file()
    pictures = ROOT / 'gfx/event_pictures/ffpa'

    def expect(number, stem, window=None):
        block = EVENTS[f'ffpa_usa_flavor.{number}']
        assert fields(block, 'gui_window') == ([window] if window else []), number
        image = one(block, 'event_image')
        actual = one(image, 'texture').strip('"')
        expected = pictures / f'ffpa_{stem}.dds'
        assert not fields(image, 'video') and ROOT / actual == expected and expected.is_file(), (number, actual)

    expect(100, 'milestone_usa_second_union', 'event_window_superevent_modern')
    expect(140, 'milestone_usa_continental_restored', 'event_window_superevent_modern')
    crops = json.loads((ROOT / 'tools/ffpa_art_crops.json').read_text(encoding='utf-8'))['scenes']
    wide_events = {125, 135}
    for name, numbers in {
        'potomac_rebuild': [101],
        'power_grid': [120, 121, 128, 153],
        'robotics_floor': [123, 124, 125, 129, 154],
        'science_lab': [131, 132, 135, 138],
    }.items():
        stem = f'ffpa_scene_usa_{name}'
        needs_wide = not wide_events.isdisjoint(numbers)
        assert (pictures / f'{stem}_event.dds').is_file(), name
        assert (crops[stem].get('wide') is not False) == needs_wide, name
        assert (pictures / f'{stem}_wide.dds').is_file() == needs_wide, name
        for number in numbers:
            if number in wide_events:
                expect(number, f'scene_usa_{name}_wide', 'event_window_widescreen_classic')
            else:
                expect(number, f'scene_usa_{name}_event')
    print('PASS: regional banner and 16 US event pictures matched to their windows, including two milestones.')


def presentation(roots):
    check_theme_icons()
    check_region_and_event_pictures()
    gui = (ROOT/'gui/ffpa_usa_journal_presentation.gui').read_text()
    guards = read('scripted_guis','ffpa_usa_v2_presentation')
    banners = [one(w,'name').strip('"') for b in JOURNALS.values() for w in fields(b,'widget')
               if one(w,'container') == '"custom_widget_container_je_icon"']
    assert len(set(banners)) == len(banners) == 7
    for name in banners:
        body = gui.split('type '+name+' = ffpa_journal_modifier_banner {')[1].split(' type ',1)[0]
        tests = re.findall(r"GetScriptedGui\('(\w+)'\)", body)
        assert tests[0] == name+'_visible'
        wanted = one(one(guards[tests[0]],'is_valid'),'OR')
        icons = re.findall(r'texture = "([^"]+)"', body)
        assert len(icons) == len(set(icons)) == len(tests)-1 > 0, name
        assert wanted == sum((one(guards[key],'is_valid') for key in tests[1:]), []), name
    bars = read('scripted_progress_bars','ffpa_usa_v2_progress_bars')
    assert len(bars) == 7 and not any('_crisis_bar' in n for n in bars)
    for name, bar in bars.items():
        assert one(bar, 'desc') == name + '_caption'
        assert not fields(bar, 'second_desc'), f'{name}: one counter, one caption'
    assert 'ffpa_usa_science_phases_v2' in gui and 'ffpa_usa_mandate_strain_bar_v2' in gui
    paths = set()
    for source in (read('journal_entry_groups','ffpa_usa_regional_works_group'),
                   read('journal_entries','ffpa_usa_regional_works'),read('company_types','ffpa_usa_companies'),
                   read('prestige_goods','ffpa_usa_prestige_goods'), JOURNALS, EVENTS):
        for key, block in source.items():
            refs = re.findall(r'gfx/[\w/.-]+\.dds', str(block))
            assert refs, key
            paths.update(refs)
    for path in paths:
        actual = next((p/path for p in roots if (p/path).is_file()), None)
        assert actual, path
        with actual.open('rb') as stream:
            header = stream.read(128)
        assert len(header) == 128 and header[:4] == b'DDS ', actual
    print('PASS: seven banners with matching guards, seven bars and', len(paths), 'DDS headers.')


def language():
    banned = re.compile(r'蒸汽起重机|蒸汽磨|银号|银元|羊皮卷|铁皮档案匣|蘸满黑墨|互致礼帽|行会理事|老爷们|托拉斯|马车|'
                        r'telegraph ticker|steam crane|parchment|silver dollar|iron-gall|trust-busting|'
                        r'天火|烈火|铁血|铁序|核浩劫|俱生怨怼|美利坚凯撒|霸权铁蹄|——.*！|拍桌|#ffpa_ink_', re.I)
    options = {one(o,'name') for b in EVENTS.values() for o in fields(b,'option')}
    keys = []
    for lang in ('english','simp_chinese'):
        loc = {}
        for path in (ROOT/'localization'/lang).rglob('*.yml'):
            raw = path.read_bytes()
            relevant = path.name.startswith(('ffpa_usa_','ffpa_na_','ffpa_north_american'))
            for k, v in parse_loc(raw.decode('utf-8-sig'), lang).items():
                if not relevant and not re.search('_(usa|na)_', k):
                    continue
                assert raw.startswith(b'\xef\xbb\xbf') and k not in loc, (path,k)
                loc[k] = v
                assert not banned.search(v), (path,k,v)
                if k in options or re.fullmatch(r'ffpa_(usa|na)_flavor\.\d+\.[a-z]',k):
                    assert not re.search(r'[！!—]',re.sub(r'#!|@[\w-]+!', '', v)), (k,v)
                assert v.count('@money!') == len(re.findall(r'@money!\[[^]]+\|D\]',v)), (k,v)
        assert options <= loc.keys(), options-loc.keys()
        for key, b in EVENTS.items():
            assert all(one(b,f) in loc for f in ('title','desc','flavor')), key
        for alias in read('scripted_guis','ffpa_usa_party_names_v2'):
            assert alias in loc[alias[9:-3]] and loc['ffpa_'+alias[9:-3]+'_original_v2']
        keys.append(set(loc))
    assert keys[0] == keys[1]
    print('PASS:',len(keys[0]),'bilingual keys with BOM, zero L1 / ink / option / money violations.')


class Recovery(Script):
    """Check regional payouts, JE immediates and bar writes with optional IG scopes absent."""
    def __init__(self):
        super().__init__()
        self.effects = EFFECTS
        self.triggers = TRIGGERS
        self.values = catalog('script_values', 'ffpa_usa_v2_common_values','ffpa_usa_v2_presentation')
        self.country.update(inactive=set(), bars={}, owned=set(), capital=None, currently_enacting_law=None)

    def cond(self, block, c=None, p=None):
        c = self.country if c is None else c
        for k, op, v in entries(block):
            if k == 'owns_entire_state_region':
                ok = v in c['owned']
            elif k == 'radical_fraction':
                ok = self.cond(v, {'value':c['radicals']}, c)
            elif k == 'has_inactive_journal_entry':
                ok = v in c['inactive']
            elif k == 'exists' and v.startswith('var:'):
                ok = v[4:] in c['variables']
            elif k.startswith('var:') and op == '?=' and isinstance(v, list):
                target = c['variables'].get(k[4:])
                ok = target is not None and self.cond(v, target, c)
            elif k == 'NOR':
                ok = not self.cond(['OR','=',v],c,p)
            else:
                ok = super().cond([k,op,v],c,p)
            if not ok:
                return False
        return True

    def calc(self, block, c, p=None, result=0):
        if fields(block,'ceiling'):
            assert one(block,'ceiling') == 'yes'
            idx = block.index('ceiling')
            result = math.ceil(super().calc(block[:idx],c,p,result))
            block = block[idx+3:]
        return super().calc(block,c,p,result)

    def run(self, block, c=None, p=None):
        c = self.country if c is None else c
        if isinstance(block,str):
            block = self.effects[block]
        # Delegate complete if/else_if chains to Script without splitting them.
        pending = []
        for k, op, v in entries(block):
            if k == 'add_modifier' and isinstance(v,str):
                v = ['name','=',v]
            if not k.startswith(('je:', 'ig:')) and k != 'add_journal_entry':
                pending.extend([k,op,v])
                continue
            super().run(pending,c,p)
            pending = []
            if k.startswith('ig:'):
                assert op == '?='
            elif k == 'add_journal_entry':
                journal = one(v,'type')
                assert journal not in c['journals'] | c['inactive']
                c['journals'].add(journal)
                for immediate in fields(JOURNALS[journal],'immediate'):
                    self.run(immediate,c,p)
            else:
                assert op == '?='
                if k[3:] in c['journals']:
                    bar = one(v,'set_bar_progress')
                    c['bars'][one(bar,'name')] = self.value(one(bar,'value'),self.scope(),c)
        super().run(pending,c,p)

    def twice(self, name='ffpa_usa_ensure_all_v2'):
        self.run(name)
        first = deepcopy(self.country)
        self.now += 1  # Detect a renewed timed benefit on the next recovery.
        self.run(name)
        assert not self.events and first == self.country, (name,first,self.country,self.events)


def independent_zones():
    retired = re.compile(
        r'ffpa_na_(?:homebase|readiness|origin|legacy|interstate_compact|frontier_foundation|'
        r'propose_compact|coordinate_standards|grant_readiness|trade_|standards_|mutual_aid)|'
        r'ffpa_usa_inherited_readiness|ffpa_na_flavor\.(?:10|12)\d\b|'
        r'ffpa_usa_strain_(?:politics|grid|science)_(?:full|light)_v2')
    for folder in ('common', 'events', 'localization', 'gui'):
        for path in (ROOT / folder).rglob('ffpa*.*'):
            if path.suffix in ('.txt', '.gui', '.yml'):
                match = retired.search(path.read_text(encoding='utf-8-sig'))
                assert not match, (path, match[0])
    pulse = ACTIONS['ffpa_na_country_monthly_v2']
    formation = ACTIONS['ffpa_na_formed_v2']
    for tag in EXPECTED_TAGS:
        sim = Recovery()
        c = sim.country
        c['country_definition'] = 'cd:' + tag
        assert sim.cond(one(pulse, 'trigger')) and not sim.cond(one(formation, 'trigger'))
        sim.run(one(pulse, 'effect'))
        assert not (c['journals'] or c['variables'] or c['modifiers'] or sim.events)
        c['is_revolutionary'] = 'yes'
        assert not sim.cond(one(pulse, 'trigger'))

    names = ('potomac', 'atlantic', 'great_lakes', 'mississippi_south', 'plains_texas', 'pacific_west')
    assert set(read('static_modifiers', ZONES)) == {f'ffpa_na_zone_{name}_v2' for name in names}
    assert {k for k in EVENTS if k.startswith('ffpa_na_')} == {f'ffpa_na_flavor.{i}' for i in range(110,116)}
    for index, name in enumerate(names):
        regions = fields(TRIGGERS[f'ffpa_na_owns_zone_{name}_v2'], 'owns_entire_state_region')
        assert len(regions) == (3, 6, 5, 5, 6, 6)[index]
        event_id = f'ffpa_na_flavor.{110 + index}'
        event = EVENTS[event_id]
        modifier = f'ffpa_na_zone_{name}_v2'
        for tag in ('cd:ZZZGEORGIA', 'cd:USA'):
            sim = Recovery()
            c = sim.country
            c['country_definition'] = tag
            c['owned'].update(regions[:-1])
            sim.run('ffpa_na_v2_monthly_zones')
            assert not sim.events
            c['owned'].add(regions[-1])
            sim.run('ffpa_na_v2_monthly_zones')
            sim.run('ffpa_na_v2_monthly_zones')
            assert sim.events == [event_id] and sim.cond(one(event, 'trigger'))
            c['states'] = [sim.scope(state_region='s:' + r) for r in [*regions, 'STATE_ALASKA']]
            sim.run(one(event, 'immediate'))
            assert not sim.cond(one(event, 'trigger'))
            assert c['variables'] == {f'ffpa_na_zone_{name}_fired_v2': 1}
            assert c['modifiers'] == ({modifier: (60, 1)} if index == 0 else {})
            for state in c['states']:
                rewarded = index > 0 and state['state_region'] != 's:STATE_ALASKA'
                assert state['modifiers'] == ({modifier: (72, 1)} if rewarded else {})
            c['states'] = []
            if tag != 'cd:USA':
                c['country_definition'] = 'cd:USA'
                sim.run(one(formation, 'effect'))
            sim.events.clear()
            c['owned'].remove(regions[-1])
            sim.run('ffpa_na_v2_monthly_zones')
            c['owned'].add(regions[-1])
            sim.run('ffpa_na_v2_monthly_zones')
            assert not sim.events and not sim.cond(one(event, 'trigger'))
    print('PASS: 15 founders without journals, six rewards before/after formation, partial ownership and replay.')


def recovery():
    layers = {
        'politics': ('settlement_half', 'settlement_complete'),
        'grid': ('grid_half', 'grid_complete'),
        'science': ('science_stage1_complete', 'science_stage2_complete'),
    }
    modifiers = read('static_modifiers', 'ffpa_usa_v2_opening_modifiers')
    assert set(modifiers) == {f'ffpa_usa_strain_{layer}_{tier}_v2'
                              for layer in layers for tier in ('mid', 'half')}
    for layer, field, initial, reduced in (
        ('politics', 'country_legitimacy_base_add', -8, -5),
        ('grid', 'state_infrastructure_mult', -0.12, -0.075),
        ('science', 'country_tech_research_speed_mult', -0.12, -0.075),
    ):
        assert float(one(modifiers[f'ffpa_usa_strain_{layer}_mid_v2'], field)) == initial
        assert float(one(modifiers[f'ffpa_usa_strain_{layer}_half_v2'], field)) == reduced
    for phases in product(range(3), repeat=3):
        sim = Recovery()
        c = sim.country
        expected = set()
        for (layer, milestones), phase in zip(layers.items(), phases):
            for milestone in milestones[:phase]:
                c['variables'][f'ffpa_usa_{milestone}_v2'] = 1
            for index, tier in enumerate(('mid', 'half')):
                # Seed conflicting modifiers to verify repair and milestone precedence.
                key = f'ffpa_usa_strain_{layer}_{tier}_v2'
                c['modifiers'][key] = (math.inf, 1)
                if phase == index:
                    expected.add(key)
        sim.twice('ffpa_usa_sync_opening_strains_v2')
        assert set(c['modifiers']) == expected, phases

    sim = Recovery()
    c = sim.country
    values = c['variables']
    values.update(ffpa_usa_settlement_progress_v2=47, ffpa_usa_grid_progress_v2=23, ffpa_usa_science_progress_v2=8)
    c['inactive'].add('je_ffpa_usa_charter_v2')
    sim.twice()
    assert not any('readiness' in k or k.startswith('ffpa_na_') for k in values)
    assert {k for k in c['modifiers'] if k.startswith('ffpa_usa_strain_')} == {
        f'ffpa_usa_strain_{layer}_mid_v2' for layer in layers}
    assert not any('_choice_' in k or '_const_' in k or '_doctrine_' in k for k in values)
    assert c['bars'] == {'ffpa_usa_settlement_bar_v2':47, 'ffpa_usa_grid_bar_v2':23,
                         'ffpa_usa_science_bar_v2':8, 'ffpa_usa_mainland_bar_v2':0}
    sim = Recovery()
    sim.country['variables'].update(ffpa_usa_grid_complete_v2=1, ffpa_usa_science_stage1_complete_v2=1,
                                    ffpa_usa_industry_baseline_v2=41)
    sim.twice()
    assert sim.country['variables']['ffpa_usa_industry_target_v2'] == 52
    assert 'ffpa_usa_strain_science_half_v2' in sim.country['modifiers']
    subprocess.run([sys.executable, str(ROOT/'tools/generate_usa_consolidated_modifiers.py'), '--check'], check=True)
    slots_by_id = read('static_modifiers','ffpa_usa_consolidated_gen')
    assert len([k for k in EFFECTS if k.startswith('ffpa_sync_usa_')]) == 5
    for policy, capital, path in product((1,2),(1,2,3),(1,2)):
        sim = Recovery()
        c = sim.country
        flags = ('settlement_complete','grid_complete','industry_complete','science_stage1_complete',
                 'science_stage2_complete','science_stage3_complete','continental_union_complete',
                 'amendment_commerce','amendment_fiscal','amendment_science','amendment_rights','charter_signed')
        chosen = ('const_works','const_titles','const_rep','const_oversight','science_stage1_choice',
                  'science_stage2_choice','science_stage3_choice','americas_doctrine')
        c['variables'].update({'ffpa_usa_'+k+'_v2':1 for k in flags})
        c['variables'].update({'ffpa_usa_'+k+'_v2':path for k in chosen})
        c['variables'].update(ffpa_usa_industry_policy_v2=policy, ffpa_usa_capital_choice_v2=capital,
                              ffpa_usa_mandate_cycle_v2=23, ffpa_usa_mandate_act_v2=3)
        sim.twice()
        assert c['bars']['ffpa_usa_mandate_cycle_bar_v2'] == 23
        permanent = {m for m,(end,_) in c['modifiers'].items() if math.isinf(end)}
        assert len(permanent) == 6 and permanent <= slots_by_id.keys(), permanent
        assert sum(int(x) for m in permanent for x in fields(slots_by_id[m],'country_max_companies_add')) == 3-policy
    print('PASS: repeated recovery, 27 independent relief combinations, industry and 12 end states, six slots and +1/+2.')
    print('NOT TESTED: engine saves, native dispatch, production, AI, diplomacy, popups and rendering.')

def lifecycle():
    formation = one(ACTIONS['ffpa_na_formed_v2'],'effect')
    for tag, revolutionary in [('cd:CAN','no'),('cd:USA','yes')]:
        sim = Recovery()
        c = sim.country
        c['owned'].add('STATE_DISTRICT_OF_COLUMBIA')
        assert sim.cond(one(ACTIONS['ffpa_na_formed_v2'], 'trigger'))
        sim.run(formation)
        first = deepcopy(c)
        sim.run(formation)
        assert first == c and sim.events == ['ffpa_usa_flavor.100','ffpa_usa_flavor.101']
        assert c['bars']['ffpa_usa_mainland_bar_v2'] == 1
        assert {k for k in c['modifiers'] if k.startswith('ffpa_usa_strain_')} == {
            f'ffpa_usa_strain_{layer}_mid_v2' for layer in ('politics', 'grid', 'science')}
        assert sim.cond(one(ACTIONS['ffpa_na_formed_v2'], 'trigger'))
        c.update(country_definition=tag, is_revolutionary=revolutionary)
        assert sim.cond(one(ACTIONS['ffpa_na_formed_v2'], 'trigger'))
        sim.run(formation)
        assert not any(k.startswith(('ffpa_na_legacy_', 'ffpa_usa_strain_', 'ffpa_usa_union_')) for k in c['modifiers'])
        assert not {'ffpa_usa_union_mandate_active_v2','ffpa_usa_et_active_v2'} & c['variables'].keys()
        assert 'ffpa_usa_inherited_readiness_v2' not in c['variables']
        assert not sim.cond(one(JOURNALS['je_ffpa_usa_continental_union_v2'],'possible'))
    sim = Recovery()
    sim.country['owned'].update(fields(TRIGGERS['ffpa_usa_owns_all_49_mainland_v2'],'owns_entire_state_region'))
    sim.run('ffpa_usa_refresh_union_v2')
    event = EVENTS['ffpa_usa_flavor.140']
    assert sim.cond(one(event,'trigger'))
    sim.run(one(event,'immediate'))
    sim.run('ffpa_usa_refresh_union_v2')
    assert sim.events == ['ffpa_usa_flavor.140'] and not sim.cond(one(event,'trigger'))

    # Use the fifth act for its deterministic month-24 hearing. Expire the one-day
    # pulse lock manually between months, retaining it for a repeated call that day.
    for failed in (False,True):
        sim = Recovery()
        c = sim.country
        values = c['variables']
        c.update(government_legitimacy=65, radicals=0.11, scaled_debt=0.8 if failed else 0)
        values.update(ffpa_usa_settlement_complete_v2=1)
        sim.run('ffpa_usa_ensure_all_v2')
        sim.run(parse('ffpa_usa_mandate_sign_v2 = { ACT = 5 }'))
        for month in range(1, (12 if failed else 48)+1):
            values.pop('ffpa_usa_mandate_pulsed_v2', None)
            sim.run('ffpa_usa_union_mandate_v2_monthly')
            sim.run('ffpa_usa_union_mandate_v2_monthly')
            assert values['ffpa_usa_mandate_cycle_v2'] == month
        if not failed:
            assert sim.events == ['ffpa_usa_flavor.156','ffpa_usa_flavor.160']
            assert values['ffpa_usa_mandate_capital_v2'] == 1
        else:
            assert sim.events == ['ffpa_usa_flavor.165'] and values['ffpa_usa_mandate_strain_v2'] == 12
            c['scaled_debt'] = 0
            for _ in range(12):
                sim.run('ffpa_usa_mandate_recover_v2')
            assert sim.events[-1] == 'ffpa_usa_flavor.167' and 'ffpa_usa_mandate_repair_v2' not in values
            assert c['modifiers']['ffpa_usa_mandate_shutdown_v2'][0] == 48
    print('PASS: formation replay, exit, revolution, mainland lock, same-day double pulse, hearing, success and repair.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('game', 'techres', 'firefall'):
        parser.add_argument('--' + name + '-root', type=Path, required=True)
    args = parser.parse_args()
    check_dispatch()
    regions(args.firefall_root)
    companies(args.game_root, args.techres_root, args.firefall_root)
    charter()
    identity()
    mandate()
    presentation([ROOT, args.firefall_root, args.techres_root, args.game_root])
    language()
    independent_zones()
    lifecycle()
    recovery()
