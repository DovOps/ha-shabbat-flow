"""Binary pilot tests: synthetic devices only; no production service calls."""
from copy import deepcopy
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import Mock
import json
import pytest
from test_integration import host,fixtures,room,wizard_room,ROOT,Request,decoded
from custom_components.shabbat_flow.household import empty_settings,inventory,validate_settings,workspace,internal_id
from custom_components.shabbat_flow.execution import DEFAULT_RECOVERY,load_store,source_scope
from custom_components.shabbat_flow.ownership import instant
from custom_components.shabbat_flow.api import ExecutionView
from homeassistant.helpers import entity_registry as er

async def prepared(host,monkeypatch):
    hass,_=host;bed,bath,light,shared=fixtures(hass)
    rooms={bed.id:wizard_room(room(lights=[light.id]),home=True,service=True)}
    inv=inventory(hass);saved={**empty_settings(),'rooms':rooms,'bindings':validate_settings(rooms,inv),'post_shutoff':True}
    hass.data['shabbat_flow']['household']=saved
    snap=json.loads((ROOT/'examples/period-preview.json').read_text())['plan']['snapshot'];snap['segments']=snap['segments'][:1];snap['end']=snap['segments'][0]['end']
    bundle=workspace(saved,inv,snap)
    for a in bundle['plan']['availability']:a['state']='home'
    for m in bundle['plan']['meals']:m['choice']='away'
    hass.data['automation']=SimpleNamespace(get_entity=lambda eid:None)
    calls=[]
    async def service(call):
        calls.append(call)
        hass.states.async_set(light.entity_id,'on' if call.service=='turn_on' else 'off',context=call.context)
    for s in ('turn_on','turn_off'):hass.services.async_register('light',s,service)
    executor=hass.data['shabbat_flow']['executor'];now=instant(snap['preparation_start'])-timedelta(hours=1)
    monkeypatch.setattr('custom_components.shabbat_flow.execution.now_utc',lambda:now)
    report=await executor.review(bundle,now);physical=internal_id('load_',light.id)
    assert not report['loads'][0]['reasons'], report
    assert report['loads'][0]['first_event']
    return hass,executor,bundle,physical,light,calls,now,report

async def approved(f,options=None,key='example-request'):
    hass,x,b,p,e,c,now,report=f
    return await x.approve(b,[p],report['review_digest'],{p:'Verified explicit on and off in weekday test.'},{},options or DEFAULT_RECOVERY,key,'example-owner',now,True)

@pytest.mark.asyncio
async def test_approve_arm_idempotency_matching_and_report(host,monkeypatch):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    r=await approved(f);assert await approved(f)==r
    assert not c and load_store(x.path)['runs'][r['id']]['status']=='approved'
    r=await x.arm(r['id'],r['revision'],r['approval_digest'],now)
    duplicate=await x.arm(r['id'],1,r['approval_digest'],now);assert duplicate==r
    assert len(hass.data['shabbat_flow']['observer'].data['runs'])==1 and not c
    on=next(event for event in r['events'] if event['action']['state']=='on');at=instant(on['utc'])
    hass.states.async_set(e.entity_id,'on');await x.tick(at)
    assert not c and x.data['runs'][r['id']]['ledger'][on['id']]['status']=='already_correct'
    off=next(event for event in r['events'] if event['action']['state']=='off');at=instant(off['utc'])
    await x.tick(at);assert len(c)==1 and c[0].service=='turn_off' and c[0].data=={'entity_id':e.entity_id}
    await x.tick(at+timedelta(seconds=1));assert len(c)==1
    assert x.data['runs'][r['id']]['ledger'][off['id']]['status']=='confirmed'
    export=hass.data['shabbat_flow']['observer'].export(r['observer_id'])
    assert export['mode']=='control_and_observe' and export['dispatch_attempts']==1 and export['device_commands_sent'] is None

