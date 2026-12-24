"""Generate charter structural checks from the installed law stack; never edit upstream."""
import argparse
import json
from pathlib import Path
from ffpa_script import ROOT, definitions, fields, one

CORE_ID = 'com.wyb.2050-firefall-core-balance'
CHOICES = {
 'governance_principles': ['law_presidential_republic','law_parliamentary_republic'],
 'distribution_of_power': ['law_universal_suffrage','law_census_voting','law_wealth_voting'],
 'economic_system': ['law_interventionism','law_laissez_faire','law_agrarianism'],
}
CHOICES_V2 = {
    'governance_principles': ['law_presidential_republic', 'law_parliamentary_republic', 'law_council_republic', 'law_corporate_state'],
    'distribution_of_power': ['law_universal_suffrage', 'law_census_voting', 'law_technocracy', 'law_single_party_state'],
    'economic_system': ['law_interventionism', 'law_laissez_faire', 'law_command_economy', 'law_cooperative_ownership'],
    'basic_law': ['law_multicultural', 'law_cultural_exclusion', 'law_public_universities', 'law_modern_national_electric_system'],
}
BASIC_GROUPS = ['citizenship', 'citizenship', 'advanced_education', 'national_electric_system']
STRUCTURAL=('disallowing_laws','unlocking_laws','requires_law_or','requires_law_and')


def load_laws(roots):
    files={}
    core = None
    for root in roots:
        meta=root/'.metadata/metadata.json'
        if meta.exists():
            data = json.loads(meta.read_text(encoding='utf-8-sig'))
            if data.get('id') == CORE_ID:
                assert core is None, 'Repeated Core Balance root'
                core = root
            for section in (data, data.get('game_custom_data', {})):
                assert not any(str(x).rstrip('/') in ('common','common/laws')
                               for x in section.get('replace_paths', []))
        for p in sorted((root/'common/laws').glob('*.txt')):files[p.name]=p
    laws={}
    for filename,p in sorted(files.items()):
        for raw,block in definitions(p,allow_duplicates=True).items():
            op,sep,key=raw.partition(':')
            if not sep:key=op;op='CREATE'
            assert op in ('CREATE','REPLACE','REPLACE_OR_CREATE','INJECT'),(p,raw)
            # Apply replacement operations after ordinary objects below.
            if op=='CREATE':laws[key]=block
    for filename,p in sorted(files.items()):
        for raw,block in definitions(p,allow_duplicates=True).items():
            if ':' in raw:
                op,key=raw.split(':',1)
                if op=='INJECT':
                    assert not any(fields(block,f) for f in ('group','parent')), (p,raw)
                    # Core Balance adds reverse incompatibilities. Treat a list as
                    # one replaced child table and reject loss of any prior entry.
                    for field in STRUCTURAL:
                        if not fields(block, field):
                            continue
                        assert p.parents[2] == core and field == 'disallowing_laws', (p, raw, field)
                        additions = one(block, field)
                        old = fields(laws[key], field)
                        previous = {name for row in old for name in row}
                        assert len(old) <= 1 and previous <= set(additions), (p,raw,field)
                        added = set(additions) - previous
                        assert added and all(name in laws and name.startswith('law_ffpa_') for name in added), (p, raw, added)
                        if old:
                            old[0][:] = additions
                        else:
                            laws[key].extend([field, '=', additions])
                    continue
                if op=='REPLACE':assert key in laws,key
                laws[key]=block
    return laws


