"""Immediate rehearsal tests with real HA types and service spies only."""
import asyncio
from copy import deepcopy
from datetime import timedelta
import json
from unittest.mock import Mock
import pytest
from homeassistant.core import Context
from test_integration import host,Request,decoded
from test_execution import prepared,approved
from custom_components.shabbat_flow.engine.rehearsal import catalog
from custom_components.shabbat_flow.api import RehearsalView
from custom_components.shabbat_flow.rehearsal import Rehearsal,read_store

async def fixture(host,monkeypatch):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    monkeypatch.setattr('custom_components.shabbat_flow.rehearsal.now_utc',lambda:now)
    monkeypatch.setattr('custom_components.shabbat_flow.rehearsal.calendar_status',lambda hass:{'issur_off':True})
    rehearsal=hass.data['shabbat_flow']['rehearsal'];event=base['loads'][0]['first_event']
    area=b['config']['loads'][p]['display']['room']
    from custom_components.shabbat_flow.ownership import instant
    selection={'at':instant(event['utc']).isoformat(),'mode':'transition','areas':[area]}
    report=await rehearsal.review_test(b,selection)
    payload={'bundle':b,'selection':selection,'review_digest':report['review_digest'],'reviewed_at':report['reviewed_at'],'included':[p],'qualifications':{p:'Weekday On and Off verified.'},'attestations':{},'request_id':'fictional-rehearsal','confirm':True,'restore_of':None}
    return f,rehearsal,report,payload

async def finish(service):
    if service.tasks:await asyncio.gather(*list(service.tasks))

@pytest.mark.asyncio
async def test_rehearsal_exact_plan_and_reviewed_restore(host,monkeypatch):
    f,s,report,payload=await fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f;before=deepcopy(b)
    assert not c
    r=await s.apply(payload,'owner');await finish(s)
    assert len(c)==1 and c[0].service=='turn_on' and not x.data['runs']
    r=s.export(r['id']);assert r['bundle']==before and b==before and r['status']=='completed'
    assert next(iter(r['ledger'].values()))['status']=='confirmed'
    assert (await s.apply(payload,'owner'))['id']==r['id'] and len(c)==1
    restore=await s.restore_review(r['id']);assert not restore['rows'][0]['reasons']
    restored=await s.apply({**payload,'review_digest':restore['review_digest'],'reviewed_at':restore['reviewed_at'],'restore_of':r['id'],'request_id':'fictional-restore'},'owner');await finish(s)
    assert len(c)==2 and c[-1].service=='turn_off' and s.export(restored['id'])['kind']=='restore'
    assert not x.data['runs'] and not hass.data['shabbat_flow']['observer'].data['runs']
    assert read_store(s.path)['runs'][r['id']]['snapshot_hash']==report['snapshot_hash']
    await s.feedback(r['id'],'The example lamp responded correctly.');assert s.export(r['id'])['feedback']

@pytest.mark.asyncio
async def test_matching_noop_and_restore_skips_manual_intervention(host,monkeypatch):
    f,s,report,payload=await fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    r=await s.apply(payload,'owner');await finish(s)
    hass.states.async_set(e.entity_id,'on',{'changed':True},context=Context(user_id='example'))
    restore=await s.restore_review(r['id']);assert 'rehearsal_intervened' in restore['rows'][0]['reasons']
    review=await s.review_test(b,payload['selection']);r2=await s.apply({**payload,'review_digest':review['review_digest'],'reviewed_at':review['reviewed_at'],'request_id':'another-rehearsal'},'owner');await finish(s)
    assert len(c)==1 and next(iter(s.export(r2['id'])['ledger'].values()))['status']=='already_correct'
    assert 'rehearsal_intervened' in (await s.restore_review(r2['id']))['rows'][0]['reasons']

@pytest.mark.asyncio
@pytest.mark.parametrize('fault',['issur','stale','write','confirmation','expiry'])
async def test_apply_failures_never_dispatch(host,monkeypatch,fault):
    f,s,report,payload=await fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    if fault=='issur':monkeypatch.setattr('custom_components.shabbat_flow.rehearsal.calendar_status',lambda hass:{'issur_off':False})
    elif fault=='stale':hass.states.async_set(e.entity_id,'unavailable')
    elif fault=='write':monkeypatch.setattr('custom_components.shabbat_flow.execution.atomic_save',Mock(side_effect=OSError('fixture failure')))
    elif fault=='confirmation':payload['confirm']=False
    else:monkeypatch.setattr('custom_components.shabbat_flow.rehearsal.now_utc',lambda:now+timedelta(minutes=3))
    with pytest.raises(ValueError):await s.apply(payload,'owner')
    assert not c and not x.data['runs']

