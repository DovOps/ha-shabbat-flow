"""Explicitly armed temperature windows; never invoked by preview or setup."""
import asyncio
from copy import deepcopy
from datetime import datetime, timedelta
from math import isfinite
from homeassistant.core import Context
from .engine.climate_policy import validate_thermal, desired_mode, platform_desired_mode
from .ownership import instant
from . import platform_control


def finite(value):
    return type(value) in (int, float) and isfinite(value)


def reported_transition(state, now):
    """Mode age, not attribute age; restored/unknown timestamps prove no dwell."""
    if not state or state.state not in ('off', 'cool', 'heat') or state.attributes.get('restored'):
        return None
    stamp = getattr(state, 'last_changed', None)
    if not isinstance(stamp, datetime) or stamp.tzinfo is None or stamp.utcoffset() is None:
        return None
    return stamp if stamp <= now else None


def window_transition(state, previous, now):
    """Credit an observed mode's age without backdating a later saved command."""
    stamp = reported_transition(state, now)
    if stamp is None:
        return now
    if previous.get('expected') == state.state and previous.get('transition'):
        try:
            saved = instant(previous['transition'])
            if saved > now:
                return now
            stamp = max(stamp, saved)
        except (AttributeError, TypeError, ValueError, OverflowError):
            return now
    return stamp


def unit_of(hass, state):
    unit = state.attributes.get('temperature_unit', hass.config.units.temperature_unit) if state else hass.config.units.temperature_unit
    return str(unit).replace('°', '')


def contract(hass, target, policy, platform=None):
    validate_thermal(policy)
    state = hass.states.get(target['entity_id'])
    modes = state.attributes.get('hvac_modes', []) if state else []
    required={'off',platform['mode']} if platform else {'off'} | ({'cool','heat'} if policy['direction']=='auto' else {policy['direction']})
    if not hass.services.has_service('climate', 'set_hvac_mode') or not required <= set(modes):
        return None, 'execute_service'
    unit = unit_of(hass, state)
    if unit not in ('C', 'F'): return None, 'execute_temperature_target'
    result = {'domain': 'climate', 'mode': platform['mode'] if platform else ('heat' if policy['direction']=='heat' else 'cool'), 'mode_source': 'temperature', 'thermal': deepcopy(policy), 'temperature_unit': unit}
    if policy['target_source'] == 'frozen':
        target_value = state.attributes.get('temperature') if state else None
        if not finite(target_value): return None, 'execute_temperature_target'
        result['target'] = target_value
    return result, None


def inputs(hass, entity, device, now):
    state = hass.states.get(entity)
    if not state or state.state in ('unknown', 'unavailable') or state.attributes.get('restored'):
        return None
    stamp = getattr(state, 'last_reported', state.last_updated)
    if not -60 <= (now - stamp).total_seconds() <= 3600 or unit_of(hass, state) != device['temperature_unit']:
        return None
    measured = state.attributes.get('current_temperature')
    target = device.get('target') if device['thermal']['target_source'] == 'frozen' else state.attributes.get('temperature')
    if not finite(measured) or not finite(target): return None
    lo, hi = (-50, 70) if device['temperature_unit'] == 'C' else (-58, 158)
    minimum, maximum = state.attributes.get('min_temp', lo), state.attributes.get('max_temp', hi)
    if not lo <= measured <= hi or not finite(minimum) or not finite(maximum) or not minimum <= target <= maximum:
        return None
    return {'measured': measured, 'target': target, 'unit': device['temperature_unit']}


def remember(runtime, now, status, **values):
    runtime.update(status=status, at=now.isoformat(), **values)
    item = {'at': now.isoformat(), 'status': status, **values}
    history = runtime.setdefault('history', [])
    if not history or {k:v for k,v in history[-1].items() if k!='at'} != {k:v for k,v in item.items() if k!='at'}:
        history.append(item)
        del history[:-200]


