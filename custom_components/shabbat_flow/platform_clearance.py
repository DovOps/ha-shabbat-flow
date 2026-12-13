"""Explicit, durable Off-only authority over frozen shared-system members.

No preview/rehearsal entry point. One stop attempt per peer per run prevents
uncertain replay after restart and command fights after external reactivation.
"""
import asyncio
from copy import deepcopy
from datetime import timedelta

from homeassistant.core import Context
from . import platform_control
from .ownership import instant


def request(executor, rid, physical, event_id, wanted, now, thermal):
    """Recheck the live request before each Off and before returning."""
    run = executor.data['runs'].get(rid)
    observer = executor.hass.data['shabbat_flow']['observer']
    if executor.closed or executor.error or observer.closed or observer.error or not run:
        return None
    if run['status'] not in ('armed', 'running') or physical not in run['included'] or physical in run['blocked']:
        return None
    if now > instant(run['end']) or not executor.valid_target(run, physical) or executor.dispatch_guard(run, physical) or executor.source_changed(run, physical):
        return None
    due = [e for e in run['events'] if e['physical_id'] == physical and instant(e['utc']) <= now]
    if not due or due[-1]['id'] != event_id or due[-1]['action']['state'] != 'on':
        return None
    if not thermal and (now - instant(due[-1]['utc'])).total_seconds() > 120:
        return None
    device = run['contracts'][physical]
    policy = device.get('platform')
    if not policy or not policy.get('stop_conflicts') or device.get('on_suppressed'):
        return None
    mode = device['mode'] if wanted == 'on' else wanted
    if mode != policy['mode']:
        return None
    if thermal:
        from .temperature_control import inputs, reported_transition
        from .engine.climate_policy import platform_desired_mode
        runtime = run.get('thermal', {}).get(physical, {})
        state = executor.hass.states.get(run['mapping'][physical]['entity_id'])
        if runtime.get('paused') or runtime.get('window') != event_id or not state or state.state != runtime.get('expected'):
            return None
        values = inputs(executor.hass, state.entity_id, device, now)
        if values is None or platform_desired_mode(device, state.state, **values) != mode:
            return None
        transition = max(instant(runtime.get('transition', now.isoformat())), reported_transition(state, now) or now)
        if state.state != mode and now < transition + timedelta(minutes=device['thermal']['minimum_off' if state.state == 'off' else 'minimum_on']):
            return None
    return run, policy


async def record_status(executor, rid, physical, event_id, now, reason, thermal):
    async with executor.lock:
        if executor.error:
            return
        data = deepcopy(executor.data)
        run = data['runs'].get(rid)
        if not run or run['status'] not in ('armed', 'running'):
            return
        if thermal:
            from .temperature_control import remember
            remember(run['thermal'][physical], now, reason)
        else:
            run['ledger'][event_id] = {'event_id': event_id, 'physical_id': physical, 'wanted': 'on', 'at': now.isoformat(),
                'status': 'platform_waiting' if reason in ('platform_stop_pending', 'platform_settling') else 'suppressed', 'reason': reason}
        await executor.commit(data)


