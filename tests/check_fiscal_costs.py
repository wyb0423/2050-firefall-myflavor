"""Audit every owned direct fiscal modifier; no claim to emulate engine/UI scope setup."""
import math
from script_support import ROOT, definitions, entries, fields, one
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
    assert not {'ffpa_na_homebase_expenses_v2', 'ffpa_na_standards_expenses_v2'} & mods.keys()
    costs = {
        'ffpa_' + name + '_v2': [('small', 12)] for name in (
            'usa_grid_intertie_cost',
            'usa_grid_rail_cost', 'usa_grid_port_cost', 'usa_industry_standards_cost',
            'usa_science_grants_cost', 'usa_mandate_budget_cost')
    }
    costs['ffpa_usa_capital_expenses_v2'] = [('medium', 36), ('small', 24)]
    costs['ffpa_usa_mandate_relief_cost_v2'] = [('medium', 12)]
    assert set(costs) <= fiscal.keys() and len(fiscal.keys() - costs.keys()) == 42, 'Review fiscal coverage when adding/removing an owned monetary modifier'
    for key,block in fiscal.items():
        assert [k for k,_,_ in entries(block) if k!='icon']==['country_expenses_add'], (key,'Do not scale nonfinancial effects by a money amount')
        assert one(block,'country_expenses_add')=='1',key
    s=Script()
    s.triggers.update(definitions(ROOT/'common/scripted_triggers/ffpa_turkish_flavor_triggers.txt'))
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
    for folder in ('common/scripted_effects','common/scripted_buttons','events'):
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
                        if name in costs:
                            term = int(one(value, 'months')) if fields(value, 'months') else 12 * int(one(value, 'years'))
                            rate = scale.removeprefix('ffpa_fiscal_weekly_').removesuffix('_v1')
                            assert scale == f'ffpa_fiscal_weekly_{rate}_v1'
                            costs[name].remove((rate, term))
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
    assert not any(costs.values()), costs
    assert seen_pairs==set(pairs)
    fee = 'ffpa_tur_capital_supply_expenses_v2'
    assert {name for name,_ in calls} == set(fiscal) - {fee}, 'An owned fiscal modifier has no checked application'
    effects=definitions(ROOT/'common/scripted_effects/ffpa_permanent_governance_effects.txt')
    for body in effects.values():
        for parent,key,value in walk(body):
            if key=='remove_modifier' and value in pairs:
                assert pairs[value] in fields(parent,'remove_modifier'),(value,'Missing companion cleanup')
    # The secure band now carries its maintenance without scaling nonfinancial effects by GDP.
    secure = 'ffpa_tur_capital_supply_secure_v1'
    assert float(one(mods[secure], 'country_government_wages_mult')) == .06
    assert float(one(mods[secure], 'country_bureaucracy_mult')) == -.03
    from check_byz_reform_notification import ReformScript
    sim = ReformScript('TUR')
    sim.country.update(gdp=52000000)
    for reserve in (80, 100, 79, 29, 80):
        sim.country['variables']['ffpa_tur_capital_reserve_v1'] = reserve
        for _ in range(2):
            sim.run('ffpa_tur_refresh_capital_country_tiers_v2')
            assert (secure in sim.country['modifiers']) == (reserve >= 80)
            assert fee not in sim.country['modifiers']
    clear = effects['ffpa_clear_tur_supply_tier_modifiers_v1']
    assert 'ffpa_tur_clear_capital_city_tiers_v2' in str(clear)
    for k, op, v in entries(clear):
        if k == 'if':
            sim.run([k, op, v])
    assert secure not in sim.country['modifiers'] and fee not in sim.country['modifiers']

    expected = dict(tur_cw_community_congress=24, tur_cw_civic_service=30,
                    tur_cw_multilingual_schools=24, tur_cw_social_buffer=18,
                    tur_rebuild_rail_repair=24, tur_rebuild_provincial_order=24,
                    byz_new_rome_inspection=18, byz_cw_admin_code=24,
                    byz_cw_civic_naturalization=24, byz_cw_regional_fund=24)
    buttons = {k: v for file in (ROOT/'common/scripted_buttons').glob('ffpa*.txt')
               for k, v in definitions(file).items()}
    eastern = definitions(ROOT/'common/scripted_effects/ffpa_eastern_mediterranean_effects.txt')
    for slug, cooldown in expected.items():
        button = buttons['ffpa_' + slug + '_button_v3']
        assert int(one(one(button, 'cooldown'), 'months')) == cooldown
        action = one(button, 'effect')
        if slug.startswith('byz_'):
            apply = 'ffpa_' + slug + '_apply_v3'
            assert one(action, apply) == 'yes'
            action = eastern[apply]
        timed = [v for _, k, v in walk(action) if k == 'add_modifier']
        assert timed and all(0 < int(one(v, 'months')) < cooldown for v in timed), slug
        for v in timed:
            if one(v, 'name') in fiscal:
                assert one(v, 'multiplier') in ('ffpa_fiscal_weekly_small_v1', 'ffpa_fiscal_weekly_medium_v1')
    print('PASS: 10 action cooldowns exceed every benefit and fee duration. Secure supply uses one slot.')
    print(f'PASS: {len(fiscal)} fiscal modifiers, {len(calls)} applications, root-scoped GDP, split costs, matching expiry, emergency doubling and reserve cleanup.')
    print('NOT TESTED: engine scope construction, tooltip rendering, actual budget entries or old timed snapshot migration.')


if __name__=='__main__':main()
