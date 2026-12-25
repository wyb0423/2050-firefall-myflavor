"""Rebuild only the ordered temporary-claim trios inside the Turkish effects file."""
import argparse
import re
from string import Template

from ffpa_script import ROOT, entries, parse

TARGET = ROOT / "common/scripted_effects/ffpa_turkish_flavor_effects.txt"
STATES = """
western_thrace mosul albania macedonia bulgaria dobrudja northern_thrace attica
crete east_aegean_islands west_aegean_islands ionian_islands cyprus aleppo
syria lebanon palestine transjordan baghdad deir_ez_zor basra
lower_egypt middle_egypt upper_egypt sinai matruh libya tripoli tunisia
armenia azerbaijan greater_caucasus hedjaz yemen
""".split()
PACT = {"cyprus", "aleppo"}
# Match only complete, tab-indented trios. Comments and other effects are hand-written.
NAME = r"ffpa_(?:add|ensure|cleanup)_tur_temporary_claim_([a-z0-9_]+)_v1"
TRIO = re.compile(
    r"^ffpa_add_tur_temporary_claim_([a-z0-9_]+)_v1 = \{[^\n]*(?:\n\t.*)*\n?\}\n\n"
    r"ffpa_ensure_tur_temporary_claim_\1_v1 = \{[^\n]*(?:\n\t.*)*\n?\}\n\n"
    r"ffpa_cleanup_tur_temporary_claim_\1_v1 = \{[^\n]*(?:\n\t.*)*\n?\}$", re.MULTILINE
)
HELPERS = """ffpa_tur_temp_claim_add = {
	if = {
		limit = { NOT = { owns_entire_state_region = $STATE$ } NOT = { has_claim = s:$STATE$ } }
		s:$STATE$ = { add_claim = ROOT }
		set_variable = $MARKER$
	}
}

ffpa_tur_temp_claim_add_pact = {
	if = {
		limit = {
			NOT = { owns_entire_state_region = $STATE$ }
			OR = { NOT = { has_claim = s:$STATE$ } has_variable = $PACT$ }
		}
		if = { limit = { NOT = { has_claim = s:$STATE$ } } s:$STATE$ = { add_claim = ROOT } }
		set_variable = $MARKER$
	}
}

ffpa_tur_temp_claim_ensure = {
	if = {
		limit = { has_variable = $MARKER$ NOT = { owns_entire_state_region = $STATE$ } NOT = { has_claim = s:$STATE$ } }
		s:$STATE$ = { add_claim = ROOT }
	}
}

ffpa_tur_temp_claim_cleanup = {
	if = {
		limit = { has_variable = $MARKER$ }
		if = {
			limit = { NOT = { owns_entire_state_region = $STATE$ } has_claim = s:$STATE$ }
			s:$STATE$ = { remove_claim = ROOT }
		}
		remove_variable = $MARKER$
	}
}

ffpa_tur_temp_claim_cleanup_pact = {
	if = {
		limit = { has_variable = $MARKER$ }
		if = {
			limit = { NOT = { owns_entire_state_region = $STATE$ } has_claim = s:$STATE$ NOT = { has_variable = $PACT$ } }
			s:$STATE$ = { remove_claim = ROOT }
		}
		remove_variable = $MARKER$
	}
}"""
HELPER_BLOCK = re.compile(
    r"^ffpa_tur_temp_claim_add = \{.*?^ffpa_tur_temp_claim_cleanup_pact = \{.*?\n\}",
    re.MULTILINE | re.DOTALL,
)
TEMPLATE = Template("""ffpa_add_tur_temporary_claim_$suffix = { $add_call }

ffpa_ensure_tur_temporary_claim_$suffix = { ffpa_tur_temp_claim_ensure = { STATE = $state MARKER = $marker } }

ffpa_cleanup_tur_temporary_claim_$suffix = { $cleanup_call }""")


def trio(key):
    state = "STATE_" + key.upper()
    suffix = key + "_v1"
    marker = "ffpa_tur_temporary_claim_" + suffix
    if key in PACT:
        pact = f"ffpa_tur_pact_{key}_claim_v2"
        add_call = f"ffpa_tur_temp_claim_add_pact = {{ STATE = {state} MARKER = {marker} PACT = {pact} }}"
        cleanup_call = f"ffpa_tur_temp_claim_cleanup_pact = {{ STATE = {state} MARKER = {marker} PACT = {pact} }}"
    else:
        add_call = f"ffpa_tur_temp_claim_add = {{ STATE = {state} MARKER = {marker} }}"
        cleanup_call = f"ffpa_tur_temp_claim_cleanup = {{ STATE = {state} MARKER = {marker} }}"
    return TEMPLATE.substitute(state=state, suffix=suffix, marker=marker, add_call=add_call, cleanup_call=cleanup_call)


def render(source):
    keys = [match[1] for key, _, _ in entries(parse(source)) if (match := re.fullmatch(NAME, key))]
    if keys != [key for key in STATES for _ in range(3)] or TRIO.findall(source) != STATES:
        raise ValueError("Incomplete, duplicate or reordered Turkish claim definitions")
    if HELPER_BLOCK.search(source):
        source = HELPER_BLOCK.sub(HELPERS, source, count=1)
    else:
        source = TRIO.sub(lambda match: (HELPERS + "\n\n" if match[1] == STATES[0] else "") + trio(match[1]), source)
        return source
    return TRIO.sub(lambda match: trio(match[1]), source)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O so structural checks stay enabled.")
    original = TARGET.read_bytes()
    # Retain the checkout's line endings and all unrelated content.
    newline = "\r\n" if b"\r\n" in original else "\n"
    source = original.decode("utf-8")
    if newline == "\r\n" and "\n" in source.replace(newline, ""):
        parser.error("Mixed line endings in Turkish effects")
    output = render(source.replace(newline, "\n")).replace("\n", newline).encode("utf-8")
    if output != original:
        if args.check:
            parser.error(f"Stale temporary claims in {TARGET.name}")
        TARGET.write_bytes(output)
    print(f"PASS {len(STATES)} claim trios, {len(PACT)} shared with the pact")


if __name__ == "__main__":
    main()
