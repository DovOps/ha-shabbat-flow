"""Native Activity outcomes, fictional plans and local HA event buses only."""
import json
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, Mock
import pytest
from aiohttp import web
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from test_integration import host, Request, decoded, ROOT, observation_bundle
from test_execution import prepared, approved
from test_rehearsal import fixture, finish
from custom_components.shabbat_flow.activity import WORDS, record
from custom_components.shabbat_flow.api import PreviewView, ExecutionView, ObserveView, RehearsalView
from custom_components.shabbat_flow.observe import DEFAULT_POLICY, Observer


def listening(hass):
    events=[]
    hass.bus.async_listen('logbook_entry',events.append)
    return events


def request(payload, user='fictional-user', admin=True):
    req=Request(json.dumps(payload).encode(),admin=admin)
    req['hass_user'].id=user
    return req


@pytest.mark.asyncio
@pytest.mark.parametrize('language',['en','he'])
async def test_explicit_preview_native_context_privacy_and_retry(host,monkeypatch,language):
    hass,_=host;events=listening(hass);view=PreviewView(hass)
    service=AsyncMock(side_effect=AssertionError('Preview cannot call services'))
    monkeypatch.setattr(type(hass.services),'async_call',service)
    bundle=json.loads((ROOT/'examples/period-preview.json').read_text())
    plain=decoded(await view.post(request(bundle)))
    await hass.async_block_till_done();assert not events
    payload={**bundle,'activity':{'id':'preview-request-001','language':language}}
    result=await view.post(request(payload));assert decoded(result)==plain
    await view.post(request(payload))
    await hass.async_block_till_done();assert len(events)==1
    event=events[0];assert event.context.user_id=='fictional-user'
    assert event.data['domain']=='shabbat_flow' and event.data['name']=='Shabbat Flow'
    assert WORDS[language]['preview_generated'] in event.data['message']
    assert str(len(plain['events'])) in event.data['message']
    assert 'entity_id' not in event.data and 'config' not in event.data['message']
    for load in bundle['config']['loads']:assert load not in event.data['message']
    service.assert_not_awaited()


@pytest.mark.asyncio
async def test_preview_incomplete_failure_and_invalid_activity(host):
    hass,_=host;events=listening(hass);view=PreviewView(hass)
    bundle=json.loads((ROOT/'examples/period-preview.json').read_text())
    for row in bundle['plan']['availability']:row['state']='unset'
    result=await view.post(request({**bundle,'activity':{'id':'incomplete-001','language':'en'}}))
    assert result.status==200 and not decoded(result)['complete']
    bad={'config':{},'plan':{},'activity':{'id':'rejected-001','language':'en'}}
    assert (await view.post(request(bad))).status==400
    for value in (None,{}, {'id':'x','language':'en'}, {'id':'valid-id','language':'en','message':'armed'}):
        assert (await view.post(request({**bundle,'activity':value}))).status==400
    with pytest.raises(web.HTTPForbidden):await view.post(request(bad,admin=False))
    await hass.async_block_till_done()
    assert len(events)==2
    assert WORDS['en']['preview_incomplete'] in events[0].data['message']
    assert events[1].data['message']==WORDS['en']['preview_failed']


@pytest.mark.asyncio
async def test_activate_and_disarm_api_log_once_after_persistence(host,monkeypatch):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,_=f
    events=listening(hass);view=ExecutionView(hass);report=await x.readiness(b,now)
    payload={'op':'activate','bundle':b,'included':[p],'review_digest':report['review_digest'],'request_id':'activity-arm-001','confirmed':True}
    r=decoded(await view.post(request(payload)))
    assert r['status']=='armed';await view.post(request(payload))
    await hass.async_block_till_done();assert len(events)==1
    assert WORDS['en']['armed'] in events[0].data['message']
    assert r['id'] in events[0].data['message']
    assert not c and x.data['runs'][r['id']]['status']=='armed'
    stop={'op':'disarm','id':r['id'],'revision':r['revision']}
    result=decoded(await view.post(request(stop,'other-fictional-user')))
    assert result['status']=='disarmed';await view.post(request(stop,'other-fictional-user'))
    await hass.async_block_till_done();assert len(events)==2
    assert events[-1].context.user_id=='other-fictional-user'
    assert WORDS['en']['disarmed'] in events[-1].data['message']
    assert hass.data['shabbat_flow']['observer'].data['runs'][r['observer_id']]['status']=='scheduled'
    await x.tick(now+timedelta(days=1));assert not c
    # A malformed or rejected mutation never claims success.
    assert (await view.post(request({**stop,'id':'missing'}))).status==400
    await hass.async_block_till_done();assert len(events)==2


@pytest.mark.asyncio
async def test_failed_store_no_success_and_failed_activity_does_not_block_disarm(host,monkeypatch):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,_=f;events=listening(hass)
    r=await approved(f);r=await x.arm(r['id'],r['revision'],r['approval_digest'],now)
    commit=x.commit
    monkeypatch.setattr(x,'commit',AsyncMock(side_effect=ValueError('execute_store')))
    with pytest.raises(ValueError):await x.disarm(r['id'],r['revision'],activity_context=Context(user_id='fixture'))
    await hass.async_block_till_done();assert not events and x.data['runs'][r['id']]['status']=='armed'
    monkeypatch.setattr(x,'commit',commit)
    emitter=Mock(side_effect=RuntimeError('private error text'))
    monkeypatch.setattr('homeassistant.components.logbook.async_log_entry',emitter)
    result=await x.disarm(r['id'],r['revision'],activity_context=Context(user_id='fixture'))
    assert result['status']=='disarmed' and emitter.call_count==1 and not c
    assert x.data['runs'][r['id']]['status']=='disarmed'


