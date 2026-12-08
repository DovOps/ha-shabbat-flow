"""Read-only contracts for scheduled power commands; no household test prerequisites."""
from datetime import timedelta
from homeassistant.helpers import entity_registry as er
from .rehearsal_devices import MODES


def recorded_mode(hass, entity_id, since, now):
    """Latest retained active state, bounded to this registry entity's lifetime."""
    from sqlalchemy import select
    from homeassistant.components.recorder.db_schema import States, StatesMeta
    from homeassistant.components.recorder.util import session_scope
    with session_scope(hass=hass, read_only=True) as session:
        metadata = select(StatesMeta.metadata_id).where(StatesMeta.entity_id == entity_id).scalar_subquery()
        row = session.execute(select(States.state).where(States.metadata_id == metadata,
            States.state.in_(sorted(MODES)), States.last_updated_ts >= since.timestamp(),
            States.last_updated_ts <= now.timestamp()).order_by(States.last_updated_ts.desc()).limit(1)).first()
        return row[0] if row else None


async def historical_mode(hass, target, now):
    try:
        from homeassistant.components.recorder import get_instance
        entry=er.async_get(hass).async_get(target['entity_id'])
        if not entry or entry.id != target['registry_id']:return None
        since=max(now-timedelta(days=90),entry.created_at)
        return await get_instance(hass).async_add_executor_job(recorded_mode,hass,target['entity_id'],since,now)
    except Exception:
        return None


async def contract(hass, target, events, now, fallback_mode=None):
    entity = target['entity_id'];domain = entity.split('.')[0]
    state = hass.states.get(entity)
    if domain != 'climate':
        return ({'domain':domain}, None) if domain in ('light','switch','fan') and all(hass.services.has_service(domain,s) for s in ('turn_on','turn_off')) else (None,'execute_service')
    if any(e['action']['type'] != 'hvac_power' for e in events):
        return None,'execute_unsupported'
    modes = state.attributes.get('hvac_modes',[]) if state else []
    if not hass.services.has_service('climate','set_hvac_mode') or 'off' not in modes:
        return None,'execute_service'
    mode = state.state if state and state.state in MODES and not state.attributes.get('restored') else None
    source = 'current'
    if mode is None and any(e['action']['state']=='on' for e in events):
        source = 'history'
        mode = await historical_mode(hass,target,now)
        if mode is None:
            rehearsal = hass.data.get('shabbat_flow',{}).get('rehearsal')
            baseline = next((v for v in rehearsal.data.get('baselines',{}).values() if v.get('target')==target),None) if rehearsal and not rehearsal.error and not rehearsal.closed else None
            if baseline and baseline.get('state') in MODES:
                from .ownership import instant
                if 0 <= (now-instant(baseline['at'])).total_seconds() <= 90*86400:
                    mode=baseline['state'];source='captured'
    if mode is None and any(e['action']['state']=='on' for e in events) and 'cool' in modes:
        mode='cool';source='default_cool'
    if any(e['action']['state']=='on' for e in events) and (mode not in MODES or mode not in modes):
        if fallback_mode in ('heat','cool') and fallback_mode in modes:
            return {'domain':'climate','mode':fallback_mode,'mode_source':'platform_selected'},None
        return None,'execute_mode_unknown'
    return {'domain':'climate','mode':mode,'mode_source':source},None


def command(contract,wanted,entity):
    if contract['domain']=='climate':
        return 'climate','set_hvac_mode',{'entity_id':entity,'hvac_mode':contract['mode'] if wanted=='on' else 'off'}
    return contract['domain'],'turn_'+wanted,{'entity_id':entity}
