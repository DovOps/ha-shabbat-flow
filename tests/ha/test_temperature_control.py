"""Fictional A/C entities and service spies; no hardware access."""
from copy import deepcopy
from datetime import timedelta
from unittest.mock import Mock
import pytest
from test_integration import host, fixtures, room, ROOT
from test_rehearsal_climate import climate_fixture
from custom_components.shabbat_flow.engine.climate_policy import DEFAULT_THERMAL, desired_mode, validate_thermal
from custom_components.shabbat_flow.execution import Executor, load_store
from custom_components.shabbat_flow.ownership import instant
from custom_components.shabbat_flow import temperature_control as tc


async def thermal_fixture(host,monkeypatch,**policy):
    hass,x,b,p,e,c,now,*rest=await climate_fixture(host,monkeypatch)
    b['config']['loads'][p]['thermal']={**DEFAULT_THERMAL,**policy}
    b['config']['post_shutoff']=False  # Conditional windows still close at the period boundary.
    attrs={**rest[-1],'temperature_unit':'°C','current_temperature':26,'min_temp':16,'max_temp':30}
    hass.states.async_set(e.entity_id,'off',attrs)
    ready=await x.readiness(b,now)
    assert not ready['loads'][0]['reasons'] and not c
    run=await x.activate(b,[p],ready['review_digest'],'thermal-window-example','owner',True,now)
    assert not c and load_store(x.path)['runs'][run['id']]['contracts'][p]['thermal']==b['config']['loads'][p]['thermal']
    assert run['events'][-1]['action']['state']=='off'
    start=instant(next(e for e in run['events'] if e['action']['state']=='on')['utc'])
    hass.states.get(e.entity_id).last_changed=start
    async def tick(minutes,temperature=26,mode=None,target=23,fresh=True):
        at=start+timedelta(minutes=minutes)
        state=hass.states.get(e.entity_id)
        hass.states.async_set(e.entity_id,mode or state.state,{**attrs,'current_temperature':temperature,'temperature':target},force_update=True)
        hass.states.get(e.entity_id).last_changed=state.last_changed if (mode or state.state)==state.state else at
        hass.states.get(e.entity_id).last_reported=at if fresh else at-timedelta(hours=2)
        await x.tick(at)
        if hass.states.get(e.entity_id).state != (mode or state.state):
            hass.states.get(e.entity_id).last_changed=at
        return x.data['runs'][run['id']].get('thermal',{}).get(p,{})
    return hass,x,b,p,e,c,run,start,tick


@pytest.mark.asyncio
async def test_thresholds_dwell_live_target_and_end(host,monkeypatch):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(host,monkeypatch)
    assert x.listing()['runs'][0]['next_event']['conditional']
    await tick(0);await tick(29,24.6);assert not c
    await tick(30,24.6);assert [v.data['hvac_mode'] for v in c]==['cool']
    await tick(31,23.3);await tick(89,23.3);assert len(c)==1
    await tick(90,23.3);assert [v.data['hvac_mode'] for v in c]==['cool','off']
    await tick(91,24,target=20);await tick(119,24,target=20);assert len(c)==2
    await tick(120,24,target=20);assert c[-1].data['hvac_mode']=='cool'
    end=instant(r['events'][-1]['utc']);await tick((end-start).total_seconds()/60,26)
    assert c[-1].data['hvac_mode']=='off'
    await tick((end-start).total_seconds()/60+1,26)
    assert x.data['runs'][r['id']]['status']=='completed'
    assert all(set(call.data)=={'entity_id','hvac_mode'} for call in c)
    assert hass.states.get(e.entity_id).attributes['fan_mode']=='auto'
    assert load_store(x.path)['runs'][r['id']]['thermal'][p]['dispatch_count']==4
    from custom_components.shabbat_flow.pdf_render import render_pdf
    for locale in ('en','he'):
        assert render_pdf({'bundle':b,'execution':x.public(x.data['runs'][r['id']])},locale,'preview').startswith(b'%PDF-')


@pytest.mark.asyncio
@pytest.mark.parametrize('fault',['missing','stale','nan','manual','disarm','mapping','storage'])
async def test_no_start_when_guard_fails(host,monkeypatch,fault):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(host,monkeypatch)
    await tick(0)
    if fault=='disarm':await x.disarm(r['id'],r['revision'])
    if fault=='mapping':
        from homeassistant.helpers import entity_registry as er
        er.async_get(hass).async_update_entity(e.entity_id,area_id=None)
    if fault=='storage':monkeypatch.setattr('custom_components.shabbat_flow.execution.atomic_save',Mock(side_effect=OSError('fixture')))
    await tick(30,temperature=None if fault=='missing' else float('nan') if fault=='nan' else 26,mode='heat' if fault=='manual' else None,fresh=fault!='stale')
    assert not c
    if fault=='manual':assert x.data['runs'][r['id']]['thermal'][p]['paused']


