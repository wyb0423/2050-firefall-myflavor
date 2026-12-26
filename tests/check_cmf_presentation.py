"""Static CMF contracts and exhaustive arithmetic cases; no engine/UI simulation.

python3 tests/check_cmf_presentation.py --game-root GAME --cmf-root CMF \
    --upstream KAI --upstream TECHRES --upstream WWR \
    --upstream FIREFALL --upstream FIREFALL_COMPAT
"""
import argparse
import itertools
import json
from pathlib import Path
import re
from script_support import ROOT, definitions, entries, fields, journal_outcome, one, parse
from validate_localization import parse as parse_loc

def progress_presentation(key, block):
    assert fields(block, 'scripted_progress_bar'), key
    assert all(one(widget, 'container').strip('"') != 'com_custom_widget_container_scripted_progress_bars'
               for widget in fields(block, 'widget')), key
    return 'native'


def gui_declarations(files):
    """Resolve FFPA declarations and instances even when no journal mounts them."""
    templates, bases, instances = {}, {}, {}
    banners = {}
    for file, root in files.items():
        instances[file] = set()
        for i, block in enumerate(root):
            if not isinstance(block, list):
                continue
            key, name = root[i-2:i]
            if key == 'template':
                assert name not in templates, (file, name)
                templates[name] = block
            elif key == 'types':
                # The types reader does not register templates in this scope.
                for j, body in enumerate(block):
                    if not isinstance(body, list):
                        continue
                    assert j >= 4 and block[j-4] == 'type' and block[j-2] == '=', (
                        file, name, 'expected a type declaration', block[j-2:j])
                    widget, parent = block[j-3], block[j-1]
                    assert widget not in bases, (file, widget)
                    bases[widget] = parent
                    if parent == 'ffpa_journal_modifier_banner':
                        banners[widget] = body
            elif name == '=' and (key.startswith('ffpa_') or fields(block, 'name')):
                assert one(block, 'name') == f'"{key}"', (file, key)
                assert key not in instances[file], (file, key)
                instances[file].add(key)

    assert 'ffpa_banner_icon' in templates, 'Missing top-level ffpa_banner_icon template'
    banner = templates['ffpa_banner_icon']
    assert one(banner, 'using') == 'tooltip_se' and one(banner, 'size') == ['35', '35'], banner
    icon_count = 0
    for widget, body in banners.items():
        assert body[:2] == ['blockoverride', '"buffs"'], widget
        icons = fields(body[2], 'icon')
        assert icons, widget
        for icon in icons:
            assert one(icon, 'using') == 'ffpa_banner_icon', widget
            assert not fields(icon, 'size'), (widget, 'overrides template size')
            assert one(icon, 'texture') != '""' and one(icon, 'tooltip') != '""', widget
        icon_count += len(icons)
    assert icon_count == 202, icon_count
    for file, names in instances.items():
        assert names <= bases.keys(), (file, 'undefined GUI types', names - bases.keys())
    return bases, instances


def gui_container_checks(journal_gui, phase_gui):
    """Check mounted root types and direct children, including inherited types."""
    files = {file.name: parse(file.read_text()) for file in (ROOT / 'gui').glob('*.gui')}
    local_bases, instances = gui_declarations(files)
    bases = dict(re.findall(r'\btype\s+(\w+)\s*=\s*(\w+)\s*\{', phase_gui))
    bases.update(local_bases)

    def base(name):
        while name in bases:
            name = bases[name]
        return name

    boxes = {'hbox', 'vbox'}
    containers = {'container', 'flowcontainer'}

    def check(parent, child, context):
        assert not (base(parent) in containers and base(child) in boxes), (
            f'{context}: {parent} cannot directly contain {child} ({base(child)})')

    def walk(block, parent, context):
        for i, child in enumerate(block):
            if not isinstance(child, list):
                continue
            if i >= 4 and block[i-4] == 'type' and block[i-2] == '=':
                walk(child, block[i-3], context)
            elif i >= 2 and block[i-1] == '=' and block[i-2] != 'item':
                name = block[i-2]
                check(parent, name, context)
                walk(child, name, context)
            else:
                # Datamodel items and block overrides insert into the parent.
                walk(child, parent, context)

    mounts = dict((name, kind) for kind, name in re.findall(
        r'\b(flowcontainer|container)\s*=\s*\{\s*name\s*=\s*"([^"]+)"', journal_gui))
    checked = set()
    usa_file = 'ffpa_usa_journal_presentation.gui'
    usa_banners = {
        'federal_settlement': 'ui_settlement', 'charter': 'ui_charter', 'continental_grid': 'grid',
        'advanced_industry': 'industry', 'science_frontier': 'science',
        'continental_union': 'ui_union', 'federal_mandate': 'ui_mandate',
    }
    usa_widgets = []
    for file in (ROOT / 'common/journal_entries').glob('*.txt'):
        for journal, block in definitions(file).items():
            for widget in fields(block, 'widget'):
                gui = ROOT / one(widget, 'gui').strip('"')
                if not gui.exists():
                    continue
                name = one(widget, 'name').strip('"')
                container = one(widget, 'container').strip('"')
                assert container in mounts, (journal, container)
                assert name in bases, (journal, name)
                assert name in instances[gui.name], (journal, gui.name, name)
                if gui.name == usa_file:
                    usa_widgets.append(name)
                    if container == 'custom_widget_container_je_icon':
                        stem = journal.removeprefix('je_ffpa_usa_').removesuffix('_v2')
                        assert name == f'ffpa_usa_{usa_banners[stem]}_effects_v2', (journal, name)
                check(mounts[container], name, journal)
                checked.add(name)
    # Seven USA banners, the science phases and the mandate crisis row.
    assert len(usa_widgets) == 9 and all(name.endswith('_v2') for name in usa_widgets), usa_widgets
    assert sorted(usa_widgets) == sorted(instances[usa_file]), usa_widgets
    for name, content in files.items():
        walk(content, '', name)
    return len(checked)


