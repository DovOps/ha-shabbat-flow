"""Off-only clearance uses fictional units and service spies, never a live home."""
from copy import deepcopy
from datetime import timedelta
import pytest
from homeassistant.helpers import entity_registry as er
from test_integration import host
from test_platform_control import platform_fixture, activate, states
from custom_components.shabbat_flow.execution import load_store, Executor
from custom_components.shabbat_flow.ownership import instant


async def fixture(host, monkeypatch, thermal=True, clearance=True):
    f = await platform_fixture(host, monkeypatch, 'align', 'heat', thermal)
    hass, x, b, p, q, own, peer, calls, now, attrs = f
    b['config']['climate_platforms']['system']['stop_conflicts'] = clearance
    async def service(call):
        calls.append(call)
        hass.states.async_set(call.data['entity_id'], call.data['hvac_mode'], attrs, context=call.context)
        hass.states.get(call.data['entity_id']).last_reported = at
    hass.services.async_register('climate', 'set_hvac_mode', service)
    r = await activate(f)
    event = next(e for e in r['events'] if e['action']['state'] == 'on')
    at = instant(event['utc'])
    states(f, at, peer='cool', temp=18)
    hass.states.get(own.entity_id).last_changed = at-timedelta(hours=2)
    return f, r, event, at


@pytest.mark.asyncio
@pytest.mark.parametrize('thermal', [False, True])
async def test_excluded_peer_off_confirmed_settled_then_managed_heat(host, monkeypatch, thermal):
    f, r, event, at = await fixture(host, monkeypatch, thermal)
    hass, x, b, p, q, own, peer, calls, now, attrs = f
    assert q not in r['included']
    await x.tick(at)
    assert not x.error
    assert [c.data for c in calls] == [{'entity_id':peer.entity_id,'hvac_mode':'off'}]
    evidence = x.data['runs'][r['id']]['platform_clearance']['system'][q]
    assert evidence['confirmed_at'] and evidence['status'] == 'off_observed'
    assert load_store(x.path)['runs'][r['id']]['contracts'] == r['contracts']
    for minutes in (0.5, 1):
        when = at+timedelta(minutes=minutes)
        states(f, when, temp=18)
        await x.tick(when)
    assert [c.data['hvac_mode'] for c in calls] == ['off','heat'], str({k:x.data['runs'][r['id']].get(k) for k in ('ledger','status','blocked','last_tick')})
    assert calls[-1].data['entity_id'] == own.entity_id
    assert all(set(c.data) == {'entity_id','hvac_mode'} for c in calls)
    assert x.public(x.data['runs'][r['id']])['platform_clearance']


@pytest.mark.asyncio
@pytest.mark.parametrize('fault', ['no_demand','dwell','sensor','stale_peer','unavailable','mapping','unsupported','disarmed','legacy'])
async def test_no_clearance_without_valid_request_and_members(host, monkeypatch, fault):
    f, r, event, at = await fixture(host, monkeypatch, clearance=fault!='legacy')
    hass, x, b, p, q, own, peer, calls, now, attrs = f
    if fault == 'no_demand':states(f,at,peer='cool',temp=22)
    if fault == 'dwell':hass.states.get(own.entity_id).last_changed=at
    if fault == 'sensor':hass.states.async_set(own.entity_id,'off',{**attrs,'current_temperature':None})
    if fault == 'stale_peer':hass.states.get(peer.entity_id).last_reported=at-timedelta(hours=2)
    if fault == 'unavailable':hass.states.async_set(peer.entity_id,'unavailable')
    if fault == 'mapping':er.async_get(hass).async_update_entity(peer.entity_id,area_id=None)
    if fault == 'unsupported':hass.states.async_set(peer.entity_id,'cool',{**attrs,'hvac_modes':['heat','cool']})
    if fault == 'disarmed':await x.disarm(r['id'],r['revision'])
    await x.tick(at)
    assert not calls and not x.error


@pytest.mark.asyncio
@pytest.mark.parametrize('failure', ['ack_without_off','exception'])
async def test_unconfirmed_stop_not_replayed_after_reload(host, monkeypatch, failure):
    f,r,event,at=await fixture(host,monkeypatch)
    hass,x,b,p,q,own,peer,calls,now,attrs=f
    async def fail(call):
        calls.append(call)
        if failure=='exception':raise RuntimeError('fixture failure')
    hass.services.async_register('climate','set_hvac_mode',fail)
    await x.tick(at)
    assert len(calls)==1 and not x.error
    restored=Executor(hass);restored.data=load_store(x.path)
    hass.data['shabbat_flow']['executor']=restored
    for minute in (1,2):
        when=at+timedelta(minutes=minute);states(f,when,peer='cool',temp=18)
        await restored.tick(when)
    assert len(calls)==1 and not restored.error
    assert restored.data['runs'][r['id']]['thermal'][p]['status']=='platform_stop_failed'