@pytest.mark.asyncio
@pytest.mark.parametrize('failure',['storage','source','mapping','unavailable','missed','disarmed'])
async def test_failure_no_dispatch(host,monkeypatch,failure):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    r=await approved(f);r=await x.arm(r['id'],r['revision'],r['approval_digest'],now)
    at=instant(r['events'][0]['utc'])
    if failure=='storage':monkeypatch.setattr('custom_components.shabbat_flow.execution.atomic_save',Mock(side_effect=OSError('fixture fault')))
    if failure=='source':hass.states.async_set('automation.new_source','on')
    if failure=='mapping':er.async_get(hass).async_update_entity(e.entity_id,area_id=None)
    if failure=='unavailable':hass.states.async_set(e.entity_id,'unavailable')
    if failure=='missed':at+=timedelta(seconds=121)
    if failure=='disarmed':await x.disarm(r['id'],r['revision'])
    await x.tick(at);assert not c
    assert x.error or x.data['runs'][r['id']]['blocked'] or failure=='disarmed'

@pytest.mark.asyncio
async def test_known_reactive_writer_and_unknown_attestation(host,monkeypatch):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    raw={'triggers':[{'trigger':'state','entity_id':'switch.example'}],'actions':[{'action':'light.turn_on','target':{'entity_id':e.entity_id}}]}
    hass.states.async_set('automation.example_sync','on')
    hass.data['automation']=SimpleNamespace(get_entity=lambda eid:SimpleNamespace(raw_config=raw))
    report=await x.review(b,now);assert 'execute_writer' in report['loads'][0]['reasons']
    raw['actions']=[{'action':'script.example'}]
    report=await x.review(b,now);assert report['unknown_sources']
    f=(*f[:-1],report)
    with pytest.raises(ValueError,match='execute_attestation'):await approved(f)
    r=await x.approve(b,[p],report['review_digest'],{p:'Weekday test verified.'},{'automation.example_sync|'+p:'Reviewed script has no access to this light.'},DEFAULT_RECOVERY,'unknown-example','owner',now,True)
    assert r['status']=='approved' and not c

@pytest.mark.asyncio
async def test_away_cannot_approve_and_admin_only(host,monkeypatch):
    from aiohttp import web
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    for a in b['plan']['availability']:a['state']='away'
    report=await x.review(b,now);assert not report['has_home']
    with pytest.raises(ValueError,match='execute_away'):await approved((*f[:-1],report))
    with pytest.raises(web.HTTPForbidden):await ExecutionView(hass).get(Request(admin=False))
    assert not c

@pytest.mark.asyncio
async def test_uncertain_ack_and_restart_never_replay(host,monkeypatch):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    r=await approved(f);r=await x.arm(r['id'],r['revision'],r['approval_digest'],now)
    event=r['events'][0];at=instant(event['utc'])
    data=deepcopy(x.data);data['runs'][r['id']]['ledger'][event['id']]={'event_id':event['id'],'physical_id':p,'wanted':'on','at':at.isoformat(),'status':'dispatching','context_id':'example-intent'}
    await x.commit(data);x.resumed.add(r['id']);x.boot=at
    await x.tick(at+timedelta(minutes=1));assert not c
    await x.tick(at+timedelta(minutes=5));assert not c and x.data['runs'][r['id']]['blocked'][p]=='execute_unconfirmed'
    x.path.write_text('{}')
    with pytest.raises((KeyError,ValueError)):load_store(x.path)

@pytest.mark.asyncio
async def test_bounded_correction_and_manual_override(host,monkeypatch):
    from homeassistant.core import Context
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    r=await approved(f,{**DEFAULT_RECOVERY,'enabled':True,'interval_minutes':5});r=await x.arm(r['id'],r['revision'],r['approval_digest'],now)
    at=instant(r['events'][0]['utc']);await x.tick(at);await x.tick(at+timedelta(seconds=1));assert len(c)==1
    for i in range(2):
        hass.states.async_set(e.entity_id,'off');at+=timedelta(minutes=6);await x.tick(at);await x.tick(at+timedelta(seconds=1))
    assert len(c)==3
    hass.states.async_set(e.entity_id,'off',context=Context(user_id='example-user'));await x.tick(at+timedelta(minutes=6))
    assert len(c)==3 and x.data['runs'][r['id']]['blocked'][p]=='execute_external_change'