@pytest.mark.asyncio
async def test_stop_and_restart_do_not_replay(host,monkeypatch):
    f,s,report,payload=await fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    entered=asyncio.Event();release=asyncio.Event()
    async def command(call):c.append(call);entered.set();await release.wait()
    hass.services.async_register('light','turn_on',command)
    r=await s.apply(payload,'owner');await entered.wait();await s.disarm(r['id'],r['revision']);release.set();await finish(s)
    assert len(c)==1 and s.export(r['id'])['status']=='disarmed'
    data=deepcopy(s.data);data['runs'][r['id']]['status']='running';await s.commit(data)
    restored=Rehearsal(hass);await restored.load()
    assert restored.data['runs'][r['id']]['status']=='interrupted' and not restored.tasks and len(c)==1
    restored.path.write_text('{}');bad=Rehearsal(hass);await bad.load();assert bad.error

@pytest.mark.asyncio
async def test_overlapping_execution_and_dispatch_guard(host,monkeypatch):
    f,s,report,payload=await fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    # An active scheduled owner reserves this target, even though the rehearsal is separate.
    x.data['runs']['example']={'status':'running','included':[p],'start':now.isoformat(),'end':(now+timedelta(hours=1)).isoformat()}
    with pytest.raises(ValueError,match='execute_overlap'):await s.apply(payload,'owner')
    x.data['runs'].clear()
    original=s.dispatch
    async def changed(*args,**kwargs):
        monkeypatch.setattr('custom_components.shabbat_flow.rehearsal.calendar_status',lambda hass:{'issur_off':False})
        await original(*args,**kwargs)
    monkeypatch.setattr(s,'dispatch',changed)
    r=await s.apply(payload,'owner');await finish(s)
    assert not c and s.export(r['id'])['blocked'][p]=='rehearsal_observance'

@pytest.mark.asyncio
async def test_admin_api_and_unselected_devices(host,monkeypatch):
    from aiohttp import web
    f,s,report,payload=await fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    view=RehearsalView(hass)
    with pytest.raises(web.HTTPForbidden):await view.post(Request(json.dumps({'op':'apply','payload':payload}).encode(),admin=False))
    response=await view.post(Request(json.dumps({'op':'catalog','bundle':b}).encode()));assert decoded(response)['snapshot_hash']==report['snapshot_hash']
    response=await view.post(Request(json.dumps({'op':'apply','payload':{**payload,'included':['not-selected']}}).encode()));assert response.status==400
    assert not c

@pytest.mark.asyncio
@pytest.mark.parametrize('fault',['context','mapping','source'])
async def test_drift_after_review_blocks_dispatch(host,monkeypatch,fault):
    f,s,report,payload=await fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    original=s.dispatch
    async def changed(*args,**kwargs):
        if fault=='context':hass.states.async_set(e.entity_id,'off',{'outside':True},context=Context())
        elif fault=='mapping':monkeypatch.setattr(s,'valid_target',lambda *args:False)
        else:monkeypatch.setattr('custom_components.shabbat_flow.execution.source_scope',lambda hass:{'fingerprint':'changed'})
        await original(*args,**kwargs)
    monkeypatch.setattr(s,'dispatch',changed)
    r=await s.apply(payload,'owner');await finish(s)
    assert not c and s.export(r['id'])['blocked'][p]

@pytest.mark.asyncio
async def test_restart_invalidates_unapplied_review(host,monkeypatch):
    f,s,report,payload=await fixture(host,monkeypatch)
    restarted=Rehearsal(f[0]);await restarted.load()
    with pytest.raises(ValueError,match='execute_stale'):await restarted.apply(payload,'owner')
    assert not f[5]

