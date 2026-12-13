"""Fictional armed replacements; no production connection or devices."""
import asyncio
from copy import deepcopy
from datetime import datetime, timedelta
import json
import pytest
from test_integration import host, Request, decoded
from test_execution import prepared
from test_sequence_devices import activate
from custom_components.shabbat_flow import replacement as rp
from custom_components.shabbat_flow.execution import load_store, sealed_fields
from custom_components.shabbat_flow.api import ExecutionView
from custom_components.shabbat_flow.observe import read_store
from custom_components.shabbat_flow.ownership import instant


async def fixture(host, monkeypatch, friday=False):
    f=await prepared(host,monkeypatch);h,x,b,p,e,c,now,_=f
    if friday:
        days=(4-datetime.fromisoformat(b['plan']['snapshot']['segments'][0]['candle_lighting']).weekday())%7
        def shifted(v):
            if isinstance(v,dict):return {k:shifted(w) for k,w in v.items()}
            if isinstance(v,list):return [shifted(w) for w in v]
            if isinstance(v,str) and 'T' in v:
                try:return (datetime.fromisoformat(v)+timedelta(days=days)).isoformat()
                except ValueError:pass
            return v
        b=shifted(b);now+=timedelta(days=days);f=(h,x,b,p,e,c,now,f[-1])
        monkeypatch.setattr('custom_components.shabbat_flow.execution.now_utc',lambda:now)
    _,run=await activate(x,b,p,now)
    original=deepcopy(x.data['runs'][run['id']])
    candidate=deepcopy(b)
    # Existing planner clock edit, preserving the complete frozen calendar.
    original_end=candidate['plan']['availability'][0]['end']
    candidate['plan']['availability'][0]['end']=(datetime.fromisoformat(original_end)-timedelta(minutes=30)).isoformat()
    candidate['plan']['availability'].append({'id':'leave_early','start':candidate['plan']['availability'][0]['end'],'end':original_end,'state':'away'})
    review=await rp.review(x,rp.source_identity(original),candidate,[p])
    payload={'op':'replace','source':rp.source_identity(original),'bundle':candidate,'included':[p],
             'review_digest':review['review_digest'],'operation_id':'replacement-fixture-001','confirmed':True}
    return f,original,review,payload


@pytest.mark.asyncio
async def test_replacement_atomic_history_idempotency_and_observer(host,monkeypatch):
    f,old,review,payload=await fixture(host,monkeypatch);h,x,b,p,e,c,now,_=f
    assert not c
    response=await rp.replace(x,payload,'owner')
    assert response['status']=='committed',response
    assert response['effects']=='done'
    new=x.data['runs'][response['successor_id']];prior=x.data['runs'][old['id']]
    assert prior['status']=='replaced' and new['status']=='armed'
    assert prior['sealed']==old['sealed'] and sealed_fields(prior)==sealed_fields(old)
    assert prior['bundle']==old['bundle'] and prior['events']==old['events']
    assert new['bundle']==payload['bundle'] and not c
    assert sum(r['status']=='armed' for r in x.data['runs'].values())==1
    assert (await rp.replace(x,payload,'owner'))['successor_id']==new['id']
    assert (await rp.outcome(x,payload['operation_id']))['status']=='committed'
    assert load_store(x.path)==x.data
    observer=h.data['shabbat_flow']['observer'];assert read_store(observer.path)==observer.data
    assert observer.data['runs'][old['observer_id']]['status']=='replaced'
    assert observer.data['runs'][new['observer_id']]['status']=='scheduled'
    assert not h.data['shabbat_flow']['notifications'].data['events']
    with pytest.raises(ValueError,match='execute_stale'):
        await x.disarm(old['id'],prior['revision'])
    changed=deepcopy(payload);changed['included']=[]
    with pytest.raises(ValueError,match='execute_stale'):await rp.replace(x,changed,'owner')


