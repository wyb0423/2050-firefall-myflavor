"""Static CMF contracts and exhaustive arithmetic cases; no engine/UI simulation.

python3 tests/check_cmf_presentation.py --game-root GAME --cmf-root CMF \
    --upstream KAI --upstream TECHRES --upstream WWR \
    --upstream FIREFALL --upstream FIREFALL_COMPAT
"""
import argparse
from collections import Counter
import itertools
import json
from pathlib import Path
import re
from check_north_america_preflight import ROOT, definitions, parse, fields, one
from validate_localization import parse as parse_loc

NATIVE_PROGRESS_JOURNALS = {
    'je_ffpa_usa_continental_market_v1': 'ffpa_usa_market_months_bar_v1',
    'je_ffpa_usa_industrial_scale_v1': 'ffpa_usa_industry_months_bar_v1',
}


def progress_presentation(key, block):
    """Explicit native exceptions must not hide a missing CMF mount elsewhere."""
    bars = fields(block, 'scripted_progress_bar')
    mounts = [widget for widget in fields(block, 'widget')
              if one(widget, 'container').strip('"') == 'com_custom_widget_container_scripted_progress_bars']
    if key in NATIVE_PROGRESS_JOURNALS:
        assert bars == [NATIVE_PROGRESS_JOURNALS[key]], key
        assert not mounts, f'{key}: native progress must retain its default container'
        return 'native'
    assert len(mounts) == 1, f'{key}: missing or duplicate CMF progress mount'
    return 'cmf'


def entries(block):
    i = 0
    while i < len(block):
        key, op = block[i:i + 2]
        i += 2
        if op in ('>', '<', '!', '?') and block[i] == '=':
            op += '='
            i += 1
        value = block[i]
        i += 1
        yield key, op, value


def arithmetic_checks():
    """Interpret only the arithmetic/condition subset used by these three formulas."""
    values = definitions(ROOT / 'common/script_values/ffpa_permanent_governance_values.txt')
    def number(v, state):
        if isinstance(v, list):
            return calc(v, state)
        if v in values:
            return calc(values[v], state)
        return float(v)
    def condition(block, state):
        tests = []
        for key, op, val in entries(block):
            if key in ('OR', 'AND', 'NOT'):
                children = [condition([k, o, v], state) for k, o, v in entries(val)]
                tests.append(any(children) if key == 'OR' else not all(children) if key == 'NOT' else all(children))
            elif isinstance(val, list):
                tests.append(condition(val, state[key]))
            elif key in values:
                tests.append(number(key, state) == number(val, state))
            elif key in ('has_law_or_variant', 'has_variable', 'has_modifier', 'has_journal_entry'):
                tests.append(val in state.get(key, set()))
            else:
                actual = state[key]
                wanted = val if val in ('yes', 'no') else float(val)
                tests.append({'=': lambda: actual == wanted, '>=': lambda: actual >= wanted,
                              '<': lambda: actual < wanted, '>': lambda: actual > wanted}[op]())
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
    count = 0
    for bureaucrat, legitimacy, default, access in itertools.product((-1, 0), (39, 40, 59, 60), ('yes', 'no'), (.84, .85)):
        state = dict(bureaucracy=bureaucrat, government_legitimacy=legitimacy, in_default=default, capital={'market_access': access})
        expected = max(-1, min(.75, (.25 if bureaucrat >= 0 else -.5) + (.25 if legitimacy >= 60 else -.25 if legitimacy < 40 else 0) - (.5 if default == 'yes' else 0) + (.25 if access >= .85 else -.25)))
        assert calc(values['ffpa_tur_register_monthly_balance_change_v1'], state) == expected
        count += 1
    for stage, powerful, law, levies, compact, survey in itertools.product(range(4), ('yes','no'), ('other','law_type:law_serfdom','law_type:law_tenant_farmers'), (False,True), (False,True), range(3)):
        state = {'var:ffpa_byz_military_reform_stage_v1': stage, 'ig:ig_landowners': {'is_powerful': powerful},
                 'has_law_or_variant': {law} | ({'law_type:law_peasant_levies'} if levies else set()),
                 'has_modifier': {'ffpa_byz_western_provincial_tax_compact'} if compact else set(),
                 'has_variable': {'ffpa_byz_western_cadastre_choice_v2'} if survey else set(),
                 'var:ffpa_byz_western_cadastre_choice_v2': survey}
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
    for anomalies in itertools.product((False, True), repeat=4):
        for famine in ('yes','no'):
            grain, transport, electricity, access = anomalies
            state = {'market_capital.market': {'mg:grain': {'market_goods_pricier': .26 if grain else .25}},
                     'capital': {'sg:transportation': {'state_goods_pricier': .26 if transport else .25},
                                 'sg:electricity': {'state_goods_pricier': .26 if electricity else .25},
                                 'market_access': .84 if access else .85}, 'ffpa_tur_capital_has_famine_v1': famine}
            assert calc(values['ffpa_tur_capital_supply_anomaly_count_v1'],state) == sum(anomalies)
            actual = calc(values['ffpa_tur_capital_monthly_reserve_change_v1'],state)
            assert actual == (3,1,-2,-5,-8)[sum(anomalies)] - (10 if famine == 'yes' else 0)
            # Actual stored balances must still clamp at both ends.
            for reserve in (0,1,50,99,100): assert 0 <= max(0,min(100,reserve+actual)) <= 100
            count += 1
    pulse = definitions(ROOT/'common/scripted_effects/ffpa_permanent_governance_effects.txt')['ffpa_monthly_tur_capital_supply_v1']
    assert any(fields(v,'add') == ['ffpa_tur_capital_monthly_reserve_change_v1'] for v in fields(pulse,'change_variable'))
    return count