@pytest.mark.asyncio
async def test_auto_reversal_and_missing_sensor_stop(host,monkeypatch):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(host,monkeypatch,direction='auto',minimum_off=5,minimum_on=5)
    await tick(0);await tick(5);assert c[-1].data['hvac_mode']=='cool'
    await tick(10,19);assert c[-1].data['hvac_mode']=='off'
    await tick(11,19);assert len(c)==2
    await tick(15,19);assert c[-1].data['hvac_mode']=='heat'
    await tick(20,None);assert c[-1].data['hvac_mode']=='off'


@pytest.mark.asyncio
async def test_manual_override_pauses_even_final_off(host,monkeypatch):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(host,monkeypatch,minimum_off=5)
    await tick(0);await tick(5);await tick(6)
    runtime=await tick(7,mode='heat');assert runtime['paused'] and len(c)==1
    end=instant(r['events'][-1]['utc']);await tick((end-start).total_seconds()/60,mode='heat')
    assert len(c)==1


@pytest.mark.asyncio
async def test_frozen_target_restart_and_no_replay(host,monkeypatch):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(host,monkeypatch,target_source='frozen',minimum_off=5)
    await tick(0,24,target=20);await tick(5,24,target=20);assert not c
    await tick(6,26,target=20);assert len(c)==1
    await x.close();restored=Executor(hass);await restored.load();restored.boot=start+timedelta(minutes=7)
    assert not restored.error
    await restored.tick(start+timedelta(minutes=8));assert len(c)==1
    hass.states.get(e.entity_id).last_reported=start+timedelta(minutes=12)
    await restored.tick(start+timedelta(minutes=12));assert len(c)==1
    await restored.disarm(r['id'],restored.data['runs'][r['id']]['revision']);await restored.tick(start+timedelta(minutes=15));assert len(c)==1
    await restored.close()


@pytest.mark.asyncio
async def test_uncertain_command_is_not_retried(host,monkeypatch):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(host,monkeypatch,minimum_off=5)
    async def fail(call):c.append(call);raise RuntimeError('fictional failure')
    hass.services.async_register('climate','set_hvac_mode',fail)
    await tick(0);await tick(5);await tick(10)
    assert len(c)==1 and x.data['runs'][r['id']]['thermal'][p]['paused']


def test_policy_boundaries_units_and_validation():
    p=DEFAULT_THERMAL
    assert desired_mode(p,'off',24.5,23,'C')=='off'
    assert desired_mode(p,'off',24.51,23,'C')=='cool'
    assert desired_mode(p,'cool',23.5,23,'C')=='off'
    assert desired_mode(p,'cool',23.51,23,'C')=='cool'
    assert desired_mode(p,'off',78,73.4,'F')=='cool'
    assert desired_mode(p,'off',18,23,'C')=='off'
    for change in ({'start_delta':0.5},{'minimum_on':0},{'minimum_off':True},{'start_delta':float('nan')}):
        with pytest.raises(ValueError):validate_thermal({**p,**change})


