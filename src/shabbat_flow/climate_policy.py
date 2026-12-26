"""Pure, unit-aware temperature policy. No device or clock access."""
from math import isfinite
from .compiler import PlanError

DEFAULT_THERMAL = {'direction': 'cool', 'start_delta': 1.5, 'stop_delta': 0.5,
                   'unit': 'C', 'minimum_on': 60, 'minimum_off': 30,
                   'target_source': 'live'}


def validate_thermal(value):
    if not isinstance(value, dict) or set(value) != set(DEFAULT_THERMAL):
        raise PlanError('climate_policy_invalid')
    if value['direction'] not in ('cool', 'heat', 'auto') or value['unit'] not in ('C', 'F') or value['target_source'] not in ('live', 'frozen'):
        raise PlanError('climate_policy_invalid')
    for key in ('start_delta', 'stop_delta'):
        n = value[key]
        if type(n) not in (int, float) or not isfinite(n) or not 0 <= n <= (10 if value['unit'] == 'C' else 18):
            raise PlanError('climate_policy_invalid')
    if not 0 <= value['stop_delta'] < value['start_delta']:
        raise PlanError('climate_policy_invalid')
    if any(type(value[k]) is not int or not 1 <= value[k] <= 60 for k in ('minimum_on', 'minimum_off')):
        raise PlanError('climate_policy_invalid')
    return value


def desired_mode(policy, current, measured, target, unit):
    """Hysteresis; reversal always passes through Off and the off timer."""
    delta = measured - target
    if unit != policy['unit']:
        delta *= 5 / 9 if unit == 'F' else 9 / 5
    if current in ('cool', 'heat') and policy['direction'] not in ('auto', current):
        return 'off'
    if current == 'cool':
        return 'off' if delta <= policy['stop_delta'] else 'cool'
    if current == 'heat':
        return 'off' if delta >= -policy['stop_delta'] else 'heat'
    if policy['direction'] in ('cool', 'auto') and delta > policy['start_delta']:
        return 'cool'
    if policy['direction'] in ('heat', 'auto') and delta < -policy['start_delta']:
        return 'heat'
    return 'off'


def validate_platforms(config):
    """Explicit physical membership; never infer outdoor piping from room labels."""
    groups = config.get('climate_platforms', {})
    if not isinstance(groups, dict) or len(groups) > 40:
        raise PlanError('platform_invalid')
    physical = {l['physical_id']: l for l in config['loads'].values()}
    used = set()
    for key, group in groups.items():
        if not isinstance(key, str) or not key or len(key) > 64 or not isinstance(group, dict):
            raise PlanError('platform_invalid')
        if set(group) != {'name','members','strategy','conflict','threshold_c','fallback','weather'} | (set(group) & {'stop_conflicts'}):
            raise PlanError('platform_invalid')
        if 'stop_conflicts' in group and type(group['stop_conflicts']) is not bool:
            raise PlanError('platform_invalid')
        members = group['members']
        if not isinstance(group['name'], str) or not 1 <= len(group['name'].strip()) <= 100:
            raise PlanError('platform_invalid')
        if not isinstance(members, list) or not 1 <= len(members) <= 100 or any(not isinstance(m, str) for m in members):
            raise PlanError('platform_invalid')
        if len(set(members)) != len(members) or used.intersection(members) or any(m not in physical or physical[m]['kind'] not in ('hvac','hvac_power') for m in members):
            raise PlanError('platform_invalid')
        used.update(members)
        if group['strategy'] not in ('cool','heat','weather') or group['conflict'] not in ('suppress','align') or group['fallback'] not in ('cool','heat'):
            raise PlanError('platform_invalid')
        if type(group['threshold_c']) not in (int,float) or not isfinite(group['threshold_c']) or not -30 <= group['threshold_c'] <= 45:
            raise PlanError('platform_invalid')
        weather = group['weather']
        if weather is not None:
            if not isinstance(weather, dict) or set(weather) != {'temperature','unit','start','end'}:
                raise PlanError('platform_invalid')
            if weather['unit'] not in ('C','F') or type(weather['temperature']) not in (int,float) or not isfinite(weather['temperature']):
                raise PlanError('platform_invalid')
            c = weather['temperature'] if weather['unit']=='C' else (weather['temperature']-32)*5/9
            if not -60 <= c <= 60 or any(not isinstance(weather[k], str) or not 1 <= len(weather[k]) <= 64 for k in ('start','end')):
                raise PlanError('platform_invalid')
    return groups


