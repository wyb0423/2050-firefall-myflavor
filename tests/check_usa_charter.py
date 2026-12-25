"""Execute the active USA v2 charter script subset and audit generated law rules.

Pass --game-root GAME --load-order LOAD, or --game-root GAME --upstream ...
This does not emulate native law activation callbacks or engine event scheduling.
"""
import argparse
import itertools
from pathlib import Path
from script_support import ROOT, definitions, entries, fields, one, parse
from generate_postwar_compat import GROUPS, read_playset
from generate_usa_charter_rules import CHOICES_V2, load_laws, render

P = 'ffpa_usa_charter_'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-root', type=Path, required=True)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--upstream', type=Path, action='append', default=[])
    group.add_argument('--load-order', type=Path)
    args = parser.parse_args()
    mods, core = read_playset(args.load_order) if args.load_order else ([*args.upstream, ROOT], None)
    laws = load_laws([args.game_root, *mods])
    for path, text in render(laws).items():
        assert (ROOT / path).read_text() == text, path

    triggers = definitions(ROOT / 'common/scripted_triggers/ffpa_north_american_charter_rules.txt')
    triggers.update(definitions(ROOT / 'common/scripted_triggers/ffpa_usa_politics_v2.txt'))
    actions = definitions(ROOT / 'common/on_actions/ffpa_north_american_on_actions.txt')
    state = {}
    current = {}
    expiry = {}
    activated = []
    context = {}

    def value(v):
        if v.startswith('var:'):
            return state.get(v[4:], -999)
        try:
            return float(v)
        except ValueError:
            return v

    def has(k, variant):
        for law in current.values():
            if law == k:
                return True
            while variant and fields(laws[law], 'parent'):
                law = one(laws[law], 'parent')
                if law == k:
                    return True
        return False

    def subst(token, params):
        if isinstance(token, list):
            return [subst(v, params) for v in token]
        for key, val in params.items():
            token = token.replace('$' + key + '$', val)
        return token

    def cond(block):
        result = []
        for k, op, v in entries(block):
            if k in ('NOT', 'AND'):
                result.append(not cond(v) if k == 'NOT' else cond(v))
            elif k == 'OR':
                result.append(any(cond([a, b, c]) for a, b, c in entries(v)))
            elif k == 'trigger_if':
                result.append(not cond(one(v, 'limit')) or cond([x for a, b, c in entries(v) if a != 'limit' for x in (a, b, c)]))
            elif k in ('hidden_trigger', 'custom_tooltip'):
                result.append(cond([x for a, b, c in entries(v) if a != 'text' for x in (a, b, c)]))
            elif k in triggers:
                result.append(cond(subst(triggers[k], {a: c for a, b, c in entries(v)})) if isinstance(v, list) else cond(triggers[k]) == (v == 'yes'))
            elif k == 'has_variable':
                result.append(v in state)
            elif k in ('has_law', 'has_law_or_variant'):
                result.append(has(v.removeprefix('law_type:'), k == 'has_law_or_variant'))
            elif k == 'always':
                result.append(v == 'yes')
            else:
                actual = value(k) if k.startswith('var:') else context[k]
                want = value(v)
                result.append({
                    '=': lambda: actual == want,
                    '?=': lambda: k[4:] in state and actual == want,
                    '>': lambda: actual > want,
                    '>=': lambda: actual >= want,
                    '<': lambda: actual < want,
                }[op]())
        return all(result)

    def execute(block):
        taken = False
        for k, op, v in entries(block):
            if k in ('if', 'else_if', 'else'):
                if k == 'if':
                    taken = False
                if not taken and (k == 'else' or cond(one(v, 'limit'))):
                    taken = True
                    execute([x for a, b, c in entries(v) if a != 'limit' for x in (a, b, c)])
            elif k == 'hidden_effect':
                execute(v)
            elif k == 'set_variable':
                if isinstance(v, str):
                    state[v] = 1
                else:
                    name = one(v, 'name')
                    state[name] = value(fields(v, 'value')[0]) if fields(v, 'value') else 1
                    if fields(v, 'months'):
                        expiry[name] = int(one(v, 'months'))
            elif k == 'remove_variable':
                state.pop(v, None)
                expiry.pop(v, None)
            elif k == 'activate_law':
                law = v.removeprefix('law_type:')
                activated.append(law)
                if law not in context['blocked_laws']:
                    current[one(laws[law], 'group')] = law
            elif k in ('custom_tooltip', 'error_log'):
                pass
            else:
                raise AssertionError((k, op, v))

    def reset():
        state.clear()
        current.clear()
        expiry.clear()
        activated.clear()
        context.clear()
        context.update(country_definition='cd:USA', is_revolutionary='no', is_subject='no', blocked_laws=set())
        for law in ('law_monarchy', 'law_autocracy', 'law_traditionalism', 'law_national_supremacy'):
            current[one(laws[law], 'group')] = law

    def lineage(law):
        yield law
        while fields(laws[law], 'parent'):
            law = one(laws[law], 'parent')
            yield law

    def compatible(final):
        active = {parent for law in final.values() for parent in lineage(law)}
        for law in final.values():
            for field in ('disallowing_laws', 'unlocking_laws', 'requires_law_or', 'requires_law_and'):
                rows = next((fields(laws[k], field) for k in lineage(law) if fields(laws[k], field)), [])
                targets = {x for row in rows for x in row}
                if not targets:
                    continue
                if field == 'disallowing_laws':
                    if targets & active:
                        return False
                elif field == 'requires_law_and':
                    if not targets <= active:
                        return False
                elif not targets & active:
                    return False
        return True

    reset()
    rules = triggers[P + 'structure_valid_v2']
    reasons = definitions(ROOT / 'common/customizable_localization/ffpa_north_american_charter_rules.txt')
    assert one(reasons[P + 'structure_reason_v2'], 'type') == 'country'
    explanations = fields(reasons[P + 'structure_reason_v2'], 'text')

    def reason():
        return next(one(r, 'localization_key') for r in explanations if cond(one(r, 'trigger')))

    assert not cond(rules) and reason() == P + 'structure_incomplete_v2'

    def matrix(label_set):
        valid = 0
        for draft_v2 in itertools.product(range(5), repeat=4):
            final = current.copy()
            for (chapter, candidates), index in zip(CHOICES_V2.items(), draft_v2):
                state[P + chapter + '_v2'] = index
                if index:
                    chosen = candidates[index - 1]
                    if not has(chosen, True):
                        final[one(laws[chosen], 'group')] = chosen
            expected = compatible(final)
            assert cond(rules) == expected, (draft_v2, final, reason())
            label = reason()
            assert (label == P + 'structure_ok_v2') if expected else label.startswith(P + 'rule_v2_')
            valid += expected
        assert 0 < valid < 625
        print(f'PASS: {label_set}: 625 v2 charter combinations and first conflict explanations ({valid} compatible in fixture).')

    matrix('baseline')
    if 'law_ffpa_provisional_council' in laws:
        reset()
        current['lawgroup_governance_principles'] = 'law_presidential_republic'
        for law, group in GROUPS.items():
            assert one(laws[law], 'group') == group and not fields(laws[law], 'parent')
            current[group] = law
        matrix('six temporary laws')

        def check_draft(gov, power, economy, allowed):
            for chapter, index in zip(CHOICES_V2, (gov, power, economy, 0)):
                state[P + chapter + '_v2'] = index
            assert cond(rules) == allowed, (gov, power, economy, reason())
            assert (reason() == P + 'structure_ok_v2') == allowed

        check_draft(0, 0, 0, True)
        check_draft(2, 0, 0, False)
        check_draft(0, 0, 3, False)
        check_draft(0, 3, 3, True)
        check_draft(3, 3, 4, True)
        current[one(laws['law_factory_councils'], 'group')] = 'law_factory_councils'
        check_draft(0, 0, 0, False)
        assert 'law_ffpa_emergency_rationing' in reason() or 'law_factory_councils' in reason()
        del current[one(laws['law_factory_councils'], 'group')]
        check_draft(0, 3, 3, True)
        v2 = definitions(ROOT / 'common/scripted_effects/ffpa_usa_politics_v2.txt')
        signing = one(v2[P + 'sign_v2'], 'if')
        applications = fields(signing, P + 'apply_law_v2')
        success = one(one(signing, 'if'), 'limit')
        assert len(applications) == 16
        context['blocked_laws'] = {'law_command_economy'}
        for expected, accepted in ((['law_command_economy', 'law_technocracy'], False),
                                   (['law_command_economy'], True), ([], True)):
            activated.clear()
            for application in applications:
                params = {k: val for k, _, val in entries(application)}
                execute(subst(v2[P + 'apply_law_v2'], params))
            assert activated == expected and cond(success) == accepted
            assert (P + 'changed_economic_system_v2' in state) == accepted
            assert P + 'changed_distribution_of_power_v2' in state
            context['blocked_laws'].clear()
        print('PASS: retained and replaced transition laws, factory council conflicts and partial v2 retry.')

    if core:
        active = laws, rules, explanations
        laws = load_laws([args.game_root, *(root for root in mods if root != core)])
        disabled = render(laws)
        assert not any('law_ffpa_' in text for text in disabled.values())
        rules = one(parse(disabled['common/scripted_triggers/ffpa_north_american_charter_rules.txt']),
                    P + 'structure_valid_v2')
        messages = parse(disabled['common/customizable_localization/ffpa_north_american_charter_rules.txt'])
        explanations = fields(one(messages, P + 'structure_reason_v2'), 'text')
        reset()
        matrix('Core disabled')
        laws, rules, explanations = active

    assert 'ffpa_na_on_country_formed_v1' not in actions and 'ffpa_usa_charter_monthly_action_v1' not in actions
    for phase in ('started', 'ended'):
        hook = 'on_law_enactment_' + phase
        wrapper = 'ffpa_usa_law_' + phase + '_v2'
        assert one(actions[hook], 'on_actions') == [wrapper]
        assert one(actions[wrapper], 'effect') == [P + 'v2_enactment_' + phase, '=', 'yes']
    print('PASS: v2 charter rules and enactment hooks verified.')
    print('NOT TESTED: native activation order/callbacks, UI, AI, save reload or Launcher load order.')


if __name__ == '__main__':
    main()