def arithmetic_checks():
    """Interpret only the arithmetic/condition subset used by these three formulas."""
    values = definitions(ROOT / 'common/script_values/ffpa_permanent_governance_values.txt')
    supply = definitions(ROOT / 'common/scripted_triggers/ffpa_permanent_governance_triggers.txt')
    def number(v, state):
        if isinstance(v, list):
            return calc(v, state)
        if v == '$THRESHOLD$':
            return number(state['_root']['threshold'], state)
        if v.startswith('root.'):
            return number(v[5:], state.get('_root', state))
        if v in values:
            return calc(values[v], state)
        if v.startswith('var:'):
            return state.get(v, 0)
        return float(v)
    def condition(block, state):
        tests = []
        for key, op, val in entries(block):
            if key in ('OR', 'AND', 'NOT'):
                children = [condition([k, o, v], state) for k, o, v in entries(val)]
                tests.append(any(children) if key == 'OR' else not all(children) if key == 'NOT' else all(children))
            elif key.startswith('var:') and op == '?=':
                tests.append(key in state and state[key] == number(val, state))
            elif key == 'any_country':
                tests.append(any(condition(val, item) for item in state.get('countries', [])))
            elif key == 'ffpa_tur_capital_external_pressure_v2':
                tests.append((state.get('infamy', 0) >= 50 or state.get('embargo', False)) == (val == 'yes'))
            elif key == 'ffpa_tur_capital_grain_above_v2':
                tests.append(condition(supply[key], dict(state, threshold=one(val, 'THRESHOLD'))))
            elif isinstance(val, list):
                if op == '?=' and key not in state:
                    tests.append(False)
                else:
                    tests.append(condition(val, dict(state[key], _root=state.get('_root', state))))
            elif key in values:
                a, b = number(key, state), number(val, state)
                tests.append({'=': a == b, '>=': a >= b, '<': a < b, '>': a > b, '<=': a <= b}[op])
            elif key in ('has_law_or_variant', 'has_variable', 'has_modifier', 'has_journal_entry'):
                tests.append(val in state.get(key, set()))
            else:
                actual = state.get(key, 0)
                wanted = val if val in ('yes', 'no') else number(val, state)
                tests.append({'=': lambda: actual == wanted, '>=': lambda: actual >= wanted,
                              '<': lambda: actual < wanted, '>': lambda: actual > wanted, '<=': lambda: actual <= wanted}[op]())
        return all(tests)
    def calc(block, state, result=0):
        taken = False
        for key, _, val in entries(block):
            if key in ('if', 'else_if', 'else'):
                if key == 'if':
                    taken = False
                eligible = key == 'else' or condition(one(val, 'limit'), state)
                if not taken and eligible:
                    result = calc([x for k, op, v in entries(val) if k != 'limit' for x in (k, op, v)], state, result)
                    taken = True
            elif key == 'value': result = number(val, state)
            elif key == 'add': result += number(val, state)
            elif key == 'subtract': result -= number(val, state)
            elif key == 'multiply': result *= number(val, state)
            elif key == 'min': result = max(result, number(val, state))
            elif key == 'max': result = min(result, number(val, state))
            else: assert key == 'desc', key
        return result
    monthly_change = 'ffpa_tur_register_monthly_balance_change_v1'
    bars = definitions(ROOT / 'common/scripted_progress_bars/ffpa_permanent_governance_progress_bars.txt')
    forecast = definitions(ROOT / 'common/script_values/ffpa_journal_forecasts.txt')
    effects = definitions(ROOT / 'common/scripted_effects/ffpa_permanent_governance_effects.txt')
    monthly_bar = one(bars['ffpa_tur_register_balance_bar_v1'], 'monthly_progress')
    assert len(fields(one(monthly_bar, 'if'), 'add')) == 9
    values.update(forecast)
    reserve_bar = one(bars['ffpa_tur_capital_reserve_bar_v1'], 'monthly_progress')
    embargo = one(one(supply['ffpa_tur_capital_external_pressure_v2'], 'OR'), 'any_country')
    assert ('country_rank', '>=', 'rank_value:major_power') in list(entries(embargo))
    assert one(one(embargo, 'has_diplomatic_pact'), 'type') == 'embargo'
    assert one(forecast['ffpa_tur_register_balance_bar_v1_monthly_total'], 'value') == monthly_change
    register_tick = one(effects['ffpa_monthly_tur_register_v1'], 'if')
    assert any(one(item, 'value') == monthly_change for item in fields(register_tick, 'set_variable')
               if fields(item, 'name') == ['ffpa_tur_register_monthly_change_v1'])
    assert number(monthly_change, {'has_modifier': {'ffpa_tur_register_audit_cost_v1'}}) == 0
    count = 1
    for bureaucracy, legitimacy, default, radical, balance, stage, law, share in itertools.product(
            (-1, 0), (44, 45, 74, 75), ('yes', 'no'), (.14, .15, .25, .35),
            (10, 50, 90), (0, 1), ('other', 'law_type:law_autocracy'), (0, .2, .8)):
        state = {'bureaucracy': bureaucracy, 'government_legitimacy': legitimacy, 'in_default': default,
                 'radical_fraction': {'value': radical}, 'var:ffpa_tur_register_balance_v1': balance,
                 'var:ffpa_tur_center_reform_stage_v2': stage, 'has_law_or_variant': {law},
                 'has_variable': {'ffpa_tur_register_balance_v1', 'ffpa_tur_center_reform_stage_v2', 'ffpa_tur_center_unincorporated_fraction_v2', 'ffpa_tur_center_tax_waste_fraction_v2'},
                 'var:ffpa_tur_center_unincorporated_fraction_v2': share,
                 'var:ffpa_tur_center_tax_waste_fraction_v2': share}
        target = 50 + (12 if law.endswith('autocracy') else 0) + (4 if legitimacy >= 75 else -8 if legitimacy < 45 else 0)
        target -= min(24, share * 40) + min(18, share * 30) * (.6 if stage else 1)
        target -= 22 if radical >= .35 else 14 if radical >= .25 else 6 if radical >= .15 else 0
        target -= 15 if default == 'yes' else 12 if bureaucracy < 0 else 0
        target = max(0, min(100, target))
        assert abs(number('ffpa_tur_center_target_v2', state) - target) < 1e-8
        for policy, bias in ((None, 0), ('audit', .25), ('provincial_roll', -.25)):
            state['has_modifier'] = {f'ffpa_tur_register_{policy}_cost_v1'} if policy else set()
            change = number(monthly_change, state)
            assert abs(change - max(-2.5, min(2.5, .15 * (target - balance) + bias))) < 1e-8
            assert abs(calc(monthly_bar, state) - change) < 1e-8
        count += 1
    for stage, powerful, law, levies, compact, survey in itertools.product(range(4), ('yes','no'), ('other','law_type:law_serfdom','law_type:law_tenant_farmers'), (False,True), (False,True), range(3)):
        state = {'var:ffpa_byz_military_reform_stage_v1': stage, 'ig:ig_landowners': {'is_powerful': powerful},
                 'has_law_or_variant': {law} | ({'law_type:law_peasant_levies'} if levies else set()),
                 'has_modifier': {'ffpa_byz_western_provincial_tax_compact'} if compact else set(),
                 'has_variable': {'ffpa_byz_western_cadastre_choice_v2'} if survey else set(),
                 'var:ffpa_byz_western_cadastre_choice_v2': survey}
        state['has_variable'].update(('ffpa_byz_military_reform_stage_v1', 'ffpa_byz_polity_route_v2'))
        state.update({'ig:ig_armed_forces': {'is_powerful': 'yes'}, 'infamy': 50,
                      'var:ffpa_byz_polity_route_v2': 3,
                      'has_journal_entry': {'je_ffpa_byz_restore_balkans', 'je_ffpa_byz_restore_italia'}})
        expected = .30 + (.30 if powerful == 'yes' else 0) + .25 + .25
        expected += .6 if law.endswith(':law_serfdom') else .3 if law.endswith(':law_tenant_farmers') else 0
        expected += .4 if stage == 0 and levies else 0
        expected *= .5 if stage >= 2 else 1
        expected += .70 - (.25 if survey == 1 else 0)
        assert abs(calc(values['ffpa_byz_dynatoi_monthly_pressure_gain_v1'], state) - expected) < 1e-8
        count += 1
    for anomalies, famine, completed, war, pressure, egypt in itertools.product(
            itertools.product((False, True), repeat=4), ('yes', 'no'), (False, True), ('yes', 'no'), (False, True), (False, True)):
        grain, transport, electricity, access = anomalies
        threshold = .35 if completed else .25
        state = {'market_capital': {'market': {'mg:grain': {'market_goods_pricier': threshold+.01 if grain else threshold}}},
                 'capital': {'sg:transportation': {'state_goods_pricier': threshold+.01 if transport else threshold},
                             'sg:electricity': {'state_goods_pricier': threshold+.01 if electricity else threshold},
                             'market_access': .84 if access else .85}, 'ffpa_tur_capital_has_famine_v1': famine,
                 'has_variable': {'ffpa_tur_black_sea_lifeline_complete_v1','ffpa_tur_gate_of_two_continents_complete'} if completed else set(),
                 'is_at_war': war, 'infamy': 50 if pressure else 0}
        assert calc(values['ffpa_tur_capital_supply_anomaly_count_v1'],state) == sum(anomalies)
        # A missing seat, market or good suppresses only its own price signal.
        for extra in ({}, {'market_capital': {}}, {'market_capital': {'market': {}}}):
            partial = {k: v for k, v in state.items() if k != 'market_capital'}
            partial.update(extra)
            assert calc(values['ffpa_tur_capital_supply_anomaly_count_v1'], partial) == sum(anomalies[1:])
        no_city = {k: v for k, v in state.items() if k != 'capital'}
        assert calc(values['ffpa_tur_capital_supply_anomaly_count_v1'], no_city) == int(grain)
        if egypt:
            state['has_variable'].add('ffpa_tur_egypt_grain_corridor_v3')
        actual = calc(values['ffpa_tur_capital_monthly_reserve_change_v1'],state)
        expected = (3,1,-2,-5,-8)[sum(anomalies)] - (10 if famine == 'yes' else 0) + int(completed) + int(egypt)
        if pressure: expected -= 2
        if war == 'yes': expected -= 1
        rows = sum(number(f'ffpa_tur_capital_reserve_bar_v1_delta_{i}', state) for i in range(1, 11))
        assert actual == expected == calc(reserve_bar, state) == rows
        for reserve in (0,1,50,99,100): assert 0 <= max(0,min(100,reserve+actual)) <= 100
        count += 1
    pulse = definitions(ROOT/'common/scripted_effects/ffpa_permanent_governance_effects.txt')['ffpa_monthly_tur_capital_supply_v1']
    assert any(fields(v,'add') == ['ffpa_tur_capital_monthly_reserve_change_v1'] for v in fields(pulse,'change_variable'))
    return count


