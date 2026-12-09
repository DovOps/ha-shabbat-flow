"""Scheduled power contracts, using fictional devices and HA service spies only."""
from datetime import timedelta
from copy import deepcopy
import pytest
from test_integration import host
from test_execution import prepared
from test_rehearsal_climate import climate_fixture
from custom_components.shabbat_flow.execution import load_store
from custom_components.shabbat_flow.ownership import instant
from custom_components.shabbat_flow import sequence_devices

async def activate(x,b,p,now):
    ready=await x.readiness(b,now)
    assert not ready['loads'][0]['reasons'],ready
    r=await x.activate(b,[p],ready['review_digest'],'power-sequence-fixture','owner',True,now)
    assert r['events']==ready['events']
    assert load_store(x.path)['runs'][r['id']]['contracts']==r['contracts']
    return ready,r

@pytest.mark.asyncio
@pytest.mark.parametrize('domain',['climate','fan','switch'])
async def test_scheduled_native_power_without_rehearsal(host,monkeypatch,domain):
    hass,x,b,p,e,c,now,s,payload,attrs=await climate_fixture(host,monkeypatch,domain)
    ready,r=await activate(x,b,p,now)
    assert 'execute_test_missing' in ready['loads'][0]['information'] and not c
    if domain=='climate':assert ready['loads'][0]['contract']['mode']=='cool'
    for event in r['events']:
        wanted=event['action']['state']
        hass.states.async_set(e.entity_id,'off' if wanted=='on' else 'cool' if domain=='climate' else 'on',attrs)
        at=instant(event['utc']);await x.tick(at);await x.tick(at+timedelta(seconds=1))
        assert x.data['runs'][r['id']]['ledger'][event['id']]['status']=='confirmed'
        assert c[-1].data==({'entity_id':e.entity_id,'hvac_mode':'cool' if wanted=='on' else 'off'} if domain=='climate' else {'entity_id':e.entity_id})
        if domain=='climate':assert hass.states.get(e.entity_id).attributes['temperature']==23
    assert len(c)==len(r['events'])

@pytest.mark.asyncio
@pytest.mark.parametrize('source',['history','captured','default','unsupported','no_cool'])
async def test_off_climate_uses_known_last_active_mode(host,monkeypatch,source):
    hass,x,b,p,e,c,now,s,payload,attrs=await climate_fixture(host,monkeypatch)
    if source=='captured':await s.capture(b,p)
    async def history(*args):return 'heat' if source in ('history','unsupported') else None
    monkeypatch.setattr(sequence_devices,'historical_mode',history)
    hass.states.async_set(e.entity_id,'off',{**attrs,'hvac_modes':['off','cool'] if source=='unsupported' else ['off','heat'] if source=='no_cool' else attrs['hvac_modes']})
    ready=await x.readiness(b,now)
    if source in ('no_cool','unsupported'):
        assert ready['loads'][0]['reasons']==['execute_mode_unknown'] and not ready['events']
    else:
        assert ready['loads'][0]['contract']['mode']==('heat' if source=='history' else 'cool')
        assert ready['loads'][0]['contract']['mode_source']==('default_cool' if source=='default' else source)
        await activate(x,b,p,now)
    assert not c

@pytest.mark.asyncio
async def test_mode_change_invalidates_preview_but_not_frozen_schedule(host,monkeypatch):
    hass,x,b,p,e,c,now,s,payload,attrs=await climate_fixture(host,monkeypatch)
    ready=await x.readiness(b,now)
    hass.states.async_set(e.entity_id,'heat',attrs)
    with pytest.raises(ValueError,match='execute_stale'):
        await x.activate(b,[p],ready['review_digest'],'mode-stale-fixture','owner',True,now)
    ready,r=await activate(x,b,p,now)
    event=next(e for e in r['events'] if e['action']['state']=='on')
    hass.states.async_set(e.entity_id,'cool',attrs)
    await x.tick(instant(event['utc']));await x.tick(instant(event['utc'])+timedelta(seconds=1))
    assert c[-1].data['hvac_mode']=='heat'
    assert x.data['runs'][r['id']]['ledger'][event['id']]['status']=='confirmed'

