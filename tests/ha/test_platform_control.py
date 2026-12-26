"""Shared compressor interlocks; synthetic entities and mocked services only."""
from copy import deepcopy
from datetime import timedelta
import pytest
from homeassistant.helpers import entity_registry as er
from test_integration import host
from test_rehearsal_climate import climate_fixture
from custom_components.shabbat_flow.household import internal_id
from custom_components.shabbat_flow.execution import load_store
from custom_components.shabbat_flow.engine.climate_policy import DEFAULT_THERMAL
from custom_components.shabbat_flow.ownership import instant


async def platform_fixture(host,monkeypatch,conflict='suppress',strategy='cool',thermal=False):
    hass,x,b,p,e,c,now,*rest=await climate_fixture(host,monkeypatch)
    peer=er.async_get(hass).async_get_or_create('climate','fixture','second_indoor',suggested_object_id='second_indoor')
    peer=er.async_get(hass).async_update_entity(peer.entity_id,area_id=e.area_id)
    q=internal_id('load_',peer.id);b['config']['loads'][q]={**deepcopy(b['config']['loads'][p]),'physical_id':q,'climate_disabled':True}
    next(iter(hass.data['shabbat_flow']['household']['rooms'].values()))['roles']['hvac'].append(peer.id)
    b['config']['climate_platforms']={'system':dict(name='Example system',members=[p,q],strategy=strategy,conflict=conflict,threshold_c=20,fallback='cool',weather=None)}
    if thermal:b['config']['loads'][p]['thermal']={**DEFAULT_THERMAL,'direction':'auto'}
    attrs={**rest[-1],'temperature_unit':'°C','current_temperature':27}
    hass.states.async_set(e.entity_id,'heat' if not thermal else 'off',attrs)
    hass.states.async_set(peer.entity_id,'off',attrs)
    return hass,x,b,p,q,e,peer,c,now,attrs


async def activate(f):
    hass,x,b,p,q,e,peer,c,now,attrs=f
    report=await x.readiness(b,now)
    row=next(l for l in report['loads'] if l['physical_id']==p)
    assert not row['reasons'],row
    run=await x.activate(b,[p],report['review_digest'],'outdoor-system-example','owner',True,now)
    assert not c
    assert load_store(x.path)['runs'][run['id']]['contracts']==run['contracts']
    return run


def states(f,at,own='off',peer='off',temp=27):
    hass,x,b,p,q,e,other,c,now,attrs=f
    for entry,mode in ((e,own),(other,peer)):
        hass.states.async_set(entry.entity_id,mode,{**attrs,'current_temperature':temp},force_update=True)
        hass.states.get(entry.entity_id).last_reported=at


@pytest.mark.asyncio
@pytest.mark.parametrize('conflict',['suppress','align'])
async def test_scheduled_preview_and_dispatch_policy_preserves_off(host,monkeypatch,conflict):
    f=await platform_fixture(host,monkeypatch,conflict);hass,x,b,p,q,e,peer,c,now,attrs=f
    r=await activate(f);contract=r['contracts'][p]
    assert contract['on_suppressed']==(conflict=='suppress')
    assert contract['requested_mode']=='heat'
    on=next(a for a in r['events'] if a['action']['state']=='on');at=instant(on['utc']);states(f,at)
    await x.tick(at)
    if conflict=='suppress':
        assert not c and x.data['runs'][r['id']]['ledger'][on['id']]['reason']=='platform_suppressed'
    else:assert c[-1].data=={'entity_id':e.entity_id,'hvac_mode':'cool'}
    off=next(a for a in r['events'] if a['action']['state']=='off');at=instant(off['utc']);states(f,at,own='cool',peer='heat')
    await x.tick(at);assert c[-1].data['hvac_mode']=='off'
    assert all(call.data['entity_id']==e.entity_id for call in c)