def prepare(executor, run, physical, now):
    """Update persisted decisions under executor lock; return a proposed command."""
    device = run['contracts'][physical]; policy = device['thermal']
    runtime = run.setdefault('thermal', {}).setdefault(physical, {})
    events = [e for e in run['events'] if e['physical_id'] == physical and instant(e['utc']) <= now]
    if not events: return None
    event = events[-1]; opened = event['action']['state'] == 'on'
    if opened and now >= instant(run['end']):
        remember(runtime,now,'thermal_ended');return None
    for old in events:
        run['ledger'].setdefault(old['id'], {'event_id': old['id'], 'physical_id': physical, 'status': 'conditional', 'at': now.isoformat()})
    entity = run['mapping'][physical]['entity_id']; state = executor.hass.states.get(entity)
    mode = state.state if state else 'unavailable'
    if runtime.get('window') != event['id']:
        previous = runtime.copy()
        runtime.update(window=event['id'], next_check=now.isoformat())
        if opened:
            runtime.update(paused=False, expected=mode,
                           transition=window_transition(state, previous, now).isoformat(),
                           managed=mode in ('cool','heat'))
            # A previous uncertain dispatch is never retried after a window boundary.
            runtime.pop('attempt', None)
            allowed = ('off','unknown','unavailable',device['platform']['mode']) if device.get('platform') else ('off','unknown','unavailable', *(['cool','heat'] if policy['direction']=='auto' else [policy['direction']]))
            if device.get('platform',{}).get('conflict')=='suppress' and policy['direction']!='auto' and mode in ('cool','heat') and mode!=policy['direction']:allowed=('off','unknown','unavailable',policy['direction'])
            if mode not in allowed:
                runtime['paused']=True
                remember(runtime, now, 'thermal_override')
        else:
            runtime['paused']=previous.get('paused', False)
    attempt = runtime.get('attempt')
    if attempt and attempt['status'] in ('dispatching','acknowledged'):
        if mode == attempt['mode']:
            attempt['status']='confirmed'; runtime['expected']=mode
            remember(runtime, now, 'thermal_confirmed', mode=mode)
        elif (now-instant(attempt['at'])).total_seconds() >= 30:
            attempt['status']='uncertain'; runtime['paused']=True
            remember(runtime, now, 'thermal_unconfirmed')
        else: return None
    if runtime.get('paused'): return None
    if now < instant(runtime.get('next_check', now.isoformat())): return None
    runtime['next_check']=(now+timedelta(seconds=60)).isoformat()
    if runtime.get('expected') in ('unknown','unavailable') and mode in ('off','cool','heat'):
        runtime.update(expected=mode,transition=window_transition(state, {}, now).isoformat())
    if mode not in ('unknown','unavailable') and mode != runtime.get('expected', mode):
        runtime['paused']=True; remember(runtime, now, 'thermal_override'); return None
    if not opened:
        if now > instant(event['utc'])+timedelta(seconds=120):
            remember(runtime, now, 'thermal_ended'); return None
        desired='off' if runtime.get('managed') and mode in ('cool','heat') else mode
        status='thermal_ended'
    else:
        values=inputs(executor.hass,entity,device,now)
        if values is None:
            desired='off' if runtime.get('managed') and mode in ('cool','heat') else mode
            status='thermal_sensor'; remember(runtime, now, status)
        else:
            runtime['inputs']=values
            desired=platform_desired_mode(device,mode,**values)
            status='thermal_waiting' if desired=='off' else 'thermal_'+desired
            if desired=='off' and mode=='off' and device.get('platform',{}).get('conflict')=='suppress' and desired_mode(policy,mode,**values)!='off':status='platform_suppressed'
            remember(runtime, now, status, **values)
        # A later observed mode transition (including after restart) cannot use
        # an older persisted timer to bypass the remaining minimum dwell.
        reported = reported_transition(state, now)
        transition = instant(runtime.get('transition', now.isoformat()))
        if reported is not None and reported > transition:
            transition = reported
            runtime['transition'] = transition.isoformat()
        elapsed=(now-transition).total_seconds()
        delay=policy['minimum_off' if mode=='off' else 'minimum_on']*60
        if desired != mode and elapsed < delay:
            remember(runtime, now, 'thermal_delay', until=(instant(runtime['transition'])+timedelta(seconds=delay)).isoformat()); return None
    reason=platform_control.guard(executor,run,physical,desired,now) if desired in ('cool','heat') else None
    if reason:
        remember(runtime,now,reason)
        if reason in ('platform_busy','platform_stop_pending','platform_settling') and device.get('platform',{}).get('stop_conflicts'):
            return (run['id'],physical,event['id'],desired,mode,now)
        return None
    if desired == mode or desired not in ('off','cool','heat'):
        if not opened: remember(runtime, now, status)
        return None
    return (run['id'],physical,event['id'],desired,mode,now)


