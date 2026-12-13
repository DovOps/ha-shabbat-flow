"""Armed alerts use fictional frozen plans and intercepted services only."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock
import pytest
from homeassistant.core import ServiceRegistry
from custom_components.shabbat_flow import notifications, reminders
from custom_components.shabbat_flow.notifications import Notifications, DEFAULT, ARMED_DEFAULT, validate, capability
from custom_components.shabbat_flow.observe import atomic_save
from test_integration import host
from test_notifications import provider

RID='d'*32


def frozen(status='armed', candle='2027-01-08T16:40:00+02:00',zone='Asia/Jerusalem'):
    return {'status':status,'bundle':{'plan':{'snapshot':{'timezone':zone,'start':'2027-01-08T16:20:00+02:00','preparation_start':'2027-01-08T15:40:00+02:00','segments':[{'candle_lighting':candle}]}}}}


def setup(host,monkeypatch):
    hass,_=host;n=hass.data['shabbat_flow']['notifications'];cfg=provider(hass)
    hass.data['mobile_app']={'config_entries':{'fixture':SimpleNamespace(data={'device_name':'Example Phone'})}}
    for name in ['mobile_app_example_phone','mobile_app_tablet']:hass.services.async_register('notify',name,lambda call:None)
    executor=hass.data['shabbat_flow']['executor'];executor.data['runs']={RID:frozen()}
    cfg.update(enabled=False,armed_reminder_enabled=True,armed_push_services=['mobile_app_example_phone','mobile_app_tablet'],armed_sms_recipients=['+12025550101','+12025550102'])
    clock=[datetime(2027,1,8,7,tzinfo=timezone.utc)]
    class Clock(datetime):
        @classmethod
        def now(cls,tz=None):return clock[0]
    monkeypatch.setattr(notifications,'datetime',Clock)
    call=AsyncMock();monkeypatch.setattr(ServiceRegistry,'async_call',call)
    return hass,n,cfg,executor,clock,call


@pytest.mark.asyncio
async def test_both_times_all_recipients_restart_and_no_actuation(host,monkeypatch):
    hass,n,cfg,executor,clock,call=setup(host,monkeypatch)
    before=deepcopy(executor.data)
    assert capability(hass)['push_devices'][0]=={'service':'mobile_app_example_phone','name':'Example Phone'}
    await n.configure(cfg);call.assert_not_called()
    await n.reminder_tick(clock[0]);await hass.async_block_till_done();assert call.await_count==4
    assert {c.args[0] for c in call.call_args_list}=={'notify','twilio_sms_ui'}
    assert all('16:40' in c.args[2]['message'] for c in call.call_args_list)
    for c in call.call_args_list:
        if c.args[0]=='notify':assert c.args[2]['data']['url']=='/shabbat-flow?armed='+RID
        else:assert c.args[2]['message'].endswith('https://ha.example.test/shabbat-flow?armed='+RID)
    assert [c.args[2]['target'] for c in call.call_args_list if c.args[0]=='twilio_sms_ui']==[['+12025550101'],['+12025550102']]
    await n.reminder_tick(clock[0]+timedelta(minutes=1));await hass.async_block_till_done();assert call.await_count==4
    restored=Notifications(hass);await restored.load();assert not restored.error
    await restored.reminder_tick(clock[0]);await hass.async_block_till_done();assert call.await_count==4
    clock[0]=datetime(2027,1,8,12,40,tzinfo=timezone.utc)
    await restored.reminder_tick(clock[0]);await hass.async_block_till_done();assert call.await_count==8
    assert executor.data==before
    restored.close()


@pytest.mark.asyncio
@pytest.mark.parametrize('state',['approved','disarmed','completed','blocked'])
async def test_only_active_schedules(host,monkeypatch,state):
    hass,n,cfg,executor,clock,call=setup(host,monkeypatch)
    executor.data['runs'][RID]['status']=state
    await n.configure(cfg);await n.reminder_tick(clock[0]);await hass.async_block_till_done();call.assert_not_called()


@pytest.mark.asyncio
async def test_disarm_after_queue_or_durable_claim_cancels(host,monkeypatch):
    hass,n,cfg,executor,clock,call=setup(host,monkeypatch)
    monkeypatch.setattr(n,'kick',lambda:None)
    await n.configure(cfg);await n.reminder_tick(clock[0]);assert len(n.data['events'])==4
    executor.data['runs'][RID]['status']='disarmed'
    await n.flush();call.assert_not_called();assert all(e['status']=='cancelled' for e in n.data['events'])
    executor.data['runs'][RID]['status']='armed';clock[0]=datetime(2027,1,8,12,40,tzinfo=timezone.utc)
    await n.reminder_tick(clock[0])
    save=n.save
    async def disarm_on_claim(data):
        await save(data)
        if any(e['status']=='dispatching' for e in data['events']):executor.data['runs'][RID]['status']='disarmed'
    monkeypatch.setattr(n,'save',disarm_on_claim)
    await n.flush();call.assert_not_called()


@pytest.mark.asyncio
async def test_failure_isolated_and_interrupted_not_retried(host,monkeypatch):
    hass,n,cfg,executor,clock,call=setup(host,monkeypatch)
    call.side_effect=[TimeoutError(),None,None,None]
    await n.configure(cfg);await n.reminder_tick(clock[0]);await hass.async_block_till_done()
    assert call.await_count==4 and [e['status'] for e in n.data['events']]==['failed']+['submitted_unconfirmed']*3
    data=deepcopy(n.data);data['events'][0]['status']='dispatching';await n.save(data)
    restored=Notifications(hass);await restored.load();await restored.reminder_tick(clock[0]);await hass.async_block_till_done()
    assert call.await_count==4 and restored.data['events'][0]['status']=='interrupted_unknown';restored.close()


@pytest.mark.asyncio
async def test_invalid_recipients_migration_and_disable(host,monkeypatch):
    hass,n,cfg,executor,clock,call=setup(host,monkeypatch)
    for patch in [dict(armed_sms_recipients=['123']),dict(armed_push_services=['notify_all']),dict(armed_push_services=['mobile_app_absent']),dict(armed_push_services=[],armed_sms_recipients=[]),dict(armed_reminder_enabled=1),dict(armed_sms_recipients=['+12025550101']*2)]:
        with pytest.raises(ValueError):validate(dict(cfg,**patch),hass)
    old={k:v for k,v in DEFAULT.items() if k not in ARMED_DEFAULT}
    atomic_save(n.path,{'settings':old,'revision':3,'events':[]})
    restored=Notifications(hass);await restored.load();assert restored.error is None
    assert restored.data['revision']==3 and restored.data['settings']==DEFAULT;restored.close()
    monkeypatch.setattr(n,'kick',lambda:None)
    await n.configure(cfg);await n.reminder_tick(clock[0]);await n.configure(dict(cfg,armed_reminder_enabled=False));await n.flush();call.assert_not_called()


@pytest.mark.asyncio
async def test_stale_missing_provider_and_late_start(host,monkeypatch):
    hass,n,cfg,executor,clock,call=setup(host,monkeypatch)
    await n.configure(cfg)
    await n.reminder_tick(clock[0]-timedelta(seconds=1));await n.reminder_tick(clock[0]+timedelta(minutes=3));await hass.async_block_till_done();call.assert_not_called()
    monkeypatch.setattr(n,'kick',lambda:None);await n.reminder_tick(clock[0])
    hass.data.pop('twilio_sms_ui');hass.services.async_remove('notify','mobile_app_tablet')
    await n.flush();assert call.await_count==1
    assert [e['status'] for e in n.data['events']]==['submitted_unconfirmed','unavailable','unavailable','unavailable']


def test_frozen_friday_anchors_dst_holidays_and_rehearsals():
    for stamp,offset in [('2027-01-08T16:40:00+02:00',2),('2027-07-09T19:20:00+03:00',3)]:
        slots=reminders.armed_slots(frozen(candle=stamp))
        assert datetime.fromisoformat(slots[0]['due']).hour==9
        assert datetime.fromisoformat(slots[0]['due']).utcoffset()==timedelta(hours=offset)
        assert datetime.fromisoformat(slots[1]['candle'])-datetime.fromisoformat(slots[1]['due'])==timedelta(hours=2)
    assert reminders.armed_slots(frozen(candle='2027-01-07T16:40:00+02:00'))==[]
    assert reminders.armed_slots(dict(frozen(),kind='rehearsal'))==[]
    run=frozen(status='running');run['bundle']['plan']['snapshot']['segments'].insert(0,{'candle_lighting':'2027-01-07T16:40:00+02:00'})
    assert len(reminders.armed_slots(run))==2


@pytest.mark.asyncio
async def test_sms_only_hebrew_and_legacy_settings_client(host,monkeypatch):
    hass,n,cfg,executor,clock,call=setup(host,monkeypatch)
    cfg.update(armed_push_services=[],language='he');hass.data.pop('mobile_app')
    await n.configure(cfg)
    legacy={k:v for k,v in cfg.items() if k not in ARMED_DEFAULT}
    await n.configure(legacy)
    assert n.data['settings']['armed_sms_recipients']==cfg['armed_sms_recipients']
    await n.reminder_tick(clock[0]);await hass.async_block_till_done()
    assert call.await_count==2 and all('התוכנית דרוכה' in c.args[2]['message'] for c in call.call_args_list)


@pytest.mark.asyncio
async def test_native_twilio_armed_recipients_and_frozen_schedule_preserved(host,monkeypatch):
    from test_notifications import native_provider
    hass,n,cfg,executor,clock,call=setup(host,monkeypatch)
    before=deepcopy(executor.data)
    cfg['sender']=native_provider(hass)['sender'];cfg['armed_push_services']=[]
    await n.configure(cfg);call.assert_not_called()
    await n.reminder_tick(clock[0]);await hass.async_block_till_done()
    assert call.await_count==2
    assert all(c.args[:2]==('notify','house_sms') for c in call.call_args_list)
    assert [c.args[2]['target'] for c in call.call_args_list]==[['+12025550101'],['+12025550102']]
    assert all(set(c.args[2])=={'target','message'} for c in call.call_args_list)
    assert executor.data==before
    await n.reminder_tick(clock[0]);await hass.async_block_till_done();assert call.await_count==2
