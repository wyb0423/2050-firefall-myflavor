"""Read-only project-view contracts; does not execute the game GUI."""
import re
from script_support import ROOT, definitions, entries, fields, journal_outcome, one, parse
from generate_cmf_project_widgets import outputs, TUR_PROJECTS, TUR_PILLAR_BARS, TUR_CENTER_BAR, TUR_CAPITAL_BAR
from validate_localization import parse as parse_localization


def crisis_views():
    from check_usa_governance import Script
    sim = Script()
    sim.triggers.update({k: v for k, v in definitions(ROOT / 'common/scripted_triggers/ffpa_permanent_governance_triggers.txt').items() if k.startswith('ffpa_tur_center_')})
    guards = {}
    panels = ''
    for stem in ('ffpa_permanent_governance_cmf', 'ffpa_usa_journal_presentation'):
        guards.update(definitions(ROOT / 'common/scripted_guis' / (stem + '.txt')))
    for stem in ('ffpa_permanent_governance_values', 'ffpa_usa_journal_presentation'):
        sim.values.update(definitions(ROOT / 'common/script_values' / (stem + '.txt')))
    for stem in ('ffpa_eastern_mediterranean_cmf', 'ffpa_usa_journal_presentation'):
        panels += (ROOT / 'gui' / (stem + '.gui')).read_text()
    # Metric, safe boundary, first dangerous value and failure duration.
    cases = (
        ('tur_register_low', 'tur_register_balance', 15, 14, 24),
        ('tur_register_high', 'tur_register_balance', 85, 86, 24),
        ('tur_capital_supply', 'tur_capital_reserve', 1, 0, 6),
        ('tur_capital_famine', 'tur_capital_reserve', 1, 0, 3),
        ('byz_public_all_broken', 'byz_public_broken_pillars', 2, 3, 6),
        ('byz_public_two_broken', 'byz_public_broken_pillars', 1, 2, 12),
        ('byz_dynatoi_at_max', 'byz_dynatoi_pressure', 99, 100, 6),
        ('byz_dynatoi_high', 'byz_dynatoi_pressure', 89, 90, 18),
        ('usa_gov_credit', 'usa_gov_credit', 20, 19, 12),
        ('usa_gov_risk', 'usa_gov_risk', 84, 85, 12),
    )
    for short, metric, safe, danger, months in cases:
        bar = 'ffpa_' + short + '_crisis_bar'
        guard = one(guards[bar + '_visible'], 'is_valid')
        fraction = sim.values[bar + '_fraction']
        source = one(fraction, 'value')
        counter = one(one(one(sim.values[source], 'if'), 'limit'), 'has_variable')
        metric = 'ffpa_' + metric + '_v1'
        c = sim.scope(ffpa_tur_capital_supply_severe_crisis_v1='yes', ffpa_tur_capital_has_famine_v1='yes')
        state = c['variables']
        assert not sim.cond(guard, c) and sim.calc(fraction, c) == 0
        state.update({metric: danger, 'ffpa_byz_public_warning_pillars_v1': 1})
        assert sim.cond(guard, c) and sim.calc(fraction, c) == 0
        if short.startswith('usa_'):
            grace = metric.removesuffix('_v1') + '_grace_v1'
            state[grace] = 1
            assert not sim.cond(guard, c)
            state[grace] = 0
        state[metric] = safe
        assert not sim.cond(guard, c)
        for count in (1, months // 2, months, months + 1):
            state[counter] = count
            assert sim.cond(guard, c) and sim.calc(fraction, c) == min(count/months, 1)
        assert panels.count("GetScriptedGui('" + bar + "_visible')") == 2  # Section and individual row.
        assert f"ScriptValue('{bar}_fraction')" in panels and f'tooltip = {bar}_tt' in panels
    assert panels.count(' = ffpa_journal_crisis_section {') == 6
    assert panels.count('ffpa_journal_crisis_bar = {') == 11
    for stem in ('ffpa_usa_union_mandate_v2', 'ffpa_usa_v2_presentation'):
        sim.values.update(definitions(ROOT / 'common/script_values' / (stem + '.txt')))
    gates = definitions(ROOT / 'common/scripted_guis/ffpa_usa_v2_presentation.txt')
    strain = 'ffpa_usa_mandate_strain_bar_v2'
    assert f'type {strain} = ffpa_journal_crisis_section' in panels
    assert f"GetScriptedGui('{strain}_visible')" in panels
    for count in (None, 0, 1, 6, 12, 13):
        state = sim.scope()
        if count is not None:
            state['variables']['ffpa_usa_mandate_strain_v2'] = count
        assert sim.cond(one(gates[strain + '_visible'], 'is_valid'), state) == bool(count)
        assert sim.value('ffpa_usa_mandate_strain_fraction_v2', state) == min(count or 0, 12)/12


def main():
    crisis_views()
    # AccessStates needs a Country context. A chained GetCountry promote is const.
    for name, count in (('regional_development_cmf', 19), ('eastern_mediterranean_cmf', 0),
                        ('usa_journal_presentation', 0)):
        gui = (ROOT / f'gui/ffpa_{name}.gui').read_text(encoding='utf-8-sig')
        assert 'JournalEntry.GetCountry.AccessStates' not in gui
        assert 'MakeScope.AccessCountry.AccessStates' not in gui
        assert gui.count('datamodel = "[Country.AccessStates]"') == count
        if name == 'regional_development_cmf':
            assert not re.search(r'\btype\s+\w+\s*=\s*[hv]box\b', gui)
            assert '.ExecuteTooltip(' not in gui
            for binding in ('datacontext = "[JournalEntry.GetCountry]"', 'visible = "[JournalEntry.IsActive]"',
                            'Not(IsDataModelEmpty(Country.AccessStates))', 'State.ZoomToCapital'):
                assert gui.count(binding) == count, binding
        else:
            assert 'datamodel =' not in gui and 'State.GetTimedModifiers' not in gui
    generated = outputs()
    sguis = {}
    for path in (ROOT / 'common/scripted_guis').glob('ffpa*.txt'):
        sguis.update(definitions(path))
    for name, content in generated.items():
        assert (ROOT / name).read_text() == content, f'Regenerate {name}'
        if name.endswith('.yml'):
            continue
        parse(content)
        assert not re.search(r'\b(set_variable|change_variable|add_modifier|every_country|every_pop)\s*=', content)
        for ref in re.findall(r"GetScriptedGui\('([^']+)'\)", content):
            assert ref in sguis, ref
        for expression in re.findall(r'"(\[[^"\n]*\])"', content):
            depth = 0
            for char in re.sub(r"'[^']*'", '', expression):
                depth += (char == '(') - (char == ')')
                assert depth >= 0, expression
            assert depth == 0, expression
    # Generated native captions provide a scope-safe second hover with literal zero and a final total.
    forecasts = definitions(ROOT / 'common/scripted_guis/ffpa_journal_forecasts.txt')
    values = definitions(ROOT / 'common/script_values/ffpa_journal_forecasts.txt')
    dormant = {f'ffpa_tur_commonwealth_{axis}_bar' for axis in ('administration', 'civic', 'stability')}
    mounted = {bar for path in (ROOT / 'common/journal_entries').glob('*.txt')
               for body in definitions(path).values() for bar in fields(body, 'scripted_progress_bar')}
    from generate_cmf_project_widgets import USA_DELTAS
    assert not dormant & mounted and len(forecasts) == 15 + len(USA_DELTAS)
    strain = 'ffpa_usa_mandate_strain_bar_v2'
    assert strain not in mounted and len(USA_DELTAS) == 7
    assert not any(key.startswith('ffpa_na_') for key in USA_DELTAS)
    mounted.add(strain)  # separate crisis widget checked in crisis_views()
    for bar, delta in USA_DELTAS.items():
        assert one(values[bar + '_monthly_total'], 'value') == delta
    assert all(name.removesuffix('_breakdown') in mounted for name in forecasts)
    for path in (ROOT / 'common/scripted_progress_bars').glob('ffpa*.txt'):
        for bar, block in definitions(path).items():
            if '_campaign_elapsed_bar' in bar or '_pillar_bar_' in bar or bar.endswith(('_cores_bar_v2', '_elapsed_bar_v2')) or bar in TUR_PILLAR_BARS:
                assert bar + '_breakdown' not in forecasts  # Mirrored counters use their own native breakdown.
                if bar.endswith(('_cores_bar_v2', '_elapsed_bar_v2')):
                    assert fields(block, 'monthly_progress')
                    for lang in ('english', 'simp_chinese'):
                        catalog = parse_localization((ROOT / f'localization/{lang}/ffpa_turkish_flavor_l_{lang}.yml').read_text(encoding='utf-8-sig'), lang)
                        caption = catalog[one(block, 'desc')]
                        assert bar + '_tooltip' in caption and bar + '_tooltip' in catalog
                        assert '|0]' in caption and '#tooltippable' not in caption
                continue
            if bar in dormant:
                assert bar + '_breakdown' not in forecasts and not any(k.startswith(bar) for k in values)
                for lang in ('english', 'simp_chinese'):
                    filename = f'localization/{lang}/ffpa_journal_forecasts_l_{lang}.yml'
                    catalog = parse_localization(generated[filename].lstrip('\ufeff'), lang)
                    assert {k for k in catalog if k.startswith(bar)} == {one(block, 'desc')}
                    assert '_breakdown' not in catalog[one(block, 'desc')]
                continue
            total = bar + '_monthly_total'
            body = one(forecasts[bar + '_breakdown'], 'effect')
            structural = bar in (TUR_CENTER_BAR, TUR_CAPITAL_BAR)
            # Every amount row ends in a literal grey zero; the total keeps the same contract.
            assert one(fields(body, 'else')[-1], 'custom_tooltip_no_bullet') == total + '_off'
            if structural:
                assert len(fields(body, 'if')) == (9 if bar == TUR_CENTER_BAR else 11)
            for lang in ('english', 'simp_chinese'):
                filename = f'localization/{lang}/ffpa_journal_forecasts_l_{lang}.yml'
                catalog = parse_localization(generated[filename].lstrip('\ufeff'), lang)
                caption = catalog[one(block, 'desc')]
                if bar == strain:
                    assert ':' not in caption and '：' not in caption
                    assert strain + '_breakdown' in (ROOT/f'localization/{lang}/ffpa_journal_ui_l_{lang}.yml').read_text()
                else:
                    assert bar + '_breakdown' in caption
                assert '#tooltippable' not in caption
                assert 'JournalEntry.GetCurrentBarValue(ScriptedProgressBar.Self)' in caption
                assert 'Country.MakeScope' in catalog[bar + '_breakdown']
                factors = ([f'{bar}_delta_{i}' for i in range(1, (8 if bar == TUR_CENTER_BAR else 11))]
                           if structural else fields(values[total], 'add'))
                for factor in [*factors, total]:
                    if not structural:
                        assert catalog[factor + '_off'].removesuffix('#!').endswith('  +0')
                    sign = '-' if fields(block, 'is_inverted') else '+'
                    assert f'|{sign}=2]' in catalog[factor + '_pos']
                    assert f'|{sign}=2]' in catalog[factor + '_neg']
    journals = definitions(ROOT / 'common/journal_entries/ffpa_imperial_regional_development.txt')
    modifiers = definitions(ROOT/'common/static_modifiers/ffpa_eastern_mediterranean_modifiers.txt')
    reward_text = {}
    for lang in ('english', 'simp_chinese'):
        filename = f'localization/{lang}/ffpa_regional_development_cmf_l_{lang}.yml'
        reward_text[lang] = parse_localization(generated[filename].lstrip('\ufeff'), lang)
    projects = generated['gui/ffpa_regional_development_cmf.gui']
    custom = definitions(ROOT / 'common/customizable_localization/ffpa_regional_development_cmf.txt')
    references = re.findall(r"(Country|State)\.GetCustom\('([^']+)'\)", projects)
    assert {name for _, name in references} == set(custom)
    for scope, name in references:
        assert one(custom[name], 'type') == scope.lower()
        rows = fields(custom[name], 'text')
        assert one(one(rows[-1], 'trigger'), 'always') == 'yes'
        for row in rows:
            assert all(one(row, 'localization_key') in loc for loc in reward_text.values())
    tur = definitions(ROOT / 'common/journal_entries/ffpa_turkish_reconstruction_programs.txt')
    all_projects = {**journals, **{key: tur[key] for key in TUR_PROJECTS}}
    count = 0
    for key, journal in all_projects.items():
        name = key.removeprefix('je_') + '_cmf_project'
        outcome = journal_outcome(journal, 'complete')
        if key in journals:
            reward = one(one(one(outcome, 'effect'), 'every_scope_state'), 'add_modifier')
            assert reward in modifiers
        assert all(name+'_reward_body' not in catalog for catalog in reward_text.values())
        assert 'reward_body' not in projects
        states = fields(one(outcome, 'trigger'), 'any_scope_state')
        shown = fields(custom[name + '_row_0'], 'text')
        assert len(shown) == 2 * len(states) + 1
        for original, row in zip(states, shown[::2]):
            # Preserve every comparison, the full per-state AND and each detail line.
            assert original == one(row, 'trigger')
            region = one(original, 'state_region')
            checks = [(k,op,v) for k,op,v in entries(original) if k != 'state_region']
            for slot, (k,op,v) in enumerate(checks, 1):
                rows = fields(custom[f'{name}_row_{slot}'], 'text')
                yes, = [r for r in rows if list(entries(one(r, 'trigger'))) == [('state_region', '=', region), (k, op, v)]]
                assert one(yes, 'localization_key').endswith('_yes')
            count += 1
    assert len(all_projects) == 19 and count == 63
    levels = definitions(ROOT / 'common/script_values/ffpa_regional_development_cmf.txt')
    for block in levels.values():
        loop = one(block, 'every_scope_building')
        # Script-value min is a floor (max would cap the result at zero).
        assert one(block, 'value') == '0' and one(loop, 'min') == 'this.level'
        assert not fields(loop, 'add') and not fields(loop, 'max')
    assert list(entries(one(sguis['ffpa_na_cmf_building_staffed'], 'is_valid'))) == [('level', '>', '0'), ('occupancy', '>=', '0.60')]
    gui = generated['gui/ffpa_north_american_cmf.gui']
    routes = definitions(ROOT / 'common/scripted_triggers/ffpa_north_american_triggers.txt')
    kinds = [kind for route in range(1, 4) for kind in fields(one(routes[f'ffpa_na_local_building_{route}_v1'], 'OR'), 'is_building_type')]
    assert len(kinds) == 16
    assert re.findall(r'text = (building_\w+) autoresize', gui) == kinds
    assert 'GetExpansionLevel' not in gui and '.Execute(' not in gui
    values = definitions(ROOT / 'common/script_values/ffpa_permanent_governance_values.txt')
    counters = [k for k in values if k.endswith('_months_v1_display') and '_repair_' not in k]
    assert len(counters) == 8
    runtime = (ROOT / 'common/scripted_effects/ffpa_permanent_governance_effects.txt').read_text()
    for key in counters:
        variable = key.removesuffix('_display')
        block = values[key]
        assert variable in runtime and one(block, 'value') == '0'
        branch = one(block, 'if')
        assert one(one(branch, 'limit'), 'has_variable') == variable
        assert one(branch, 'value') == 'var:' + variable
    print('PASS: 19 journals / 63 state requirements; 16 route building rows; 8 safe counters; 11 conditional crisis rows; generated consistency, GUI expressions and read-only scope contracts.')


if __name__ == '__main__':
    main()