@pytest.mark.asyncio
async def test_shared_zone_union_independent_lighting_and_unchanged(host):
    import json
    from homeassistant.helpers import entity_registry as er
    from custom_components.shabbat_flow.household import inventory,empty_settings,validate_settings,workspace,internal_id
    from custom_components.shabbat_flow.engine.schedule import compile_schedule
    hass,_=host;a,b,light_a,light_b=fixtures(hass)
    climate=er.async_get(hass).async_get_or_create('climate','test','shared_climate')
    climate=er.async_get(hass).async_update_entity(climate.entity_id,area_id=a.id)
    hass.states.async_set(climate.entity_id,'off',{'hvac_modes':['off','cool','heat']})
    first=room(['recreation'],[light_a.id]);first['roles']['hvac']=[climate.id];first['hvac'].update(mode='temperature',lead_minutes=0)
    second=room(['recreation'],[light_b.id]);second.update(climate_source=a.id);second['hvac']['mode']='preserve'
    rooms={a.id:first,b.id:second};inv=inventory(hass)
    settings={**empty_settings(),'rooms':rooms,'bindings':validate_settings(rooms,inv)}
    snapshot=json.loads((ROOT/'examples/period-preview.json').read_text())['plan']['snapshot'];snapshot['segments']=snapshot['segments'][:1];snapshot['end']=snapshot['segments'][0]['end']
    bundle=workspace(settings,inv,snapshot);plan=bundle['plan'];plan['availability'][0]['state']='home'
    for meal in plan['meals']:meal['choice']='away'
    from datetime import datetime
    start=datetime.fromisoformat(snapshot['start']);segment=snapshot['segments'][0]['id']
    for idx,(area,offset) in enumerate([(a,1),(b,2)]):
        profile=next(k for k,v in bundle['config']['profiles'].items() if v['room']==internal_id('room_',area.id))
        plan['room_uses'].append({'id':'zone_'+str(idx),'room':internal_id('room_',area.id),'segment':segment,'purpose':'recreation','control':'planner','profile':profile,'start':(start+timedelta(hours=offset)).isoformat(),'end':(start+timedelta(hours=offset+2)).isoformat()})
    result=compile_schedule(**bundle);assert result['complete'],result
    climate_id=internal_id('load_',climate.id)
    assert bundle['config']['loads'][climate_id]['thermal']==DEFAULT_THERMAL
    assert 'thermal' not in first['hvac']
    saved={**DEFAULT_THERMAL,'minimum_on':5,'minimum_off':5,'start_delta':2}
    first['hvac']['thermal']=saved
    assert workspace(settings,inv,snapshot)['config']['loads'][climate_id]['thermal']==saved
    events=[e for e in result['events'] if e['physical_id']==climate_id]
    assert len(events)==2 and instant(events[0]['utc'])==start+timedelta(hours=1) and instant(events[1]['utc'])==start+timedelta(hours=4)
    for entity,offset in [(light_a,1),(light_b,2)]:
        events=[e for e in result['events'] if e['physical_id']==internal_id('load_',entity.id)]
        assert [instant(e['utc']) for e in events]==[start+timedelta(hours=offset),start+timedelta(hours=offset+2)]
    first['hvac']['mode']='none';empty=workspace(settings,inv,snapshot)
    assert empty['config']['loads'][climate_id]['climate_disabled']
    empty['plan']=deepcopy(plan)
    assert not any(e['physical_id']==climate_id for e in compile_schedule(**empty)['events'])
    assert empty['config']['loads'][climate_id]['climate_rooms']==[internal_id('room_',a.id),internal_id('room_',b.id)]
    del empty['config']['loads'][climate_id]['climate_disabled']
    assert len([e for e in compile_schedule(**empty)['events'] if e['physical_id']==climate_id])==2
    assert first['hvac']['mode']=='none'
    first['climate_source']=b.id
    with pytest.raises(ValueError):validate_settings(rooms,inv)


@pytest.mark.asyncio
async def test_planning_area_does_not_change_ha_area_or_bindings(host):
    from homeassistant.helpers import area_registry as ar, entity_registry as er
    from custom_components.shabbat_flow.household import inventory,empty_settings,validate_settings,issues
    hass,_=host;a,b,light_a,light_b=fixtures(hass)
    original=er.async_get(hass).async_get(light_b.entity_id).area_id
    area_count=len(ar.async_get(hass).async_list_areas())
    rooms={a.id:room(['recreation'],[light_a.id]),'planning_example':{**room(['recreation'],[light_b.id]),'planning_name':'Example dining'}}
    inv=inventory(hass);bindings=validate_settings(rooms,inv)
    hass.data['shabbat_flow']['household']={**empty_settings(),'rooms':rooms,'bindings':bindings}
    inv=inventory(hass)
    assert next(a for a in inv['areas'] if a['id']=='planning_example')['planning_only']
    assert not issues(hass.data['shabbat_flow']['household'],inv)
    assert er.async_get(hass).async_get(light_b.entity_id).area_id==original
    assert len(ar.async_get(hass).async_list_areas())==area_count


@pytest.mark.asyncio
async def test_sensor_changes_during_write_ahead_prevent_start(host,monkeypatch):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(host,monkeypatch,minimum_off=5)
    await tick(0)
    commit=x.commit
    async def intervene(data):
        await commit(data)
        runtime=data['runs'][r['id']].get('thermal',{}).get(p,{})
        if runtime.get('attempt',{}).get('status')=='dispatching':
            state=hass.states.get(e.entity_id)
            hass.states.async_set(e.entity_id,'off',{**dict(state.attributes),'current_temperature':23})
            hass.states.get(e.entity_id).last_reported=start+timedelta(minutes=5)
    monkeypatch.setattr(x,'commit',intervene)
    await tick(5)
    assert not c


