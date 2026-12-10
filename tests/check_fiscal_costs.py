"""Audit every owned direct fiscal modifier; no claim to emulate engine/UI scope setup."""
import math
from check_north_america_preflight import ROOT, definitions, fields, one
from check_cmf_presentation import entries
from check_usa_governance import Script


def walk(block):
    if block and isinstance(block[0], list):
        for child in block:
            yield from walk(child)
        return
    for key, op, value in entries(block):
        yield block, key, value
        if isinstance(value, list):
            yield from walk(value)


def main():
    mods={}
    for file in (ROOT/'common/static_modifiers').glob('*.txt'):
        mods.update({k:v for k,v in definitions(file).items() if k.startswith('ffpa_')})
    fiscal={k:v for k,v in mods.items() if fields(v,'country_expenses_add') or fields(v,'country_tax_income_add')}
    assert len(fiscal)==33, 'Review fiscal coverage when adding/removing an owned monetary modifier'
    for key,block in fiscal.items():
        assert [k for k,_,_ in entries(block) if k!='icon']==['country_expenses_add'], (key,'Do not scale nonfinancial effects by a money amount')
        assert one(block,'country_expenses_add')=='1',key
    s=Script()
    for file in (ROOT/'common/script_values').glob('*.txt'):s.values.update(definitions(file))
    assert one(s.values['ffpa_usa_economy_weekly_grant_v1'],'value')=='root.gdp'
    for action in ('conference','credit_line','relief'):
        assert one(s.values[f'ffpa_usa_gov_{action}_cost_v1'],'value')=='root.gdp'
    pairs={
        'ffpa_tur_register_audit_cost_v1':'ffpa_tur_register_audit_expenses_v2',
        'ffpa_tur_register_provincial_roll_cost_v1':'ffpa_tur_register_provincial_roll_expenses_v2',
        'ffpa_tur_register_dual_ledgers_cost_v1':'ffpa_tur_register_dual_ledgers_expenses_v2',
        'ffpa_byz_public_benefaction_cost_v1':'ffpa_byz_public_benefaction_expenses_v2',
        'ffpa_byz_dynatoi_village_redemption_cost_v1':'ffpa_byz_dynatoi_village_redemption_expenses_v2',
        'ffpa_byz_supply_veterans_reform_cost_v1':'ffpa_byz_supply_veterans_reform_expenses_v2',
    }
    calls=[]; seen_pairs=set()
    for folder in ('common/scripted_effects','events'):
        for file in (ROOT/folder).glob('*.txt'):
            if not file.name.startswith('ffpa_'):continue
            for top,body in definitions(file).items():
                for parent,key,value in walk(body):
                    if key!='add_modifier':continue
                    name=one(value,'name') if isinstance(value,list) else value
                    if name in fiscal:
                        assert isinstance(value,list) and fields(value,'multiplier'),(file,name,'Missing monetary multiplier')
                        scale=one(value,'multiplier')
                        assert scale in s.values and not scale.startswith('money_amount_'),(name,scale)
                        calls.append((name,scale))
                        for gdp in (0,52000000,104000000000):
                            s.country['gdp']=gdp
                            amount=s.value(scale,s.country)
                            assert math.isfinite(amount) and amount>=0
                            assert (amount>0)==(gdp>0),(name,gdp,amount)
                            # The current scope may be absent or another country; payer stays root.
                            for current in (s.scope(),s.scope(gdp=1)):
                                assert math.isclose(s.value(scale,current),amount),(name,'Unanchored amount')
                    if name in pairs:
                        peer=next(x for x in fields(parent,'add_modifier') if isinstance(x,list) and one(x,'name')==pairs[name])
                        seen_pairs.add(name)
                        for duration in ('days','months','years'):assert fields(value,duration)==fields(peer,duration),(name,'Duration mismatch')
                        # Apply the actual two modifier clauses: fixed nonmoney cost, frozen fiscal snapshot.
                        s.country['gdp']=52000000;s.country['modifiers']={};s.now=0
                        s.run(['add_modifier','=',value,'add_modifier','=',peer])
                        base=s.country['modifiers'][name];fee=s.country['modifiers'][pairs[name]]
                        assert base[0]==fee[0] and base[1] in (1,2)
                        rate=.0025 if 'audit_cost' in name or 'provincial_roll' in name else .005
                        factor = 2 if name == "ffpa_tur_register_dual_ledgers_cost_v1" and one(peer,"multiplier") == "ffpa_fiscal_weekly_double_medium_v1" else base[1]
                        assert math.isclose(fee[1],52000000*rate/52*factor),name
                        before=dict(s.country['modifiers']);s.country['gdp']*=10
                        assert s.country['modifiers']==before
                        s.tick(base[0]);assert not s.country['modifiers'],name
    assert seen_pairs==set(pairs)
    assert {name for name,_ in calls}==set(fiscal), 'An owned fiscal modifier has no checked application'
    effects=definitions(ROOT/'common/scripted_effects/ffpa_permanent_governance_effects.txt')
    for body in effects.values():
        for parent,key,value in walk(body):
            if key=='remove_modifier' and value in pairs:
                assert pairs[value] in fields(parent,'remove_modifier'),(value,'Missing companion cleanup')
    # Permanent reserve fee is added once, preserved during a band, and removed on tier loss/cleanup.
    s.effects=effects;s.country=s.scope(gdp=52000000);s.now=0
    s.country['variables']['ffpa_tur_capital_reserve_v1']=80
    refresh='ffpa_tur_refresh_capital_country_tiers_v2'
    # Only this shorthand is needed by the existing reserve branch.
    def normalize(block):
        return [x for k,o,v in entries(block) for x in (k,o,(['name','=',v] if k=='add_modifier' and isinstance(v,str) else normalize(v) if isinstance(v,list) else v))]
    s.effects={k:normalize(v) for k,v in effects.items()}
    s.run(refresh);fee='ffpa_tur_capital_supply_expenses_v2'
    snapshot=s.country['modifiers'][fee];assert snapshot==(math.inf,2500)
    s.country['gdp']*=10;s.run(refresh);assert s.country['modifiers'][fee]==snapshot
    s.country['variables']['ffpa_tur_capital_reserve_v1']=29;s.run(refresh);assert fee not in s.country['modifiers']
    s.country['variables']['ffpa_tur_capital_reserve_v1']=80;s.run(refresh)
    clear=s.effects['ffpa_clear_tur_supply_tier_modifiers_v1']
    assert 'ffpa_tur_clear_capital_city_tiers_v2' in str(clear)
    for k,o,v in entries(clear):
        if k=='if': s.run([k,o,v])
    assert fee not in s.country['modifiers']
    print(f'PASS: {len(fiscal)} fiscal modifiers, {len(calls)} applications, root-scoped GDP, split costs, matching expiry, emergency doubling and reserve cleanup.')
    print('NOT TESTED: engine scope construction, tooltip rendering, actual budget entries or old timed snapshot migration.')


if __name__=='__main__':main()