def tur_gate_banner_checks(loc):
    gui = parse((ROOT / 'gui/ffpa_eastern_mediterranean_cmf.gui').read_text(encoding='utf-8-sig'))
    group = gui[gui.index('ffpa_governance_effect_widgets') + 1]
    name = 'ffpa_tur_gate_cmf_icons'
    widget = group[group.index(name) + 3]
    assert widget[:2] == ['blockoverride', '"buffs"']
    buffs = widget[2]
    # A single state bonus must not bind the journal to lists of states or timed modifiers.
    assert 'datamodel' not in str(widget), name
    visible = one(buffs, 'visible')
    guard = name + '_visible'
    assert 'JournalEntry.IsActive' in visible and f"GetScriptedGui('{guard}')" in visible
    assert 'SetRoot(JournalEntry.GetCountry.MakeScope)' in visible
    guards = definitions(ROOT / 'common/scripted_guis/ffpa_permanent_governance_cmf.txt')
    assert one(guards[guard], 'scope') == 'country'
    region = one(one(guards[guard], 'is_valid'), 's:STATE_EASTERN_THRACE')
    state = one(region, 'any_scope_state')
    mod = 'ffpa_tur_straits_construction_drive'
    assert one(state, 'owner') == 'ROOT' and one(state, 'has_modifier') == mod
    modifiers = definitions(ROOT / 'common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt')
    icon = one(buffs, 'icon')
    assert one(icon, 'using') == 'ffpa_banner_icon' or one(icon, 'size') == ['35', '35']
    assert one(icon, 'texture').strip('"') == one(modifiers[mod], 'icon')
    for strings in loc.values():
        tooltip = strings[one(icon, 'tooltip').strip('"')]
        assert f"GetStaticModifier('{mod}').GetDesc" in tooltip and '$STATE_EASTERN_THRACE$' in tooltip


