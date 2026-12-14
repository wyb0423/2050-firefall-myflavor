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
    r"^ffpa_add_tur_temporary_claim_([a-z0-9_]+)_v1 = \{\n(?:\t.*\n)+\}\n\n"
    r"ffpa_ensure_tur_temporary_claim_\1_v1 = \{\n(?:\t.*\n)+\}\n\n"
    r"ffpa_cleanup_tur_temporary_claim_\1_v1 = \{\n(?:\t.*\n)+\}$", re.MULTILINE
)
TEMPLATE = Template("""ffpa_add_tur_temporary_claim_$suffix = {
	if = {
		limit = {
			NOT = { owns_entire_state_region = $state }
			$eligible
		}
		$acquire
		set_variable = $marker
	}
}

ffpa_ensure_tur_temporary_claim_$suffix = {
	if = {
		limit = {
			has_variable = $marker
			NOT = { owns_entire_state_region = $state }
			$missing
		}
		$add
	}
}

ffpa_cleanup_tur_temporary_claim_$suffix = {
	if = {
		limit = { has_variable = $marker }
		if = {
			limit = {
				NOT = { owns_entire_state_region = $state }
				has_claim = s:$state$keep_pact
			}
			s:$state = { remove_claim = ROOT }
		}
		remove_variable = $marker
	}
}""")


def trio(key):
    state = "STATE_" + key.upper()
    suffix = key + "_v1"
    missing = f"NOT = {{ has_claim = s:{state} }}"
    add = f"s:{state} = {{ add_claim = ROOT }}"
    eligible, acquire, keep_pact = missing, add, ""
    if key in PACT:
        # Both sources may own the claim. Release it only after the other one expires.
        pact = f"has_variable = ffpa_tur_pact_{key}_claim_v2"
        eligible = f"OR = {{ {missing} {pact} }}"
        acquire = f"if = {{ limit = {{ {missing} }} {add} }}"
        keep_pact = f"\n\t\t\t\tNOT = {{ {pact} }}"
    return TEMPLATE.substitute(
        state=state, suffix=suffix, marker="ffpa_tur_temporary_claim_" + suffix,
        missing=missing, add=add, eligible=eligible, acquire=acquire, keep_pact=keep_pact,
    )


def render(source):
    keys = [match[1] for key, _, _ in entries(parse(source)) if (match := re.fullmatch(NAME, key))]
    if keys != [key for key in STATES for _ in range(3)] or TRIO.findall(source) != STATES:
        raise ValueError("Incomplete, duplicate or reordered Turkish claim definitions")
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
