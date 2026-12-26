"""Independent bedroom comfort while home. Uses only frozen plan data."""
from collections import defaultdict

from .compiler import parse_instant, require


def validate_choices(choices, supported):
    require(type(choices) is dict and choices.keys() <= supported.keys()
            and all(type(value) is bool for value in choices.values()), 'invalid_mapping')


def validate_defaults(config):
    defaults = config.get('daytime_defaults', {})
    require(type(defaults) is dict, 'invalid_mapping')
    bedrooms = {p['room'] for p in config['profiles'].values() if p['purpose'] == 'sleeping'}
    require(defaults.keys() <= bedrooms, 'invalid_mapping')
    for room, choices in defaults.items():
        supported = {}
        for load in config['loads'].values():
            if load['owner'] != 'planner':
                continue
            display = load.get('display', {})
            if load['kind'] == 'binary' and display.get('role') == 'fan' and display['room'] == room:
                supported['fans'] = True
            if load['kind'] in ('hvac', 'hvac_power') and room in load.get('climate_rooms', [display.get('room')]):
                supported['hvac'] = True
        validate_choices(choices, supported)


def windows(config, plan, calendar, availability, issues):
    defaults = config.get('daytime_defaults', {})
    overrides = plan.get('daytime_overrides', {})
    require(type(overrides) is dict and overrides.keys() <= calendar['segments'].keys(), 'invalid_mapping')
    for choices in overrides.values():
        require(type(choices) is dict and choices.keys() <= defaults.keys(), 'invalid_mapping')
        for room, selected in choices.items():
            validate_choices(selected, defaults[room])
    result = []
    for sid, segment in calendar['segments'].items():
        for room, base in defaults.items():
            choices = {**base, **overrides.get(sid, {}).get(room, {})}
            if not any(choices.values()):
                continue
            for start, end, state in availability:
                left, right = max(start, segment['sunrise']), min(end, segment['end'])
                if state != 'home' or left >= right:
                    continue
                for use in plan['room_uses']:
                    if (use['room'] == room and use['control'] == 'existing'
                            and parse_instant(use['start'], calendar['zone']) < right
                            and parse_instant(use['end'], calendar['zone']) > left):
                        issues.append({'code': 'room_overlap', 'room': room, 'uses': [use['id'], room]})
                result.append((sid, room, left, right, choices))
    return result


def fan_intervals(start, end, exceptions):
    """A rest Off beats this extra window, without changing ordinary fan rules."""
    for left, right in sorted(exceptions):
        if left >= end:
            break
        if left > start:
            yield start, left
        start = max(start, right)
    if start < end:
        yield start, end


def demands(config, selected, sleep_fans, tracked, excluded):
    if not selected:
        return
    loads = config['loads']
    off = defaultdict(list)
    for physical, start, end, _, _, mode, _ in sleep_fans:
        if mode == 'off':
            off[physical].append((start, end))
    # Reuse the room's validated A/C action, including any weekly conversion.
    # Only timing changes. In particular, there is no bedtime lead or light action.
    targets = defaultdict(dict)
    enabled = {room for _, room, _, _, choices in selected if choices.get('hvac')}
    for profile in config['profiles'].values():
        if profile['purpose'] != 'sleeping' or profile['room'] not in enabled:
            continue
        room = profile['room']
        for gid in profile['groups']:
            group = config['groups'][gid]
            if group['track_only']:
                continue
            for rule in group['rules']:
                action = rule['action']
                if action['type'] not in ('hvac_power', 'hvac') or action.get('state', action.get('mode')) == 'off' or rule['release'] is None:
                    continue
                for lid in rule['targets']:
                    load = loads[lid]
                    if (load['owner'] == 'planner' and not load.get('climate_disabled')
                            and room in load.get('climate_rooms', [load.get('display', {}).get('room')])):
                        if load['physical_id'] in excluded:
                            continue
                        pair = ('hvac', action, rule['release'])
                        require(targets[room].setdefault(lid, pair) == pair, 'event_conflict')
    for lid, load in loads.items():
        display = load.get('display', {})
        if display.get('role') == 'fan' and load['kind'] == 'binary' and load['owner'] == 'planner':
            targets[display['room']][lid] = ('fans', {'type':'state','state':'on'}, {'type':'state','state':'off'})
    for sid, room, start, end, choices in selected:
        for lid, (role, action, release) in targets[room].items():
            physical = loads[lid]['physical_id']
            if not choices.get(role) or physical in excluded:
                continue
            if role == 'fans':
                require(physical not in tracked, 'sleep_fan_conflict')
                require(sum(d['physical_id'] == physical for d in loads.values()) == 1, 'invalid_mapping')
            intervals = fan_intervals(start, end, off[physical]) if role == 'fans' else [(start, end)]
            for left, right in intervals:
                yield physical, {'start': left, 'end': right, 'room': room, 'action': action, 'release': release,
                    'reason': {'kind': 'daytime', 'id': room, 'segment': sid, 'group': room, 'rule': role}}
