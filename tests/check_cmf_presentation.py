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

def progress_presentation(key, block):
    assert fields(block, 'scripted_progress_bar'), key
    assert all(one(widget, 'container').strip('"') != 'com_custom_widget_container_scripted_progress_bars'
               for widget in fields(block, 'widget')), key
    return 'native'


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


def gui_container_checks(journal_gui, phase_gui):
    """Check mounted root types and direct children, including inherited types."""
    texts = {file.name: file.read_text() for file in (ROOT / 'gui').glob('*.gui')}
    bases = dict(re.findall(r'\btype\s+(\w+)\s*=\s*(\w+)\s*\{',
                            phase_gui + '\n' + '\n'.join(texts.values())))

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
                check(mounts[container], name, journal)
                checked.add(name)
    for name, content in texts.items():
        walk(parse(content), '', name)
    return len(checked)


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
    gui = (ROOT / 'gui/ffpa_eastern_mediterranean_cmf.gui').read_text()
    modifiers = definitions(ROOT / 'common/static_modifiers/ffpa_permanent_governance_modifiers.txt')
    guards = definitions(ROOT / 'common/scripted_guis/ffpa_permanent_governance_cmf.txt')
    covered = set()
    for guard, mod in re.findall(r"GetScriptedGui\('([^']+)'\)[^\n]+\n\s+using = tooltip_se\n\s+size = \{ 35 35 \}\n\s+texture = \"\[JournalEntry.GetCountry.GetTimedModifier\('([^']+)'\).GetIcon", gui):
        assert one(one(guards[guard], 'is_valid'), 'has_modifier') == mod
        assert f"GetTimedModifier('{mod}').GetTooltip" in gui
        covered.add(mod)
    state_mod = 'ffpa_tur_capital_supply_failure_state_v1'
    assert 'State.GetTimedModifiers' in gui and f"Localize('{state_mod}')" in gui
    assert 'tooltip = "[TimedModifier.GetTooltip]"' in gui
    assert set(modifiers) <= covered | {state_mod}, set(modifiers) - covered
    for lang in loc:
        assert len({m for m in modifiers if loc[lang][m] == loc[lang][state_mod]}) == 1
    return len(covered) + 1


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
    assert len(native_journals) == 18 and len(bar_modes) == 25
    assert native_modifiers == {'je_ffpa_tur_charter_of_the_porte', 'je_ffpa_tur_second_foundation_of_ankara',
                                'je_ffpa_tur_reconstruction_directorate'}
    assert len(banners) == 19 and not native_modifiers & banners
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
    actual = {k: one(b, 'gui_window') for path in (ROOT/'events').glob('ffpa*.txt')
              for k,b in definitions(path).items() if fields(b, 'gui_window')}
    assert actual == expected
    assert event_count == len(expected) + 1  # Upstream Meiji tabloid.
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
            assert fields(block, 'monthly_progress'), bar
            assert '_crisis_bar' not in bar
            if 'campaign_elapsed_bar' in bar or 'dynatoi_pressure' in bar or bar == 'ffpa_usa_gov_risk_bar':
                assert one(block, 'default_bad') == one(block, 'is_inverted') == 'yes'
            if 'pillar_bar' in bar:
                assert one(block, 'default_green') == 'yes' and one(block, 'max_value') == '100'
            for lang in loc:
                caption = loc[lang][one(block, 'desc')]
                assert '#tooltippable' not in caption and '|2]' not in caption, bar
                if 'pillar_bar' in bar:
                    # Pillar faces show the four-state label and its own counter instead of a raw value.
                    assert f"GetCustom('{bar.removesuffix('_pillar_bar_v1')}_solidity_detail')" in caption, bar
                else:
                    assert 'JournalEntry.GetCurrentBarValue(ScriptedProgressBar.Self)' in caption, bar
                    assert '#v [JournalEntry.GetCurrentBarProgress(ScriptedProgressBar.Self)|%]#!' in caption, bar
    assert checked_bars==set(bar_modes), 'Missing progress bar definition'
    for key,value in loc['english'].items():
        for ref in re.findall(r"(?:GetCustom|ScriptValue|GetScriptValueDesc)\('([^']+)'\)",value):
            if 'cmf' in key: assert ref in catalogs,ref
    for file in (ROOT/'common').glob('*/ffpa*cmf*.txt'):
        text=file.read_text();parse(text)
        assert not re.search(r'\b(?:set_variable|change_variable|add_modifier|every_country|every_pop)\s*=',text),file
    print(f'PASS: {arithmetic_checks()} arithmetic cases; {governance_effect_checks(loc)} governance effects matched to runtime modifiers; {len(native_journals)} native journals / {len(bar_modes)} bars, {event_count} styled events; {layout_count} GUI mount types, nested layouts, assets, localization and read-only adapters.')
    print('NOT TESTED: engine GUI rendering, hover scope, font fallback, save reload, AI and pulse ordering.')


if __name__=='__main__': main()