def resolve_platform(group, snapshot):
    mode, basis = group['strategy'], 'fixed'
    if mode == 'weather':
        weather = group['weather']
        if weather is None or weather['start'] != snapshot['preparation_start'] or weather['end'] != snapshot['end']:
            mode, basis = group['fallback'], 'fallback'
        else:
            temperature = weather['temperature'] if weather['unit']=='C' else (weather['temperature']-32)*5/9
            mode, basis = ('heat' if temperature <= group['threshold_c'] else 'cool'), 'weather'
    return {'name':group['name'], 'mode':mode, 'basis':basis, 'conflict':group['conflict'],
            **({'stop_conflicts':group['stop_conflicts']} if 'stop_conflicts' in group else {})}


def platform_desired_mode(device, current, **values):
    """Align changes demand direction, never converts opposite thermal demand to On."""
    policy = device['thermal']; platform = device.get('platform')
    if not platform:
        return desired_mode(policy, current, **values)
    selected = platform['mode']
    if platform['conflict'] == 'align':
        return desired_mode({**policy, 'direction':selected}, current, **values)
    result = desired_mode(policy, current, **values)
    return result if result in ('off',selected) else 'off'


def validate_climate_defaults(value):
    if value is None:
        return None
    if not isinstance(value, dict) or set(value)-{'systems','stop_conflicts'} != {'scope', 'direction', 'conflict'}:
        raise PlanError('climate_defaults_invalid')
    if 'stop_conflicts' in value and type(value['stop_conflicts']) is not bool:
        raise PlanError('climate_defaults_invalid')
    if value['scope'] not in ('one_system', 'per_plan', 'groups') or value['direction'] not in ('cool', 'heat', 'auto') or value['conflict'] not in ('align', 'suppress'):
        raise PlanError('climate_defaults_invalid')
    if value['scope'] == 'one_system' and value['direction'] == 'auto':
        raise PlanError('climate_defaults_invalid')
    systems = value.get('systems', {})
    if value['scope'] == 'groups':
        if not isinstance(systems, dict) or len(systems) > 40:
            raise PlanError('climate_defaults_invalid')
        used = set()
        for key, group in systems.items():
            if (not isinstance(key, str) or not 1 <= len(key) <= 64 or not isinstance(group, dict)
                    or set(group) != {'name', 'members'} or not isinstance(group['name'], str)
                    or not 1 <= len(group['name'].strip()) <= 100 or not isinstance(group['members'], list)
                    or not 1 <= len(group['members']) <= 100
                    or any(not isinstance(m, str) or not 1 <= len(m) <= 100 for m in group['members'])):
                raise PlanError('climate_defaults_invalid')
            members = set(group['members'])
            if len(members) != len(group['members']) or used.intersection(members):
                raise PlanError('climate_defaults_invalid')
            used.update(members)
        if systems and value['direction'] == 'auto':
            raise PlanError('climate_defaults_invalid')
    elif systems:
        raise PlanError('climate_defaults_invalid')
    return value


def apply_climate_defaults(config, value):
    """Return an independent config snapshot. Never alter timing or device intent."""
    from copy import deepcopy
    result = deepcopy(config)
    validate_climate_defaults(value)
    if value is None:
        return result
    result['climate_defaults'] = deepcopy(value)
    members = set()
    for load in result['loads'].values():
        if load['kind'] not in ('hvac', 'hvac_power'):
            continue
        members.add(load['physical_id'])
        for key in ('thermal', 'thermal_preset'):
            if key in load:
                load[key]['direction'] = value['direction']
    if value['scope'] == 'one_system' and members:
        result['climate_platforms'] = {'whole_home': {
            'name': 'Whole-home A/C system', 'members': sorted(members),
            'strategy': value['direction'], 'conflict': value['conflict'],
            'threshold_c':20, 'fallback':value['direction'], 'weather':None}}
    if value['scope'] == 'groups':
        result['climate_platforms'] = {key: {
            **deepcopy(group), 'strategy': value['direction'], 'conflict': value['conflict'],
            'threshold_c':20, 'fallback':value['direction'], 'weather':None}
            for key, group in value.get('systems', {}).items()}
    if value['scope'] in ('one_system','groups') and 'stop_conflicts' in value:
        for group in result.get('climate_platforms', {}).values():
            group['stop_conflicts'] = value['stop_conflicts']
    return result
