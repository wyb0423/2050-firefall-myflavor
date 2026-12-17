"""Generate TUR/BYZ country rewards from the existing, immutable choice IDs.

Run with --check to compare all four files byte-for-byte without writing.
A decision is an ordered {condition: subtree} mapping with an optional None
fallback. A leaf names one static modifier or is None (no earned reward).
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP

from ffpa_script import ROOT, definitions, entries, parse


STEM = "ffpa_consolidated_modifiers_gen"
SOURCES = ("turkish_flavor", "permanent_governance", "eastern_mediterranean")
ROUTES = {"porte": 1, "republic": 2, "directorate": 3}

# Source order is the saved choice number, starting at 1. Never sort these.
CONSTITUTIONS = {
    "porte": (
        ("fundamental_law", ("porte_parliamentary_law", "porte_imperial_prerogative")),
        ("provincial_councils", ("porte_direct_vali", "porte_vilayet_assemblies", "porte_notable_mediation")),
        ("waqf", ("porte_waqf_autonomy", "porte_municipal_waqf", "porte_public_endowment")),
        ("charter", ("porte_central_charter", "porte_vilayet_commonwealth", "porte_palace_bureaucracy")),
    ),
    "republic": (
        ("assembly", ("rep_parliamentary_supremacy", "rep_executive_presidency")),
        ("education", ("rep_village_institutes", "rep_urban_polytechnics")),
        ("civil_military", ("rep_civilian_supremacy", "rep_guardian_doctrine")),
        ("settlement", ("republic_assembly_settlement", "republic_developmental_settlement",
                        "republic_guardian_settlement")),
    ),
    "directorate": (
        ("cadastre", ("dir_national_cadastre", "dir_municipal_cadastre")),
        ("combines", ("dir_state_combines_doctrine", "dir_mixed_enterprises", "dir_regional_coops")),
        ("technical_corps", ("dir_central_corps", "dir_provincial_institutes", "dir_guild_standards")),
        ("settlement", ("directorate_etatist_settlement", "directorate_mixed_planning_settlement",
                        "directorate_local_compacts_settlement")),
    ),
}

# Bit 0 comes first. These orders, like the choice numbers, are save data.
FRONTS = {
    "porte": ("rumelia", "aegean_cyprus", "levant", "mesopotamia", "egypt", "ifriqiya", "hejaz_red_sea"),
    "republic": ("western_pact", "mosul"),
    "directorate": ("rumelia", "levant", "mesopotamia", "caucasus_corridor"),
}
CAMPAIGNS = ("balkans", "anatolia", "oriens", "aegyptus", "africa", "italia", "spania")
ARROWS = ("civil_code", "literacy", "equality", "tax", "republicanism")
PILLARS = ("law", "welfare", "recognition")


def has(var):
    return f"has_variable = ffpa_{var}"


def choice(var, value):
    return f"{has(var)} var:ffpa_{var} ?= {value}"


def project(route):
    return choice("tur_state_project_v1", ROUTES[route])


def masks(bits, finish, mask=0, sources=()):
    """Branch on exactly one flag per level, without any temporary game state."""
    if not bits:
        return finish(mask, sources)
    condition, source = bits[-1]
    return {
        condition: masks(bits[:-1], finish, mask | (1 << (len(bits) - 1)), (source,) + sources),
        None: masks(bits[:-1], finish, mask, sources),
    }


@dataclass
class Group:
    name: str
    guard: str = ""
    tree: dict = field(default_factory=dict)
    variants: dict = field(default_factory=dict)
    obsolete: set = field(default_factory=set)

    def reward(self, suffix, sources, label=None):
        if not sources:
            return None
        label = label or self.name
        key = f"ffpa_cons_{label}_{suffix}_v3"
        assert key not in self.variants and len(set(sources)) == len(sources), key
        self.variants[key] = (label, sources)
        self.obsolete.update(sources)
        return key


def constitution(route):
    group = Group(f"tur_{route}_constitution", project(route))
    stages = CONSTITUTIONS[route]
    group.obsolete.update(f"tur_{name}_v1" for name in stages[-1][1])

    def build(stage, code, sources):
        if stage == len(stages):
            return group.reward(code, sources)
        debate, options = stages[stage]
        branches = {
            choice(f"tur_{route}_{debate}_choice_v1", i):
                build(stage + 1, code + str(i), sources + (f"tur_{name}_v2",))
            for i, name in enumerate(options, 1)
        }
        # The pre-v2 migration can recover just the final charter from a
        # legacy modifier. Keep it without inventing any debate decisions.
        if stage == 0:
            branches[None] = build(3, "000", sources)
        else:
            branches[None] = group.reward("0" if code == "000" else code, sources)
        return branches

    group.tree = build(0, "", ("tur_federal_reunion_v2",))
    return group


def frontier():
    group = Group("tur_frontier_hegemony", has("tur_state_project_v1"))
    for route, fronts in FRONTS.items():
        bits = [(has(f"tur_front_{front}_complete_v1"), f"tur_front_{front}_country_v2")
                for front in fronts]
        label = f"{group.name}_{route}"

        def finish(mask, sources):
            return group.reward(mask, sources, label)

        # Early ownership can qualify for .139/.119 without earning the
        # individual campaign rewards. Keep the terminal bit independent.
        if route == "porte":
            group.tree[project(route)] = {
                choice("tur_route_terminal_v2", 1): masks(bits, finish, 128, ("tur_porte_two_seas_sovereign_v2",)),
                None: masks(bits, finish),
            }
        elif route == "republic":
            # The pact can finish before either front and before .119.
            pact = ("tur_pact_legacy_v2",)
            group.tree[project(route)] = {
                has("tur_pact_complete_v2"): {
                    choice("tur_route_terminal_v2", 2):
                        masks(bits, finish, 12, pact + ("tur_republic_golden_order_v2",)),
                    None: masks(bits, finish, 4, pact),
                },
                None: masks(bits, finish),
            }
        else:
            group.tree[project(route)] = masks(bits, finish)
    return group


def six_arrows():
    group = Group("tur_six_arrows_codex", project("republic"))
    group.obsolete.add("tur_reform_momentum_v2")
    bits = [(has(f"tur_reform_{arrow}_complete_v2"), f"tur_reform_{arrow}_v2") for arrow in ARROWS]

    def finish(mask, sources):
        if len(sources) == 6:
            sources += ("tur_modernization_legacy_v2",)
        return group.reward(mask, sources)

    # A missing .22 choice does not silently select civilian defence.
    defense = has("tur_reform_defense_complete_v2")
    group.tree = {
        f"{defense} {choice('tur_republic_civil_military_choice_v1', i)}":
            masks(bits, finish, i << 5, (source,))
        for i, source in enumerate(("tur_reform_defense_v2", "tur_reform_defense_industry_v2"), 1)
    }
    group.tree[None] = masks(bits, finish)
    return group


def landbridge():
    group = Group("tur_landbridge_master", project("directorate"))
    first = ("tur_dir_stage1_v2",)
    second = first + ("tur_dir_stage2_v2",)
    third = {}
    for i, source in enumerate(("tur_dir_stage3_v2", "tur_dir_stage3_international_v2"), 1):
        selected = second + (source,)
        full = selected + ("tur_directorate_landbridge_legacy_v2", "tur_landbridge_legacy_v2")
        third[has("tur_landbridge_stage3_v2") + " " + choice("tur_landbridge_stage3_choice_v2", i)] = {
            has("tur_landbridge_stage4_v2"): group.reward(f"4_{i}", full),
            None: group.reward(f"3_{i}", selected),
        }
    third[None] = group.reward(2, second)  # Stage 3 may still be awaiting .121.
    group.tree = {has("tur_landbridge_stage1_v2"): {
        has("tur_landbridge_stage2_v2"): third, None: group.reward(1, first),
    }}
    return group


def administration():
    group = Group("tur_center_administration")
    first = ("tur_center_reform_tax_v2",)
    second = first + ("tur_center_reform_audit_v2",)
    stage = "tur_center_reform_stage_v2"
    finals = {
        choice("tur_center_legacy_choice_v2", i): group.reward(f"3_{i}", second + (f"tur_center_legacy_{i}_v2",))
        for i in range(1, 7)
    }
    second_key = group.reward(2, second)
    finals[None] = second_key  # Stage 3, before the player answers .145.
    group.tree = {
        choice(stage, 3): finals, choice(stage, 2): second_key, choice(stage, 1): group.reward(1, first),
    }
    return group


def pair(name, left, right):
    """Two independently answerable conferences, including either one alone."""
    group = Group(name)
    for i, (condition, source) in enumerate([(None, None)] + left):
        row = {test: group.reward(f"{i}_{j}", tuple(s for s in (source, other) if s))
               for j, (test, other) in enumerate(right, 1)}
        row[None] = group.reward(f"{i}_0", (source,)) if source else None
        group.tree[condition] = row
    return group


def options(var, *sources):
    return [(choice(var, i), source) for i, source in enumerate(sources, 1)]


def conferences():
    yield pair("tur_anatolia_straits_policy",
               options("tur_anatolian_plan_congress_choice_v1", "tur_anatolian_state_combines_v1",
                       "tur_anatolian_village_institutes_v1", "tur_anatolian_development_banks_v1"),
               options("tur_straits_convention_choice_v1", "tur_straits_open_passage_country_v2",
                       "tur_straits_balanced_stewardship_country_v2", "tur_straits_fortified_narrows_country_v2"))
    fiscal = pair("byz_western_fiscal",
                  options("byz_western_investment_choice_v2", "byz_mediterranean_industrial_credit_v2",
                          "byz_mediterranean_concessions_v2", "byz_mediterranean_banking_compact_v2"),
                  options("byz_western_cadastre_choice_v2", "byz_western_uniform_cadastre_burden_v2",
                          "byz_western_municipal_vetoes_v2", "byz_western_military_survey_corps_v2"))
    fiscal.obsolete.update(("byz_mediterranean_industrial_credit", "byz_mediterranean_port_rail_fund",
                            "byz_mediterranean_development_banks", "byz_western_uniform_cadastre_cost",
                            "byz_western_provincial_tax_compact"))
    yield fiscal
    # Both senate options in .33 write 3, with distinct variant flags.
    var = "byz_western_representation_choice_v2"
    representation = options(var, "byz_western_common_electoral_roll_v2", "byz_western_provincial_delegations_v2")
    for senate in ("crown", "notables"):
        name = f"byz_western_{senate}_senate"
        representation.append((choice(var, 3) + " " + has(name + "_variant_v2"), name + "_v2"))
    civic = pair("byz_western_civic",
                 options("byz_western_citizenship_choice_v2", "byz_western_universal_citizenship_v2",
                         "byz_western_provincial_civic_compact_v2", "byz_western_service_citizenship_v2"),
                 representation)
    civic.obsolete.update(("byz_western_universal_citizenship", "byz_western_provincial_civic_compact",
                           "byz_western_common_electoral_roll", "byz_western_provincial_delegations",
                           "byz_western_crown_senate"))
    yield civic


def restoration():
    group = Group("byz_restoration_hegemony")
    bits = [(has(f"byz_{area}_restored_complete_v1"), f"byz_{area}_restored_v2") for area in CAMPAIGNS]
    group.obsolete.update(f"byz_{area}_restored_v1" for area in CAMPAIGNS)

    def finish(mask, sources):
        plain = group.reward(mask, sources)
        if len(sources) == 7:
            return {has("byz_renovatio_imperii_complete_v1"):
                    group.reward("full", sources + ("byz_renovatio_imperii_v1",)), None: plain}
        return plain

    group.tree = masks(bits, finish)
    return group


def public_polity():
    group = Group("byz_public_polity_intact")
    bits = [(choice(f"byz_public_{pillar}_state_v1", 0), f"byz_public_{pillar}_intact_v1")
            for pillar in PILLARS]
    group.tree = masks(bits, group.reward)
    return group

# Each entry supplies the expected number of states, one icon and one
# bilingual name/description pair. No per-combination prose is duplicated.
LABELS = {
    "tur_porte_constitution": (
        84, "charter", "Constitutional Order of the Porte", "高门宪政体制",
        "The constitution allocates powers between the central government, provincial councils and public foundations.",
        "宪法划定中央政府与各省议会的权限，也规定了公共基金的管理办法。"),
    "tur_republic_constitution": (
        42, "assembly", "Ankara Constitutional Order", "安卡拉宪政体制",
        "Delegates in Ankara debate the education budget and who should set defence policy.",
        "安卡拉的制宪议程把教育经费和国防决策权一并交给代表们讨论。"),
    "tur_directorate_constitution": (
        84, "directorate", "National Reconstruction Directorate Programme", "国家重建总署纲领",
        "The Directorate coordinates land registration, industrial investment and technical training across the provinces.",
        "重建总署统筹各省的土地登记、产业投资和技术人员培训。"),
    "tur_frontier_hegemony_porte": (
        255, "frontier_front", "Integration of the Two Seas", "两海边疆伟业",
        "Provincial authorities coordinate border security and the return of public services along the two coasts.",
        "沿海各省协调边境防务，分区恢复交通和公共服务。"),
    "tur_frontier_hegemony_republic": (
        11, "ankara_pact", "Republican Border Security System", "共和国边疆安全体系",
        "Ankara combines border security with regional diplomacy to keep trade routes open.",
        "安卡拉通过边境防务和地区协商保障跨境通商。"),
    "tur_frontier_hegemony_directorate": (
        15, "trade_corridor", "Eurasian Corridor Security System", "欧亚走廊边疆体系",
        "The Directorate assigns engineers and border units to protect key transport and energy links.",
        "重建总署调派工程队与边防部队，共同保障运输干线和能源供应。"),
    "tur_six_arrows_codex": (
        95, "six_arrows_reform", "Modern Code of the Six Arrows", "六矢现代法典",
        "Each completed reform adds a chapter to the code that governs public institutions and civil rights.",
        "每项改革完成后，主管部门将新的公民权利和公共机构职责写入法典。"),
    "tur_landbridge_master": (
        6, "eurasian_bridge", "Eurasian Land Bridge Programme", "欧亚大陆陆桥总纲",
        "Rail operators, ports and energy suppliers coordinate investment along the Eurasian corridor.",
        "铁路运营商、港口和能源企业沿欧亚干线协调投资计划。"),
    "tur_center_administration": (
        8, "registers", "Modern National Administration", "国家现代行政体制",
        "Central and provincial offices use the same tax records to check revenue and review public spending.",
        "中央与地方财政部门依据同一套税务登记资料核对收入、审查公共开支。"),
    "tur_anatolia_straits_policy": (
        15, "straits", "Anatolia and the Straits Policy", "安纳托利亚与海峡国策",
        "National planners weigh the needs of inland producers against the demands of shipping through the Straits.",
        "国家投资规划既要考虑内陆生产企业的运输需求，也要为海峡航运留出运力。"),
    "byz_restoration_hegemony": (
        128, "imperial_restoration", "Eastern Roman Restoration", "东罗马光复伟业",
        "As each campaign ends, the government takes on responsibility for local security and economic recovery.",
        "每收复一地，东罗马政府就要接手当地的安全保障和经济重建。"),
    "byz_western_fiscal": (
        15, "treasury_census", "Western Provincial Finance and Infrastructure Accord", "西方行省财税与基建协定",
        "Western provinces and the central government negotiate how to finance infrastructure and collect local taxes.",
        "西方各省与中央政府协商基建融资方案和地方税收征管办法。"),
    "byz_western_civic": (
        19, "federal_compact", "Western Provincial Charter of Citizenship and Representation", "西方行省公民与代议宪章",
        "The charter defines the rights of western residents and how they can participate in national politics.",
        "宪章规定西方各省居民的公民权利和参与国家政治的途径。"),
    "byz_public_polity_intact": (
        7, "public_polity", "Eastern Roman Civic Stability", "东罗马公共体稳态",
        "Public confidence depends on the rule of law, living standards and a shared sense of citizenship.",
        "法治、民生和共同的公民认同支撑着公众对东罗马政府的信任。"),
}

OTTOMAN = (
    "Ottoman citizens carry the traditions of the Balkans, the Arab world and the Iranian plateau into public life.",
    "奥斯曼公民在帝国的公共生活中延续着巴尔干、阿拉伯地区和伊朗高原的文化传统。",
)


def read_sources():
    result = {}
    for module in SOURCES:
        path = ROOT / f"common/static_modifiers/ffpa_{module}_modifiers.txt"
        for key, block in definitions(path).items():
            if key.startswith(("ffpa_tur_", "ffpa_byz_")):
                assert key[5:] not in result, key
                result[key[5:]] = block
    return result


def aggregate(source_blocks, sources):
    totals = defaultdict(Decimal)
    for source in sources:
        for key, op, raw in entries(source_blocks[source]):
            if key == "icon":
                continue
            if op != "=" or key == "country_expenses_add" or not isinstance(raw, str):
                raise ValueError(f"Unsafe country reward in {source}: {key} {op} {raw}")
            value = Decimal(raw)
            if not value.is_finite():
                raise ValueError(f"Invalid modifier value in {source}: {raw}")
            if source.startswith("tur_reform_"):
                value *= Decimal("1.20")
            elif source == "tur_modernization_legacy_v2" and key == "country_bureaucracy_mult":
                value = Decimal("0.08")  # §2.6.1 permanent completion bonus
            totals[key] += value
    result = {}
    for key, value in sorted(totals.items()):
        rounded = value.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
        if rounded:
            result[key] = format(rounded, "f").rstrip("0").rstrip(".")
    assert result, sources
    return result


def render_tree(tree, depth, group, ensure):
    pad = "\t" * depth
    if not isinstance(tree, dict):
        if tree is None:
            # Losing the last healthy pillar is also a change of tier.
            if ensure and group.name == "byz_public_polity_intact":
                yield f"{pad}ffpa_clear_{group.name}_v3 = yes"
        elif ensure:
            yield (f"{pad}if = {{ limit = {{ NOT = {{ has_modifier = {tree} }} }} "
                   f"ffpa_sync_{group.name}_v3 = yes }}")
        else:
            yield f"{pad}add_modifier = {tree}"
        return

    keyword = "if"
    for condition, child in tree.items():
        if condition is None:
            continue
        yield f"{pad}{keyword} = {{"
        yield f"{pad}\tlimit = {{ {condition} }}"
        yield from render_tree(child, depth + 1, group, ensure)
        yield f"{pad}}}"
        keyword = "else_if"
    fallback = list(render_tree(tree.get(None), depth + 1, group, ensure))
    if fallback:
        yield f"{pad}else = {{"
        yield from fallback
        yield f"{pad}}}"


def effects(group):
    # Removal is also callable after a tag change, when the former country's
    # identity gate must no longer grant anything. Never touch state rewards.
    yield f"ffpa_clear_{group.name}_v3 = {{"
    for key in sorted(["ffpa_" + source for source in group.obsolete] + list(group.variants)):
        yield f"\tif = {{ limit = {{ has_modifier = {key} }} remove_modifier = {key} }}"
    yield "}"
    tag = group.name.split("_")[0].upper()
    guard = f"country_definition = cd:{tag}"
    if group.guard:
        guard += " " + group.guard
    for action in ("sync", "ensure"):
        yield ""
        yield f"ffpa_{action}_{group.name}_v3 = {{"
        yield "\tif = {"
        yield f"\t\tlimit = {{ {guard} }}"
        if action == "sync":
            yield f"\t\tffpa_clear_{group.name}_v3 = yes"
        yield from render_tree(group.tree, 2, group, action == "ensure")
        yield "\t}"
        yield "}"


def localization(language, index, variants):
    yield f"l_{language}:"
    yield " # Generated by tools/generate_consolidated_modifiers.py"
    yield f' ffpa_ottoman_desc: "#lore {OTTOMAN[index]}#!"'
    for label, (_, _, en, zh, desc_en, desc_zh) in LABELS.items():
        yield f' ffpa_cons_{label}_name: "{(en, zh)[index]}"'
        yield f' ffpa_cons_{label}_desc: "#lore {(desc_en, desc_zh)[index]}#!"'
    for key, (label, _) in variants.items():
        yield f' {key}: "$ffpa_cons_{label}_name$"'
        yield f' {key}_desc: "$ffpa_cons_{label}_desc$"'


def generate():
    groups = [*(constitution(route) for route in ROUTES), frontier(), six_arrows(),
              landbridge(), administration(), *conferences(), restoration(), public_polity()]
    blocks = read_sources()
    variants = {}
    counts = Counter()
    types = set()
    header = "# Generated by tools/generate_consolidated_modifiers.py. Do not edit."
    static = [header]
    scripted = [header, "# Country scope. Sync on change, ensure on recovery, clear on exit."]
    for group in groups:
        assert group.obsolete <= blocks.keys(), group.obsolete - blocks.keys()
        scripted.extend(("", *effects(group)))
        for key, (label, sources) in group.variants.items():
            assert key not in variants, key
            variants[key] = label, sources
            counts[label] += 1
            icon = f"gfx/interface/icons/ffpa_icons/ffpa_icon_{LABELS[label][1]}.dds"
            assert (ROOT / icon).is_file(), icon
            values = aggregate(blocks, sources)
            types.update(values)
            static.extend(("", f"{key} = {{", f"\ticon = {icon}"))
            static.extend(f"\t{k} = {v}" for k, v in values.items())
            static.append("}")
        print(f"{group.name}: {len(group.variants)} variants, {len(group.obsolete)} old modifiers")

    assert counts == {key: data[0] for key, data in LABELS.items()}, counts
    assert len({group.name for group in groups}) == 12
    print(f"{len(groups)} sync effects, {len(variants)} modifiers, {len(types)} types")
    files = {
        f"common/static_modifiers/{STEM}.txt": static,
        f"common/scripted_effects/{STEM}.txt": scripted,
    }
    for index, language in enumerate(("english", "simp_chinese")):
        files[f"localization/{language}/{STEM}_l_{language}.yml"] = localization(language, index, variants)
    for path, lines in files.items():
        text = "\n".join(lines) + "\n"
        if path.endswith(".txt"):
            keys = [key for key, _, _ in entries(parse(text))]
            assert len(keys) == len(set(keys)), path
        yield path, text.encode("utf-8-sig")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Assertions must be enabled")
    stale = []
    # Validate every generated file before replacing any output.
    for relative, data in list(generate()):
        path = ROOT / relative
        if not path.exists() or path.read_bytes() != data:
            if args.check:
                stale.append(relative)
            else:
                path.write_bytes(data)
                print("Wrote", relative)
    if stale:
        raise SystemExit("Missing or stale generated files:\n" + "\n".join(stale))
    print("Consolidated modifiers OK")


if __name__ == "__main__":
    main()