@pytest.mark.asyncio
@pytest.mark.parametrize('fault',['deadline','running','ledger','thermal','inflight','period','stale_review','closed','disarmed'])
async def test_replacement_blocks_changed_or_started_source(host,monkeypatch,fault):
    f,old,review,payload=await fixture(host,monkeypatch);h,x,b,p,e,c,now,_=f
    if fault=='deadline':monkeypatch.setattr('custom_components.shabbat_flow.execution.now_utc',lambda:instant(review['deadline']))
    if fault=='running':x.data['runs'][old['id']]['status']='running'
    if fault=='disarmed':await x.disarm(old['id'],old['revision'])
    if fault=='ledger':x.data['runs'][old['id']]['ledger']['example']={'status':'dispatching'}
    if fault=='thermal':x.data['runs'][old['id']]['thermal']={p:{'history':[]}}
    if fault=='inflight':x.inflight.add((old['id'],'example'))
    if fault=='period':payload['bundle']['plan']['snapshot']['timezone']='UTC'
    if fault=='stale_review':payload['review_digest']='0'*64
    if fault=='closed':x.closed=True
    if fault=='closed':
        with pytest.raises(ValueError,match='execute_replace_unknown'):await rp.replace(x,payload,'owner')
    else:
        result=await rp.replace(x,payload,'owner');assert result['status']=='rejected',result
        assert (await rp.outcome(x,payload['operation_id']))['status']=='rejected'
    assert len(x.data['runs'])==1 and not c
    assert x.data['runs'][old['id']]['sealed']==old['sealed']


@pytest.mark.asyncio
async def test_noop_and_exact_source_read_do_not_write(host,monkeypatch):
    f=await prepared(host,monkeypatch);h,x,b,p,e,c,now,_=f;_,r=await activate(x,b,p,now)
    before=x.path.read_bytes();source=await rp.source(x,r['id'])
    assert source['bundle']==b and source['included']==[p]
    with pytest.raises(ValueError,match='execute_replace_noop'):await rp.review(x,source['source'],b,[p])
    assert x.path.read_bytes()==before and not c


@pytest.mark.asyncio
async def test_competing_replacement_only_one_winner(host,monkeypatch):
    f,old,review,payload=await fixture(host,monkeypatch);h,x,b,p,e,c,now,_=f
    other={**payload,'operation_id':'replacement-fixture-002'}
    results=await asyncio.gather(rp.replace(x,payload,'owner'),rp.replace(x,other,'owner'))
    assert sorted(r['status'] for r in results)==['committed','rejected']
    assert len(x.data['runs'])==2 and not c


@pytest.mark.asyncio
async def test_admin_api_and_unknown_result(host,monkeypatch):
    from aiohttp import web
    f,old,review,payload=await fixture(host,monkeypatch);h,x,*_=f
    view=ExecutionView(h)
    with pytest.raises(web.HTTPForbidden):await view.post(Request(json.dumps(payload).encode(),admin=False))
    assert (await rp.outcome(x,'request-not-delivered'))['status']=='unknown'
    result=decoded(await view.post(Request(json.dumps(payload).encode())))
    assert result['status']=='committed',result

@pytest.mark.asyncio
@pytest.mark.parametrize('stage',['before_swap','after_swap','permanent'])
async def test_authority_storage_faults_reconcile_without_double_arming(host,monkeypatch,stage):
    from custom_components.shabbat_flow import execution
    f,old,review,payload=await fixture(host,monkeypatch);h,x,b,p,e,c,now,_=f
    save=execution.atomic_save;seen=False
    def fault(path,data,**kwargs):
        nonlocal seen
        if stage=='permanent':raise OSError('fictional disk failure')
        if not seen and data.get('replacements',{}).get(payload['operation_id'],{}).get('status')=='committed':
            seen=True
            if stage=='after_swap':save(path,data,**kwargs)
            raise OSError('fictional write interruption')
        return save(path,data,**kwargs)
    monkeypatch.setattr(execution,'atomic_save',fault)
    if stage=='permanent':
        with pytest.raises(ValueError,match='execute_replace_unknown'):await rp.replace(x,payload,'owner')
        assert x.error and (await rp.outcome(x,payload['operation_id']))['status']=='unknown'
        assert load_store(x.path)['runs'][old['id']]['status']=='armed'
    else:
        result=await rp.replace(x,payload,'owner')
        assert result['status']==('committed' if stage=='after_swap' else 'rejected'),result
        saved=load_store(x.path)
        assert sum(r['status']=='armed' for r in saved['runs'].values())==1
        assert saved['runs'][old['id']]['sealed']==old['sealed']
        assert x.data==saved and not x.error
    assert not c