@pytest.mark.asyncio
@pytest.mark.parametrize('fault',['unavailable','missed','unconfirmed','service_error'])
async def test_failed_event_does_not_cancel_next_event(host,monkeypatch,fault):
    hass,x,b,p,e,c,now,report=await prepared(host,monkeypatch)
    ready,r=await activate(x,b,p,now);first,second=r['events'][:2]
    async def broken(call):
        c.append(call)
        if fault=='service_error':raise RuntimeError('fictional service error')
    if fault in ('unconfirmed','service_error'):hass.services.async_register('light','turn_'+first['action']['state'],broken)
    hass.states.async_set(e.entity_id,'unavailable' if fault=='unavailable' else 'off' if first['action']['state']=='on' else 'on')
    at=instant(first['utc']);await x.tick(at+timedelta(seconds=121) if fault=='missed' else at)
    await x.tick(at+timedelta(seconds=150))
    assert not x.data['runs'][r['id']]['blocked']
    assert x.data['runs'][r['id']]['ledger'][first['id']]['status']=={'unavailable':'unavailable','missed':'missed','unconfirmed':'failed','service_error':'failed'}[fault]
    hass.states.async_set(e.entity_id,'on' if second['action']['state']=='off' else 'off')
    at=instant(second['utc']);await x.tick(at);await x.tick(at+timedelta(seconds=1))
    assert x.data['runs'][r['id']]['ledger'][second['id']]['status']=='confirmed'

@pytest.mark.asyncio
async def test_changed_mapping_still_stops_dispatch(host,monkeypatch):
    from homeassistant.helpers import entity_registry as er
    hass,x,b,p,e,c,now,report=await prepared(host,monkeypatch)
    ready,r=await activate(x,b,p,now)
    er.async_get(hass).async_remove(e.entity_id)
    await x.tick(instant(r['events'][0]['utc']))
    assert x.data['runs'][r['id']]['blocked'][p]=='execute_mapping' and not c

