"""Ordered read-only helpers for FFPA script blocks, repeated fields and JE outcomes."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
TOKEN = re.compile(r'\s+|#[^\n]*|"(?:\\.|[^"\\])*"|[{}=]|[^\s{}=#"]+')


def parse(text):
    """Nested token lists for data blocks, preserving duplicate assignments."""
    result = []
    stack = [result]
    pos = 0
    for match in TOKEN.finditer(text.lstrip("\ufeff")):
        assert match.start() == pos, f"Invalid token at {pos}"
        pos = match.end()
        token = match[0]
        if token.isspace() or token.startswith("#"):
            continue
        if token == "{":
            block = []
            stack[-1].append(block)
            stack.append(block)
        elif token == "}":
            assert len(stack) > 1, "Unexpected closing brace"
            stack.pop()
        else:
            stack[-1].append(token)
    assert pos == len(text.lstrip("\ufeff")), "Unparsed trailing text"
    assert len(stack) == 1, "Unclosed block"
    return result


def fields(block, name):
    return [block[i + 2] for i in range(len(block) - 2)
            if block[i] == name and block[i + 1] == "="]


def one(block, name):
    values = fields(block, name)
    assert len(values) == 1, f"Expected exactly one {name}, got {len(values)}"
    return values[0]


def journal_outcome(block, kind):
    outcomes = []
    for outcome in fields(block, "outcome"):
        flags = next(iter(fields(outcome, "flags")), [])
        header = next(iter(fields(outcome, "header")), None)
        actual = ("invalid" if "invalid_outcome" in flags else
                  "timeout" if "timeout" in flags else
                  "fail" if header == "je_standard_failure_header" else "complete")
        if actual == kind:
            outcomes.append(outcome)
    assert len(outcomes) == 1, (kind, len(outcomes))
    return outcomes[0]


def definitions(path, *, allow_duplicates=False):
    block = parse(path.read_text(encoding="utf-8-sig"))
    result = {}
    for i in range(len(block) - 2):
        if isinstance(block[i], str) and block[i + 1] == "=" and isinstance(block[i + 2], list):
            key = block[i]
            assert allow_duplicates or key not in result, f"Duplicate definition {key} in {path.name}"
            result[key] = block[i + 2]
    return result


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
