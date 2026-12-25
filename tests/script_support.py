"""Make the generator readers and shared script simulator available to regression scripts."""
import math
import operator
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from ffpa_script import ROOT, definitions, entries, fields, journal_outcome, one, parse

EXPECTED_TAGS = {
    "ZZZCONNECTICUT", "ZZZDELAWARECITY", "ZZZFLORIDACITY", "ZZZGEORGIA",
    "ZZZIDAHOWOOD", "ZZZILLINOISCITY", "ZZZILLINOISWOOD", "ZZZIOWAFARM",
    "ZZZNEWHAMPSHIREWOOD", "ZZZNEWMEXICOFARM", "ZZZNEWYORKFARM",
    "ZZZOREGONMINE", "ZZZSOUTHCAROLINAMINE", "ZZZWISCONSINMINE",
    "ZZZWYOMINGMINE",
}


def without(block, *names):
    return [x for k, o, v in entries(block) if k not in names for x in (k, o, v)]


def subst(block, params):
    if isinstance(block, list):
        return [subst(x, params) for x in block]
    for k, v in params.items():
        block = block.replace("$" + k + "$", str(v))
    return block


class Script:
    """Execute the small Clausewitz subset used by governance and flavor regression checks."""

    def __init__(self, module="ffpa_north_american_governance"):
        self.effects = definitions(ROOT / f"common/scripted_effects/{module}.txt") if (ROOT / f"common/scripted_effects/{module}.txt").is_file() else {}
        self.triggers = definitions(ROOT / f"common/scripted_triggers/{module}.txt") if (ROOT / f"common/scripted_triggers/{module}.txt").is_file() else {}
        self.values = definitions(ROOT / f"common/script_values/{module}.txt") if (ROOT / f"common/script_values/{module}.txt").is_file() else {}
        self.mods = definitions(ROOT / f"common/static_modifiers/{module}.txt") if (ROOT / f"common/static_modifiers/{module}.txt").is_file() else {}
        self.now = 0
        self.events = []
        self.scopes = {}
        self.country = self.scope(
            country_definition="cd:USA", is_revolutionary="no", gdp=52000000,
            government_legitimacy=60, bureaucracy=0, produced_bureaucracy=100,
            in_default="no", scaled_debt=0, ffpa_usa_mainland_population_v1=100,
            ffpa_usa_industry_levels_v1=100,
        )
        self.country["states"] = []

    def scope(self, **kwargs):
        return dict(variables={}, expiry={}, modifiers={}, journals=set(), **kwargs)

    def value(self, x, c, p=None):
        if isinstance(x, list):
            return self.calc(x, c, p)
        if x == "root":
            return self.country
        if x == "this":
            return c
        if x == "prev":
            return p
        if x.startswith("prev."):
            return self.value(x[5:], p, c)
        if x.startswith("root."):
            return self.value(x[5:], self.country, c)
        if x.startswith("this."):
            return self.value(x[5:], c, p)
        if x.startswith("var:"):
            return c["variables"].get(x[4:], 0)
        if x.startswith("scope:"):
            return self.scopes.get(x[6:])
        if x in self.values:
            return self.calc(self.values[x], c, p)
        if x in c:
            return c[x]
        if x == "modifier:country_bureaucracy_mult":
            return c.get(x, 0)
        try:
            return float(x)
        except ValueError:
            return x

    def cond(self, block, c=None, p=None):
        c = self.country if c is None else c
        ops = {"=": operator.eq, ">": operator.gt, "<": operator.lt, ">=": operator.ge, "<=": operator.le}
        for k, o, v in entries(block):
            if k == "OR":
                ok = any(self.cond([a, b, d], c, p) for a, b, d in entries(v))
            elif k in ("AND", "hidden_trigger"):
                ok = self.cond(v, c, p)
            elif k == "NOT":
                ok = not self.cond(v, c, p)
            elif k == "always":
                ok = v == "yes"
            elif k == "custom_tooltip":
                ok = self.cond(without(v, "text"), c, p)
            elif k.startswith("var:") and o == "?=":
                ok = k[4:] in c["variables"] and self.value(k, c, p) == self.value(v, c, p)
            elif k == "has_variable":
                ok = v in c["variables"]
            elif k == "has_modifier":
                ok = v in c["modifiers"]
            elif k == "has_journal_entry":
                ok = v in c["journals"]
            elif k == "exists":
                ok = self.value(v, c, p) is not None
            elif k in self.triggers:
                ok = self.cond(subst(self.triggers[k], {a: d for a, b, d in entries(v)}), c, p) if isinstance(v, list) else self.cond(self.triggers[k], c, p) == (v == "yes")
            elif k in ("any_scope_state", "any_scope_building"):
                ok = any(self.cond(v, s, c) for s in c.get("states" if k == "any_scope_state" else "buildings", []))
            else:
                a, b = self.value(k, c, p), self.value(v, c, p)
                ok = a is b if isinstance(a, dict) or isinstance(b, dict) else ops[o](a, b)
            if not ok:
                return False
        return True

    def calc(self, block, c, p=None, result=0):
        taken = False
        for k, o, v in entries(block):
            if k in ("if", "else_if", "else"):
                if k == "if":
                    taken = False
                if not taken and (k == "else" or self.cond(one(v, "limit"), c, p)):
                    result = self.calc(without(v, "limit"), c, p, result)
                    taken = True
            elif k in ("every_scope_state", "every_scope_building"):
                for s in c.get("states" if k == "every_scope_state" else "buildings", []):
                    if self.cond(one(v, "limit"), s, c):
                        result = self.calc(without(v, "limit"), s, c, result)
            elif k == "desc":
                pass
            else:
                n = self.value(v, c, p)
                if k == "value":
                    result = n
                elif k == "add":
                    result += n
                elif k == "subtract":
                    result -= n
                elif k == "multiply":
                    result *= n
                elif k == "divide":
                    assert n
                    result /= n
                elif k == "min":
                    result = max(result, n)
                elif k == "max":
                    result = min(result, n)
                else:
                    raise AssertionError((k, v))
        return result

    def run(self, block, c=None, p=None):
        c = self.country if c is None else c
        if isinstance(block, str):
            block = self.effects[block]
        taken = False
        for k, o, v in entries(block):
            if k in ("if", "else_if", "else"):
                if k == "if":
                    taken = False
                if not taken and (k == "else" or self.cond(one(v, "limit"), c, p)):
                    self.run(without(v, "limit"), c, p)
                    taken = True
            elif k in self.effects:
                self.run(subst(self.effects[k], {a: d for a, b, d in entries(v)}) if isinstance(v, list) else self.effects[k], c, p)
            elif k in ("hidden_effect", "effect"):
                self.run(v, c, p)
            elif k in ("custom_tooltip", "ai_chance", "default_option", "name", "trigger"):
                pass
            elif k == "set_variable":
                if isinstance(v, list):
                    name = one(v, "name")
                    val = one(v, "value") if fields(v, "value") else "1"
                    c["variables"][name] = self.value(val, c, p)
                    duration = float(one(v, "months")) if fields(v, "months") else float(one(v, "years")) * 12 if fields(v, "years") else 0
                    if duration:
                        c["expiry"][name] = self.now + duration
                else:
                    c["variables"][v] = 1
            elif k == "change_variable":
                name = one(v, "name")
                a = c["variables"].get(name, 0)
                for operation in ["add", "subtract", "multiply", "divide"]:
                    if fields(v, operation):
                        b = self.value(one(v, operation), c, p)
                        a = {"add": lambda: a + b, "subtract": lambda: a - b, "multiply": lambda: a * b, "divide": lambda: a / b}[operation]()
                c["variables"][name] = a
            elif k == "clamp_variable":
                name = one(v, "name")
                c["variables"][name] = max(float(one(v, "min")), min(float(one(v, "max")), c["variables"][name]))
            elif k == "remove_variable":
                c["variables"].pop(v, None)
                c["expiry"].pop(v, None)
            elif k == "add_modifier":
                name = one(v, "name")
                duration = float(one(v, "months")) if fields(v, "months") else float(one(v, "years")) * 12 if fields(v, "years") else math.inf
                c["modifiers"][name] = (self.now + duration, self.value(one(v, "multiplier"), c, p) if fields(v, "multiplier") else 1)
            elif k == "remove_modifier":
                c["modifiers"].pop(v, None)
            elif k == "add_journal_entry":
                c["journals"].add(one(v, "type"))
            elif k == "trigger_event":
                self.events.append(one(v, "id"))
            elif k == "save_scope_value_as":
                self.scopes[one(v, "name")] = self.value(one(v, "value"), c, p)
            elif k in ("every_scope_state", "every_scope_building"):
                for s in c.get("states" if k == "every_scope_state" else "buildings", []):
                    if self.cond(one(v, "limit"), s, c):
                        self.run(without(v, "limit"), s, c)
            elif k == "owner":
                self.run(v, c["owner"], c)
            else:
                raise AssertionError((k, v))

    def tick(self, months=1):
        self.now += months
        for c in [self.country, *self.country["states"]]:
            for name, expiry in list(c["expiry"].items()):
                if expiry <= self.now:
                    c["variables"].pop(name, None)
                    del c["expiry"][name]
            for name, (expiry, _) in list(c["modifiers"].items()):
                if expiry <= self.now:
                    del c["modifiers"][name]

    def state(self, sol=20, pop=100):
        s = self.scope(owner=self.country, average_sol=sol, state_population=pop, ffpa_na_is_mainland_state_v1="yes", turmoil=0, buildings=[])
        self.country["states"].append(s)
        return s


__all__ = ["EXPECTED_TAGS", "ROOT", "Script", "definitions", "entries", "fields", "journal_outcome", "one", "parse", "subst", "without"]