@pytest.mark.asyncio
@pytest.mark.parametrize('scheduled',[True,False])
async def test_observation_lifecycle_no_internal_or_duplicate_entries(host,monkeypatch,scheduled):
    hass,_=host;b,_=observation_bundle(hass);events=listening(hass);o=hass.data['shabbat_flow']['observer']
    start=datetime.fromisoformat(b['plan']['snapshot']['preparation_start'])
    now=start-timedelta(hours=1) if scheduled else start+timedelta(minutes=1)
    context=Context(user_id='fixture')
    service=AsyncMock(side_effect=AssertionError('Observe cannot call services'));monkeypatch.setattr(type(hass.services),'async_call',service)
    r=await o.start(b,DEFAULT_POLICY,'observe-activity-001','fixture',now,activity_context=context)
    await o.start(b,DEFAULT_POLICY,'observe-activity-001','fixture',now,activity_context=context)
    await o.stop(r['id'],now,activity_context=context);await o.stop(r['id'],now,activity_context=context)
    await hass.async_block_till_done();assert len(events)==2
    assert WORDS['en']['observation_scheduled' if scheduled else 'observation_started'] in events[0].data['message']
    assert WORDS['en']['observation_stopped'] in events[1].data['message']
    restored=Observer(hass);await restored.load()
    await restored.start(b,DEFAULT_POLICY,'observe-activity-001','fixture',now,activity_context=context)
    await hass.async_block_till_done();assert len(events)==2
    service.assert_not_awaited()


@pytest.mark.asyncio
async def test_study_api_context_and_stop(host,monkeypatch):
    hass,_=host;events=listening(hass);registry=er.async_get(hass)
    climate=registry.async_get_or_create('climate','demo','activity-example')
    hass.states.async_set(climate.entity_id,'off',{'current_temperature':24,'temperature':23})
    selection={'hours':1,'zones':[{'entity_id':climate.entity_id,'lights':[],'reference':None}],'weather_entity_id':None,'note':'Private fictional note'}
    view=ObserveView(hass);payload={'op':'study_start','selection':selection,'request_id':'study-activity-001'}
    r=decoded(await view.post(request(payload)))
    await view.post(request(payload));await view.post(request({'op':'stop','id':r['id']}))
    await hass.async_block_till_done();assert len(events)==2
    assert WORDS['en']['study_started'] in events[0].data['message']
    assert WORDS['en']['study_stopped'] in events[1].data['message']
    assert all(e.context.user_id=='fictional-user' for e in events)
    assert all('Private' not in e.data['message'] and climate.entity_id not in e.data['message'] for e in events)


@pytest.mark.asyncio
async def test_rehearsal_restore_activity_is_acceptance_not_device_confirmation(host,monkeypatch):
    f,s,report,payload=await fixture(host,monkeypatch);hass,x,b,p,e,c,now,_=f
    events=listening(hass);view=RehearsalView(hass)
    r=decoded(await view.post(request({'op':'apply','payload':payload})));await finish(s)
    await view.post(request({'op':'apply','payload':payload}))
    restore=await s.restore_review(r['id'])
    restored={**payload,'review_digest':restore['review_digest'],'reviewed_at':restore['reviewed_at'],'restore_of':r['id'],'request_id':'activity-restore'}
    rr=decoded(await view.post(request({'op':'apply','payload':restored})));await finish(s)
    await view.post(request({'op':'stop','id':rr['id'],'revision':rr['revision']}))
    await hass.async_block_till_done();assert len(events)==3
    assert WORDS['en']['rehearsal_started'] in events[0].data['message']
    assert WORDS['en']['restore_started'] in events[1].data['message']
    assert WORDS['en']['rehearsal_stopped'] in events[2].data['message']
    assert len(c)==2 and not x.data['runs']  # Only the existing fictional service spies ran.


@pytest.mark.asyncio
async def test_activity_bounded_dedup_ttl_and_locales(host,monkeypatch):
    hass,_=host;events=listening(hass);ctx=Context(user_id='fixture')
    assert WORDS['en'].keys()==WORDS['he'].keys()
    monkeypatch.setattr('custom_components.shabbat_flow.activity.monotonic',lambda:0)
    for i in range(260):record(hass,'preview_generated',ctx,request_id=f'example-{i}')
    assert len(hass.data['shabbat_flow']['activity']['recent'])==256
    record(hass,'preview_generated',ctx,request_id='example-259')
    await hass.async_block_till_done();assert len(events)==260
    monkeypatch.setattr('custom_components.shabbat_flow.activity.monotonic',lambda:301)
    record(hass,'preview_generated',ctx,request_id='example-259')
    record(hass,'preview_generated',None)
    await hass.async_block_till_done();assert len(events)==261