@pytest.mark.asyncio
async def test_more_than_twenty_planning_areas_remain_bounded(host):
    from custom_components.shabbat_flow.household import inventory,validate_settings
    hass,_=host;inv=inventory(hass)
    rooms={'planning_'+str(i):{**room(), 'planning_name':'Example area '+str(i)} for i in range(21)}
    assert validate_settings(rooms,inv)=={}
    rooms.update({'planning_'+str(i):{**room(), 'planning_name':'Example area '+str(i)} for i in range(21,41)})
    with pytest.raises(ValueError):validate_settings(rooms,inv)


@pytest.mark.asyncio
async def test_weekly_disabled_preview_cannot_change_frozen_run(host,monkeypatch):
    from custom_components.shabbat_flow.engine.schedule import compile_schedule
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(host,monkeypatch)
    frozen=deepcopy(x.data['runs'][r['id']])
    previous=await x.readiness(b,start-timedelta(hours=1))
    b['config']['loads'][p]['climate_disabled']=True
    with pytest.raises(ValueError,match='execute_stale'):
        await x.activate(b,[p],previous['review_digest'],'weekly-stale-example','owner',True,start-timedelta(hours=1))
    ready=await x.readiness(b,start-timedelta(hours=1))
    assert not c and not any(v['physical_id']==p for v in ready['events'])
    assert not any(v['physical_id']==p for v in compile_schedule(**b)['events'])
    assert x.data['runs'][r['id']]==frozen
    b['config']['loads'][p].pop('climate_disabled');b['config']['loads'][p].pop('thermal')
    ready=await x.readiness(b,start-timedelta(hours=1))
    load=next(v for v in ready['loads'] if v['physical_id']==p)
    assert load['contract'].get('thermal') is None
    assert ready['events']==compile_schedule(**b)['events'] and not c
    assert x.data['runs'][r['id']]==frozen


@pytest.mark.asyncio
async def test_heating_only_cycle_reload_and_cooling_override(host,monkeypatch):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(host,monkeypatch,direction='heat',minimum_off=5,minimum_on=5)
    assert r['contracts'][p]['mode']=='heat'
    from custom_components.shabbat_flow.api import ClimateSettingsView
    from test_integration import Request
    import json
    frozen=deepcopy(x.data['runs'][r['id']])
    await ClimateSettingsView(hass).post(Request(json.dumps({'op':'save','revision':0,'defaults':{'scope':'one_system','direction':'cool','conflict':'align'}}).encode()))
    assert x.data['runs'][r['id']]==frozen
    await tick(0,19);await tick(5,19)
    assert [call.data['hvac_mode'] for call in c]==['heat']
    await tick(10,22.7)
    assert [call.data['hvac_mode'] for call in c]==['heat','off']
    await tick(15,29);assert len(c)==2
    await x.close();other=Executor(hass);await other.load()
    assert other.data['runs'][r['id']]['contracts'][p]['thermal']['direction']=='heat'
    await other.close()


@pytest.mark.asyncio
async def test_heating_only_contract_accepts_heat_without_cool(host):
    hass,_=host
    hass.services.async_register('climate','set_hvac_mode',lambda call:None)
    hass.states.async_set('climate.example_heat','off',{'hvac_modes':['off','heat'],'temperature':22})
    target={'entity_id':'climate.example_heat'}
    contract,reason=tc.contract(hass,target,{**DEFAULT_THERMAL,'direction':'heat'})
    assert reason is None and contract['mode']=='heat'
    assert tc.contract(hass,target,DEFAULT_THERMAL)[1]=='execute_service'
    assert tc.contract(hass,target,{**DEFAULT_THERMAL,'direction':'auto'})[1]=='execute_service'


@pytest.mark.asyncio
@pytest.mark.parametrize('off_minutes,remaining', [(120, 0), (60, 0), (40, 20), (0, 60)])
async def test_window_credits_existing_off_time(host,monkeypatch,off_minutes,remaining):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(
        host,monkeypatch,direction='heat',start_delta=1,stop_delta=0,minimum_on=60,minimum_off=60)
    hass.states.get(e.entity_id).last_changed=start-timedelta(minutes=off_minutes)
    await tick(0,18,target=20)
    if remaining:
        assert not c
        await tick(remaining-1,18,target=20);assert not c
        await tick(remaining,18,target=20)
    assert [call.data['hvac_mode'] for call in c]==['heat']
    await tick(remaining+1,20,target=20);assert len(c)==1
    # The minimum On period is not a maximum: stay enabled while below target.
    await tick(remaining+60,19.5,target=20);assert len(c)==1
    await tick(remaining+61,20,target=20)
    assert [call.data['hvac_mode'] for call in c]==['heat','off']