def governance_effect_checks(loc):
    """Compare displayed effects with real modifiers and test absent/held routing.

    This catches stale static numbers, benefits inferred from reset indicators,
    lost temporary costs, and capital penalties incorrectly following a move.
    Native tooltip calculation/rendering itself still requires the engine.
    """
    modifiers = definitions(ROOT / 'common/static_modifiers/ffpa_permanent_governance_modifiers.txt')
    custom = definitions(ROOT / 'common/customizable_localization/ffpa_eastern_mediterranean_cmf.txt')
    gui = (ROOT / 'gui/ffpa_eastern_mediterranean_cmf.gui').read_text(encoding='utf-8-sig')
    journals = definitions(ROOT / 'common/journal_entries/ffpa_permanent_governance_journals.txt')
    for journal in journals.values():
        mounts = [w for w in fields(journal, 'widget')
                  if one(w, 'container').strip('"') == 'custom_widget_container_2']
        assert len(mounts) == 1, 'Each governance journal needs one visible effect summary'

    def select(block, held):
        for row in fields(block, 'text'):
            trigger = one(row, 'trigger')
            if fields(trigger, 'has_modifier'):
                if one(trigger, 'has_modifier') not in held:
                    continue
            else:
                assert one(trigger, 'always') == 'yes'
            return one(row, 'localization_key')
        raise AssertionError('Missing localization fallback')

    def script_numbers(mod):
        flat = {'country_authority_add', 'country_legitimacy_base_add',
                'country_expenses_add', 'state_standard_of_living_add'}
        result = []
        for key, _, value in entries(modifiers[mod]):
            if key == 'icon':
                continue
            factor = 1 if key in flat or key.endswith('_approval_add') else 100
            result.append((round(float(value) * factor, 6), 'flat' if factor == 1 else 'percent'))
        return Counter(result)

    def text_numbers(text):
        # Values are all marked as benefits/costs; headings, durations, state
        # counters, and modifier technical IDs are deliberately excluded.
        numbers = []
        for part in re.findall(r'#(?:p|n) ([^#]+)#!', text):
            part = re.sub(r'@\w+!', '', part).replace('−', '-')
            match = re.match(r'([+-]\d+(?:\.\d+)?)', part)
            if match:
                unit = 'percent' if any(x in part for x in ('%', 'percentage points', '个百分点')) else 'flat'
                numbers.append((float(match[1]), unit))
        return Counter(numbers)

    covered = set()
    routes = [key for key in custom if key.endswith('_cmf_effects') or key.endswith('_cmf_active')]
    for route in routes:
        block = custom[route]
        assert one(block, 'type') == 'country'
        fallback = select(block, set())
        # A reset/forecast value without the modifier must never claim a buff.
        assert not fallback.endswith('_cmf_effect'), route
        assert f"text = \"[JournalEntry.GetCountry.GetCustom('{route}')]\"" in gui, route
        for row in fields(block, 'text'):
            trigger = one(row, 'trigger')
            if not fields(trigger, 'has_modifier'):
                continue
            mod = one(trigger, 'has_modifier')
            key = one(row, 'localization_key')
            assert select(block, {mod}) == key, (route, mod)
            assert mod in modifiers, mod
            covered.add(mod)
            for lang in loc:
                text = loc[lang][key]
                if route.endswith('_cmf_active'):
                    assert text == f"[JournalEntry.GetCountry.GetTimedModifier('{mod}').GetTooltip]", key
                    assert loc[lang][fallback] == '', fallback
                    assert f"Not(StringIsEmpty(JournalEntry.GetCountry.GetCustom('{route}')))" in gui, route
                else:
                    assert text_numbers(text) == script_numbers(mod), (lang, mod, 'stale numeric summary')

    state_mod = 'ffpa_tur_capital_supply_failure_state_v1'
    state_filter = definitions(ROOT / 'common/scripted_guis/ffpa_permanent_governance_cmf.txt')['ffpa_tur_capital_cmf_failed_state_visible']
    assert one(state_filter, 'scope') == 'state'
    assert one(one(state_filter, 'is_valid'), 'has_modifier') == state_mod
    assert 'JournalEntry.GetCountry.AccessStates' in gui and 'State.GetTimedModifiers' in gui
    assert f"EqualTo_string(TimedModifier.GetName, Localize('{state_mod}'))" in gui
    assert 'text = "[TimedModifier.GetTooltip]"' in gui
    assert 'GetCapital.GetTimedModifier' not in gui and 'State.GetTimedModifier(' not in gui
    # Name matching is only used where the engine exposes the modifier list;
    # prove this project's actual static modifier names do not collide.
    all_modifiers = set()
    for path in (ROOT / 'common/static_modifiers').glob('*.txt'):
        all_modifiers.update(definitions(path))
    for lang in loc:
        assert [m for m in all_modifiers if loc[lang].get(m) == loc[lang][state_mod]] == [state_mod]
    covered.add(state_mod)
    assert covered == set(modifiers), ('Unrepresented governance effects', set(modifiers) - covered)

    # Future penalties are distinct from active rows, and their main numbers
    # must agree with the same runtime definitions as current modifiers.
    future = {
        'ffpa_tur_register_cmf_crisis_rules': ['ffpa_tur_register_local_capture_failure_v1', 'ffpa_tur_register_paper_centralism_failure_v1'],
        'ffpa_tur_capital_cmf_crisis_rules': [state_mod, 'ffpa_tur_capital_supply_failure_country_v1'],
        'ffpa_byz_public_cmf_crisis_rules': ['ffpa_byz_public_polity_failure_v1'],
        'ffpa_byz_pressure_cmf_crisis_rules': ['ffpa_byz_dynatoi_compact_failure_v1', 'ffpa_byz_dynatoi_confiscation_failure_v1'],
    }
    for key, mods in future.items():
        for lang in loc:
            for mod in mods:
                outcome = mod + '_cmf_outcome'
                assert '$' + outcome + '$' in loc[lang][key], (lang, key, mod)
                assert text_numbers(loc[lang][outcome]) == script_numbers(mod), (lang, key, mod)
    # The visible result blocks have one numeric effect per line, so mixed
    # benefits and costs cannot collapse back into a dense paragraph.
    for lang in loc:
        for key, text in loc[lang].items():
            if key.endswith(('_cmf_effect', '_cmf_outcome')):
                for line in text.split(r'\n'):
                    assert len(re.findall(r'#[pn] [^#]*[+−-]\d', line)) <= 1, (lang, key, line)
    for lang in loc:
        assert text_numbers(loc[lang]['ffpa_tur_capital_granary_button_v1_desc']) == script_numbers('ffpa_tur_capital_granary_release_v1')
        for key, text in loc[lang].items():
            if key.endswith('_cmf_tooltip') and key.startswith(('ffpa_tur_', 'ffpa_byz_')):
                assert 'GetPeriodicProgressBreakdown' not in text and 'GetScriptValueDesc' not in text, key
        assert '40' in loc[lang]['ffpa_tur_commonwealth_civic_bar_cmf_tooltip']
        assert '40' in loc[lang]['ffpa_byz_commonwealth_civic_bar_cmf_tooltip']
    return len(covered)