@pytest.mark.asyncio
async def test_disarm_inflight_and_overlapping_approval(host,monkeypatch):
    import asyncio
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    r=await approved(f);other=await approved(f,key='second-example')
    r=await x.arm(r['id'],r['revision'],r['approval_digest'],now)
    with pytest.raises(ValueError,match='execute_overlap'):await x.arm(other['id'],other['revision'],other['approval_digest'],now)
    entered=asyncio.Event();release=asyncio.Event()
    async def service(call):c.append(call);entered.set();await release.wait()
    hass.services.async_register('light','turn_on',service)
    task=asyncio.create_task(x.tick(instant(r['events'][0]['utc'])))
    await entered.wait();stopped=await x.disarm(r['id'],r['revision']);assert stopped['inflight']==1
    release.set();await task
    await x.tick(instant(r['events'][-1]['utc']));assert len(c)==1

@pytest.mark.asyncio
async def test_expired_and_stale_review_no_arm(host,monkeypatch):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    r=await approved(f)
    with pytest.raises(ValueError,match='execute_stale'):await x.arm(r['id'],99,r['approval_digest'],now)
    with pytest.raises(ValueError,match='execute_deadline'):await x.arm(r['id'],r['revision'],r['approval_digest'],instant(r['start']))
    assert not c

@pytest.mark.asyncio
async def test_matching_without_context_is_not_owned_for_recovery(host,monkeypatch):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    async def service(call):c.append(call);hass.states.async_set(e.entity_id,'on')
    hass.services.async_register('light','turn_on',service)
    r=await approved(f);r=await x.arm(r['id'],r['revision'],r['approval_digest'],now)
    at=instant(r['events'][0]['utc']);await x.tick(at);await x.tick(at+timedelta(seconds=1))
    assert not x.data['runs'][r['id']]['changed']
    assert x.data['runs'][r['id']]['ledger'][r['events'][0]['id']]['status']=='satisfied_uncertain'

@pytest.mark.asyncio
async def test_execution_api_bounds_and_explicit_export(host,monkeypatch):
    from aiohttp import web
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    view=ExecutionView(hass);r=await approved(f)
    assert 'ledger' not in decoded(await view.get(Request()))['runs'][0]
    response=await view.post(Request(json.dumps({'op':'export','id':r['id']}).encode()))
    assert decoded(response)['ledger']=={}
    bad=await view.post(Request(json.dumps({'op':'arm','id':r['id'],'revision':True,'approval_digest':r['approval_digest']}).encode()))
    assert bad.status==400
    with pytest.raises(web.HTTPForbidden):await view.post(Request(json.dumps({'op':'review','bundle':b}).encode(),admin=False))
    assert not c

@pytest.mark.asyncio
async def test_control_report_pdf_both_languages(host,monkeypatch):
    from custom_components.shabbat_flow.pdf_render import render_pdf
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    r=await approved(f);r=await x.arm(r['id'],r['revision'],r['approval_digest'],now)
    at=instant(r['events'][0]['utc']);await x.tick(at);await x.tick(at+timedelta(seconds=1))
    data=hass.data['shabbat_flow']['observer'].export(r['observer_id'])
    for language in ('en','he'):
        pdf=await hass.async_add_executor_job(render_pdf,data,language,"report")
        assert pdf.startswith(b'%PDF-')

@pytest.mark.asyncio
async def test_device_action_registry_target_is_resolved_without_global_unknown(host,monkeypatch):
    from types import SimpleNamespace
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    raw={'actions':[{'domain':'light','type':'turn_on','entity_id':e.id,'device_id':'example_device'}]}
    hass.states.async_set('automation.device_action','on')
    hass.data['automation']=SimpleNamespace(get_entity=lambda eid:SimpleNamespace(raw_config=raw))
    scope=source_scope(hass)
    assert scope['sources'][0]['targets']==[e.entity_id]
    assert not scope['sources'][0]['unknown']
    assert 'execute_writer' in (await x.review(b,now))['loads'][0]['reasons']

@pytest.mark.asyncio
async def test_compact_control_listing_reports_next_pending_event_without_history(host,monkeypatch):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    run=await approved(f);r=x.data['runs'][run['id']]
    listing=x.listing()['runs'][0]
    assert listing['status']=='approved' and listing['next_event']['entity_id']==e.entity_id
    assert 'events' not in listing and 'ledger' not in listing
    r['blocked'][p]='execute_unavailable'
    assert x.listing()['runs'][0]['next_event'] is None
    r['blocked'].clear();r['status']='disarmed'
    assert x.listing()['runs'][0]['next_event'] is None
    assert not c