@pytest.mark.asyncio
async def test_observer_crash_recovers_without_old_fallback(host,monkeypatch):
    from unittest.mock import AsyncMock
    f,old,review,payload=await fixture(host,monkeypatch);h,x,b,p,e,c,now,_=f
    observer=h.data['shabbat_flow']['observer'];real=observer.replace_staged
    monkeypatch.setattr(observer,'replace_staged',AsyncMock(side_effect=ValueError('observe_store')))
    result=await rp.replace(x,payload,'owner');assert result['status']=='committed' and result['effects']=='pending'
    successor=result['successor_id'];assert x.data['runs'][old['id']]['status']=='replaced'
    await x.tick(instant(x.data['runs'][successor]['start']));assert not c and x.data['runs'][successor]['status']=='armed'
    x.data=load_store(x.path);observer.data=read_store(observer.path)
    monkeypatch.setattr(observer,'replace_staged',real)
    assert (await rp.outcome(x,payload['operation_id']))['effects']=='done'
    event=x.data['runs'][successor]['events'][0];h.states.async_set(e.entity_id,'off')
    await x.tick(instant(event['utc']));assert len(c)==1
    assert not x.data['runs'][old['id']]['ledger']


@pytest.mark.asyncio
@pytest.mark.parametrize('stage',['readiness','observer','write'])
async def test_fresh_clock_after_each_await_and_before_file_swap(host,monkeypatch,stage):
    from custom_components.shabbat_flow import observe
    f,old,review,payload=await fixture(host,monkeypatch);h,x,b,p,e,c,now,_=f
    late=instant(review['deadline'])
    if stage=='readiness':
        real=x.readiness
        async def delayed(*args,**kwargs):
            value=await real(*args,**kwargs)
            monkeypatch.setattr('custom_components.shabbat_flow.execution.now_utc',lambda:late)
            return value
        monkeypatch.setattr(x,'readiness',delayed)
    elif stage=='observer':
        observer=h.data['shabbat_flow']['observer'];real=observer.start
        async def delayed(*args,**kwargs):
            value=await real(*args,**kwargs)
            monkeypatch.setattr('custom_components.shabbat_flow.execution.now_utc',lambda:late)
            return value
        monkeypatch.setattr(observer,'start',delayed)
    else:
        real=observe.os.fsync;calls=0
        def delayed(fd):
            nonlocal calls
            real(fd);calls+=1
            # Two fsyncs stage the observer; the next is the authority temp file.
            if calls==3:monkeypatch.setattr('custom_components.shabbat_flow.execution.now_utc',lambda:late)
        monkeypatch.setattr(observe.os,'fsync',delayed)
    result=await rp.replace(x,payload,'owner');assert result['status']=='rejected',result
    assert x.data['runs'][old['id']]['status']=='armed' and not c
    assert not any(r['status']=='staged' for r in h.data['shabbat_flow']['observer'].data['runs'].values())


@pytest.mark.asyncio
async def test_replacement_lineage_prevents_duplicate_reminder_and_resolves_pending_link(host,monkeypatch):
    from custom_components.shabbat_flow.reminders import armed_key, armed_slots, armed_tick, current_run
    from unittest.mock import Mock
    f,old,review,payload=await fixture(host,monkeypatch,friday=True);h,x,b,p,e,c,now,_=f
    notifier=h.data['shabbat_flow']['notifications'];monkeypatch.setattr(notifier,'kick',Mock())
    slot=armed_slots(old)[0]
    notifier.data['settings'].update(armed_reminder_enabled=True,armed_push_services=['mobile_app_example'])
    event={**slot,'run_id':old['id'],'kind':'armed','channel':'push','target':'mobile_app_example','status':'submitted_unconfirmed','revision':notifier.data['revision'],'at':now.isoformat()}
    event['key']=armed_key(event);notifier.data['events'].append(event)
    before=deepcopy(event)
    result=await rp.replace(x,payload,'owner');assert result['status']=='committed'
    new=x.data['runs'][result['successor_id']]
    assert armed_key({**event,'run_id':new['id'],'lineage_id':new['lineage_id']})==event['key']
    await armed_tick(notifier,instant(slot['due']))
    assert notifier.data['events']==[before]
    assert current_run(x,old['id'])['id']==new['id'] and not c


@pytest.mark.asyncio
async def test_upgrade_load_without_replacement_is_byte_preserving(host,monkeypatch):
    from custom_components.shabbat_flow.execution import Executor
    f=await prepared(host,monkeypatch);h,x,b,p,e,c,now,_=f;_,r=await activate(x,b,p,now)
    observer=h.data['shabbat_flow']['observer'];before=(x.path.read_bytes(),observer.path.read_bytes())
    reloaded=Executor(h);await reloaded.load()
    assert (x.path.read_bytes(),observer.path.read_bytes())==before
    assert reloaded.data==x.data and not c
    await reloaded.close()