@pytest.mark.asyncio
@pytest.mark.parametrize('fault',['heat','auto','unavailable','stale','mapping','own_heat','race'])
async def test_unchanged_member_and_late_race_suppress_start(host,monkeypatch,fault):
    f=await platform_fixture(host,monkeypatch,'align');hass,x,b,p,q,e,peer,c,now,attrs=f;r=await activate(f)
    on=next(a for a in r['events'] if a['action']['state']=='on');at=instant(on['utc']);states(f,at,own='heat' if fault=='own_heat' else 'off',peer=fault if fault in ('heat','auto','unavailable') else 'off')
    if fault=='stale':hass.states.get(peer.entity_id).last_reported=at-timedelta(hours=2)
    if fault=='mapping':er.async_get(hass).async_update_entity(peer.entity_id,area_id=None)
    if fault=='race':
        commit=x.commit
        async def changed(data):
            await commit(data)
            if any(a['status']=='dispatching' for a in data['runs'][r['id']]['ledger'].values()):states(f,at,peer='heat')
        monkeypatch.setattr(x,'commit',changed)
    await x.tick(at)
    assert not c and not x.error
    row=x.data['runs'][r['id']]['ledger'][on['id']]
    assert row['status']=='suppressed' and row['reason'].startswith('platform_')
    assert not x.data['runs'][r['id']]['blocked']


@pytest.mark.asyncio
@pytest.mark.parametrize('strategy,temperature,mode',[('cool',27,'cool'),('heat',18,'heat')])
async def test_thermal_platform_waits_for_peer_then_recovers(host,monkeypatch,strategy,temperature,mode):
    f=await platform_fixture(host,monkeypatch,'align',strategy,True);hass,x,b,p,q,e,peer,c,now,attrs=f;r=await activate(f)
    on=next(a for a in r['events'] if a['action']['state']=='on');start=instant(on['utc'])
    states(f,start,temp=temperature)
    hass.states.get(e.entity_id).last_changed=start  # Newly stopped. Wait for a full rest interval.
    await x.tick(start)
    at=start+timedelta(minutes=30);states(f,at,peer='heat' if mode=='cool' else 'cool',temp=temperature);await x.tick(at)
    assert not c and x.data['runs'][r['id']]['thermal'][p]['status']=='platform_busy'
    at+=timedelta(minutes=1);states(f,at,temp=temperature);await x.tick(at)
    assert [call.data['hvac_mode'] for call in c]==[mode]


@pytest.mark.asyncio
async def test_frozen_membership_weather_change_and_overlap(host,monkeypatch):
    f=await platform_fixture(host,monkeypatch,'align');hass,x,b,p,q,e,peer,c,now,attrs=f
    report=await x.readiness(b,now);changed=deepcopy(b);changed['config']['climate_platforms']['system']['strategy']='heat'
    with pytest.raises(ValueError,match='execute_stale'):
        await x.activate(changed,[p],report['review_digest'],'changed-policy-example','owner',True,now)
    r=await activate(f)
    # A different indoor unit in the same group cannot establish a second run.
    other=deepcopy(b);other['config']['loads'][p]['climate_disabled']=True;other['config']['loads'][q].pop('climate_disabled')
    for group in other['config']['groups'].values():
        for rule in group['rules']:rule['targets']=[q if t==p else t for t in rule['targets']]
    ready=await x.readiness(other,now)
    with pytest.raises(ValueError,match='execute_overlap'):
        await x.activate(other,[q],ready['review_digest'],'overlapping-indoor-example','owner',True,now)
    b['config']['climate_platforms']['system']['strategy']='heat'
    assert load_store(x.path)['runs'][r['id']]['contracts'][p]['platform']['mode']=='cool'
    assert not c


@pytest.mark.asyncio
@pytest.mark.parametrize('thermal',[False,True])
async def test_heat_priority_uses_supported_selected_mode_without_cool(host,monkeypatch,thermal):
    f=await platform_fixture(host,monkeypatch,'align','heat',thermal);hass,x,b,p,q,e,peer,c,now,attrs=f
    hass.states.async_set(e.entity_id,'off',{**attrs,'hvac_modes':['off','heat']})
    r=await activate(f)
    assert r['contracts'][p]['mode']=='heat'
    assert not c