@pytest.mark.asyncio
async def test_status_overview_is_admin_read_only_and_skips_inventory_discovery(host,monkeypatch):
    from aiohttp import web
    from custom_components.shabbat_flow.api import ObserveView
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    await approved(f)
    monkeypatch.setattr('custom_components.shabbat_flow.study.sources',lambda hass:(_ for _ in ()).throw(AssertionError('no inventory discovery')))
    view=ObserveView(hass)
    with pytest.raises(web.HTTPForbidden):await view.post(Request(b'{"op":"status"}',admin=False))
    data=decoded(await view.post(Request(b'{"op":"status"}')))
    assert data['study_sources']=={} and data['weather_sources']==[]
    assert data['execution']['runs'][0]['status']=='approved'
    assert not c


def recorded_tests(hass, report, physical, now):
    rehearsal = hass.data['shabbat_flow']['rehearsal']
    rehearsal.data['runs'] = {
        'fictional-proof': {'id': 'fictional-proof', 'status': 'completed',
            'mapping': {physical: deepcopy(report['mapping'][physical])},
            'contracts': {physical: {'domain': 'light', 'settings': {}}},
            'ledger': {action: {'physical_id': physical, 'wanted': action,
                'status': 'confirmed', 'context_id': 'fixture-context',
                'confirmed_at': now.isoformat()} for action in ('on', 'off')}}}
    return rehearsal.data['runs']['fictional-proof']


@pytest.mark.asyncio
async def test_readiness_reuses_both_tests_and_one_confirmation_arms(host, monkeypatch):
    hass,x,b,p,e,c,now,report=await prepared(host,monkeypatch)
    assert 'execute_test_missing' in (await x.readiness(b,now))['loads'][0]['information']
    recorded_tests(hass,report,p,now)
    ready=await x.readiness(b,now)
    assert not ready['loads'][0]['reasons']
    assert set(ready['loads'][0]['test_evidence'])=={'on','off'}
    with pytest.raises(ValueError,match='execute_exclusions'):
        await x.activate(b,[p],ready['review_digest'],'activation-fixture','owner',False,now)
    assert not x.data['runs'] and not c
    run=await x.activate(b,[p],ready['review_digest'],'activation-fixture','owner',True,now)
    assert run['status']=='armed' and not c
    again=await x.activate(b,[p],ready['review_digest'],'activation-fixture','owner',True,now)
    assert again==run and len(x.data['runs'])==1
    assert len(hass.data['shabbat_flow']['observer'].data['runs'])==1
    with pytest.raises(ValueError,match='execute_stale'):
        await x.activate(b,[p],'changed-review','activation-fixture','owner',True,now)


@pytest.mark.asyncio
@pytest.mark.parametrize('change',['missing_off','uncertain','already_correct','interrupted','expired','future','mapping','settings','store','writer','unknown'])
async def test_readiness_informs_about_unproven_or_conflicted_devices(host,monkeypatch,change):
    hass,x,b,p,e,c,now,report=await prepared(host,monkeypatch)
    run=recorded_tests(hass,report,p,now)
    ready=await x.readiness(b,now)
    if change=='missing_off':del run['ledger']['off']
    if change in ('uncertain','already_correct'):run['ledger']['off']['status']=change
    if change=='interrupted':run['status']='interrupted'
    if change=='expired':run['ledger']['off']['confirmed_at']=(now-timedelta(days=91)).isoformat()
    if change=='future':run['ledger']['off']['confirmed_at']=(now+timedelta(days=1)).isoformat()
    if change=='mapping':run['mapping'][p]['registry_id']='changed'
    if change=='settings':run['contracts'][p]['settings']={'temperature':20}
    if change=='store':hass.data['shabbat_flow']['rehearsal'].error='execute_store'
    if change in ('writer','unknown'):
        raw={'actions':[{'action':'light.turn_on','target':{'entity_id':e.entity_id}}] if change=='writer' else [{'action':'script.unresolved'}]}
        hass.states.async_set('automation.fixture','on')
        hass.data['automation']=SimpleNamespace(get_entity=lambda eid:SimpleNamespace(raw_config=raw))
    changed=await x.readiness(b,now)
    assert not changed['loads'][0]['reasons']
    assert changed['loads'][0]['information']
    assert ready['review_digest']==changed['review_digest']
    armed=await x.activate(b,[p],ready['review_digest'],'information-fixture','owner',True,now)
    assert armed['status']=='armed' and not c