@pytest.mark.asyncio
@pytest.mark.parametrize('fault',['mapping','rehearsal','other_run','no_selected','observer_stopped','shutdown'])
async def test_rechecks_scope_mapping_observer_and_shutdown(host,monkeypatch,fault):
    from unittest.mock import Mock
    from homeassistant.helpers import entity_registry as er
    f,old,review,payload=await fixture(host,monkeypatch);h,x,b,p,e,c,now,_=f
    if fault=='mapping':er.async_get(h).async_update_entity(e.entity_id,new_entity_id='light.renamed_fixture')
    if fault=='rehearsal':monkeypatch.setattr(h.data['shabbat_flow']['rehearsal'],'overlaps',Mock(return_value=True))
    if fault=='other_run':
        other=deepcopy(old);other['id']='e'*32;x.data['runs'][other['id']]=other
    if fault=='no_selected':payload['included']=[]
    if fault in ('observer_stopped','shutdown'):
        observer=h.data['shabbat_flow']['observer'];real=observer.start
        async def intervene(*args,**kwargs):
            value=await real(*args,**kwargs)
            if fault=='shutdown':x.closed=True
            else:await observer.stop(old['observer_id'],now)
            return value
        monkeypatch.setattr(observer,'start',intervene)
    result=await rp.replace(x,payload,'owner');assert result['status']=='rejected',result
    assert x.data['runs'][old['id']]['status']=='armed' and not c


@pytest.mark.asyncio
async def test_excluded_device_is_never_automatically_added_and_removal_is_reviewed(host,monkeypatch):
    from homeassistant.helpers import entity_registry as er
    from custom_components.shabbat_flow.household import workspace,inventory,internal_id,validate_settings
    f=await prepared(host,monkeypatch);h,x,b,p,e,c,now,_=f
    other=er.async_get(h).async_get_or_create('light','test','second-replacement-light',suggested_object_id='second_replacement_light')
    other=er.async_get(h).async_update_entity(other.entity_id,area_id=e.area_id);h.states.async_set(other.entity_id,'off')
    household=h.data['shabbat_flow']['household'];next(iter(household['rooms'].values()))['roles']['main_lights'].append(other.id)
    household['bindings']=validate_settings(household['rooms'],inventory(h))
    b=workspace(household,inventory(h),b['plan']['snapshot'])
    for a in b['plan']['availability']:a['state']='home'
    for m in b['plan']['meals']:m['choice']='away'
    q=internal_id('load_',other.id);ready=await x.readiness(b,now)
    r=await x.activate(b,[p],ready['review_digest'],'explicit-inclusions-fixture','owner',True,now);old=deepcopy(x.data['runs'][r['id']])
    source=await rp.source(x,r['id']);assert source['included']==[p] and q in source['excluded']
    # Ready second device stays excluded unless explicitly selected.
    with pytest.raises(ValueError,match='execute_replace_noop'):await rp.review(x,source['source'],b,[p])
    review=await rp.review(x,source['source'],b,[q]);assert {v['kind'] for v in review['diff']['actions']}=={'added','removed'}
    payload={'op':'replace','source':source['source'],'bundle':b,'included':[q],'review_digest':review['review_digest'],'operation_id':'explicit-scope-fixture','confirmed':True}
    result=await rp.replace(x,payload,'owner');assert result['status']=='committed'
    new=x.data['runs'][result['successor_id']];assert new['included']==[q] and p in new['excluded']
    assert x.data['runs'][old['id']]['included']==[p] and not c