def check_state_icon(gui, loc, modifiers, guard, mod, tip):
    assert 'State.GetTimedModifiers' not in gui and 'TimedModifier.GetName' not in gui
    assert gui.count(f'tooltip = "{tip}"') == 1
    before = gui.split(f'tooltip = "{tip}"')[0]
    icon = before.rsplit('icon = {', 1)[1]
    assert 'using = ffpa_banner_icon' in icon or ('size = { 35 35 }' in icon and 'using = tooltip_se' in icon)
    assert f'texture = "{one(modifiers[mod], "icon")}"' in icon
    assert f"GetScriptedGui('{guard}')" in before.rsplit('blockoverride "buffs"', 1)[1]
    for catalog in loc.values():
        assert f"GetStaticModifier('{mod}').GetDesc" in catalog[tip]


def governance_effect_checks(loc):
    gui = (ROOT / 'gui/ffpa_eastern_mediterranean_cmf.gui').read_text()
    modifiers = definitions(ROOT / 'common/static_modifiers/ffpa_permanent_governance_modifiers.txt')
    guards = definitions(ROOT / 'common/scripted_guis/ffpa_permanent_governance_cmf.txt')
    covered = set()
    for guard, mod in re.findall(r"GetScriptedGui\('([^']+)'\)[^\n]+\n\s+(?:using = ffpa_banner_icon|using = tooltip_se\n\s+size = \{ 35 35 \})\n\s+texture = \"\[JournalEntry.GetCountry.GetTimedModifier\('([^']+)'\).GetIcon", gui):
        assert one(one(guards[guard], 'is_valid'), 'has_modifier') == mod
        assert f"GetTimedModifier('{mod}').GetTooltip" in gui
        covered.add(mod)
    state_mod = 'ffpa_tur_capital_supply_failure_state_v1'
    state_mods = {state_mod} | {m for m in modifiers if m.startswith(('ffpa_tur_capital_city_', 'ffpa_tur_capital_granary_city_'))}
    for mod in state_mods:
        guard = mod + '_icon_visible'
        state = one(one(guards[guard], 'is_valid'), 'any_scope_state')
        assert one(state, 'has_modifier') == mod
        check_state_icon(gui, loc, modifiers, guard, mod, mod + '_icon_tt')
    mod = 'ffpa_byz_new_rome_construction_drive'
    guard = 'ffpa_byz_restore_new_rome_cmf_icons_visible'
    assert one(one(one(one(guards[guard], 'is_valid'), 'OR'), 'any_scope_state'), 'has_modifier') == mod
    eastern = definitions(ROOT / 'common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt')
    check_state_icon(gui, loc, eastern, guard, mod, mod + '_icon_tt')
    retired = {'ffpa_tur_capital_supply_expenses_v2', 'ffpa_tur_center_reform_tax_v2',
               'ffpa_tur_center_reform_audit_v2', *(f'ffpa_tur_center_legacy_{i}_v2' for i in range(1, 7)),
               *(f'ffpa_byz_public_{p}_intact_v1' for p in ('law', 'welfare', 'recognition'))}
    assert retired <= modifiers.keys() and not retired & covered
    assert set(modifiers) - retired <= covered | state_mods, set(modifiers) - retired - covered - state_mods
    generated = definitions(ROOT / 'common/static_modifiers/ffpa_consolidated_modifiers_gen.txt')
    current = {m for m in generated if m.startswith(('ffpa_cons_byz_public_', 'ffpa_cons_tur_center_'))}
    assert len(current) == 15 and current <= covered
    for name in ('ffpa_byz_public', 'ffpa_tur_register', 'ffpa_tur_commonwealth', 'ffpa_tur_frontier'):
        body = gui.split('type ' + name + '_cmf_icons =', 1)[1].split('\n }\n', 1)[0]
        outer = name + '_cmf_icons_visible' + ('_v3' if name == 'ffpa_tur_frontier' else '')
        assert f"GetScriptedGui('{outer}')" in body.split('icon = {', 1)[0]
        rendered = re.findall(r"GetTimedModifier\('([^']+)'\).GetIcon", body)
        gates = fields(one(one(guards[outer], 'is_valid'), 'OR'), 'has_modifier')
        assert sorted(rendered) == sorted(gates) and len(set(rendered)) == len(rendered), name
    assert {f'ffpa_tur_commonwealth_{m}_v3' for m in ('backlash_mid', 'backlash_high', 'setback')} <= covered
    assert {f'ffpa_tur_frontier_mobilization_{r}_v3' for r in ('porte', 'republic', 'directorate')} <= covered
    for lang in loc:
        assert len({m for m in modifiers if loc[lang][m] == loc[lang][state_mod]}) == 1
    return len(covered | state_mods)