@pytest.mark.asyncio
async def test_unsupported_group_mode_explained_without_calls(host,monkeypatch):
    f=await platform_fixture(host,monkeypatch,'align','heat');hass,x,b,p,q,e,peer,c,now,attrs=f
    hass.states.async_set(e.entity_id,'cool',{**attrs,'hvac_modes':['off','cool']})
    report=await x.readiness(b,now)
    assert 'platform_unsupported' in next(l for l in report['loads'] if l['physical_id']==p)['reasons']
    assert not c


@pytest.mark.asyncio
async def test_missing_member_mapping_keeps_preview_readable(host,monkeypatch):
    f=await platform_fixture(host,monkeypatch,'align');hass,x,b,p,q,e,peer,c,now,attrs=f
    er.async_get(hass).async_remove(peer.entity_id)
    report=await x.readiness(b,now)
    assert 'platform_mapping' in next(l for l in report['loads'] if l['physical_id']==p)['reasons']
    assert not c and not x.error


@pytest.mark.asyncio
async def test_temperature_late_peer_change_suppressed_after_persist(host,monkeypatch):
    f=await platform_fixture(host,monkeypatch,'align','cool',True);hass,x,b,p,q,e,peer,c,now,attrs=f;r=await activate(f)
    start=instant(next(a for a in r['events'] if a['action']['state']=='on')['utc'])
    states(f,start)
    hass.states.get(e.entity_id).last_changed=start  # Keep the later dispatch race under test.
    await x.tick(start)
    at=start+timedelta(minutes=30);states(f,at)
    commit=x.commit
    async def changed(data):
        await commit(data)
        if data['runs'][r['id']].get('thermal',{}).get(p,{}).get('attempt',{}).get('status')=='dispatching':states(f,at,peer='heat')
    monkeypatch.setattr(x,'commit',changed)
    await x.tick(at)
    runtime=x.data['runs'][r['id']]['thermal'][p]
    assert not c and runtime['status']=='platform_busy' and runtime['attempt']['status']=='suppressed'


@pytest.mark.asyncio
@pytest.mark.parametrize('peer_mode',['heat','unavailable'])
async def test_credited_off_time_does_not_bypass_platform_guard(host,monkeypatch,peer_mode):
    f=await platform_fixture(host,monkeypatch,'align','cool',True)
    hass,x,b,p,q,e,peer,c,now,attrs=f;r=await activate(f)
    start=instant(next(a for a in r['events'] if a['action']['state']=='on')['utc'])
    states(f,start,peer=peer_mode)
    hass.states.get(e.entity_id).last_changed=start-timedelta(hours=2)
    await x.tick(start)
    assert not c and x.data['runs'][r['id']]['thermal'][p]['status'].startswith('platform_')


@pytest.mark.asyncio
@pytest.mark.parametrize('direction',['cool','heat'])
async def test_simultaneous_mixed_requests_obey_priority_not_dispatch_order(host,monkeypatch,direction):
    f=await platform_fixture(host,monkeypatch,'suppress',direction);hass,x,b,p,q,e,peer,c,now,attrs=f
    b['config']['loads'][q].pop('climate_disabled')
    for group in b['config']['groups'].values():
        for rule in group['rules']:
            if p in rule['targets']:rule['targets'].append(q)
    hass.states.async_set(peer.entity_id,'cool',attrs)
    async def service(call):
        c.append(call)
        hass.states.async_set(call.data['entity_id'],call.data['hvac_mode'],attrs,context=call.context)
    hass.services.async_register('climate','set_hvac_mode',service)
    ready=await x.readiness(b,now)
    r=await x.activate(b,[p,q],ready['review_digest'],'simultaneous-platform-example','owner',True,now)
    at=instant(next(a for a in r['events'] if a['action']['state']=='on')['utc']);states(f,at)
    await x.tick(at)
    assert len(c)==1 and c[0].data['hvac_mode']==direction
    assert c[0].data['entity_id']==(e.entity_id if direction=='heat' else peer.entity_id)
    assert not x.error
    from custom_components.shabbat_flow.pdf_render import render_pdf
    for locale in ('en','he'):
        assert render_pdf({'bundle':b,'execution':x.public(x.data['runs'][r['id']])},locale,'preview').startswith(b'%PDF-')