@pytest.mark.asyncio
@pytest.mark.parametrize('race', ['demand','disarm','mapping','unavailable'])
async def test_stop_write_ahead_revalidates_before_device_call(host, monkeypatch, race):
    f,r,event,at=await fixture(host,monkeypatch)
    hass,x,b,p,q,own,peer,calls,now,attrs=f
    commit=x.commit
    async def changed(data):
        await commit(data)
        if data['runs'][r['id']].get('platform_clearance',{}).get('system',{}).get(q,{}).get('status')=='dispatching':
            if race=='demand':states(f,at,peer='cool',temp=22)
            if race=='disarm':x.data['runs'][r['id']]['status']='disarmed'
            if race=='mapping':er.async_get(hass).async_update_entity(peer.entity_id,area_id=None)
            if race=='unavailable':hass.states.async_set(peer.entity_id,'unavailable')
    monkeypatch.setattr(x,'commit',changed)
    await x.tick(at)
    assert not calls and not x.error


@pytest.mark.asyncio
async def test_demand_disappearing_after_stop_does_not_start_heat(host,monkeypatch):
    f,r,event,at=await fixture(host,monkeypatch)
    hass,x,b,p,q,own,peer,calls,now,attrs=f
    await x.tick(at)
    states(f,at+timedelta(minutes=1),temp=22)
    await x.tick(at+timedelta(minutes=1))
    assert [c.data['hvac_mode'] for c in calls]==['off']


@pytest.mark.asyncio
async def test_reactivated_peer_is_not_repeatedly_stopped(host,monkeypatch):
    f,r,event,at=await fixture(host,monkeypatch)
    hass,x,b,p,q,own,peer,calls,now,attrs=f
    await x.tick(at)
    for minute in (1,2):
        when=at+timedelta(minutes=minute);states(f,when,peer='cool',temp=18)
        await x.tick(when)
    assert len(calls)==1 and not x.error
    assert x.data['runs'][r['id']]['thermal'][p]['status']=='platform_reactivated'


@pytest.mark.asyncio
async def test_parallel_managed_requests_stop_shared_peer_once(host,monkeypatch):
    f=await platform_fixture(host,monkeypatch,'align','heat',True)
    hass,x,b,p,q,own,peer,calls,now,attrs=f
    second=er.async_get(hass).async_get_or_create('climate','fixture','third_indoor',suggested_object_id='third_indoor')
    second=er.async_get(hass).async_update_entity(second.entity_id,area_id=own.area_id)
    from custom_components.shabbat_flow.household import internal_id
    second_id=internal_id('load_',second.id)
    b['config']['loads'][second_id]={**deepcopy(b['config']['loads'][p]),'physical_id':second_id}
    next(iter(hass.data['shabbat_flow']['household']['rooms'].values()))['roles']['hvac'].append(second.id)
    b['config']['climate_platforms']['system'].update(stop_conflicts=True,members=[p,q,second_id])
    for group in b['config']['groups'].values():
        for rule in group['rules']:
            if p in rule['targets']:rule['targets'].append(second_id)
    hass.states.async_set(second.entity_id,'off',attrs)
    ready=await x.readiness(b,now)
    r=await x.activate(b,[p,second_id],ready['review_digest'],'parallel-clearance','owner',True,now)
    at=instant(next(e for e in r['events'] if e['action']['state']=='on')['utc'])
    async def service(call):
        calls.append(call)
        hass.states.async_set(call.data['entity_id'],call.data['hvac_mode'],{**attrs,'current_temperature':18},context=call.context)
        hass.states.get(call.data['entity_id']).last_reported=at
    hass.services.async_register('climate','set_hvac_mode',service)
    for minute in (0,1):
        when=at+timedelta(minutes=minute)
        states(f,when,peer='cool' if minute==0 else 'off',temp=18)
        hass.states.async_set(second.entity_id,'off',{**attrs,'current_temperature':18},force_update=True)
        for entity in (own,second):
            state=hass.states.get(entity.entity_id);state.last_changed=at-timedelta(hours=2);state.last_reported=when
        await x.tick(when)
    assert not x.error
    assert [(c.data['entity_id'],c.data['hvac_mode']) for c in calls].count((peer.entity_id,'off'))==1
    assert {c.data['entity_id'] for c in calls if c.data['hvac_mode']=='heat'}=={own.entity_id,second.entity_id}


@pytest.mark.asyncio
async def test_clearance_storage_failure_prevents_stop(host,monkeypatch):
    f,r,event,at=await fixture(host,monkeypatch)
    hass,x,b,p,q,own,peer,calls,now,attrs=f
    commit=x.commit
    async def failed(data):
        if data['runs'][r['id']].get('platform_clearance'):raise OSError('fixture disk failure')
        await commit(data)
    monkeypatch.setattr(x,'commit',failed)
    await x.tick(at)
    assert not calls and x.error=='execute_store'