def render_version(laws, version):
    groups={k:one(b,'group').removeprefix('lawgroup_') for k,b in laws.items()}
    choices = CHOICES_V2 if version == 'v2' else CHOICES
    affected = {}
    for chapter, candidates in choices.items():
        for index, law in enumerate(candidates, 1):
            group = BASIC_GROUPS[index - 1] if chapter == 'basic_law' else chapter
            assert groups[law] == group, (law, group)
            affected.setdefault(group, []).append((chapter, index, law))

    def ancestors(k):
        result=[k]
        while fields(laws[k],'parent'):
            k=one(laws[k],'parent');assert k not in result
            result.append(k)
        return result
    def present(k,exact=False):
        group=groups[k];has='has_law' if exact else 'has_law_or_variant'
        if group not in affected:return f'{has} = law_type:{k}'
        if version == 'v2':
            # Article IV replaces just one of three groups. A retained law or an
            # already active variant must survive the same test as apply_law.
            chapter = affected[group][0][0]
            var = f'var:ffpa_usa_charter_{chapter}_v2'
            keep = [f'{var} ?= 0']
            alts = []
            for i, chosen in enumerate(choices[chapter], 1):
                if groups[chosen] != group or chosen in ancestors(k):
                    keep.append(f'{var} ?= {i}')
                if not exact and k in ancestors(chosen):
                    alts.append(f'{var} ?= {i}')
                elif k == chosen:
                    alts.append(f'AND = {{ {var} ?= {i} NOT = {{ has_law_or_variant = law_type:{chosen} }} }}')
            alts.append(f'AND = {{ OR = {{ {" ".join(keep)} }} {has} = law_type:{k} }}')
            return 'OR = { ' + ' '.join(alts) + ' }'
        var=f'var:ffpa_usa_charter_{group}_v1'
        alts=[f'AND = {{ {var} = 0 {has} = law_type:{k} }}']
        for i,chosen in enumerate(CHOICES[group],1):
            if k==chosen or not exact and k in ancestors(chosen):alts.append(f'{var} = {i}')
        return 'OR = { '+' '.join(alts)+' }'
    rules=[]; reasons=[]; localizations=[]
    for k,b in sorted(laws.items()):
        for field in STRUCTURAL:
            data=[]
            for parent in ancestors(k):
                if fields(laws[parent],field):
                    # Duplicated source lists are conservatively unioned; no removal syntax is used here.
                    data=sorted(set(x for row in fields(laws[parent],field) for x in row));break
            if not data:continue
            if groups[k] not in affected and not any(groups.get(x) in affected for x in data):continue
            assert all(x in laws for x in data),(k,data)
            owner=present(k,True)
            if field=='disallowing_laws':
                condition=' '.join(f'NOT = {{ {present(x)} }}' for x in data)
            else:
                condition=('AND' if field=='requires_law_and' else 'OR')+' = { '+' '.join('AND = { '+present(x)+' }' for x in data)+' }'
            rules.append(f' # {k}: {field}\n trigger_if = {{ limit = {{ {owner} }} {condition} }}')
            prefix = 'ffpa_usa_charter_rule_v2_' if version == 'v2' else 'ffpa_usa_charter_rule_'
            key = f'{prefix}{k}_{field}'
            reasons.append(f' text = {{ trigger = {{ {owner} NOT = {{ {condition} }} }} localization_key = {key} }}')
            label=f"[GetLawType('{k}').GetName]"
            if version == 'v2' or any(law.startswith('law_ffpa_') for law in [k, *data]):
                names = [f"[GetLawType('{law}').GetName]" for law in data]
                if len(names) == 1:
                    zh, en = ('与{}冲突', 'conflicts with {}') if field == 'disallowing_laws' else ('须具备{}', 'requires {}')
                elif field == 'disallowing_laws':
                    zh, en = '与下列任一法律冲突（{}）', 'conflicts with any of the following laws ({})'
                elif field == 'requires_law_and':
                    zh, en = '须全部具备下列法律（{}）', 'requires all of the following laws ({})'
                else:
                    zh, en = '须至少具备下列法律中的一项（{}）', 'requires at least one of the following laws ({})'
                localizations.append((key, label + zh.format('、'.join(names)) + '。',
                                      label + ' ' + en.format(', '.join(names)) + '.'))
                continue
            targets=', '.join(f"[GetLawType('{x}').GetName]" for x in data)
            en='incompatible with' if field=='disallowing_laws' else 'requires all of' if field=='requires_law_and' else 'requires at least one of'
            zh='不能同时保留' if field=='disallowing_laws' else '须同时具备' if field=='requires_law_and' else '须至少具备一项'
            localizations.append((key,f'{label}{zh}：{targets}。',f'{label} {en}: {targets}.'))
    if version == 'v2':
        checks = [' ffpa_usa_charter_drafted_v2 = yes']
        for chapter in choices:
            options = ' '.join(f'var:ffpa_usa_charter_{chapter}_v2 ?= {i}' for i in range(5))
            checks.append(' OR = { ' + options + ' }')
        rules[:0] = checks
        reasons.insert(0, ' text = { trigger = { NOT = { ' + ' '.join(checks) +
                       ' } } localization_key = ffpa_usa_charter_structure_incomplete_v2 }')
        localizations.extend([
            ('ffpa_usa_charter_structure_incomplete_v2', '四编须逐一表决，也可明确保留现行法。',
             'Vote on each of the four articles. You may keep the current law.'),
            ('ffpa_usa_charter_structure_ok_v2', '四编草案与保留的法律相容。',
             'The four articles are compatible with the laws that remain in force.'),
        ])
    rules_text = ('# Generated by tools/generate_usa_charter_rules.py. Country scope; virtual final laws, no effects.\n'
                  f'ffpa_usa_charter_structure_valid_{version} = {{\n' + '\n'.join(rules) + '\n}\n')
    custom = (f'ffpa_usa_charter_structure_reason_{version} = {{\n type = country\n' + '\n'.join(reasons) +
              '\n text = { trigger = { always = yes } localization_key = ffpa_usa_charter_structure_ok_' +
              version + ' }\n}\n')
    outputs = {
        'common/scripted_triggers/ffpa_north_american_charter_rules.txt': rules_text,
        'common/customizable_localization/ffpa_north_american_charter_rules.txt': custom,
    }
    for lang, index in [('simp_chinese', 1), ('english', 2)]:
        rows = ''.join(f' {row[0]}: "{row[index]}"\n' for row in localizations)
        outputs[f'localization/{lang}/ffpa_usa_charter_rules_l_{lang}.yml'] = f'\ufeffl_{lang}:\n' + rows
    return outputs


def render(laws):
    # Keep the legacy names available for the dormant convention and its regression suite.
    outputs = render_version(laws, 'v1')
    for path, text in render_version(laws, 'v2').items():
        outputs[path] += text.partition('\n')[2] if path.endswith('.yml') else '\n' + text
    return outputs



def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game-root',type=Path,required=True)
    p.add_argument('--upstream',type=Path,action='append',default=[])
    p.add_argument('--check',action='store_true');a=p.parse_args()
    output=render(load_laws([a.game_root,*a.upstream,ROOT]))
    for name,text in output.items():
        dest=ROOT/name
        if a.check:assert dest.read_text()==text, 'Regenerate charter rules after reviewing upstream law changes: '+name
        else:dest.write_text(text)
    print('PASS: generated structural checks and matching bilingual conflict explanations; engine semantics remain untested.')



if __name__=='__main__':main()