def outcome_preview_checks(loc):
    # The native "possible event effects" control already provides the outer tooltip.
    def check(key, strings, path=()):
        assert key not in path, path
        text = strings[key]
        assert 'tooltip:' not in text and 'GetTooltipTag' not in text, (path, key)
        for ref in re.findall(r'\$([\w.-]+)\$', text):
            if ref in strings:
                check(ref, strings, path + (key,))
    for lang, strings in loc.items():
        previews = [key for key in strings if key.startswith('je_ffpa_') and key.endswith('_preview')]
        assert len(previews) >= 59, lang
        for key in previews:
            check(key, strings)
            detail = key.removesuffix('_preview') + '_details'
            if detail in strings:
                assert '$' + detail + '$' in strings[key], (lang, key)


def tur_gate_preview_checks(loc):
    journals = definitions(ROOT / 'common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt')
    outcome = journal_outcome(journals['je_ffpa_tur_gate_of_two_continents'], 'complete')
    assert one(one(one(outcome, 'effect'), 'trigger_event'), 'id') == 'ffpa_flavor.4'
    desc = one(outcome, 'event_outcome_desc')
    key = one(one(one(desc, 'first_valid'), 'triggered_desc'), 'desc')
    event = definitions(ROOT / 'events/ffpa_eastern_mediterranean_events.txt')['ffpa_flavor.4']
    modifiers = definitions(ROOT / 'common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt')
    options = fields(event, 'option')
    assert len(options) == 3
    for lang, strings in loc.items():
        # The engine already wraps the preview in a tooltip, including on inactive entries.
        preview = strings[key]
        assert not re.search(r'[#\[\]$]', preview), (lang, key, 'expected plain text')
        heading, *lines = preview.split(r'\n')
        assert heading.strip() and len(lines) == len(options), (lang, key)
        for line, option in zip(lines, options):
            reward = one(one(option, 'every_scope_state'), 'add_modifier')
            values = [f'+{value}' if field == 'state_infrastructure_add' else f'+{float(value)*100:g}%'
                      for field, _, value in entries(modifiers[reward]) if field != 'icon']
            assert re.findall(r'\+\d+(?:\.\d+)?%?', line) == values, (lang, reward, line)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game-root',type=Path,required=True)
    p.add_argument('--cmf-root',type=Path,required=True)
    p.add_argument('--upstream',type=Path,action='append',default=[])
    a=p.parse_args()
    roots=[a.game_root,a.cmf_root,*a.upstream,ROOT]
    meta=json.loads((ROOT/'.metadata/metadata.json').read_text())
    assert any(r['id']=='com.github.Victoria-3-Modding-Co-op.Community-Mod-Framework' for r in meta['relationships'])
    # Parse all FFPA syntax and register references from the final source stack.
    catalogs={}; all_gui=''; loc={}
    for root in roots:
        for file in (root/'gui').rglob('*.gui'):
            all_gui += file.read_text(encoding='utf-8-sig')+'\n'
        for folder in ('scripted_triggers','script_values','customizable_localization'):
            for file in (root/'common'/folder).glob('*.txt'):
                catalogs.update(definitions(file,allow_duplicates=True))
    for lang in ('english','simp_chinese'):
        entries_lang={}
        for file in (ROOT/'localization'/lang).glob('*.yml'):
            entries_lang.update(parse_loc(file.read_text(encoding='utf-8-sig'),lang))
        loc[lang]=entries_lang
    outcome_preview_checks(loc)
    tur_gate_preview_checks(loc)
    # CMF deliberately retains vanilla rendering when no custom bar is mounted.
    journal_gui=(a.cmf_root/'gui/com_gui_journal_entry.gui').read_text()
    layout_count = gui_container_checks(journal_gui, (a.cmf_root/'gui/com_journal_injects/enactment.gui').read_text())
    assert "Not(JournalEntry.HasCustomWidget('com_custom_widget_container_scripted_progress_bars'))" in journal_gui
    assert 'datamodel = "[JournalEntry.GetScriptedProgressBars]"' in journal_gui
    journal_count=bar_count=event_count=0
    native_journals=set(); bar_modes={}
    native_modifiers = set()
    banners = set()
    for file in (ROOT/'common/journal_entries').glob('*.txt'):
        for key,block in definitions(file).items():
            if key.startswith('je_ffpa_') and fields(block, 'modifiers_while_active'):
                native_modifiers.add(key)
            for widget in fields(block,'widget'):
                gui=ROOT/one(widget,'gui').strip('"')
                if not gui.exists():continue
                name=one(widget,'name').strip('"');container=one(widget,'container').strip('"')
                assert re.search(r'\btype\s+'+re.escape(name)+r'\s*=',gui.read_text()),name
                assert re.search(r'^'+re.escape(name)+r' = \{ name = \"'+re.escape(name)+r'\" \}',gui.read_text(),re.M),name
                assert f'name = "{container}"' in all_gui,container
                if key.startswith('je_ffpa_'):
                    assert container != 'custom_widget_container_1'
                    if container == 'custom_widget_container_je_icon':
                        assert f'type {name} = ffpa_journal_modifier_banner' in gui.read_text()
                        banners.add(key)
            if fields(block,'scripted_progress_bar') and key.startswith('je_ffpa_'):
                mode=progress_presentation(key,block)
                bars=fields(block,'scripted_progress_bar')
                for bar in bars:
                    assert bar not in bar_modes, f'Duplicate journal attachment: {bar}'
                    bar_modes[bar]=mode
                if mode=='native':
                    native_journals.add(key)
                else:
                    journal_count+=1;bar_count+=len(bars)
    usa = {
        'usa_federal_settlement': 'usa_settlement', 'usa_continental_grid': 'usa_grid',
        'usa_advanced_industry': 'usa_industry', 'usa_science_frontier': 'usa_science',
        'usa_continental_union': 'usa_mainland', 'usa_federal_mandate': 'usa_mandate_cycle',
    }
    journals = {k:b for path in (ROOT/'common/journal_entries').glob('ffpa*.txt') for k,b in definitions(path).items()}
    for key, stem in usa.items():
        journal = 'je_ffpa_' + key + '_v2'
        bar = 'ffpa_' + stem + '_bar_v2'
        assert journal in native_journals and one(journals[journal], 'scripted_progress_bar') == bar
        assert bar_modes[bar] == 'native' and journal in banners
    midye = {'tur': 11, 'gre': 9}
    for tag, total in midye.items():
        stem = f'ffpa_pre_midye_{tag}'
        journal, bar = f'je_{stem}_formation_v2', f'{stem}_cores_bar_v2'
        assert journal in native_journals and one(journals[journal], 'scripted_progress_bar') == bar
        for catalog in loc.values():
            assert f'|0]/{total}' in catalog[bar + '_caption']
    assert len(native_journals) == 31 + len(usa) + len(midye)
    assert len(bar_modes) == 36 + len(usa) + len(midye)
    strain = 'ffpa_usa_mandate_strain_bar_v2'
    assert strain not in bar_modes
    for journal, name, slot in [('federal_mandate', strain, '4'), ('science_frontier', 'ffpa_usa_science_phases_v2', '2')]:
        mounts = fields(journals[f'je_ffpa_usa_{journal}_v2'], 'widget')
        assert [one(w, 'name').strip('"') for w in mounts if one(w, 'container').strip('"') == 'custom_widget_container_' + slot] == [name]
    assert 'je_ffpa_usa_charter_v2' in banners
    east = definitions(ROOT/'common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt')
    assert fields(east['je_ffpa_tur_ottoman_commonwealth'], 'scripted_progress_bar') == [
        'ffpa_tur_commonwealth_consensus_bar_v3', 'ffpa_tur_commonwealth_backlash_bar_v3']
    assert one(east['je_ffpa_byz_new_rome'], 'scripted_progress_bar') == 'ffpa_byz_new_rome_consolidation_bar_v3'
    dormant = {f'ffpa_tur_commonwealth_{k}_bar' for k in ('administration', 'civic', 'stability')}
    assert not dormant.intersection(bar_modes)
    burdens = {'tur_rebuild_anatolia': 'tur_anatolia_postwar_disorder',
               'tur_ottoman_commonwealth': 'tur_commonwealth_transition_strain',
               'tur_gate_of_two_continents': 'tur_straits_works_burden',
               'byz_new_rome': 'byz_new_rome_consolidation_strain',
               'byz_rhomaic_commonwealth_v2': 'byz_commonwealth_admin_cost',
               'byz_restore_new_rome': 'byz_new_rome_works_burden'}
    for je, modifier in burdens.items():
        assert one(east['je_ffpa_' + je], 'modifiers_while_active') == ['ffpa_' + modifier + '_v3']
    pillars = {'je_ffpa_tur_republic_modernization_v2', 'je_ffpa_tur_republic_regional_pact_v2',
               'je_ffpa_tur_directorate_landbridge_v2'}
    assert native_modifiers == pillars | {'je_ffpa_' + j for j in burdens} | {'je_ffpa_tur_charter_of_the_porte', 'je_ffpa_tur_second_foundation_of_ankara',
                                          'je_ffpa_tur_reconstruction_directorate'}
    assert len(banners) == 27 + 7 and native_modifiers & banners == pillars | {
        'je_ffpa_tur_ottoman_commonwealth', 'je_ffpa_tur_gate_of_two_continents', 'je_ffpa_byz_restore_new_rome'}
    assert (ROOT / 'gui/ffpa_turkish_route_pillars.gui').read_text().count('datamodel = "[JournalEntry.GetTimedModifiers]"') == 2
    pillar_gui = (ROOT / 'gui/ffpa_turkish_route_pillars.gui').read_text()
    pillar_guards = definitions(ROOT / 'common/scripted_guis/ffpa_turkish_route_pillars.txt')
    for journal in pillars:
        name = journal.removeprefix('je_').removesuffix('_v2') + '_cmf_icons'
        body = pillar_gui.split('type ' + name + ' =', 1)[1].split('\n }\n', 1)[0]
        outer = name + '_visible'
        assert f"GetScriptedGui('{outer}')" in body.split('icon = {', 1)[0]
        gates = fields(one(one(pillar_guards[outer], 'is_valid'), 'OR'), 'has_modifier')
        icons = re.findall(r"GetTimedModifier\('([^']+)'\).GetIcon", body)
        assert icons and sorted(icons) == sorted(gates) and len(set(icons)) == len(icons)
        for icon in icons:
            guard = icon + '_pillar_visible'
            assert f"GetScriptedGui('{guard}')" in body and f"GetTimedModifier('{icon}').GetTooltip" in body
            assert one(one(pillar_guards[guard], 'is_valid'), 'has_modifier') == icon
    tur_gate_banner_checks(loc)
    layout = (ROOT / 'gui/ffpa_journal_layout.gui').read_text()
    for required in ('size = { 560 120 }', 'JournalEntry.GetType.GetGroup.GetIllustration', 'JournalEntry.GetIcon',
                     'JournalEntry.IsProgressing', 'parentanchor = vcenter|right', 'wrap_count = 4', 'using = fade_left_simple',
                     'size = { 504 30 }', 'minimumsize = { 504 0 }', 'bad_progressbar_horizontal'):
        assert required in layout, required
    for file in (ROOT/'events').glob('*.txt'):
        for block in definitions(file).values():
            for style in fields(block,'gui_window'):
                assert re.search(r'\btype\s+'+re.escape(style)+r'\s*=',all_gui) or f'name = "{style}"' in all_gui,style
                event_count+=1
    expected = {'formation.3': 'event_window_superevent_modern', 'ffpa_flavor.65': 'event_window_superevent_modern'}
    expected.update({f'ffpa_flavor.{n}': 'event_window_widescreen_classic' for n in (2, 30, 31, 32, 33, 39, 45)})
    expected.update({f'ffpa_tur_flavor.{n}': 'event_window_superevent_modern' for n in (119,129,139)})
    expected['ffpa_tur_flavor.102'] = 'event_window_superevent_modern'
    expected.update({f'ffpa_tur_flavor.{n}': 'event_window_widescreen_classic' for n in (40, 41, 60)})
    expected.update({f'ffpa_usa_flavor.{n}': 'event_window_superevent_modern' for n in (100, 140)})
    expected.update({f'ffpa_usa_flavor.{n}': 'event_window_widescreen_classic' for n in (110, 125, 135)})
    event_files = [*(ROOT/'events').glob('ffpa*.txt'), ROOT/'events/misc_unifications.txt']
    actual = {k: one(b, 'gui_window') for path in event_files
              for k,b in definitions(path).items() if fields(b, 'gui_window')}
    assert actual == expected
    assert event_count == len(expected) + 1  # Upstream Meiji tabloid.
    for file in (ROOT/'gui').glob('*.gui'):
        text=file.read_text();parse(text)
        for asset in re.findall(r'(?:texture|progresstexture)\s*=\s*"(gfx/[^"\[]+)"',text):
            assert any((r/asset).exists() for r in roots),asset
        assert 'GetPlayer' not in text and '.Execute(' not in text
    checked_bars=set()
    for file in (ROOT/'common/scripted_progress_bars').glob('ffpa*.txt'):
        for bar,block in definitions(file).items():
            checked_bars.add(bar)
            for field in (('name','desc') if bar == strain or bar in dormant or bar_modes[bar]=='native' else ('desc','second_desc')):
                key=one(block,field).strip('"')
                assert all(key in loc[lang] for lang in loc),key
            assert fields(block, 'monthly_progress'), bar
            assert '_crisis_bar' not in bar
            if bar == strain or 'campaign_elapsed_bar' in bar or bar.endswith('_elapsed_bar_v2') or 'dynatoi_pressure' in bar or bar in ('ffpa_usa_gov_risk_bar', 'ffpa_tur_commonwealth_backlash_bar_v3'):
                assert one(block, 'default_bad') == one(block, 'is_inverted') == 'yes'
            if 'pillar_bar' in bar:
                assert one(block, 'default_green') == 'yes' and one(block, 'max_value') == '100'
            for lang in loc:
                caption = loc[lang][one(block, 'desc')]
                assert '#tooltippable' not in caption and '|2]' not in caption, bar
                if bar == 'ffpa_usa_industry_bar_v2':
                    assert 'GetCurrentBarValue(ScriptedProgressBar.Self)|1]' in caption
                if 'pillar_bar' in bar:
                    # Pillar faces show the four-state label and its own counter instead of a raw value.
                    assert f"GetCustom('{bar.removesuffix('_pillar_bar_v1')}_solidity_detail')" in caption, bar
                else:
                    assert 'JournalEntry.GetCurrentBarValue(ScriptedProgressBar.Self)' in caption, bar
                    if bar == 'ffpa_tur_register_balance_bar_v1':
                        assert 'ffpa_tur_center_target_v2' in caption
                    elif bar.endswith('_growth_bar'):
                        assert '|0]%#!' in caption and caption.count('|D]') == caption.count('@money!') == 2
                    else:
                        assert '#v [JournalEntry.GetCurrentBarProgress(ScriptedProgressBar.Self)|%]#!' in caption, bar
    assert checked_bars == set(bar_modes) | dormant | {strain}, 'Missing progress bar definition'
    for key,value in loc['english'].items():
        for ref in re.findall(r"(?:GetCustom|ScriptValue|GetScriptValueDesc)\('([^']+)'\)",value):
            if 'cmf' in key: assert ref in catalogs,ref
    for file in (ROOT/'common').glob('*/ffpa*cmf*.txt'):
        text=file.read_text();parse(text)
        assert not re.search(r'\b(?:set_variable|change_variable|add_modifier|every_country|every_pop)\s*=',text),file
    print(f'PASS: {arithmetic_checks()} arithmetic cases; {governance_effect_checks(loc)} governance effects matched to runtime modifiers; {len(native_journals)} native journals / {len(bar_modes)} bars, {event_count} styled events; {layout_count} GUI mount types, nested layouts, assets, localization and read-only adapters.')
    print('NOT TESTED: engine GUI rendering, hover scope, font fallback, save reload, AI and pulse ordering.')


if __name__=='__main__': main()
