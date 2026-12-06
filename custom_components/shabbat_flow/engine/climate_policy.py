"""Pure, unit-aware temperature policy. No device or clock access."""
from math import isfinite
from .compiler import PlanError

DEFAULT_THERMAL = {'direction': 'cool', 'start_delta': 2.0, 'stop_delta': 0.5,
                   'unit': 'C', 'minimum_on': 5, 'minimum_off': 5,
                   'target_source': 'live'}


def validate_thermal(value):
    if not isinstance(value, dict) or set(value) != set(DEFAULT_THERMAL):
        raise PlanError('climate_policy_invalid')
    if value['direction'] not in ('cool', 'auto') or value['unit'] not in ('C', 'F') or value['target_source'] not in ('live', 'frozen'):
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
    if current == 'cool':
        return 'off' if delta <= policy['stop_delta'] else 'cool'
    if current == 'heat':
        return 'off' if delta >= -policy['stop_delta'] else 'heat'
    if delta > policy['start_delta']:
        return 'cool'
    if policy['direction'] == 'auto' and delta < -policy['start_delta']:
        return 'heat'
    return 'off'