@pytest.mark.asyncio
async def test_preconditioning_still_obeys_window_and_temperature(host,monkeypatch):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(
        host,monkeypatch,direction='heat',start_delta=1,stop_delta=0,minimum_off=60)
    hass.states.get(e.entity_id).last_changed=start-timedelta(hours=2)
    await tick(-1,18,target=20);assert not c
    await tick(0,19,target=20);assert not c  # Strictly below 19, not at 19.
    await tick(1,18.5,target=20)
    assert [call.data['hvac_mode'] for call in c]==['heat']


@pytest.mark.asyncio
@pytest.mark.parametrize('fault',['missing','stale','restored','future','naive','absent'])
async def test_window_cannot_credit_untrusted_evidence(host,monkeypatch,fault):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(
        host,monkeypatch,direction='heat',minimum_off=60)
    state=hass.states.get(e.entity_id)
    stamp=start-timedelta(hours=2)
    if fault=='future':stamp=start+timedelta(hours=1)
    if fault=='naive':stamp=start.replace(tzinfo=None)
    if fault=='absent':stamp=None
    state.last_changed=stamp
    if fault=='restored':
        hass.states.async_set(e.entity_id,'off',{**dict(state.attributes),'restored':True})
        hass.states.get(e.entity_id).last_changed=stamp
        hass.states.get(e.entity_id).last_reported=start
        await x.tick(start)
    else:
        await tick(0,temperature=None if fault=='missing' else 18,target=20,fresh=fault!='stale')
    assert not c


@pytest.mark.asyncio
async def test_new_window_credits_gap_but_not_old_transition(host,monkeypatch):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(host,monkeypatch,minimum_off=60)
    state=hass.states.get(e.entity_id)
    # A saved Off command predates the next window, but a newer mode transition
    # shows that only 15 minutes of rest can be credited.
    state.last_changed=start-timedelta(minutes=15)
    previous={'expected':'off','transition':(start-timedelta(hours=2)).isoformat()}
    assert tc.window_transition(state,previous,start)==state.last_changed
    state.last_changed=start-timedelta(hours=2)
    previous['transition']=(start-timedelta(minutes=30)).isoformat()
    assert tc.window_transition(state,previous,start)==start-timedelta(minutes=30)
    # Once the full rest is established, opening another window does not reset it.
    previous['transition']=(start-timedelta(hours=1)).isoformat()
    assert tc.window_transition(state,previous,start)==start-timedelta(hours=1)


@pytest.mark.asyncio
async def test_restart_preserves_remaining_rest_and_boot_guard(host,monkeypatch):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(
        host,monkeypatch,direction='heat',start_delta=1,stop_delta=0,minimum_off=60)
    hass.states.get(e.entity_id).last_changed=start-timedelta(minutes=30)
    await tick(0,18,target=20);assert not c
    await x.close();restored=Executor(hass);await restored.load()
    restored.boot=start+timedelta(minutes=28)
    for minute in (29,30,32):
        hass.states.get(e.entity_id).last_reported=start+timedelta(minutes=minute)
        await restored.tick(start+timedelta(minutes=minute));assert not c
    hass.states.get(e.entity_id).last_reported=start+timedelta(minutes=33)
    await restored.tick(start+timedelta(minutes=33))
    assert [call.data['hvac_mode'] for call in c]==['heat']
    await restored.close()


@pytest.mark.asyncio
async def test_window_end_overrides_minimum_run_after_credited_start(host,monkeypatch):
    hass,x,b,p,e,c,r,start,tick=await thermal_fixture(
        host,monkeypatch,direction='heat',start_delta=1,stop_delta=0,minimum_on=60,minimum_off=60)
    hass.states.get(e.entity_id).last_changed=start-timedelta(hours=2)
    end=instant(r['events'][-1]['utc']);minutes=(end-start).total_seconds()/60
    await tick(minutes-10,18,target=20)
    assert [call.data['hvac_mode'] for call in c]==['heat']
    await tick(minutes,18,target=20)
    assert [call.data['hvac_mode'] for call in c]==['heat','off']