@pytest.mark.asyncio
async def test_reminder_pending_delivery_retargets_without_new_claim(host,monkeypatch):
    from test_armed_reminders import setup, frozen, RID
    from custom_components.shabbat_flow import reminders,notifications
    from types import SimpleNamespace
    h,n,cfg,x,clock,calls=setup(host,monkeypatch)
    # The reminder suite supplies a synthetic delivery clock/provider.
    x=h.data['shabbat_flow']['executor'];old=x.data['runs'][RID]
    new_id='f'*32;new={**deepcopy(old),'id':new_id,'lineage_id':RID,'replaces':RID};x.data['runs'][new_id]=new
    old.update(status='replaced',replaced_by=new_id)
    assert reminders.current_run(x,RID)['id']==new_id
    slot=reminders.armed_slots(new)[0]
    event={**slot,'run_id':RID,'kind':'armed','channel':'push','target':'mobile_app_example_phone','status':'pending','revision':n.data['revision'],'at':slot['due']}
    event['key']=reminders.armed_key(event)
    n.data['settings'].update(armed_reminder_enabled=True,armed_push_services=['mobile_app_example_phone'])
    n.data['events']=[event]
    class Clock(datetime):
        @staticmethod
        def now(zone=None):return instant(slot['due'])
    monkeypatch.setattr(notifications,'datetime',Clock)
    await n.flush()
    assert n.data['events'][0]['run_id']==RID
    assert n.data['events'][0]['key']==event['key']
    assert n.data['events'][0]['status']=='submitted_unconfirmed'
    assert calls.call_args.args[2]['data']['url'].endswith(new_id)


@pytest.mark.asyncio
async def test_cancelled_request_waits_for_authority_write_and_keeps_one_successor(host,monkeypatch):
    from threading import Event
    from custom_components.shabbat_flow import execution
    f,old,review,payload=await fixture(host,monkeypatch);h,x,b,p,e,c,now,_=f
    started=asyncio.Event();release=Event();real=execution.atomic_save;loop=asyncio.get_running_loop()
    def paused(path,data,**kwargs):
        if kwargs.get('not_after'):
            loop.call_soon_threadsafe(started.set)
            assert release.wait(5), 'test must release authority writer'
        return real(path,data,**kwargs)
    monkeypatch.setattr(execution,'atomic_save',paused)
    operation=asyncio.create_task(rp.replace(x,payload,'owner'))
    await asyncio.wait_for(started.wait(),3);operation.cancel();await asyncio.sleep(0)
    assert x.lock.locked() and x.tick_lock.locked() and not operation.done()
    release.set()
    with pytest.raises(asyncio.CancelledError):await operation
    receipt=await rp.outcome(x,payload['operation_id'])
    assert receipt['status']=='committed' and receipt['effects']=='done'
    assert load_store(x.path)==x.data and sum(r['status']=='armed' for r in x.data['runs'].values())==1
    assert x.data['runs'][old['id']]['sealed']==old['sealed'] and not c


@pytest.mark.asyncio
async def test_maximum_operation_id_and_duplicate_queue_have_one_successor(host,monkeypatch):
    f,old,review,payload=await fixture(host,monkeypatch);h,x,b,p,e,c,now,_=f
    payload['operation_id']='q'*100
    a,b=await asyncio.gather(rp.replace(x,payload,'owner'),rp.replace(x,payload,'owner'))
    assert a['status']==b['status']=='committed' and a['successor_id']==b['successor_id']
    assert len(x.data['runs'])==2 and not c

@pytest.mark.asyncio
async def test_thermal_contract_review_and_replacement_preserve_conditional_windows(host,monkeypatch):
    from test_temperature_control import thermal_fixture
    h,x,b,p,e,c,r,start,tick=await thermal_fixture(host,monkeypatch)
    old=deepcopy(x.data['runs'][r['id']]);candidate=deepcopy(b)
    candidate['config']['loads'][p]['thermal']['direction']='heat'
    review=await rp.review(x,rp.source_identity(old),candidate,[p])
    assert review['diff']['devices'] and not review['diff']['actions']
    assert review['preview']['devices'][0]['thermal']['direction']=='heat'
    payload=dict(op='replace',source=rp.source_identity(old),bundle=candidate,included=[p],review_digest=review['review_digest'],operation_id='thermal-replacement-example',confirmed=True)
    receipt=await rp.replace(x,payload,'owner');assert receipt['status']=='committed'
    new=x.data['runs'][receipt['successor_id']]
    assert new['events']==old['events'] and new['contracts'][p]['thermal']['direction']=='heat'
    assert receipt['next_event']['conditional'] and x.data['runs'][old['id']]['sealed']==old['sealed'] and not c


