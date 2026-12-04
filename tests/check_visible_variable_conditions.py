"""Trace player-visible condition trees, including calls into local scripted triggers."""
from check_north_america_preflight import ROOT, definitions, fields


def assignments(block):
    """Lists of flags/identifiers are also legal script blocks."""
    i = 0
    while i + 2 < len(block):
        key, op = block[i:i + 2]
        if not isinstance(key, str) or op not in ('=', '?', '!', '>', '<', '>=', '<=', '!=', '?='):
            i += 1
            continue
        i += 2
        if op != '=' and block[i] == '=':
            i += 1
        yield key, block[i]
        i += 1


def leaks(block, triggers, path=()):
    for key, value in assignments(block):
        if key in ('hidden_trigger', 'custom_tooltip', 'custom_tooltip_no_bullet'):
            continue
        # The branch selector is evaluated silently. Its selected body is visible.
        if key == 'limit' and path[-1:] in (('trigger_if',), ('trigger_else_if',)):
            continue
        if key == 'has_variable' or 'var:' in key or isinstance(value, str) and 'var:' in value:
            yield (*path, key, str(value))
        if key in triggers and key not in path:
            yield from leaks(triggers[key], triggers, (*path, key))
        if isinstance(value, list):
            yield from leaks(value, triggers, (*path, key))


def main():
    triggers = {}
    for file in (ROOT / 'common/scripted_triggers').rglob('*.txt'):
        for key, body in definitions(file).items():
            # Calls use the unprefixed key even when a file replaces an upstream trigger.
            triggers.setdefault(key.removeprefix('REPLACE:'), []).extend(body)
    assert list(leaks(['gate', '=', 'yes'], {'gate': ['var:x', '>', '=', '1']}))
    assert not list(leaks(['hidden_trigger', '=', ['has_variable', '=', 'x']], {}))
    nested = {'first': ['second', '=', 'yes'], 'second': ['NOT', '=', ['count', '>', 'var:x']]}
    assert list(leaks(['first', '=', 'yes'], nested))
    assert not list(leaks(['custom_tooltip', '=', ['first', '=', 'yes']], nested))
    assert not list(leaks(['trigger_if', '=', ['limit', '=', ['first', '=', 'yes']]], nested))
    assert list(leaks(['trigger_if', '=', ['limit', '=', ['always', '=', 'yes'], 'first', '=', 'yes']], nested))
    errors = []
    count = 0
    for folder in ('journal_entries', 'scripted_buttons', 'decisions'):
        for file in sorted((ROOT / 'common' / folder).rglob('*.txt')):
            for name, block in definitions(file).items():
                trees = fields(block, 'possible')
                for outcome in fields(block, 'outcome'):
                    if 'hidden' not in next(iter(fields(outcome, 'flags')), []):
                        trees.extend(fields(outcome, 'trigger'))
                for tree in trees:
                    count += 1
                    errors.extend(' > '.join(line) for line in leaks(tree, triggers, (file.name, name)))
    assert not errors, '\n' + '\n'.join(errors)
    print(f'PASS: {count} visible condition trees, including nested scripted triggers.')


if __name__ == '__main__':
    main()
