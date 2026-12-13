"""Opt-in, same-local-day pre-candle push reminders. No plan activation."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from homeassistant.helpers import entity_registry as er
from .engine.schedule import digest


def status(hass):
    entries=hass.config_entries.async_entries('jewish_calendar')
    if len(entries)!=1:return {'available':False,'issur_off':False}
    entities=[e for e in er.async_get(hass).entities.values() if e.platform=='jewish_calendar' and e.config_entry_id==entries[0].entry_id and e.disabled_by is None]
    def matches(key):return [e for e in entities if e.translation_key==key]
    signals=matches('issur_melacha_in_effect')
    state=hass.states.get(signals[0].entity_id) if len(signals)==1 else None
    available=len(signals)==1 and all(len(matches(k))==1 for k in ('daily_events','yearly_events')) and hass.services.has_service('calendar','get_events')
    return {'available':available,'issur_off':bool(state and state.state=='off')}


def allowed(hass,event,now):
    try:
        candle=datetime.fromisoformat(event['candle']);due=datetime.fromisoformat(event['due']);zone=ZoneInfo(event['timezone'])
        return status(hass)['issur_off'] and due<=now<candle and (now-due).total_seconds()<=120 and now.astimezone(zone).date()==candle.astimezone(zone).date()
    except (KeyError,TypeError,ValueError):return False


async def tick(notifier,now):
    if notifier.closed or notifier.error or not notifier.data['settings']['reminder_enabled']:return
    hass=notifier.hass
    state=status(hass)
    if not state['available'] or not state['issur_off']:return
    # Date discovery is throttled independently of the minute due-time check.
    if notifier.calendar_checked is None or (now-notifier.calendar_checked).total_seconds()>=900:
        notifier.calendar_checked=now;notifier.calendar_snapshot=None
        try:
            from .upcoming import upcoming
            notifier.calendar_snapshot=(await upcoming(hass,now))['snapshot']
        except Exception:return
    snapshot=notifier.calendar_snapshot
    if not snapshot:return
    candle=datetime.fromisoformat(snapshot['start'])
    async with notifier.lock:
        data=deepcopy(notifier.data);cfg=data['settings'];changed=False
        if not cfg['reminder_enabled']:return
        for minutes in cfg['reminder_offsets']:
            due=candle-timedelta(minutes=minutes)
            rid=digest({'candle':candle.isoformat(),'offset':minutes})[:32];key=rid+':reminder:push'
            event={'key':key,'run_id':rid,'kind':'reminder','event':'reminder','channel':'push','status':'pending','revision':data['revision'],'at':now.isoformat(),'candle':candle.isoformat(),'due':due.isoformat(),'timezone':snapshot['timezone']}
            if allowed(hass,event,now) and not any(e['key']==key for e in data['events']):data['events'].append(event);changed=True
        if changed:
            data['events']=data['events'][-500:];await notifier.save(data)
    notifier.kick()


def armed_key(event):
    return event.get('lineage_id',event['run_id'])+':'+event['event']+':'+event['channel']+':'+digest({'candle':event['candle'],'target':event['target']})[:32]


def current_run(executor, rid):
    """Follow retained provenance, without changing old notification evidence."""
    for _ in range(21):
        run=executor.data['runs'].get(rid)
        if not run or run['status']!='replaced':return run
        rid=run.get('replaced_by')
    return None


def validate_armed_event(event):
    import re
    from .notifications import PHONE
    if 'lineage_id' in event and not re.fullmatch(r'[a-f0-9]{32}',event['lineage_id']):raise ValueError()
    if event['event'] not in ('friday_morning','before_candles'):raise ValueError()
    pattern=PHONE.pattern if event['channel']=='sms' else r'mobile_app_[a-z0-9_]+'
    if not isinstance(event['target'],str) or not re.fullmatch(pattern,event['target']):raise ValueError()
    for key in ('candle','due'):
        if datetime.fromisoformat(event[key]).tzinfo is None:raise ValueError()
    ZoneInfo(event['timezone'])


def armed_slots(run):
    """Read the frozen calendar only; preparation/start are not candle lighting."""
    if run.get('kind') in ('rehearsal','restore') or run.get('status') not in ('armed','running'):return []
    snapshot=run['bundle']['plan']['snapshot'];zone=ZoneInfo(snapshot['timezone']);result=[]
    for segment in snapshot['segments']:
        raw=segment.get('candle_lighting')
        if not raw:continue
        candle=datetime.fromisoformat(raw).astimezone(zone)
        if candle.weekday()!=4:continue
        for name,due in [('friday_morning',candle.replace(hour=9,minute=0,second=0,microsecond=0)),('before_candles',candle-timedelta(hours=2))]:
            if due.date()==candle.date() and due<candle:
                result.append({'event':name,'due':due.isoformat(),'candle':candle.isoformat(),'timezone':snapshot['timezone']})
    return result


def armed_allowed(notifier,event,now):
    cfg=notifier.data['settings'];executor=notifier.hass.data.get('shabbat_flow',{}).get('executor')
    if not cfg['armed_reminder_enabled'] or not executor or executor.closed or executor.error:return False
    targets=cfg['armed_sms_recipients' if event['channel']=='sms' else 'armed_push_services']
    if event['revision']!=notifier.data['revision'] or event['target'] not in targets:return False
    run=current_run(executor,event['run_id'])
    if not run:return False
    try:
        due=datetime.fromisoformat(event['due']);candle=datetime.fromisoformat(event['candle'])
        return due<=now<candle and (now-due).total_seconds()<=120 and any(all(event[k]==slot[k] for k in ('event','due','candle','timezone')) for slot in armed_slots(run))
    except (KeyError,TypeError,ValueError):return False


async def armed_tick(notifier,now):
    if notifier.closed or notifier.error:return
    executor=notifier.hass.data.get('shabbat_flow',{}).get('executor')
    if not executor or executor.closed or executor.error:return
    async with notifier.lock:
        data=deepcopy(notifier.data);cfg=data['settings'];changed=False
        if cfg['armed_reminder_enabled']:
            for rid,run in executor.data['runs'].items():
                for slot in armed_slots(run):
                    for channel,targets in [('push',cfg['armed_push_services']),('sms',cfg['armed_sms_recipients'])]:
                        for target in targets:
                            event={**slot,'run_id':rid,'kind':'armed','channel':channel,'target':target,'status':'pending','revision':data['revision'],'at':now.isoformat()}
                            if run.get('lineage_id'):event['lineage_id']=run['lineage_id']
                            event['key']=armed_key(event)
                            if armed_allowed(notifier,event,now) and not any(e['key']==event['key'] for e in data['events']):
                                data['events'].append(event);changed=True
        if changed:
            data['events']=data['events'][-500:];await notifier.save(data)
    notifier.kick()