async def ensure(executor, rid, physical, event_id, wanted, now, thermal=False):
    """Clear, confirm and settle before the normal adapter rechecks the start."""
    from .execution import now_utc
    original = executor.data['runs'].get(rid, {})
    policy = original.get('contracts', {}).get(physical, {}).get('platform', {})
    if wanted == 'off' or not policy.get('stop_conflicts'):
        return True
    lock = executor.platform_locks.setdefault((rid, policy['id']), asyncio.Lock())
    async with lock:
        now = max(now, now_utc())
        checked = request(executor, rid, physical, event_id, wanted, now, thermal)
        if checked is None:
            return False
        run, policy = checked
        reason, conflicts = platform_control.inspect_members(executor, policy, now)
        if reason:
            await record_status(executor, rid, physical, event_id, now, reason, thermal)
            return False
        # Validate the complete set before issuing the first stop.
        if any(state.state not in ('heat', 'cool', 'auto', 'heat_cool', 'dry', 'fan_only') or 'off' not in state.attributes.get('hvac_modes', []) for _, _, state in conflicts):
            await record_status(executor, rid, physical, event_id, now, 'platform_stop_unsupported', thermal)
            return False
        async with executor.lock:
            if request(executor, rid, physical, event_id, wanted, now, thermal) is None:
                return False
            data = deepcopy(executor.data)
            run = data['runs'][rid]
            attempts = run.get('platform_clearance', {}).get(policy['id'], {})
            for peer, attempt in attempts.items():
                state = executor.hass.states.get(policy['members'][peer]['entity_id'])
                if state.state == 'off' and not attempt.get('confirmed_at'):
                    attempt.update(status='off_observed', confirmed_at=now.isoformat())
            if data != executor.data:
                await executor.commit(data)
        # A completed attempt is never replayed after external reactivation.
        for peer, target, state in conflicts:
            now = max(now, now_utc())
            async with executor.lock:
                checked = request(executor, rid, physical, event_id, wanted, now, thermal)
                if checked is None:
                    return False
                run, policy = checked
                reason, current_conflicts = platform_control.inspect_members(executor, policy, now)
                if reason:
                    break
                current = next((s for p, _, s in current_conflicts if p == peer), None)
                if current is None:
                    continue
                prior = run.get('platform_clearance', {}).get(policy['id'], {}).get(peer)
                if prior:
                    reason = 'platform_reactivated' if prior.get('confirmed_at') else 'platform_stop_failed' if (now - instant(prior['at'])).total_seconds() >= 30 else 'platform_stop_pending'
                    break
                if current.state != state.state or 'off' not in current.attributes.get('hvac_modes', []):
                    reason = 'platform_busy'
                    break
                data = deepcopy(executor.data)
                attempts = data['runs'][rid].setdefault('platform_clearance', {}).setdefault(policy['id'], {})
                context = Context()
                attempts[peer] = {'status': 'dispatching', 'at': now.isoformat(), 'context_id': context.id,
                    'request_physical': physical, 'event_id': event_id, 'entity_id': target['entity_id'], 'before': state.state}
                await executor.commit(data)
                # Persistence yields: lifecycle, demand and member identity may change.
                if request(executor, rid, physical, event_id, wanted, max(now, now_utc()), thermal) is None:
                    return False
                reason, latest = platform_control.inspect_members(executor, policy, max(now, now_utc()))
                latest_state = next((s for p, _, s in latest if p == peer), None)
                if reason or not latest_state or latest_state.state != state.state or 'off' not in latest_state.attributes.get('hvac_modes', []):
                    reason = reason or 'platform_stop_pending'
                    break
                executor.inflight.add((rid, 'platform-' + peer))
                call = executor.hass.services.async_call('climate', 'set_hvac_mode', {'entity_id': target['entity_id'], 'hvac_mode': 'off'}, blocking=True, context=context)
            try:
                async with asyncio.timeout(10):
                    await call
                outcome = 'acknowledged'
            except Exception:
                outcome = 'uncertain'
            finally:
                executor.inflight.discard((rid, 'platform-' + peer))
            async with executor.lock:
                if executor.error:
                    return False
                data = deepcopy(executor.data)
                attempt = data['runs'][rid]['platform_clearance'][policy['id']][peer]
                attempt.update(status=outcome, outcome=outcome)
                # A service acknowledgment is not evidence of Off.
                observed = executor.hass.states.get(target['entity_id'])
                if observed and observed.state == 'off' and not observed.attributes.get('restored'):
                    attempt.update(status='off_observed', confirmed_at=max(now, now_utc()).isoformat())
                await executor.commit(data)
        else:
            reason = None
        now = max(now, now_utc())
        checked = request(executor, rid, physical, event_id, wanted, now, thermal)
        if checked is None:
            return False
        run, policy = checked
        if reason is None:
            reason = platform_control.guard(executor, run, physical, wanted, now)
        if reason == 'platform_busy' and run.get('platform_clearance', {}).get(policy['id']):
            reason = 'platform_stop_pending'
        if reason:
            await record_status(executor, rid, physical, event_id, now, reason, thermal)
            return False
        return True