@pytest.mark.asyncio
async def test_supervised_rehearsal_warns_only_same_target_and_needs_no_notes(host,monkeypatch):
    from types import SimpleNamespace
    f,s,report,payload=await fixture(host,monkeypatch)
    hass,x,b,p,e,c,now,base=f
    raw={'actions':[{'action':'light.turn_on','target':{'entity_id':e.entity_id}}]}
    hass.states.async_set('automation.same_device','on',{'friendly_name':'Same device schedule'})
    hass.states.async_set('automation.other_unknown','on')
    hass.data['automation']=SimpleNamespace(get_entity=lambda eid:SimpleNamespace(raw_config=raw if eid=='automation.same_device' else {'actions':[{'action':'script.other'}]}))
    report=await s.review_test(b,payload['selection'])
    assert report['rows'][0]['writers']==['automation.same_device']
    assert report['rows'][0]['writer_names']==['Same device schedule']
    assert 'execute_writer' not in report['rows'][0]['reasons']
    payload.update(review_digest=report['review_digest'],reviewed_at=report['reviewed_at'],qualifications={},attestations={})
    run=await s.apply(payload,'owner');await finish(s)
    assert len(c)==1
    assert s.data['runs'][run['id']]['automation_warnings'][p]==['automation.same_device']
    assert not x.data['runs']

@pytest.mark.asyncio
async def test_arbitrary_moment_preview_apply_and_next_review_preserve_armed_store(host,monkeypatch):
    f,s,report,payload=await fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    from custom_components.shabbat_flow.engine.rehearsal import instant
    original=deepcopy(x.data)
    at=instant(payload['selection']['at'])+timedelta(seconds=17)
    selection={**payload['selection'],'mode':'moment','at':at.isoformat()}
    review=await s.review_test(b,selection)
    assert not c and x.data==original
    run=await s.apply({**payload,'selection':selection,'review_digest':review['review_digest'],'reviewed_at':review['reviewed_at']},'owner');await finish(s)
    assert len(c)==1 and x.data==original
    await s.review_test(b,{**selection,'at':(at+timedelta(seconds=19)).isoformat()})
    assert len(c)==1 and x.data==original
    await s.restore_review(run['id'])
    assert len(c)==1 and x.data==original

async def saved_fixture(host,monkeypatch):
    f,s,report,payload=await fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    approved_run=await approved(f)
    run=await x.arm(approved_run['id'],approved_run['revision'],approved_run['approval_digest'],now)
    return f,s,{**payload,'selection':{**payload['selection'],'source_run':run['id']}},run['id']

@pytest.mark.asyncio
async def test_saved_rehearsal_uses_frozen_events_and_preserves_armed_plan(host,monkeypatch):
    f,s,payload,rid=await saved_fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    before=deepcopy(x.data)
    catalog_result=await s.saved_catalog(b,rid)
    review=await s.review_test(b,payload['selection'])
    assert not c and x.data==before
    assert review['saved_source']['id']==rid
    assert review['rows'][0]['event']==next(e for e in x.data['runs'][rid]['events'] if e['utc']==review['rows'][0]['event']['utc'])
    run=await s.apply({**payload,'review_digest':review['review_digest'],'reviewed_at':review['reviewed_at']},'owner');await finish(s)
    assert len(c)==1 and x.data==before
    # Restoring a test remains possible after its source is no longer active.
    x.data['runs'][rid]['status']='disarmed'
    restore=await s.restore_review(run['id']);assert restore['restore_of']==run['id'] and len(c)==1
    with pytest.raises(ValueError,match='execute_stale'):await s.saved_catalog(b,rid)
    with pytest.raises(ValueError,match='execute_stale'):await s.review_test(b,payload['selection'])

@pytest.mark.asyncio
async def test_saved_rehearsal_rejects_changed_source_and_mapping(host,monkeypatch):
    f,s,payload,rid=await saved_fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    review=await s.review_test(b,payload['selection'])
    changed=deepcopy(b);changed['plan']['language']='he'
    with pytest.raises(ValueError,match='execute_stale'):await s.review_test(changed,payload['selection'])
    x.data['runs'][rid]['revision']+=1
    with pytest.raises(ValueError,match='execute_stale'):await s.apply({**payload,'review_digest':review['review_digest'],'reviewed_at':review['reviewed_at']},'owner')
    x.data['runs'][rid]['mapping'][p]['entity_id']='light.other_fixture'
    assert 'execute_mapping' in (await s.review_test(b,payload['selection']))['rows'][0]['reasons']
    assert not c

@pytest.mark.asyncio
async def test_saved_rehearsal_does_not_enroll_saved_exclusions(host,monkeypatch):
    f,s,payload,rid=await saved_fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    source=x.data['runs'][rid];source['included']=[];source['excluded']=[p]
    selection={**payload['selection'],'mode':'moment'}
    review=await s.review_test(b,selection)
    assert review['rows'][0]['event'] is None and 'rehearsal_saved_excluded' in review['rows'][0]['reasons']
    with pytest.raises(ValueError,match='execute_blocked'):await s.apply({**payload,'selection':selection,'review_digest':review['review_digest'],'reviewed_at':review['reviewed_at']},'owner')
    assert not c

