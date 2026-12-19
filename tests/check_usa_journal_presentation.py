"""Read-only journal contracts and display branches; not engine rendering proof."""
import argparse
import operator
from pathlib import Path
import re
from script_support import ROOT, definitions, entries, fields, one, parse
from check_cmf_presentation import progress_presentation, check_state_icon
from validate_localization import parse as parse_loc

P = 'ffpa_usa_ui_'
NAME = 'ffpa_usa_journal_presentation'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cmf-root', type=Path, required=True)
    parser.add_argument('--game-root', type=Path, required=True)
    args = parser.parse_args()
    guis = definitions(ROOT / f'common/scripted_guis/{NAME}.txt')
    guis.update(definitions(ROOT / 'common/scripted_guis/ffpa_north_american_governance.txt'))
    guis.update(definitions(ROOT / 'common/scripted_guis/ffpa_usa_v2_presentation.txt'))
    locs = definitions(ROOT / f'common/customizable_localization/{NAME}.txt')
    values = definitions(ROOT / f'common/script_values/{NAME}.txt')
    gui = (ROOT / f'gui/{NAME}.gui').read_text()
    parse(gui)
    for folder in ('scripted_guis', 'customizable_localization', 'script_values'):
        text = (ROOT / f'common/{folder}/{NAME}.txt').read_text()
        assert not re.search(r'\b(effect|set_variable|change_variable|remove_variable|trigger_event|on_monthly_pulse)\s*=', text)
    assert 'onclick' not in gui and 'com_setup_enactment_journal' not in gui
    assert 'ROOT' not in gui and 'GetPlayer' not in gui
    for name in re.findall(r"GetScriptedGui\('([^']+)'\)", gui):
        assert name in guis
    cmf = (args.cmf_root / 'gui/com_journal_injects/enactment.gui').read_text()
    # A typo in an override silently leaves the inherited size: inspect the real base.
    layout = (ROOT / 'gui/ffpa_journal_layout.gui').read_text()
    progress = (args.game_root / 'gui/shared/progressbars.gui').read_text()
    blocks = set(re.findall(r'block "([^"]+)"', cmf + layout + progress))
    assert set(re.findall(r'blockoverride "([^"]+)"', gui)) <= blocks
    assert 'name = yellow' in (args.game_root / 'gui/textformatting.gui').read_text()
    for texture in re.findall(r'texture = "([^"]+\.dds)"', gui):
        assert (args.game_root / texture).exists() or (args.cmf_root / texture).exists(), texture
    for expression in re.findall(r'"(\[[^"\n]+\])"', gui):
        assert expression.count('(') == expression.count(')'), expression
        assert expression.count('[') == expression.count(']'), expression
    # The shared union view serves predecessors too; only the USA terminal goal is gated.
    assert re.search(r'text = ffpa_usa_ui_union_goal .*GetScriptedGui\(\'ffpa_usa_ui_usa\'\)', gui)

    # The metric rows must retain the original simulation predicates, including mix.
    economy = definitions(ROOT / 'common/scripted_triggers/ffpa_north_american_economy.txt')
    market = fields(economy['ffpa_usa_market_stable_v1'], 'custom_tooltip')
    industry = fields(economy['ffpa_usa_industry_stable_v1'], 'custom_tooltip')
    def without_text(block):
        return [x for k, op, v in entries(block) if k != 'text' for x in (k, op, v)]
    def canonical(block):
        return [(k, op, canonical(v) if isinstance(v, list) else v) for k, op, v in entries(block)]
    for name, source in [('population', market[0]), ('facilities', market[1]), ('categories', industry[1])]:
        assert canonical(one(guis[P + name], 'is_valid')) == canonical(without_text(source))
    for name, source, guard in [('levels', industry[0], 'ffpa_usa_industry_target_v1'),
                                ('distribution', industry[3], 'ffpa_usa_industry_route_v1')]:
        assert canonical(one(guis[P + name], 'is_valid')) == canonical(['has_variable', '=', guard] + without_text(source))
    assert canonical(one(guis[P + 'materials'], 'is_valid') + one(guis[P + 'consumer'], 'is_valid')) == canonical(without_text(industry[2]))

    comparisons = {'=': operator.eq, '>': operator.gt, '>=': operator.ge, '<': operator.lt}
    def condition(block, state):
        def value(key):
            if key.startswith('var:'):
                assert key[4:] in state, f'Unguarded missing variable: {key}'
                return state[key[4:]]
            try:
                return float(key)
            except ValueError:
                return state.get(key, key)
        for key, op, wanted in entries(block):
            if key == 'always': result = wanted == 'yes'
            elif key in ('has_variable', 'exists'): result = wanted.removeprefix('var:') in state
            elif key == 'has_modifier': result = wanted in state.get('modifiers', set())
            elif key == 'NOT': result = not condition(wanted, state)
            elif key == 'AND': result = condition(wanted, state)
            elif key == 'OR': result = any(condition([k, o, v], state) for k, o, v in entries(wanted))
            elif wanted in ('yes', 'no'): result = bool(state.get(key, False)) == (wanted == 'yes')
            else: result = comparisons[op](value(key), value(wanted))
            if not result: return False
        return True
    def choose(name, state):
        for branch in fields(locs[P + name], 'text'):
            if condition(one(branch, 'trigger'), state): return one(branch, 'localization_key')
        raise AssertionError(name)
    for name in ('market', 'industry'):
        ready, stable = f'ffpa_usa_{name}_ready_v1', f'ffpa_usa_{name}_stable_v1'
        assert choose(name + '_status', {}) == P + 'blocked'
        assert choose(name + '_status', {stable: True}) == P + 'accumulating'
        assert choose(name + '_status', {stable: True, 'ffpa_usa_economy_pending_v1': 10}) == P + 'reply'
        assert choose(name + '_status', {ready: 1, 'ffpa_usa_economy_pending_v1': 11}) == P + 'settlement'
        preview = one(guis[P + name + '_future'], 'is_valid')
        assert condition(preview, {}) and condition(preview, {ready: 1})
        assert not condition(preview, {ready: 1, f'ffpa_usa_{name}_complete_v1': 1})
        assert choose(name + '_reward_state', {}) == P + 'future'
        assert choose(name + '_reward_state', {ready: 1}) == P + 'awaiting_reward'
    assert choose('industry_reward', {}) == P + 'industry_pending_reward'
    for number, route in ((1, 'central'), (2, 'local')):
        assert choose('industry_reward', {'ffpa_usa_industry_route_v1': number}) == P + f'industry_{route}_reward'

    # Actual modifiers, not choice flags, a current GDP estimate, or stale saved fees,
    # decide what is described as currently active. Native tooltips carry real amounts.
    modifiers = {}
    for file in (ROOT / 'common/static_modifiers').glob('ffpa_north_american*.txt'):
        modifiers.update(definitions(file))
    native_rows = re.findall(r"visible = \"\[GetScriptedGui\('([^']+)'\)[^\n]+\n    using = tooltip_se\n    size = \{ 35 35 \}\n    texture = \"\[JournalEntry.GetCountry.GetTimedModifier\('([^']+)'\).GetIcon", gui)
    assert native_rows
    for predicate, modifier in native_rows:
        assert f"GetTimedModifier('{modifier}').GetTooltip" in gui
        assert modifier in modifiers
        guard = one(guis[predicate], 'is_valid')
        inactive = {'country_definition': 'cd:USA', 'gdp': 10**12,
                    'ffpa_usa_market_grant_weekly_v1': 99999,
                    'ffpa_usa_gov_credit_v1': 100}
        assert not condition(guard, inactive), modifier
        assert condition(guard, dict(inactive, modifiers={modifier})), modifier
    integration = one(guis[P + 'has_ffpa_usa_union_integration_v1'], 'is_valid')
    assert not condition(integration, {'country_definition': 'cd:ZZZGEORGIA', 'modifiers': {'ffpa_usa_union_integration_v1'}})
    for domain, unlock in (('credit', 'politics'), ('risk', 'economy')):
        guard = one(guis[P + domain + '_failure_preview'], 'is_valid')
        assert not condition(guard, {})
        state = {f'ffpa_usa_gov_{unlock}_v1': True}
        assert condition(guard, state)
        assert not condition(guard, dict(state, **{f'ffpa_usa_gov_{domain}_failed_v1': 1}))
    assert 'datamodel =' not in gui and 'State.GetTimedModifier' not in gui
    state_icons = {}
    for kind in ('public', 'producer'):
        mod = f'ffpa_na_local_{kind}_orders_v1'
        guard = mod + '_icon_visible'
        scope = one(guis[guard], 'is_valid')
        assert one(scope, 'ffpa_na_local_target_valid_v1') == 'yes'
        target, = [v for k, op, v in entries(scope) if k == 'var:ffpa_na_local_target_v1' and op == '?=']
        assert one(target, 'has_modifier') == mod
        state_icons[mod] = (guard, mod + '_icon_tt')
    for kind in ('market', 'government'):
        guard = P + 'union_' + kind + '_current'
        mod = f'ffpa_na_union_{kind}_v1'
        assert one(one(one(guis[guard], 'is_valid'), 'any_scope_state'), 'has_modifier') == mod
        state_icons[mod] = (guard, guard)
        counted = one(values[P + 'union_' + kind + '_states'], 'every_scope_state')
        assert one(one(counted, 'limit'), 'has_modifier') == f'ffpa_na_union_{kind}_v1'
        assert one(counted, 'add') == '1'
    for kind in ('works', 'titles', 'representation', 'oversight'):
        assert f'text = ffpa_usa_ui_choice_{kind} ' not in gui
        assert choose('phase_' + kind + '_choice', {}) == P + 'phase_' + kind
        assert choose('phase_' + kind + '_choice', {f'ffpa_usa_political_{kind}_v1': 2}) == P + 'phase_' + kind + '_choice_2'
    for tag in ('USA', 'CAN', 'ZZZGEORGIA'):
        state = {'country_definition': 'cd:' + tag}
        assert condition(one(guis[P + 'usa'], 'is_valid'), state) == (tag == 'USA')
        assert choose('union_reason', state) == P + ('union_story' if tag == 'USA' else 'union_original_reason')
    assert choose('union_target', {}) == P + 'union_no_target'
    assert choose('union_target', {'ffpa_na_union_target_v1': object()}) == P + 'union_candidate'
    assert choose('union_target', {'ffpa_na_union_region_v1': object()}) == P + 'union_region'
    for state, expected in [({}, 'union_empty'), ({'ffpa_na_union_status_v1': 1}, 'union_expired'),
                            ({'ffpa_na_union_status_v1': 1, 'ffpa_na_union_deadline_v1': 1}, 'union_active'),
                            ({'ffpa_na_union_status_v1': 2}, 'settlement'),
                            ({'ffpa_na_union_status_v1': 2, 'ffpa_na_union_cooldown_v1': 1}, 'union_cooldown')]:
        assert choose('union_status', state) == P + expected
    assert choose('union_status', {'ffpa_na_union_target_v1': object()}) == P + 'union_empty'
    assert choose('union_status', {'ffpa_na_union_can_start_v1': True}) == P + 'union_propose'
    for state, expected in [({'ffpa_na_union_proposal_v1': 1}, 'proposal'),
                            ({'ffpa_na_union_target_valid_v2': True}, 'war'),
                            ({'ffpa_na_union_can_select_v2': True}, 'select')]:
        assert choose('union_status', state) == 'ffpa_na_union_status_' + expected + '_v2'
    for name in ('levels', 'distribution', 'union_progress'):
        assert not condition(one(guis[P + name], 'is_valid'), {})
    for name, metric, threshold in [('legitimacy', 'government_legitimacy', 40), ('bureaucracy', 'bureaucracy', 0)]:
        for number in (threshold - 1, threshold, threshold + 1):
            assert condition(one(guis[P + name], 'is_valid'), {metric: number}) == (number >= threshold)
    for key in ('stage', 'target', 'baseline', 'owned', 'total'):
        block = values[P + key]
        assert one(block, 'value') == '0'
        branch = one(block, 'if')
        assert one(branch, 'value') == 'var:' + one(one(branch, 'limit'), 'has_variable')
    assert 'progressbar =' not in (ROOT/'gui/ffpa_usa_journal_presentation.gui').read_text(), 'Keep the live owned/required totals in the union locator.'

    # GUI value/condition/state references resolve against the live local catalog.
    catalogs = {}
    for folder in ('script_values', 'customizable_localization'):
        for file in (ROOT / 'common' / folder).glob('*.txt'):
            catalogs.update(definitions(file))
    for lang in ('english', 'simp_chinese'):
        all_loc = {}
        for file in (ROOT / 'localization' / lang).glob('*.yml'):
            all_loc.update(parse_loc(file.read_text(encoding='utf-8-sig'), lang))
        for mod, (guard, tip) in state_icons.items():
            check_state_icon(gui, {lang: all_loc}, modifiers, guard, mod, tip)
        for key in re.findall(r'(?:text|tooltip) = (ffpa_[\w]+)', gui): assert key in all_loc, key
        for block in locs.values():
            for branch in fields(block, 'text'): assert one(branch, 'localization_key') in all_loc
        presentation = (ROOT / f'localization/{lang}/{NAME}_l_{lang}.yml').read_text(encoding='utf-8-sig')
        # Filtering the native state list uses names because the native GUI exposes no key.
        for key in ('ffpa_na_local_public_orders_v1', 'ffpa_na_local_producer_orders_v1'):
            assert list(all_loc.values()).count(all_loc[key]) == 1, key
        for key in re.findall(r"(?:ScriptValue|GetCustom)\('([^']+)'\)", gui + presentation):
            assert key in catalogs, key
    journals = {}
    for file in ('ffpa_north_american_journal_entries.txt', 'ffpa_north_american_economy.txt', 'ffpa_north_american_governance.txt'):
        journals.update(definitions(ROOT / 'common/journal_entries' / file))
    mounts = [w for block in journals.values() for w in fields(block, 'widget') if NAME in one(w, 'gui')]
    assert len(mounts) == 12
    for w in mounts:
        name = one(w, 'name').strip('"')
        if name.endswith('_effects'):
            slot = 'je_icon'
        elif name.endswith('_crisis_section'):
            slot = '4'
        else:
            slot = '2' if name == 'ffpa_usa_ui_politics' else '3'
        assert one(w, 'container') == f'"custom_widget_container_{slot}"'
    for journal in journals.values():
        assert sum(one(w, 'container') == '"custom_widget_container_je_icon"' for w in fields(journal, 'widget')) == 1
    for name in ('continental_market', 'industrial_scale'):
        key = f'je_ffpa_usa_{name}_v1'
        assert progress_presentation(key, journals[key]) == 'native'
    print('PASS: six icon rows, held-modifier tooltips, shared predecessor/USA view, guarded values, native bars, CMF blocks/assets and bilingual references.')
    print('NOT TESTED: engine layout, GUI/localization scope evaluation, tooltip hover, scaling or save reload.')


if __name__ == '__main__':
    main()