async def dispatch(executor,rid,physical,window,wanted,before,now):
    """Revalidate immediately before write-ahead and the bounded physical call."""
    async with executor.lock:
        if executor.error or executor.closed: return
        observer=executor.hass.data['shabbat_flow']['observer']
        if observer.error or observer.closed: return
        data=deepcopy(executor.data); run=data['runs'][rid]
        runtime=run.get('thermal',{}).get(physical,{})
        if run['status'] not in ('armed','running') or physical in run['blocked'] or runtime.get('paused') or runtime.get('window')!=window: return
        from .execution import now_utc
        now=max(now,now_utc())
        due=[e for e in run['events'] if e['physical_id']==physical and instant(e['utc'])<=now]
        if not due or due[-1]['id']!=window or now>instant(run['end'])+timedelta(seconds=120): return
        if not executor.valid_target(run,physical) or executor.dispatch_guard(run,physical): return
        device=run['contracts'][physical]; entity=run['mapping'][physical]['entity_id']; state=executor.hass.states.get(entity)
        if not state or state.state!=before: return
        if wanted not in state.attributes.get('hvac_modes',[]): return
        values=inputs(executor.hass,entity,device,now)
        if wanted!='off' and (values is None or platform_desired_mode(device,before,**values)!=wanted): return
        if wanted=='off' and due[-1]['action']['state']=='on' and values is not None and platform_desired_mode(device,before,**values)!='off': return
        reason=platform_control.guard(executor,run,physical,wanted,now)
        if reason:
            remember(runtime,now,reason);await executor.commit(data);return
        context=Context()
        attempt={'status':'dispatching','mode':wanted,'at':now.isoformat(),'context_id':context.id}
        runtime.update(attempt=attempt,transition=now.isoformat(),managed=True)
        runtime['dispatch_count']=runtime.get('dispatch_count',0)+1
        remember(runtime,now,'thermal_dispatch',mode=wanted)
        await executor.commit(data)
        if executor.closed or observer.error or observer.closed: return
        latest_now=max(now,now_utc())
        latest_due=[e for e in run['events'] if e['physical_id']==physical and instant(e['utc'])<=latest_now]
        latest=executor.hass.states.get(entity)
        if not latest_due or latest_due[-1]['id']!=window or latest_now>instant(run['end'])+timedelta(seconds=120): return
        if not executor.valid_target(run,physical) or executor.dispatch_guard(run,physical) or not latest or latest.state!=before: return
        latest_values=inputs(executor.hass,entity,device,latest_now)
        if wanted!='off' and (latest_values is None or platform_desired_mode(device,before,**latest_values)!=wanted): return
        if wanted=='off' and latest_due[-1]['action']['state']=='on' and latest_values is not None and platform_desired_mode(device,before,**latest_values)!='off': return
        reason=platform_control.guard(executor,run,physical,wanted,latest_now)
        if reason:
            runtime['attempt']['status']='suppressed';remember(runtime,latest_now,reason)
            await executor.commit(data);return
        executor.inflight.add((rid,'thermal-'+physical))
        call=executor.hass.services.async_call('climate','set_hvac_mode',{'entity_id':entity,'hvac_mode':wanted},blocking=True,context=context)
    try:
        async with asyncio.timeout(10): await call
        outcome='acknowledged'
    except Exception: outcome='uncertain'
    finally: executor.inflight.discard((rid,'thermal-'+physical))
    async with executor.lock:
        if executor.error: return
        data=deepcopy(executor.data); runtime=data['runs'][rid]['thermal'][physical]
        runtime['attempt']['status']=outcome
        if outcome=='uncertain': runtime['paused']=True; remember(runtime,now,'thermal_unconfirmed')
        await executor.commit(data)
