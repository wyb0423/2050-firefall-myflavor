"""Compare actual modifier scripts to the integrated pre-split revision (no game needed)."""
from collections import defaultdict
from decimal import Decimal
from itertools import product
from math import inf
from subprocess import check_output
from types import MappingProxyType

from check_byz_overhaul_v2 import Country, GENERATED, REGIONS, SYNC_EFFECTS, read
from check_tur_byz_refinement_v3 import ROUTES
from script_support import ROOT, entries, one, parse

BASE = '6a0338435782b53c4d5e76c5a11545146022969d'


def baseline(folder):
    path = f'common/{folder}/{GENERATED}.txt'
    text = check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT).decode('utf-8-sig')
    return {k: v for k, _, v in entries(parse(text))}


def flags(mask, names, fmt):
    return {fmt.format(name): 1 for bit, name in enumerate(names) if mask & (1 << bit)}


def cases():
    for i, (route, (debates, fronts)) in enumerate(ROUTES.items(), 1):
        sizes = (2, 2, 2, 3) if i == 2 else (2, 3, 3, 3)
        for values in product(*([None, *range(n + 2)] for n in sizes)):
            state = {f'tur_{route}_{name}_choice_v1': v for name, v in zip(debates.split(), values)}
            yield f'tur_{route}_constitution', dict(state, tur_state_project_v1=i)
        for mask in range(1 << len(fronts.split())):
            state = flags(mask, fronts.split(), 'tur_front_{}_complete_v1')
            state['tur_state_project_v1'] = i
            if i == 1:
                for terminal in (None, 1):
                    yield 'tur_frontier_hegemony', dict(state, tur_route_terminal_v2=terminal)
            elif i == 2:
                for pact, terminal in product((None, 1), (None, 1, 2, 3)):
                    yield 'tur_frontier_hegemony', dict(state, tur_pact_complete_v2=pact, tur_route_terminal_v2=terminal)
            else:
                yield 'tur_frontier_hegemony', state
    for mask, choice in product(range(64), (None, 0, 1, 2, 3)):
        arrows = ('civil_code', 'literacy', 'equality', 'tax', 'republicanism', 'defense')
        state = flags(mask, arrows, 'tur_reform_{}_complete_v2')
        yield 'tur_six_arrows_codex', dict(state, tur_state_project_v1=2, tur_republic_civil_military_choice_v1=choice)
    for mask, choice in product(range(16), (None, 0, 1, 2, 3)):
        state = flags(mask, range(1, 5), 'tur_landbridge_stage{}_v2')
        yield 'tur_landbridge_master', dict(state, tur_state_project_v1=3, tur_landbridge_stage3_choice_v2=choice)
    for stage, choice in product((None, *range(5)), (None, *range(8))):
        yield 'tur_center_administration', dict(tur_center_reform_stage_v2=stage, tur_center_legacy_choice_v2=choice)
    for mask in range(256):
        state = flags(mask, REGIONS, 'byz_{}_restored_complete_v1')
        yield 'byz_restoration_hegemony', dict(state, byz_renovatio_imperii_complete_v1=1 if mask & 128 else None)
    for state in product((None, -1, 0, 1, 2), repeat=3):
        yield 'byz_public_polity_intact', {f'byz_public_{p}_state_v1': v for p, v in zip(('law', 'welfare', 'recognition'), state)}
    for a, b in product((None, *range(5)), repeat=2):
        yield 'tur_anatolia_straits_policy', dict(tur_anatolian_plan_congress_choice_v1=a, tur_straits_convention_choice_v1=b)
        yield 'byz_western_fiscal', dict(byz_western_investment_choice_v2=a, byz_western_cadastre_choice_v2=b)
        for mask in range(4):
            state = flags(mask, ('crown', 'notables'), 'byz_western_{}_senate_variant_v2')
            yield 'byz_western_civic', dict(state, byz_western_citizenship_choice_v2=a, byz_western_representation_choice_v2=b)


def totals(mods, catalog):
    result = defaultdict(Decimal)
    for name, duration in mods.items():
        assert duration == (inf, 1), (name, duration)
        for key, op, value in entries(catalog[name]):
            if key != 'icon':
                assert op == '='
                result[key] += Decimal(value)
    return {k: v for k, v in result.items() if v}


def main():
    old, new = Country(), Country()
    old.effects = baseline('scripted_effects')
    original = baseline('static_modifiers')
    current = read('static_modifiers', GENERATED)
    assert len(original) == 784 and len(current) == 80
    assert all(original[key] == body for key, body in current.items())
    catalog = dict(current)
    for module in ('turkish_flavor', 'permanent_governance', 'eastern_mediterranean'):
        catalog.update(read('static_modifiers', f'ffpa_{module}_modifiers'))

    seen, active, empty = set(), set(), set()
    for n, (name, state) in enumerate(cases(), 1):
        sync, ensure, clear = (f'ffpa_{verb}_{name}_v3' for verb in ('sync', 'ensure', 'clear'))
        tag = 'cd:' + name[:3].upper()
        variables = {'ffpa_' + k: v for k, v in state.items() if v is not None}
        for script in (old, new):
            script.country = script.scope(country_definition=tag, states=[])
            script.country['variables'] = variables.copy()
            script.run(sync)
            assert script.country['variables'] == variables and not script.events
        before, after = old.country['modifiers'], new.country['modifiers']
        assert len(before) <= 1 and len(after) <= 3
        assert totals(before, original) == totals(after, catalog), (name, state, before, after)
        active.update(after)
        # Every old non-empty state gets a write-protected steady tick, missing
        # and surplus recovery, an exit and an ineligible identity check.
        if (before and seen.issuperset(before)) or (not before and name in empty):
            continue
        if not before:
            empty.add(name)
        seen.update(before)
        new.country['modifiers'] = MappingProxyType(after)
        new.run(ensure)
        new.country['modifiers'] = {}
        new.run(ensure)
        assert new.country['modifiers'] == after
        owned = {one(v, 'ID') for k, _, v in entries(SYNC_EFFECTS[clear]) if k == 'ffpa_cons_drop_v3'}
        assert set(after) <= owned
        if len(after) > 1:
            del new.country['modifiers'][next(iter(after))]
            new.run(ensure)
            assert new.country['modifiers'] == after
        new.country['modifiers'] = dict.fromkeys(owned, (inf, 1))
        new.run(ensure)
        assert new.country['modifiers'] == after, (name, state)
        new.country['country_definition'] = 'cd:GRE'
        new.run(clear)
        new.run(sync)
        new.run(ensure)
        assert not new.country['modifiers'] and not new.events
    assert n == 4265 and seen == set(original)
    assert current.keys() <= active and len(active) == 135
    print(f'PASS: {n} cases, {len(seen)} original states, 80 retained combinations and 55 single rewards.')


if __name__ == '__main__':
    main()