@pytest.mark.asyncio
async def test_mode_change_after_replacement_review_requires_new_review(host,monkeypatch):
    from test_rehearsal_climate import climate_fixture
    h,x,b,p,e,c,now,*rest=await climate_fixture(host,monkeypatch)
    _,r=await activate(x,b,p,now);old=deepcopy(x.data['runs'][r['id']])
    h.states.async_set(e.entity_id,'heat',rest[-1])
    review=await rp.review(x,rp.source_identity(old),b,[p]);assert review['diff']['devices']
    h.states.async_set(e.entity_id,'cool',rest[-1])
    payload=dict(op='replace',source=rp.source_identity(old),bundle=b,included=[p],review_digest=review['review_digest'],operation_id='changed-climate-example',confirmed=True)
    result=await rp.replace(x,payload,'owner');assert result['status']=='rejected'
    assert x.data['runs'][old['id']]==old and not c


@pytest.mark.asyncio
async def test_replacement_preserves_shared_outdoor_scope_overlap(host,monkeypatch):
    from test_platform_control import platform_fixture,activate as platform_activate
    f=await platform_fixture(host,monkeypatch);h,x,b,p,q,e,peer,c,now,attrs=f
    r=await platform_activate(f);old=deepcopy(x.data['runs'][r['id']]);candidate=deepcopy(b)
    candidate['config']['climate_platforms']['system']['conflict']='align'
    review=await rp.review(x,rp.source_identity(old),candidate,[p]);assert review['diff']['devices']
    other=deepcopy(old);other.update(id='e'*32,included=[q],contracts={});x.data['runs'][other['id']]=other
    payload=dict(op='replace',source=rp.source_identity(old),bundle=candidate,included=[p],review_digest=review['review_digest'],operation_id='shared-scope-example',confirmed=True)
    result=await rp.replace(x,payload,'owner');assert result['status']=='rejected' and result['reason']=='execute_overlap'
    assert x.data['runs'][old['id']]==old and not c


@pytest.mark.asyncio
@pytest.mark.parametrize('stage',['prepare_before','prepare_after','effect_before','effect_after'])
async def test_observer_store_faults_recover_from_persisted_authority(host,monkeypatch,stage):
    from custom_components.shabbat_flow import observe
    f,old,review,payload=await fixture(host,monkeypatch);h,x,b,p,e,c,now,_=f
    observer=h.data['shabbat_flow']['observer'];real=observe.atomic_save;failed=False
    def fail(path,data,**kwargs):
        nonlocal failed
        match=(any(r['status']=='staged' for r in data['runs'].values()) if stage.startswith('prepare') else any(r['status']=='replaced' for r in data['runs'].values()))
        if path==observer.path and match and not failed:
            failed=True
            if stage.endswith('after'):real(path,data,**kwargs)
            raise OSError('fictional observer storage failure')
        return real(path,data,**kwargs)
    monkeypatch.setattr(observe,'atomic_save',fail)
    receipt=await rp.replace(x,payload,'owner')
    assert receipt['status']==('rejected' if stage.startswith('prepare') else 'committed')
    assert not c and failed
    # Restart-equivalent reload of both private authorities, with storage recovered.
    observer.data=read_store(observer.path);observer.error=None;x.data=load_store(x.path)
    recovered=await rp.outcome(x,payload['operation_id'])
    assert recovered['status']==receipt['status']
    if receipt['status']=='committed':assert recovered['effects']=='done'
    else:assert x.data['runs'][old['id']]==old
    assert sum(r['status']=='armed' for r in x.data['runs'].values())==1
    assert not any(r['status']=='staged' for r in observer.data['runs'].values()) and not c

@pytest.mark.asyncio
@pytest.mark.parametrize('language',['en','he'])
async def test_replaced_pdf_retains_frozen_events_and_labels_history(host,monkeypatch,language):
    from custom_components.shabbat_flow import armed_pdf
    from custom_components.shabbat_flow.armed_plan import project
    f,old,review,payload=await fixture(host,monkeypatch);h,x,b,p,e,c,now,_=f
    result=await rp.replace(x,payload,'owner');assert result['status']=='committed'
    data=project(x.data['runs'][old['id']]);assert data['events']==project(old)['events']
    text=[];real=armed_pdf.Text
    def capture(value,*args,**kwargs):text.append(value);return real(value,*args,**kwargs)
    monkeypatch.setattr(armed_pdf,'Text',capture)
    words=json.loads((__import__('pathlib').Path(armed_pdf.__file__).parent/'www/armed-plan-i18n.json').read_text())[language]
    pdf=await h.async_add_executor_job(armed_pdf.render,data,language)
    assert pdf.startswith(b'%PDF-') and words['history_title'] in text and words['replaced'] in text
    assert words['title'] not in text and not c