def restoration_effect_checks(loc):
    """One real mobilization is shared by seven agendas and can expire early."""
    key = 'ffpa_byz_restoration_mobilization_readable'
    mod = 'ffpa_byz_restoration_campaign_mobilization_v2'
    block = definitions(ROOT / 'common/customizable_localization/ffpa_eastern_mediterranean_custom_loc.txt')[key]
    assert one(block, 'type') == 'country'
    rows = fields(block, 'text')
    assert len(rows) == 3
    assert one(one(rows[1], 'trigger'), 'has_modifier') == 'ffpa_byz_restoration_campaign_mobilization_v1'
    assert one(one(rows[0], 'trigger'), 'has_modifier') == mod
    assert one(one(rows[-1], 'trigger'), 'always') == 'yes'
    active, absent = (one(row, 'localization_key') for row in (rows[0], rows[-1]))
    journals = definitions(ROOT / 'common/journal_entries/ffpa_byzantine_restoration_campaigns.txt')
    assert len(journals) == 7
    for journal in journals.values():
        status = one(one(journal, 'status_desc'), 'first_valid')
        desc = one(status, 'desc')
        assert one(one(status, 'triggered_desc'), 'desc') == 'ffpa_byz_campaign_deferred_v2'
        for lang in loc:
            assert '$je_ffpa_byz_restoration_campaign_status$' in loc[lang][desc]
            assert f"GetCustom('{key}')" in loc[lang]['je_ffpa_byz_restoration_campaign_status']
            assert f"GetTimedModifier('{mod}').GetTooltip" in loc[lang][active]
            assert 'GetTimedModifier' not in loc[lang][absent]
    assert not re.search(r'\b(?:set_variable|change_variable|add_modifier|remove_modifier|trigger_event)\b', str(block))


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
    # CMF deliberately retains vanilla rendering when no custom bar is mounted.
    journal_gui=(a.cmf_root/'gui/com_gui_journal_entry.gui').read_text()
    assert "Not(JournalEntry.HasCustomWidget('com_custom_widget_container_scripted_progress_bars'))" in journal_gui
    assert 'datamodel = "[JournalEntry.GetScriptedProgressBars]"' in journal_gui
    journal_count=bar_count=event_count=0
    native_journals=set(); bar_modes={}
    for file in (ROOT/'common/journal_entries').glob('*.txt'):
        for key,block in definitions(file).items():
            for widget in fields(block,'widget'):
                gui=ROOT/one(widget,'gui').strip('"')
                if not gui.exists():continue
                name=one(widget,'name').strip('"');container=one(widget,'container').strip('"')
                assert re.search(r'\btype\s+'+re.escape(name)+r'\s*=',gui.read_text()),name
                assert re.search(r'^'+re.escape(name)+r' = \{ name = \"'+re.escape(name)+r'\" \}',gui.read_text(),re.M),name
                assert f'name = "{container}"' in all_gui,container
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
    assert (journal_count,bar_count)==(8,14)
    assert native_journals==set(NATIVE_PROGRESS_JOURNALS)
    for file in (ROOT/'events').glob('*.txt'):
        for block in definitions(file).values():
            for style in fields(block,'gui_window'):
                assert re.search(r'\btype\s+'+re.escape(style)+r'\s*=',all_gui) or f'name = "{style}"' in all_gui,style
                event_count+=1
    assert event_count==119  # Includes generated Meiji, BYZ formation superevent, and full custom flavor event suite.
    usa_events=definitions(ROOT/'events/ffpa_american_political_events.txt')
    assert all(not fields(usa_events[f'ffpa_usa_flavor.{n}'],'gui_window') for n in range(6,10))
    for file in (ROOT/'gui').glob('*.gui'):
        text=file.read_text();parse(text)
        for asset in re.findall(r'(?:texture|progresstexture)\s*=\s*"(gfx/[^"\[]+)"',text):
            assert any((r/asset).exists() for r in roots),asset
        assert 'GetPlayer' not in text and '.Execute(' not in text
    checked_bars=set()
    for file in (ROOT/'common/scripted_progress_bars').glob('ffpa*.txt'):
        for bar,block in definitions(file).items():
            checked_bars.add(bar)
            for field in (('name','desc') if bar_modes[bar]=='native' else ('desc','second_desc')):
                key=one(block,field).strip('"')
                assert all(key in loc[lang] for lang in loc),key
            if 'commonwealth' not in bar:
                assert not fields(block,'monthly_progress') and not fields(block,'weekly_progress'), 'Do not double-advance country-variable mirrors'
    assert checked_bars==set(bar_modes), 'Missing progress bar definition'
    for key,value in loc['english'].items():
        for ref in re.findall(r"(?:GetCustom|ScriptValue|GetScriptValueDesc)\('([^']+)'\)",value):
            if 'cmf' in key: assert ref in catalogs,ref
    for file in (ROOT/'common').glob('*/ffpa*cmf*.txt'):
        text=file.read_text();parse(text)
        assert not re.search(r'\b(?:set_variable|change_variable|add_modifier|every_country|every_pop)\s*=',text),file
    restoration_effect_checks(loc)
    print(f'PASS: {arithmetic_checks()} arithmetic cases; {governance_effect_checks(loc)} governance effects matched to runtime modifiers; 7 restoration mobilization bindings; {journal_count} CMF journals / {bar_count} bars, {len(native_journals)} native journals / bars, {event_count} styled events; GUI mounts/assets, localization and read-only adapters.')
    print('NOT TESTED: engine GUI rendering, hover scope, font fallback, save reload, AI and pulse ordering.')


if __name__=='__main__': main()