@pytest.mark.asyncio
async def test_activation_failure_remains_unarmed_and_retry_reuses_approval(host,monkeypatch):
    hass,x,b,p,e,c,now,report=await prepared(host,monkeypatch)
    recorded_tests(hass,report,p,now)
    ready=await x.readiness(b,now)
    original=x.arm
    async def fail(*args,**kwargs):raise ValueError('execute_overlap')
    monkeypatch.setattr(x,'arm',fail)
    with pytest.raises(ValueError,match='execute_overlap'):
        await x.activate(b,[p],ready['review_digest'],'retry-fixture','owner',True,now)
    assert len(x.data['runs'])==1
    assert next(iter(x.data['runs'].values()))['status']=='approved'
    assert not c
    monkeypatch.setattr(x,'arm',original)
    run=await x.activate(b,[p],ready['review_digest'],'retry-fixture','owner',True,now)
    assert run['status']=='armed' and len(x.data['runs'])==1 and not c


@pytest.mark.asyncio
async def test_activation_api_is_admin_only_and_cannot_accept_forged_proof(host,monkeypatch):
    from aiohttp import web
    hass,x,b,p,e,c,now,report=await prepared(host,monkeypatch)
    view=ExecutionView(hass)
    payload={'op':'activate','bundle':b,'included':[p],'review_digest':'invented','request_id':'fixture-api','confirmed':True}
    with pytest.raises(web.HTTPForbidden):
        await view.post(Request(json.dumps(payload).encode(),admin=False))
    result=decoded(await view.post(Request(json.dumps(payload).encode())))
    assert result['error']=='execute_stale' and not c and not x.data['runs']


@pytest.mark.asyncio
async def test_exact_preview_survives_drift_and_runs_next_transition(host,monkeypatch):
    hass,x,b,p,e,c,now,report=await prepared(host,monkeypatch)
    recorded_tests(hass,report,p,now)
    ready=await x.readiness(b,now)
    r=await x.activate(b,[p],ready['review_digest'],'sequential-fixture','owner',True,now)
    assert r['events']==ready['events'] and r['execution_policy']=='command_sequence'
    assert load_store(x.path)['runs'][r['id']]['events']==ready['events']
    first,second=r['events'][:2]
    hass.states.async_set(e.entity_id,first['action']['state'])
    await x.tick(instant(first['utc']))
    opposite='off' if first['action']['state']=='on' else 'on'
    hass.states.async_set(e.entity_id,opposite)
    await x.tick(instant(first['utc'])+timedelta(seconds=5))
    current=x.data['runs'][r['id']]
    assert not current['blocked'] and p in current['deviations'] and not c
    # The next event still dispatches, even after a manual/other-controller deviation.
    hass.states.async_set(e.entity_id,'on' if second['action']['state']=='off' else 'off')
    await x.tick(instant(second['utc']))
    await x.tick(instant(second['utc'])+timedelta(seconds=1))
    assert len(c)==1 and x.data['runs'][r['id']]['ledger'][second['id']]['status']=='confirmed'
    assert not x.data['runs'][r['id']]['blocked']


@pytest.mark.asyncio
@pytest.mark.parametrize('relevant',[False,True])
async def test_new_run_external_automation_does_not_cancel_commands(host,monkeypatch,relevant):
    hass,x,b,p,e,c,now,report=await prepared(host,monkeypatch)
    recorded_tests(hass,report,p,now)
    ready=await x.readiness(b,now)
    r=await x.activate(b,[p],ready['review_digest'],'scope-fixture','owner',True,now)
    raw={'actions':[{'action':'light.turn_on','target':{'entity_id':e.entity_id if relevant else 'light.other_fixture'}}]}
    hass.states.async_set('light.other_fixture','off')
    hass.states.async_set('automation.fixture','on')
    hass.data['automation']=SimpleNamespace(get_entity=lambda eid:SimpleNamespace(raw_config=raw))
    first=r['events'][0];hass.states.async_set(e.entity_id,'off' if first['action']['state']=='on' else 'on')
    await x.tick(instant(first['utc']))
    assert not x.data['runs'][r['id']]['blocked']
    assert len(c)==1


