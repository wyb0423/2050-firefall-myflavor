"""Threshold boundaries and shared-rule contracts; not an engine simulation."""
from itertools import combinations
from script_support import ROOT, definitions, entries, fields, journal_outcome, one

TR = definitions(ROOT / 'common/scripted_triggers/ffpa_eastern_mediterranean_triggers.txt')
TR.update(definitions(ROOT / 'common/scripted_triggers/ffpa_turkish_flavor_triggers.txt'))
JE = definitions(ROOT / 'common/journal_entries/ffpa_eastern_mediterranean_journal_entries.txt')


def condition(block, owned):
    results = []
    for key, op, value in entries(block):
        if key == 'owns_entire_state_region':
            results.append(value in owned)
        elif key == 'calc_true_if':
            parts = list(entries(value))
            assert parts[0][:2] == ('amount', '>=')
            results.append(sum(condition([k, o, v], owned) for k, o, v in parts[1:]) >= int(parts[0][2]))
        else:
            raise AssertionError(f'Unsupported territory condition: {key}')
    return all(results)


def scalar(block, key, op, expected):
    assert [(o, v) for k, o, v in entries(block) if k == key] == [(op, str(expected))], key


def main():
    formation = definitions(ROOT / 'common/country_formation/ffpa_byzantium.txt')['BYZ']
    states = one(formation, 'states')
    shared = 'ffpa_byz_foundation_territory_ready_v1'
    assert len(set(states)) == 12
    anchors = {'STATE_EASTERN_THRACE', 'STATE_ATTICA'}
    for n in range(13):
        for owned in combinations(states, n):
            expected = n >= 10 and anchors <= set(owned)
            assert condition(TR[shared], owned) == expected
            if expected:
                assert n / len(states) >= float(one(formation, 'required_states_fraction'))
    scalar(one(formation, 'potential'), 'country_definition', '=', 'cd:GRE')
    ambition = 'ffpa_gre_has_roman_ambition_v2'
    assert one(one(formation, 'ai_will_do'), ambition) == 'yes'
    assert set(fields(one(TR[ambition], 'OR'), 'has_variable')) == {
        'ffpa_gre_new_rome_ambition_v2', 'embrace_ambitious_agenda_var'}
    assert 'country_has_monarchy_law' not in str(formation)
    possible = fields(one(formation, 'possible'), 'custom_tooltip')
    assert any(fields(t, shared) == ['yes'] for t in possible)
    assert any(fields(t, ambition) == ['yes'] for t in possible)

    rebuild = one(journal_outcome(JE['je_ffpa_tur_rebuild_anatolia'], 'complete'), 'trigger')
    scalar(one(rebuild, 'calc_true_if'), 'amount', '>=', 8)
    scalar(next(v for tip in fields(rebuild, 'custom_tooltip') for k, o, v in entries(tip) if k == 'gdp'), 'multiply', '=', '1.20')
    scalar(one(rebuild, 'any_scope_state'), 'count', '>=', 6)
    scalar(rebuild, 'government_legitimacy', '>=', 50)
    scalar(rebuild, 'bureaucracy', '>=', 0)
    scalar(rebuild, 'ffpa_has_no_insurrectionary_movement', '=', 'yes')
    tur = JE['je_ffpa_tur_ottoman_commonwealth']
    assert len(fields(tur, 'scripted_button')) == 4
    gate = one(journal_outcome(tur, 'complete'), 'trigger')
    assert 'ffpa_tur_cw_regional_proof_v3' in str(gate)
    scalar(TR['ffpa_tur_cw_baseline_v3'], 'government_legitimacy', '>=', 60)
    scalar(one(TR['ffpa_tur_cw_advanced_v3'], 'any_scope_state'), 'turmoil', '<', '0.12')
    assert len(fields(JE['je_ffpa_byz_rhomaic_commonwealth_v2'], 'scripted_button')) == 3
    assert len(fields(JE['je_ffpa_byz_new_rome'], 'scripted_button')) == 1
    new_rome = one(journal_outcome(JE['je_ffpa_byz_new_rome'], 'complete'), 'trigger')
    stable = 'ffpa_byz_new_rome_stable_v3'
    scalar(new_rome, stable, '=', 'yes')
    assert shared not in str(new_rome) and shared not in str(TR[stable])
    scalar(TR[stable], 'country_definition', '=', 'cd:BYZ')
    scalar(TR[stable], 'government_legitimacy', '>=', 55)
    scalar(TR[stable], 'bureaucracy', '>=', 0)
    scalar(TR[stable], 'in_default', '=', 'no')
    scalar(TR[stable], 'ffpa_has_no_insurrectionary_movement', '=', 'yes')
    core = one(TR[stable], 'any_scope_state')
    scalar(core, 'count', '>=', 6)
    scalar(core, 'ffpa_is_byz_commonwealth_core_state', '=', 'yes')
    scalar(core, 'market_access', '>=', '0.80')
    scalar(core, 'turmoil', '<', '0.15')
    scalar(core, 'devastation', '<', '0.10')
    scalar(one(TR[stable], 'capital'), 'state_region', '=', 's:STATE_EASTERN_THRACE')
    progress = one(one(new_rome, 'custom_tooltip'), 'scope:journal_entry')
    scalar(progress, '"scripted_bar_progress(ffpa_byz_new_rome_consolidation_bar_v3)"', '>=', 24)
    for name, levels in [('tur_gate_of_two_continents', [4, 4, 4]), ('byz_restore_new_rome', [6, 6, 6, 4, 4])]:
        state = one(one(journal_outcome(JE['je_ffpa_' + name], 'complete'), 'trigger'), 'any_scope_state')
        buildings = fields(state, 'any_scope_building')
        assert len(buildings) == len(levels)
        for building, level in zip(buildings, levels):
            scalar(building, 'level', '>=', level)
    for name, count in [('porte_charter', 6), ('second_foundation', 6), ('directorate', 4)]:
        block = TR[f'ffpa_tur_{name}_completion_conditions_v1']
        scalar(block, 'government_legitimacy', '>=', 50)
        scalar(block, 'bureaucracy', '>=', 0)
        scalar(one(block, 'any_scope_state'), 'count', '>=', count)
        if name != 'porte_charter':
            scalar(block, 'literacy_rate', '>=', '0.50')
    council = TR['ffpa_tur_ai_frontier_council_ready_v1']
    assert {k for k, _, _ in entries(council)} == {'ffpa_tur_frontier_council_ready_v1', 'infamy', 'gold_reserves'}
    scalar(council, 'infamy', '<', 'infamy_threshold:infamous')
    scalar(council, 'gold_reserves', '>', 0)
    # Factor IDs, legitimacy, core states, market access (%) and accepted cultures.
    thresholds = [('tur', 3, 5, 5, 50, 6, 70, 3), ('byz', 2, 4, 4, 55, 7, 80, 4)]
    for tag, leg, admin, civic, legitimacy, count, access, cultures in thresholds:
        base = f'ffpa_{tag}_commonwealth_'
        scalar(TR[base + f'administration_conditions_factor_{leg}'], 'government_legitimacy', '>=', legitimacy)
        state = one(TR[base + f'administration_conditions_factor_{admin}'], 'any_scope_state')
        scalar(state, 'count', '>=', count)
        scalar(state, 'market_access', '>=', f'0.{access}')
        accepted = one(TR[base + f'civic_conditions_factor_{civic}'], 'calc_true_if')
        scalar(accepted, 'amount', '>=', cultures)
        if tag == 'byz':
            for axis in ('administration', 'civic', 'stability'):
                gate = base + axis + '_conditions'
                for i in range(1, 5):
                    scalar(TR[gate], f'{gate}_factor_{i}', '=', 'yes')
            scalar(state, 'ffpa_is_byz_commonwealth_core_state', '=', 'yes')
            stable_states = one(TR[base + 'stability_conditions_factor_4'], 'any_scope_state')
            scalar(stable_states, 'ffpa_is_byz_commonwealth_core_state', '=', 'yes')
            scalar(stable_states, 'count', '>=', 7)
            scalar(stable_states, 'turmoil', '<', '0.15')
            groups = fields(accepted, 'cultural_acceptance_base')
            assert len(groups) == 5 and {one(group, 'target') for group in groups} == {
                'cu:turkish', 'cu:albanian', 'cu:bulgarian', 'cu:serb', 'cu:armenian'}
            for group in groups:
                scalar(group, 'value', '>=', 'acceptance_status_3')
    decision = definitions(ROOT / 'common/decisions/ffpa_eastern_mediterranean_decisions.txt')['ffpa_request_eastern_roman_title']
    event = definitions(ROOT / 'events/ffpa_eastern_mediterranean_events.txt')['ffpa_flavor.8']
    scalar(one(decision, 'possible'), 'government_legitimacy', '>=', 60)
    scalar(one(event, 'trigger'), 'government_legitimacy', '>=', 60)
    assert [one(one(option, 'ai_chance'), 'factor') for option in fields(event, 'option')] == ['2', '1']
    # The CMF hover text must use the same factors and retain stable IDs.
    from validate_localization import parse as parse_loc
    for lang in ('english', 'simp_chinese'):
        path = ROOT / f'localization/{lang}/ffpa_eastern_mediterranean_cmf_l_{lang}.yml'
        loc = parse_loc(path.read_text(encoding='utf-8-sig'), lang)
        assert 'ffpa_byz_commonwealth_civic_bar_cmf_tooltip' not in loc
        for tag, leg, admin, civic, legitimacy, count, access, cultures in thresholds:
            base = f'ffpa_{tag}_commonwealth_'
            for status in ('yes', 'no'):
                assert str(legitimacy) in loc[base + f'administration_conditions_factor_{leg}_status_{status}']
                text = loc[base + f'administration_conditions_factor_{admin}_status_{status}']
                assert str(count) in text and str(access) + '%' in text
                text = loc[base + f'civic_conditions_factor_{civic}_status_{status}']
                assert (f'At least {cultures}' if lang == 'english' else f'至少{cultures}') in text
                if tag == 'byz':
                    assert ('status 3' if lang == 'english' else '三级') in text
                    text = loc[base + f'stability_conditions_factor_4_status_{status}']
                    assert '7' in text and ('below 15%' if lang == 'english' else '低于15%') in text
    print('PASS: all 4096 BYZ territory subsets; shared entry rules, route/capital/commonwealth thresholds and title AI choices')


if __name__ == '__main__':
    main()
