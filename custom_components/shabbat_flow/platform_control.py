"""Shared outdoor-system contracts and read-only dispatch interlocks."""
from copy import deepcopy
from homeassistant.helpers import entity_registry as er
from .engine.climate_policy import resolve_platform


def attach(report, bundle):
    for key, group in bundle['config'].get('climate_platforms', {}).items():
        policy = {'id':key, **resolve_platform(group, bundle['plan']['snapshot'])}
        members = {p:deepcopy(report['mapping'].get(p)) for p in group['members']}
        for row in report['loads']:
            if row['physical_id'] not in members or 'contract' not in row:
                continue
            device = row['contract']
            if any(not m or not m['entity_id'].startswith('climate.') or m['platform'] in ('group','template') for m in members.values()) or len({m['entity_id'] for m in members.values() if m}) != len(members):
                row['reasons'].append('platform_mapping'); continue
            device['platform'] = {**policy, 'members':deepcopy(members)}
            if not device.get('thermal'):
                device['requested_mode'] = device['mode']
                device['on_suppressed'] = device['mode'] != policy['mode'] and policy['conflict']=='suppress'
                if policy['conflict']=='align':
                    device.update(mode=policy['mode'], mode_source='platform_selected')


def validate_contract(bundle, physical, device, mapping):
    groups = bundle['config'].get('climate_platforms', {})
    expected = next(((key,g) for key,g in groups.items() if physical in g['members']), None)
    policy = device.get('platform')
    if expected is None:
        if policy is not None: raise ValueError('execute_store')
        return
    key, group = expected
    if not isinstance(policy, dict) or set(policy) != {'id','name','mode','basis','conflict','members'} | (set(policy) & {'stop_conflicts'}):
        raise ValueError('execute_store')
    if {k:v for k,v in policy.items() if k!='members'} != {'id':key,**resolve_platform(group,bundle['plan']['snapshot'])} or set(policy['members']) != set(group['members']):
        raise ValueError('execute_store')
    for p,target in policy['members'].items():
        if not isinstance(target,dict) or not isinstance(target.get('entity_id'),str) or not target['entity_id'].startswith('climate.') or not target.get('registry_id') or p in mapping and target!=mapping[p]:
            raise ValueError('execute_store')
    if device.get('thermal') and device.get('mode') != policy['mode']:
        raise ValueError('execute_store')
    if not device.get('thermal'):
        requested=device.get('requested_mode')
        if device.get('on_suppressed') != (requested!=policy['mode'] and policy['conflict']=='suppress') or device.get('mode') != (policy['mode'] if policy['conflict']=='align' else requested):
            raise ValueError('execute_store')


def scope(run):
    result=set(run['included'])
    for device in run.get('contracts',{}).values():
        result.update(device.get('platform',{}).get('members',{}))
    return result


def inspect_members(executor, policy, now):
    """Read every frozen member before permitting any system operation."""
    conflicts=[]
    for physical,target in policy['members'].items():
        entry=er.async_get(executor.hass).async_get(target['entity_id'])
        if not entry or entry.disabled_by or entry.id!=target['registry_id'] or entry.platform!=target['platform'] or any(target.get(k)!=v for k,v in executor.target_identity(target).items()):
            return 'platform_mapping', []
        state=executor.hass.states.get(target['entity_id'])
        if state and state.attributes.get('entity_id'):return 'platform_mapping', []
        if not state or state.attributes.get('restored') or state.state in ('unknown','unavailable'):
            return 'platform_unavailable', []
        if not -60 <= (now-getattr(state,'last_reported',state.last_updated)).total_seconds() <= 3600:
            return 'platform_unavailable', []
        if state.state not in ('off',policy['mode']):conflicts.append((physical,target,state))
    return None, conflicts


def guard(executor, run, physical, wanted, now):
    """Off never acquires compressor mode. No device or registry writes."""
    if wanted=='off': return None
    device=run.get('contracts',{}).get(physical,{})
    policy=device.get('platform')
    if not policy:return None
    if device.get('on_suppressed'):return 'platform_suppressed'
    mode=device.get('mode') if wanted=='on' else wanted
    if mode!=policy['mode']:return 'platform_suppressed'
    reason,conflicts=inspect_members(executor,policy,now)
    if reason:return reason
    if conflicts:return 'platform_busy'
    if policy.get('stop_conflicts'):
        from .ownership import instant
        for attempt in run.get('platform_clearance',{}).get(policy['id'],{}).values():
            if not attempt.get('confirmed_at'):return 'platform_stop_pending'
            if (now-instant(attempt['confirmed_at'])).total_seconds()<60:return 'platform_settling'
    return None