@pytest.mark.asyncio
@pytest.mark.parametrize('kind',['unrelated','relevant','cycle','missing','template'])
async def test_bounded_script_scope(host,monkeypatch,kind):
    hass,x,b,p,e,c,now,report=await prepared(host,monkeypatch)
    hass.states.async_set('light.other_fixture','off')
    raw={'actions':[{'action':'script.fixture'}]}
    sequence=[{'action':'light.turn_on','target':{'entity_id':e.entity_id if kind=='relevant' else 'light.other_fixture'}}]
    if kind=='cycle':sequence=[{'action':'script.fixture'}]
    if kind=='template':sequence=[{'action':'light.turn_on','target':{'entity_id':'{{ target }}'}}]
    hass.data['script']=SimpleNamespace(get_entity=lambda sid:None if kind=='missing' else SimpleNamespace(raw_config={'sequence':sequence}))
    hass.states.async_set('automation.fixture','on')
    hass.data['automation']=SimpleNamespace(get_entity=lambda eid:SimpleNamespace(raw_config=raw))
    recorded_tests(hass,report,p,now)
    ready=await x.readiness(b,now)
    assert not ready['loads'][0]['reasons']
    assert bool(set(ready['loads'][0]['information']) & {'execute_writer','execute_unresolved'})==(kind!='unrelated')
    assert ready['events']
    assert not c


@pytest.mark.asyncio
@pytest.mark.parametrize('domain', ['fan', 'switch'])
async def test_opted_in_sleep_fan_reaches_review_without_climate_or_activation(host, domain):
    hass, _ = host
    bed, _, light, _ = fixtures(hass)
    registry = er.async_get(hass)
    fan = registry.async_get_or_create(domain, 'test', 'sleep-fan', suggested_object_id='sleep_fan')
    fan = registry.async_update_entity(fan.entity_id, area_id=bed.id)
    hass.states.async_set(fan.entity_id, 'off', {'friendly_name': 'Sleep fan'})
    rooms = {bed.id: room(['sleeping'], [light.id])}
    rooms[bed.id]['roles']['fans'] = [fan.id]
    inv = inventory(hass)
    saved = {**empty_settings(), 'rooms': rooms, 'bindings': validate_settings(rooms, inv)}
    hass.data['shabbat_flow']['household'] = saved
    snapshot = json.loads((ROOT / 'examples/period-preview.json').read_text())['plan']['snapshot']
    bundle = workspace(saved, inv, snapshot)
    for a in bundle['plan']['availability']: a['state'] = 'home'
    for meal in bundle['plan']['meals']: meal['choice'] = 'none'
    fid = internal_id('load_', fan.id)
    profile = next(iter(bundle['config']['profiles']))
    bundle['plan']['room_uses'] = [dict(id='sleep_1', segment=snapshot['segments'][0]['id'],
        room=internal_id('room_', bed.id), purpose='sleeping', profile=profile, control='planner',
        start='2027-01-07T21:40:00+02:00', end='2027-01-08T08:00:00+02:00', sleep_fans=[fid])]
    hass.data['automation'] = SimpleNamespace(get_entity=lambda eid: None)
    calls = []
    async def service(call): calls.append(call)
    for name in ('turn_on', 'turn_off'): hass.services.async_register(domain, name, service)
    executor = hass.data['shabbat_flow']['executor']
    report = await executor.readiness(bundle, instant(snapshot['preparation_start']) - timedelta(hours=1))
    assert [e['action']['state'] for e in report['events'] if e['physical_id'] == fid] == ['on', 'off']
    use = bundle['plan']['room_uses'][0]
    del use['sleep_fans']
    bundle['config']['loads'][fid]['sleep_fan_default'] = 'on'
    for override, expected in ((None, ['on', 'off']), ('off', ['off']), ('none', [])):
        if override:
            use['sleep_fan_overrides'] = {fid: override}
        report = await executor.readiness(bundle, instant(snapshot['preparation_start']) - timedelta(hours=1))
        assert [e['action']['state'] for e in report['events'] if e['physical_id'] == fid] == expected
    assert not calls and not executor.data['runs']