@pytest.mark.asyncio
async def test_recorder_query_chooses_latest_active_state_within_entity_lifetime(host,monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from contextlib import contextmanager
    from homeassistant.components.recorder.db_schema import Base,States,StatesMeta
    from homeassistant.components.recorder import util
    hass,_=host
    now=instant('2027-01-01T00:00:00Z');since=now-timedelta(days=7)
    engine=create_engine('sqlite://');Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([StatesMeta(metadata_id=1,entity_id='climate.example'),StatesMeta(metadata_id=2,entity_id='climate.other')])
        for i,(metadata,mode,days) in enumerate([(1,'heat',10),(1,'cool',5),(1,'heat',2),(1,'off',1),(1,'unavailable',0),(2,'cool',0),(1,'cool',-1)],1):
            session.add(States(state_id=i,metadata_id=metadata,state=mode,last_updated_ts=(now-timedelta(days=days)).timestamp()))
        session.commit()
    @contextmanager
    def scope(**kwargs):
        with Session(engine) as session:yield session
    monkeypatch.setattr(util,'session_scope',scope)
    assert sequence_devices.recorded_mode(hass,'climate.example',since,now)=='heat'
    assert sequence_devices.recorded_mode(hass,'climate.example',now-timedelta(hours=12),now) is None
    engine.dispose()

@pytest.mark.asyncio
async def test_sequence_restart_does_not_replay_prior_command(host,monkeypatch):
    from custom_components.shabbat_flow.execution import Executor
    hass,x,b,p,e,c,now,report=await prepared(host,monkeypatch)
    ready,r=await activate(x,b,p,now);first,second=r['events'][:2]
    hass.states.async_set(e.entity_id,'off' if first['action']['state']=='on' else 'on')
    at=instant(first['utc']);await x.tick(at);await x.tick(at+timedelta(seconds=1))
    await x.close();resumed=Executor(hass);await resumed.load();resumed.boot=at+timedelta(minutes=1)
    try:
        await resumed.tick(at+timedelta(minutes=7));assert len(c)==1
        hass.states.async_set(e.entity_id,'off' if second['action']['state']=='on' else 'on')
        await resumed.tick(instant(second['utc']));assert len(c)==2
        assert resumed.data['runs'][r['id']]['events']==ready['events']
    finally:await resumed.close()

@pytest.mark.asyncio
async def test_temperature_profiles_are_not_silently_converted_to_power(host,monkeypatch):
    hass,x,b,p,e,c,now,s,payload,attrs=await climate_fixture(host,monkeypatch)
    b['config']['loads'][p]['kind']='hvac'
    b['config']['loads'][p]['capabilities']={'modes':['off','cool','heat'],'unit':'C','min_temperature':16,'max_temperature':30,'fan_modes':['auto']}
    for group in b['config']['groups'].values():
        for rule in group['rules']:
            if p not in rule['targets']:continue
            for key in ('action','release'):
                if key in rule:
                    wanted=rule[key]['state'];rule[key]={'type':'hvac','mode':'cool','temperature':23,'unit':'C','fan_mode':'auto'} if wanted=='on' else {'type':'hvac','mode':'off'}
    ready=await x.readiness(b,now)
    assert 'execute_unsupported' in ready['loads'][0]['reasons'] and not ready['events'] and not c

@pytest.mark.asyncio
@pytest.mark.parametrize('mode',['heat','fan_only'])
async def test_new_observed_mode_replaces_cool_default_without_actuation(host,monkeypatch,mode):
    hass,x,b,p,e,c,now,s,payload,attrs=await climate_fixture(host,monkeypatch)
    remembered=None
    async def history(*args):return remembered
    monkeypatch.setattr(sequence_devices,'historical_mode',history)
    attrs={**attrs,'hvac_modes':['off','cool','heat','fan_only']}
    hass.states.async_set(e.entity_id,'off',attrs)
    initial=await x.readiness(b,now)
    assert initial['loads'][0]['contract']=={'domain':'climate','mode':'cool','mode_source':'default_cool'}
    # Later manual use is read from state, then from history after switching Off.
    hass.states.async_set(e.entity_id,mode,attrs)
    current=await x.readiness(b,now)
    assert current['loads'][0]['contract']['mode']==mode
    remembered=mode;hass.states.async_set(e.entity_id,'off',attrs)
    later=await x.readiness(b,now)
    assert later['loads'][0]['contract']['mode']==mode
    assert later['loads'][0]['contract']['mode_source']=='history'
    assert initial['review_digest']!=later['review_digest']
    assert not c and not x.data['runs']

@pytest.mark.asyncio
async def test_no_fan_window_is_unscheduled_not_unsupported(host,monkeypatch):
    hass,x,b,p,e,c,now,s,payload,attrs=await climate_fixture(host,monkeypatch,'fan')
    for group in b['config']['groups'].values():group['rules']=[r for r in group['rules'] if p not in r['targets']]
    report=await x.readiness(b,now)
    row=report['loads'][0]
    assert row['first_event'] is None and row['reasons']==['execute_no_events']
    assert row['planning_hint']=='schedule_fan' and not report['events'] and not c

@pytest.mark.asyncio
async def test_external_nightlight_on_only_preserves_off_and_restart(host,monkeypatch):
    from custom_components.shabbat_flow.execution import Executor
    from custom_components.shabbat_flow.armed_plan import project
    hass,x,b,p,e,c,now,_=await prepared(host,monkeypatch)
    b['config']['loads'][p]['display']['role']='night_lights'
    for room in hass.data['shabbat_flow']['household']['rooms'].values():
        room['roles']['night_lights']=room['roles']['main_lights'];room['roles']['main_lights']=[]
    for group in b['config']['groups'].values():
        group['activation']='home'
        group['rules']=[{'id':'night','targets':[p],'start':{'anchor':'candle_lighting','offset_minutes':360},'end':None,'action':{'type':'state','state':'on'},'release':None,'external_release':True}]
    legacy=await x.review(b,now)
    assert 'execute_handoff' in legacy['loads'][0]['reasons']
    ready,r=await activate(x,b,p,now)
    assert 'execute_external_off' in ready['loads'][0]['information']
    assert len(r['events'])==1 and r['events'][0]['action']=={'type':'state','state':'on'}
    assert instant(r['events'][0]['utc'])==instant(b['plan']['snapshot']['segments'][0]['candle_lighting'])+timedelta(hours=6)
    assert project(x.data['runs'][r['id']])['devices'][0]['external_off'] is True
    at=instant(r['events'][0]['utc']);hass.states.async_set(e.entity_id,'off')
    await x.tick(at);await x.tick(at+timedelta(seconds=1));assert [call.service for call in c]==['turn_on']
    # An existing controller switches it off. No planner correction or extra Off.
    hass.states.async_set(e.entity_id,'off');await x.tick(at+timedelta(hours=1));assert len(c)==1
    before=deepcopy(x.data);await x.close();resumed=Executor(hass);await resumed.load()
    try:
        assert resumed.data==before
        resumed.boot=at+timedelta(hours=1)
        await resumed.tick(at+timedelta(hours=2));await resumed.tick(instant(r['end'])+timedelta(seconds=121))
        assert len(c)==1 and resumed.data['runs'][r['id']]['events']==r['events']
    finally:await resumed.close()

@pytest.mark.asyncio
async def test_non_nightlight_external_release_stays_blocked(host,monkeypatch):
    hass,x,b,p,e,c,now,_=await prepared(host,monkeypatch)
    for group in b['config']['groups'].values():
        group['rules']=[{'id':'external','targets':[p],'start':{'anchor':'candle_lighting','offset_minutes':360},'end':None,'action':{'type':'state','state':'on'},'release':None,'external_release':True}]
    ready=await x.readiness(b,now)
    assert 'execute_handoff' in ready['loads'][0]['reasons'] and not ready['events'] and not c