@pytest.mark.asyncio
async def test_saved_catalog_api_requires_admin_and_returns_saved_moments(host,monkeypatch):
    f,s,payload,rid=await saved_fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    view=RehearsalView(hass);body=json.dumps({'op':'catalog','bundle':b,'source_run':rid}).encode()
    from aiohttp import web
    with pytest.raises(web.HTTPForbidden):await view.post(Request(body,admin=False))
    response=await view.post(Request(body));assert response.status==200
    assert not c

@pytest.mark.asyncio
async def test_saved_source_api_supplies_frozen_bundle_without_changing_execution_export(host,monkeypatch):
    f,s,payload,rid=await saved_fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    before=deepcopy(x.data)
    assert 'bundle' not in x.public(x.data['runs'][rid])
    view=RehearsalView(hass);body=json.dumps({'op':'source','id':rid}).encode()
    from aiohttp import web
    with pytest.raises(web.HTTPForbidden):await view.post(Request(body,admin=False))
    result=decoded(await view.post(Request(body)))
    assert result=={'id':rid,'status':'armed','bundle':b}
    result['bundle']['plan']['language']='he'
    assert x.data==before and not c
    x.data['runs'][rid]['status']='replaced'
    assert (await view.post(Request(body))).status==409

@pytest.mark.asyncio
async def test_history_feedback_kind_selection_survive_api_and_restart(host,monkeypatch):
    f,s,report,payload=await fixture(host,monkeypatch)
    run=await s.apply(payload,'owner');await finish(s)
    view=RehearsalView(f[0]);note='Example feedback — משוב לדוגמה'
    result=decoded(await view.post(Request(json.dumps({'op':'feedback','id':run['id'],'value':note}).encode())))
    assert result['feedback']==note
    listing=decoded(await view.get(Request(b'')))
    row=next(r for r in listing['runs'] if r['id']==run['id'])
    assert row['feedback']==note and row['kind']=='rehearsal' and row['selection']==payload['selection'] and row['restore_of'] is None
    assert not {'bundle','ledger','before','contracts'} & row.keys()
    restarted=Rehearsal(f[0]);await restarted.load()
    assert restarted.listing()==listing
    row['selection']['areas'].clear()
    assert restarted.data['runs'][run['id']]['selection']['areas']

@pytest.mark.asyncio
@pytest.mark.parametrize('fault',[None,'main_role','other_action','saved_excluded'])
async def test_on_only_nightlight_external_off_can_rehearse(host,monkeypatch,fault):
    f,s,report,payload=await fixture(host,monkeypatch);hass,x,b,p,e,c,now,base=f
    b['config']['loads'][p]['display']['role']='main_lights' if fault=='main_role' else 'night_lights'
    rules=[rule for g in b['config']['groups'].values() for rule in g['rules'] if p in rule['targets']]
    for rule in rules:
        rule.update(external_release=True,end=None,release=None)
        rule.pop('active_windows',None)
        if fault=='other_action':rule['action']={'type':'state','state':'off'}
    from custom_components.shabbat_flow.engine.schedule import compile_schedule,digest
    events=compile_schedule(**b)['events']
    payload['selection'].update(mode='moment',at=events[0]['utc'])
    if fault=='saved_excluded':
        x.data['runs']['saved-fixture']={'id':'saved-fixture','status':'armed','revision':1,'bundle':deepcopy(b),'snapshot_hash':digest(b),'events':events,'included':[],'mapping':{}}
        payload['selection']['source_run']='saved-fixture'
    review=await s.review_test(b,payload['selection'])
    row=review['rows'][0]
    assert not c
    if fault:
        assert 'rehearsal_saved_excluded' in row['reasons'] if fault=='saved_excluded' else 'execute_handoff' in row['reasons']
    else:
        assert not row['reasons'] and row['information']==['execute_external_off']
        payload.update(review_digest=review['review_digest'],reviewed_at=review['reviewed_at'])
        run=await s.apply(payload,'owner');await finish(s)
        assert len(c)==1 and c[0].service=='turn_on'
        assert next(iter(s.export(run['id'])['ledger'].values()))['status']=='confirmed'
        restore=await s.restore_review(run['id']);assert not restore['rows'][0]['reasons']
