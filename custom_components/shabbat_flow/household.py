"""Live HA inventory and explicitly reviewed household intent; no actuators."""
from copy import deepcopy
from datetime import timedelta, datetime, timezone
from hashlib import sha256
import json
import math
from homeassistant.components.climate import ClimateEntityFeature
from homeassistant.helpers import area_registry as ar, floor_registry as fr, label_registry as lr
from homeassistant.helpers import device_registry as dr, entity_registry as er
from .engine.compiler import PlanError, require
from .engine.schedule import validate_configuration, validate_rest_defaults
from .engine.planning import validate_calendar
from .engine.climate_advice import period_defaults
from .engine.climate_policy import DEFAULT_THERMAL, validate_thermal, apply_climate_defaults

ROLES = ('main_lights', 'night_lights', 'hvac', 'fans')
DOMAINS = ('light', 'switch', 'climate', 'binary_sensor', 'sensor', 'automation', 'fan')


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def strings(value):
    return [v for v in value if isinstance(v, str) and len(v) <= 100][:40] if isinstance(value, (list, tuple)) else []


def planning_areas(rooms):
    return [{'id':aid,'name':r['planning_name'],'floor_id':None,'icon':None,'labels':[],'planning_only':True} for aid,r in rooms.items() if isinstance(aid,str) and isinstance(r,dict) and aid.startswith('planning_') and isinstance(r.get('planning_name'),str) and r.get('planning_name')]


def inventory(hass):
    areas = [{'id': a.id, 'name': a.name, 'floor_id': a.floor_id, 'icon': getattr(a, 'icon', None), 'labels': sorted(a.labels)} for a in ar.async_get(hass).async_list_areas()]
    areas += planning_areas(hass.data.get('shabbat_flow',{}).get('household',{}).get('rooms',{}))
    floors = [{'id': f.floor_id, 'name': f.name} for f in fr.async_get(hass).async_list_floors()]
    device_registry = dr.async_get(hass)
    devices = {}
    entities = []
    for e in er.async_get(hass).entities.values():
        domain = e.entity_id.split('.')[0]
        if domain not in DOMAINS:
            continue
        state = hass.states.get(e.entity_id)
        attrs = state.attributes if state else {}
        # Read only relevant sensor classes; never expose a sensor's state or arbitrary attributes.
        if domain in ('binary_sensor', 'sensor') and attrs.get('device_class') not in ('occupancy', 'motion', 'presence', 'temperature'):
            continue
        device = device_registry.async_get(e.device_id) if e.device_id else None
        if device:
            devices[device.id] = device
        caps = {}
        if domain == 'climate':
            caps = {'modes': [m for m in strings(attrs.get('hvac_modes')) if m in ('off', 'heat', 'cool')],
                    'fan_modes': strings(attrs.get('fan_modes')),
                    'min_temperature': attrs.get('min_temp') if finite(attrs.get('min_temp')) else None,
                    'max_temperature': attrs.get('max_temp') if finite(attrs.get('max_temp')) else None,
                    'unit': {'°C': 'C', '°F': 'F'}.get(hass.config.units.temperature_unit)}
        entities.append({'id': e.id, 'entity_id': e.entity_id, 'name': e.name or attrs.get('friendly_name') or e.original_name or e.entity_id,
                         'icon': e.icon or attrs.get('icon') or e.original_icon,
                         'domain': domain, 'device_id': e.device_id, 'labels': sorted(e.labels),
                         'device_labels': sorted(device.labels) if device else [],
                         'area_id': e.area_id or (device.area_id if device else None),
                         'area_source': 'entity' if e.area_id else ('device' if device and device.area_id else 'unassigned'),
                         'disabled': e.disabled_by is not None,
                         'available': bool(state and state.state not in ('unknown', 'unavailable') and e.disabled_by is None),
                         'capabilities': caps,
                         'power_support': {'turn_on': bool((attrs.get('supported_features', 0) if isinstance(attrs.get('supported_features', 0), int) and not isinstance(attrs.get('supported_features', 0), bool) else 0) & ClimateEntityFeature.TURN_ON),
                                           'turn_off': bool((attrs.get('supported_features', 0) if isinstance(attrs.get('supported_features', 0), int) and not isinstance(attrs.get('supported_features', 0), bool) else 0) & ClimateEntityFeature.TURN_OFF)} if domain == 'climate' else None,
                         'current': {'mode': state.state if state else None,
                                     'temperature': attrs.get('temperature') if finite(attrs.get('temperature')) else None,
                                     'fan_mode': attrs.get('fan_mode') if attrs.get('fan_mode') in caps.get('fan_modes', []) else None,
                                     'observed_at': datetime.now(timezone.utc).isoformat()} if domain == 'climate' else None})
    used_devices = {e['device_id'] for e in entities}
    result = {'labels': sorted([{'id': l.label_id, 'name': l.name} for l in lr.async_get(hass).async_list_labels()], key=lambda v: v['id']), 'floors': sorted(floors, key=lambda v: v['id']), 'areas': sorted(areas, key=lambda v: v['id']),
              'devices': sorted([{'id': d.id, 'name': d.name_by_user or d.name or d.id, 'area_id': d.area_id, 'labels': sorted(d.labels)}
                                 for d in devices.values() if d.id in used_devices], key=lambda v: v['id']),
              'entities': sorted(entities, key=lambda v: v['id']), 'timezone': hass.config.time_zone}
    # Availability is live telemetry; renames/moves/capability changes affect the structural revision.
    result['revision'] = digest({**result, 'areas': [{k:v for k,v in a.items() if k!='icon'} for a in result['areas']], 'entities': [{k: v for k, v in e.items() if k not in ('available', 'current', 'icon')} for e in result['entities']]})
    return result


def empty_settings():
    return {'schema_version': 1, 'revision': 0, 'rooms': {}, 'bindings': {}}


def ready(room):
    return room.get('enabled', False) and room.get('setup', {}).get('status', 'ready') == 'ready'


def migrate_settings(saved):
    result = deepcopy(saved)
    require(result.get('schema_version') in (1, 2), 'invalid_mapping')
    if result['schema_version'] == 1:
        for room in result['rooms'].values():
            has_lights = bool(room['roles']['main_lights'] or room['roles']['night_lights'])
            has_hvac = bool(room['roles']['hvac'] and room['hvac']['mode'] != 'none')
            schedulable = has_lights or has_hvac or bool(room['roles'].get('fans')) or bool(room['shared_areas'])
            room['setup'] = {'status': 'ready' if room['enabled'] and schedulable else 'draft',
                             'service': not bool(room['purposes']), 'home': False,
                             'bathroom_timing': {a: 'use_window' for a in room['shared_areas']}}
        # A selected-but-unconfigured shared area cannot make a dependent room ready.
        for room in result['rooms'].values():
            if any(not ready(result['rooms'].get(a, {})) for a in room['shared_areas']):
                room['setup']['status'] = 'draft'
        result['schema_version'] = 2
    for room in result['rooms'].values():
        room['roles'].setdefault('fans', [])
    result['label_filters'] = {**empty_label_filters(), **result.get('label_filters', {})}
    result.setdefault('post_shutoff', False)
    return result


LABEL_ROLES = ('bathroom', 'main_lights', 'night_lights', 'bedroom', 'common_area', 'bathroom_area', 'hallway_area', 'fans')


def empty_label_filters():
    return dict.fromkeys(LABEL_ROLES, None)


def validate_label_filters(value, inv, previous):
    require(type(value) is dict and set(LABEL_ROLES) - {'bathroom_area', 'hallway_area', 'fans'} <= set(value) <= set(LABEL_ROLES), 'invalid_mapping')
    value = {**empty_label_filters(), **previous, **value}
    known = {label['id'] for label in inv.get('labels', [])}
    for role, label_id in value.items():
        require(label_id is None or isinstance(label_id, str) and 0 < len(label_id) <= 100
                and (label_id in known or label_id == previous.get(role)), 'invalid_mapping')
    return deepcopy(value)


def binding(entity):
    return {k: entity[k] for k in ('area_id', 'domain', 'capabilities')}


def issues(settings, inv):
    entities = {e['id']: e for e in inv['entities']}
    areas = {a['id'] for a in inv['areas']} | {a['id'] for a in planning_areas(settings['rooms'])}
    result = []
    for area_id, room in settings['rooms'].items():
        if not ready(room):
            continue
        if area_id not in areas:
            result.append({'code': 'missing_area', 'id': area_id})
        for shared in room['shared_areas']:
            if shared not in areas or not ready(settings['rooms'].get(shared, {})):
                result.append({'code': 'missing_shared', 'id': shared})
        for ids in room['roles'].values():
            for rid in ids:
                e = entities.get(rid)
                code = ('missing_entity' if not e else 'disabled_entity' if e['disabled'] else
                        'binding_changed' if binding(e) != settings['bindings'].get(rid) else
                        'unavailable_entity' if not e['available'] else None)
                if code:
                    result.append({'code': code, 'id': e['entity_id'] if e else rid})
    return sorted(result, key=lambda v: (v['code'], v['id']))


def daytime_options(room):
    if 'sleeping' not in room['purposes']:
        return {}
    options = {}
    if room['roles']['hvac'] or (room.get('climate_source') and room['hvac']['mode'] != 'none'):
        options['hvac'] = False
    if room['roles'].get('fans'):
        options['fans'] = False
    return options


def validate_settings(rooms, inv):
    require(type(rooms) is dict and len(rooms) <= 200)
    areas = {a['id'] for a in inv['areas']} | {a['id'] for a in planning_areas(rooms)}
    entities = {e['id']: e for e in inv['entities']}
    mapped = set()
    bindings = {}
    enabled = 0
    for aid, room in rooms.items():
        require(isinstance(aid, str) and len(aid) <= 100 and type(room) is dict)
        require(set(room) == {'enabled', 'purposes', 'roles', 'shared_areas', 'hvac'} | ({'setup'} if 'setup' in room else set()) | ({'climate_source'} if 'climate_source' in room else set()) | ({'planning_name'} if 'planning_name' in room else set()))
        if 'planning_name' in room:
            require(aid.startswith('planning_') and isinstance(room['planning_name'],str) and 0 < len(room['planning_name'].strip()) <= 100 and not any(a['id']==aid and not a.get('planning_only') for a in inv['areas']), 'climate_zone_invalid')
        source = room.get('climate_source')
        require(source is None or isinstance(source, str) and source != aid and source in rooms and (not ready(room) or ready(rooms[source])) and not rooms[source].get('climate_source') and bool(rooms[source]['roles']['hvac']) and not room['roles']['hvac'], 'climate_zone_invalid')
        setup = room.get('setup')
        if setup is not None:
            require(type(setup) is dict and set(setup) == {'status', 'service', 'home', 'bathroom_timing'} | ({'lighting'} if 'lighting' in setup else set()) | ({'phases'} if 'phases' in setup else set()) | ({'area_type'} if 'area_type' in setup else set()) | ({'rest_defaults'} if 'rest_defaults' in setup else set()) | (set(setup) & {'daylight_suitability', 'sleep_fan_defaults', 'daytime_defaults', 'shabbat_overnight'}))
            require(setup.get('daylight_suitability','unknown') in ('unknown','suitable','unsuitable'))
            if 'rest_defaults' in setup: validate_rest_defaults(setup['rest_defaults'])
            require(setup.get('area_type', 'legacy') in ('legacy', 'room', 'common', 'bathroom', 'hallway'))
            require('area_type' not in setup or setup['area_type'] == 'legacy' or setup['service'] == (setup['area_type'] != 'room'))
            phase = room_phases(room)
            require(type(phase) is dict and set(phase) == {'night', 'night_start', 'night_end', 'morning', 'morning_start', 'evening_main', 'evening_meal', 'daytime_meal', 'constant_main', 'night_main_off', 'morning_end', 'night_release', 'evening_hvac', 'daytime_hvac', 'recreation_hvac'})
            require(phase['night'] in ('none', 'after_use', 'home', 'entertaining'))
            for key in ('morning', 'evening_main', 'evening_meal', 'daytime_meal', 'constant_main', 'night_main_off', 'recreation_hvac'): require(type(phase[key]) is bool)
            for key, low, high in [('night_start', 0, 720), ('night_end', -180, 360), ('morning_start', 0, 360)]: require(type(phase[key]) is int and low <= phase[key] <= high)
            require(phase['night_release'] in ('planner', 'existing'))
            require(phase['night_release']!='existing' or phase['night'] in ('home','entertaining'), 'phase_external_mode')
            for key in ('evening_hvac','daytime_hvac'): require(phase[key] is None or type(phase[key]) is bool)
            require(phase['morning_end'] is None or type(phase['morning_end']) is int and 0 <= phase['morning_end'] <= 720)
            require(not phase['morning'] or phase['morning_end'] is None or phase['morning_end'] > phase['morning_start'], 'phase_morning_bounds')
            require(not phase['constant_main'] or not (phase['morning'] or phase['evening_main'] or 'sleeping' in room['purposes'] or bathroom_policy(room)['night_enabled']), 'phase_constant_conflict')
            policy = bathroom_policy(room)
            require(type(policy) is dict and set(policy) == {'mode', 'off_after_sunrise', 'on_before_sunset', 'night_enabled', 'night_after_candles', 'morning_after_sunrise'})
            require(policy['mode'] in ('always', 'daylight') and type(policy['night_enabled']) is bool)
            for key, maximum in [('off_after_sunrise', 360), ('on_before_sunset', 360), ('night_after_candles', 720), ('morning_after_sunrise', 180)]:
                require(type(policy[key]) is int and 0 <= policy[key] <= maximum)
            require(setup['status'] in ('draft', 'ready') and type(setup['service']) is bool and type(setup['home']) is bool)
            require(type(setup['bathroom_timing']) is dict and len(setup['bathroom_timing']) <= 20)
            require(all(isinstance(k, str) and len(k) <= 100 and v in ('use_window', 'whole_observance') for k,v in setup['bathroom_timing'].items()))
        require(type(room['enabled']) is bool)
        require(type(room['purposes']) is list and len(room['purposes']) == len(set(room['purposes']))
                and all(p in ('sleeping', 'recreation') for p in room['purposes']))
        if setup and 'shabbat_overnight' in setup:
            require('sleeping' in room['purposes'] and setup['shabbat_overnight'] in ('early', 'standard', 'late'),
                    'invalid_mapping')
        require(type(room['shared_areas']) is list and len(room['shared_areas']) <= 20
                and all(isinstance(a, str) for a in room['shared_areas']))
        require(type(room['roles']) is dict and set(room['roles']) in (set(ROLES), set(ROLES) - {'fans'}))
        if setup and 'sleep_fan_defaults' in setup:
            defaults = setup['sleep_fan_defaults']
            assigned = room['roles'].get('fans', [])
            require(type(defaults) is dict and type(assigned) is list and 'sleeping' in room['purposes']
                    and all(rid in assigned and mode in ('on', 'off') for rid, mode in defaults.items()),
                    'invalid_mapping')
        hvac = room['hvac']
        require(type(hvac) is dict and set(hvac) == {'mode', 'temperature', 'fan_mode', 'lead_minutes'} | ({'thermal'} if 'thermal' in hvac else set()))
        require(hvac['mode'] in ('none', 'preserve', 'temperature', 'profile', 'heat', 'cool'))
        if 'thermal' in hvac: validate_thermal(hvac['thermal'])
        require(hvac['temperature'] is None or finite(hvac['temperature']))
        require(hvac['fan_mode'] is None or isinstance(hvac['fan_mode'], str) and len(hvac['fan_mode']) <= 100)
        require(type(hvac['lead_minutes']) is int and 0 <= hvac['lead_minutes'] <= 180)
        if setup and 'daytime_defaults' in setup:
            from .engine.daytime import validate_choices
            validate_choices(setup['daytime_defaults'], daytime_options(room))
        if room['enabled']:
            enabled += 1
            require(aid in areas, 'invalid_mapping')
            if ready(room):
                phase = room_phases(room)
                require(phase['night'] == 'none' or bool(room['roles']['night_lights']), 'phase_needs_lights')
                require(not (phase['morning'] or phase['evening_main'] or phase['constant_main']) or bool(room['roles']['main_lights']), 'phase_needs_lights')
                require(phase['night'] != 'after_use' or 'recreation' in room['purposes'] or phase['evening_meal'], 'phase_needs_recreation')
                require(not ((phase['night'] != 'none' or phase['morning']) and bathroom_policy(room)['night_enabled']), 'phase_bathroom_conflict')
                require(not bathroom_policy(room)['night_enabled'] or bool(room['roles']['main_lights'] and room['roles']['night_lights']), 'bathroom_night_needs_lights')
                require(hvac['mode'] != 'profile', 'hvac_profile_required')
                require(hvac['mode'] == 'none' or bool(room['roles']['hvac'] or source), 'needs_hvac_device')
                require(hvac['mode'] == 'none' or bool(room['purposes']) or meal_binding(room,'evening',True) or meal_binding(room,'daytime',True), 'needs_hvac_use')
                require(all(a != aid and a in areas and ready(rooms.get(a, {})) for a in room['shared_areas']), 'missing_shared')
                if setup:
                    require(bool(room['purposes']) or setup['service'], 'needs_purpose')
                    require(bool(room['roles']['main_lights'] or room['roles']['night_lights'] or room['roles'].get('fans') or room['shared_areas']) or bool((room['roles']['hvac'] or source) and hvac['mode'] != 'none'), 'needs_roles')
                    require(not is_bathroom(room) or bool(room['roles']['main_lights'] or room['roles']['night_lights']), 'needs_roles')
                    require(not setup['home'] or setup['service'], 'invalid_mapping')
                    require(not is_bathroom(room) or not room['shared_areas'], 'invalid_mapping')
                    require(all(not rooms[a]['shared_areas'] for a in room['shared_areas']), 'invalid_mapping')
                    require(all(rooms[a]['roles']['main_lights'] or rooms[a]['roles']['night_lights'] for a in room['shared_areas']), 'missing_shared')
        for role, ids in room['roles'].items():
            require(type(ids) is list and len(ids) <= 100 and all(isinstance(i, str) and len(i) <= 100 for i in ids))
            require(len(ids) == len(set(ids)))
            if not ready(room):
                continue
            for rid in ids:
                e = entities.get(rid)
                require(e is not None and not e['disabled'], 'invalid_mapping')
                require(e['domain'] in (('climate',) if role == 'hvac' else ('fan', 'switch') if role == 'fans' else ('light', 'switch')), 'invalid_mapping')
                # A load has one assigned room/role; shared dependencies reuse that assignment.
                require(rid not in mapped, 'invalid_mapping'); mapped.add(rid)
                bindings[rid] = binding(e)
                if role == 'hvac' and hvac['mode'] not in ('none', 'preserve', 'temperature'):
                    c = e['capabilities']
                    require(hvac['mode'] in c['modes'] and 'off' in c['modes'] and hvac['fan_mode'] in c['fan_modes'], 'invalid_mapping')
                    require(finite(hvac['temperature']) and finite(c['min_temperature']) and finite(c['max_temperature'])
                            and c['min_temperature'] <= hvac['temperature'] <= c['max_temperature'] and c['unit'] in ('C', 'F'), 'invalid_mapping')
    require(enabled <= 40 and len(mapped) <= 100, 'invalid_mapping')
    return bindings


def room_phases(room):
    setup = room.get('setup', {})
    hall = setup.get('area_type') == 'hallway' and bool(room.get('roles', {}).get('night_lights')) and not setup.get('home') and not setup.get('lighting', {}).get('night_enabled')
    return {'night_main_off':False, 'constant_main':False, 'morning_end':None, 'night_release':'planner', 'evening_hvac':None, 'daytime_hvac':None, 'recreation_hvac':True,
        **room.get('setup', {}).get('phases', {'night': 'home' if hall else 'after_use' if 'recreation' in room.get('purposes', []) and room.get('roles', {}).get('night_lights') else 'none',
        'night_start':0 if hall else 360, 'night_end':0 if hall else -60, 'morning':False, 'morning_start':120, 'evening_main':False, 'evening_meal':False, 'daytime_meal':False})}


def meal_binding(room, kind, hvac=False):
    p=room_phases(room)
    return p[kind+'_meal'] if not hvac or p[kind+'_hvac'] is None else p[kind+'_hvac']


def is_bathroom(room):
    setup = room.get('setup', {})
    return setup.get('area_type', 'legacy') == 'bathroom' or (setup.get('area_type', 'legacy') == 'legacy' and setup.get('service', False))


def bathroom_policy(room):
    return room.get('setup', {}).get('lighting', {'mode': 'always', 'off_after_sunrise': 180,
        'on_before_sunset': 120, 'night_enabled': False, 'night_after_candles': 360, 'morning_after_sunrise': 0})


def bathroom_windows(room, calendar):
    """Allowed light intervals, resolved once from a dated calendar snapshot."""
    policy = bathroom_policy(room)
    windows = {role: [(calendar['preparation_start'], calendar['end'])] for role in ('main_lights', 'night_lights')}
    warnings = []
    def subtract(role, left, right):
        if left >= right: return
        result = []
        for a, b in windows[role]:
            if right <= a or left >= b: result.append((a, b)); continue
            if a < left: result.append((a, left))
            if right < b: result.append((right, b))
        windows[role] = result
    for seg in calendar['segments'].values():
        lo, hi = (calendar['preparation_start'] if seg['start'] == calendar['start'] else seg['start']), seg['end']
        if policy['night_enabled']:
            night = max(lo, seg['candle_lighting'] + timedelta(minutes=policy['night_after_candles']))
            morning = min(hi, seg['sunrise'] + timedelta(minutes=policy['morning_after_sunrise']))
            if night < morning:
                subtract('main_lights', night, morning)
                subtract('night_lights', lo, night)
                subtract('night_lights', morning, hi)
            else: warnings.append('bathroom_night_fallback')
        if policy['mode'] == 'daylight':
            left = seg['sunrise'] + timedelta(minutes=policy['off_after_sunrise'])
            right = seg.get('sunset')
            right = right - timedelta(minutes=policy['on_before_sunset']) if right else None
            if right is not None and lo <= left < right <= hi:
                for role in windows: subtract(role, left, right)
            else: warnings.append('bathroom_daylight_fallback')
    return {role: [{'start': a.astimezone(calendar['zone']).isoformat(), 'end': b.astimezone(calendar['zone']).isoformat()} for a, b in values] for role, values in windows.items()}, sorted(set(warnings))


def internal_id(prefix, value):
    return prefix + sha256(value.encode()).hexdigest()[:20]


def workspace(settings, inv, snapshot):
    """Create a separate planner snapshot; never mutate stored household intent."""
    require(not issues(settings, inv), 'invalid_mapping')
    calendar = validate_calendar(snapshot)
    entities = {e['id']: e for e in inv['entities']}
    areas = {a['id']: a for a in [*inv['areas'],*planning_areas(settings['rooms'])]}
    config = {'lighting_handoff': True, 'nap_nightlights': True, 'post_shutoff': settings.get('post_shutoff', False), 'schema_version': 2, 'rooms': {}, 'loads': {}, 'groups': {}, 'profiles': {}}
    label = lambda text: {'en': text[:100], 'he': text[:100]}
    rooms = {a: r for a, r in settings['rooms'].items() if ready(r)}

    def climate_owner(aid):
        return rooms[aid].get('climate_source') or aid

    def climate_settings(aid):
        return rooms[climate_owner(aid)]['hvac']

    def targets(aid, role):
        if role == 'hvac':
            if rooms[aid]['hvac']['mode'] == 'none' and rooms[aid].get('climate_source'): return []
            aid = climate_owner(aid)
        result = []
        for rid in rooms[aid]['roles'].get(role, []):
            e = entities[rid]
            lid = internal_id('load_', rid)
            power_only = role == 'hvac' and rooms[aid]['hvac']['mode'] in ('none', 'preserve', 'temperature')
            config['loads'][lid] = {'label': label(e['name']), 'physical_id': lid, 'owner': 'planner',
                                    'kind': 'hvac_power' if power_only else 'hvac' if role == 'hvac' else 'binary', 'capabilities': e['capabilities'] if role == 'hvac' and not power_only else {}}
            config['loads'][lid]['display'] = {'room': internal_id('room_', aid), 'area_type': rooms[aid].get('setup', {}).get('area_type', 'legacy'), 'role': 'fan' if role == 'fans' else role}
            if role == 'fans':
                # Earlier snapshots only inherited these defaults overnight.
                config['nap_sleep_fans'] = True
                mode = rooms[aid].get('setup', {}).get('sleep_fan_defaults', {}).get(rid)
                if mode:
                    config['loads'][lid]['sleep_fan_default'] = mode
            if role == 'hvac':
                config['loads'][lid]['climate_rooms'] = [internal_id('room_', a) for a in rooms if climate_owner(a)==aid]
                if rooms[aid]['hvac']['mode'] == 'none': config['loads'][lid]['climate_disabled'] = True
            if role == 'hvac' and rooms[aid]['hvac']['mode'] == 'temperature':
                config['loads'][lid]['thermal'] = deepcopy(rooms[aid]['hvac'].get('thermal', DEFAULT_THERMAL))
            result.append(lid)
        return result

    overnight_profiles = []
    for aid, room in sorted(rooms.items()):
        room_id = internal_id('room_', aid)
        config['rooms'][room_id] = label(areas[aid]['name'])
        if options := daytime_options(room):
            config.setdefault('daytime_defaults', {})[room_id] = {**options, **room.get('setup', {}).get('daytime_defaults', {})}
        targets(aid, 'main_lights'); targets(aid, 'night_lights')  # Mapped lights remain visible even without timing.
        targets(aid, 'fans')  # Snapshot assignments and defaults for dated sleep choices.
        phase = room_phases(room)
        for purpose in room['purposes']:
            gid = internal_id('group_', aid + purpose)
            rules = []
            def rule(ids, start, end, action, release):
                if ids:
                    rules.append({'id': 'rule_' + str(len(rules)), 'targets': sorted(set(ids)), 'start': start,
                                  'end': end, 'action': action, 'release': release})
            start = {'anchor': 'use_start', 'offset_minutes': 0}
            end = {'anchor': 'use_end', 'offset_minutes': 0}
            on, off = {'type': 'state', 'state': 'on'}, {'type': 'state', 'state': 'off'}
            main = targets(aid, 'main_lights')
            rule(main, start, None if purpose == 'sleeping' else end, off if purpose == 'sleeping' else on, None if purpose == 'sleeping' else off)
            night = targets(aid, 'night_lights')
            for shared in room['shared_areas']:
                allowed, warnings = bathroom_windows(rooms[shared], calendar)
                for role in ('main_lights', 'night_lights'):
                    ids = targets(shared, role)
                    if not ids: continue
                    whole = room.get('setup', {}).get('bathroom_timing', {}).get(shared) == 'whole_observance'
                    rule(ids, {'at': snapshot['start']} if whole else start,
                         {'at': snapshot['end']} if whole else end, on, off)
                    rules[-1].update(active_windows=allowed[role], warnings=warnings)
            if purpose == 'recreation' and phase['night'] == 'after_use':
                rule(night, end, {'anchor': 'sunrise', 'offset_minutes': phase['night_end']}, on, off)
                if night: rules[-1]['skip_empty'] = True
            elif phase['night'] not in ('home','entertaining'):
                rule(night, start, end, on, off)
            for lid in (targets(aid, 'hvac') if purpose != 'recreation' or phase['recreation_hvac'] else []):
                h = climate_settings(aid); c = config['loads'][lid]['capabilities']
                power_only = h['mode'] in ('none', 'preserve', 'temperature')
                rule([lid], {'anchor': 'use_start', 'offset_minutes': -h['lead_minutes'], 'not_before': 'preparation_start'}, end,
                     {'type': 'hvac_power', 'state': 'on'} if power_only else
                     {'type': 'hvac', 'mode': h['mode'], 'temperature': h['temperature'], 'unit': c['unit'], 'fan_mode': h['fan_mode']},
                     {'type': 'hvac_power', 'state': 'off'} if power_only else {'type': 'hvac', 'mode': 'off'})
            config['groups'][gid] = {'label': label(areas[aid]['name']), 'track_only': False, 'rules': rules}
            variants = [('early', 240, 60, 'Early', 'מוקדם'), ('standard', 360, 120, 'Standard', 'רגיל'), ('late', 480, 180, 'Late', 'מאוחר')] if purpose == 'sleeping' else [('evening', 0, 360, 'Evening', 'ערב'), ('late_evening', 0, 420, 'Late evening', 'ערב מאוחר')]
            for name, delay, duration, en, he in variants:
                window = {'start': {'anchor': 'candle_lighting', 'offset_minutes': delay},
                          'end': {'anchor': 'sunrise' if purpose == 'sleeping' else 'candle_lighting', 'offset_minutes': duration}}
                pid = internal_id('profile_', aid + purpose + name)
                config['profiles'][pid] = {'label': {'en': en, 'he': he}, 'room': room_id,
                    'purpose': purpose, 'groups': [gid], 'window': window}
                if purpose == 'sleeping':
                    config['profiles'][pid]['rest_defaults'] = deepcopy(room.get('setup', {}).get('rest_defaults', {'nap_after_sunrise':480,'nap_duration':120,'lead_minutes':room['hvac']['lead_minutes'],'late_wake_after_sunrise':240}))
                    if room.get('setup', {}).get('shabbat_overnight') == name:
                        overnight_profiles.append(pid)
            if purpose == 'recreation':
                # Daytime is independent of the evening selection. Preserve the
                # room's main/HVAC/bathroom policies, excluding its night handoff.
                daytime = internal_id('daytime_', aid)
                daytime_rules = []
                for original in rules:
                    selected = [t for t in original['targets'] if t not in night]
                    if selected:
                        daytime_rules.append({**deepcopy(original), 'targets': selected})
                config['groups'][daytime] = {'label': label(areas[aid]['name']), 'track_only': False, 'rules': daytime_rules}
                for name, offset, en, he in [('morning',120,'Morning','בוקר'), ('late_morning',240,'Late morning','בוקר מאוחר'), ('all_day',0,'All day','כל היום')]:
                    config['profiles'][internal_id('profile_', aid + 'daytime' + name)] = {
                        'label': {'en':en,'he':he}, 'room':room_id, 'purpose':'other', 'groups':[daytime],
                        'window': {'start':{'anchor':'sunrise','offset_minutes':offset}, 'end':{'anchor':'end','offset_minutes':0}}}
        if room.get('setup', {}).get('home') and phase['night'] == 'none' and not phase['morning'] and not phase['constant_main']:
            allowed, warnings = bathroom_windows(room, calendar)
            home_rules = []
            for role in ('main_lights', 'night_lights'):
                ids = targets(aid, role)
                if ids:
                    home_rules.append({'id': role, 'targets': sorted(set(ids)),
                        'start': {'anchor': 'use_start', 'offset_minutes': 0},
                        'end': {'anchor': 'use_end', 'offset_minutes': 0},
                        'action': {'type': 'state', 'state': 'on'}, 'release': {'type': 'state', 'state': 'off'},
                        'active_windows': allowed[role], 'warnings': warnings})
            require(bool(home_rules), 'needs_roles')
            config['groups'][internal_id('home_', aid)] = {
                'label': label(areas[aid]['name']), 'track_only': False, 'activation': 'home', 'rules': home_rules}
        if phase['constant_main']:
            ids=targets(aid,'main_lights')
            if ids: config['groups'][internal_id('constant_',aid)]={'label':label(areas[aid]['name']),'track_only':False,'activation':'home','rules':[
                {'id':'always_main','targets':ids,'start':{'anchor':'use_start','offset_minutes':0},'end':{'anchor':'use_end','offset_minutes':0},'action':{'type':'state','state':'on'},'release':{'type':'state','state':'off'}}]}
        if phase['night']=='entertaining' or (phase['night']=='home' and (phase['night_release']=='existing' or phase['night_main_off'])):
            start={'anchor':'entertaining_end','offset_minutes':0} if phase['night']=='entertaining' else {'anchor':'candle_lighting','offset_minutes':phase['night_start']}
            end={'anchor':'sunrise','offset_minutes':phase['night_end']}
            dynamic=[]
            ids=targets(aid,'night_lights')
            if ids: dynamic.append({'id':'night','targets':ids,'start':start,'end':end if phase['night_release']=='planner' else None,
                'action':{'type':'state','state':'on'},'release':{'type':'state','state':'off'} if phase['night_release']=='planner' else None,
                'skip_empty':True,'warnings':['external_night_release'] if phase['night_release']=='existing' else [],
                **({'external_release':True} if phase['night_release']=='existing' else {})})
            ids=targets(aid,'main_lights')
            if ids and (phase['night']=='entertaining' or phase['night_main_off']) and not phase['constant_main']:
                dynamic.append({'id':'evening_main','targets':ids,'start':{'anchor':'use_start','offset_minutes':0} if phase['evening_main'] else start,
                    'end':start if phase['evening_main'] else None,'action':{'type':'state','state':'on' if phase['evening_main'] else 'off'},
                    'release':{'type':'state','state':'off'} if phase['evening_main'] else None,'skip_empty':True})
            if dynamic: config['groups'][internal_id('circulation_',aid)]={'label':label(areas[aid]['name']),'track_only':False,'activation':'home','rules':dynamic}
        # Home-driven phases are clipped to explicit availability before union.
        if phase['night'] == 'home' or phase['morning']:
            phase_rules = []
            for role in ('main_lights', 'night_lights'):
                ids = targets(aid, role)
                if not ids: continue
                if role=='night_lights' and phase['night_release']=='existing': continue
                intervals, notices = [], []
                for seg in calendar['segments'].values():
                    lo = calendar['preparation_start'] if seg['start'] == calendar['start'] else seg['start']
                    hi = seg['end']
                    night_start = min(hi, max(lo, seg['candle_lighting'] + timedelta(minutes=phase['night_start'])))
                    night_end = min(hi, max(lo, seg['sunrise'] + timedelta(minutes=phase['night_end'])))
                    if role == 'night_lights' and phase['night'] == 'home':
                        if night_start < night_end: intervals.append((night_start, night_end))
                        else: notices.append('phase_empty')
                    if role == 'main_lights':
                        if phase['night'] == 'home' and phase['evening_main'] and lo < night_start: intervals.append((lo, night_start))
                        morning = min(hi, max(lo, seg['sunrise'] + timedelta(minutes=phase['morning_start'])))
                        morning_end = hi if phase['morning_end'] is None else min(hi,max(lo,seg['sunrise']+timedelta(minutes=phase['morning_end'])))
                        if phase['morning'] and morning < morning_end: intervals.append((morning, morning_end))
                phase_rules.append({'id': role, 'targets': ids, 'start': {'anchor':'use_start','offset_minutes':0},
                    'end': {'anchor':'use_end','offset_minutes':0}, 'action': {'type':'state','state':'on'}, 'release': {'type':'state','state':'off'},
                    'active_windows':[{'start':a.astimezone(calendar['zone']).isoformat(),'end':b.astimezone(calendar['zone']).isoformat()} for a,b in intervals], 'warnings':sorted(set(notices))})
            if phase_rules: config['groups'][internal_id('phases_',aid)]={'label':label(areas[aid]['name']), 'track_only':False, 'activation':'home','include_preparation':True,'rules':phase_rules}
        if any(meal_binding(room,k,h) for k in ('evening','daytime') for h in (False,True)):
            meal_rules=[]
            ids=targets(aid,'main_lights')
            if ids: meal_rules.append({'id':'meal_lights','targets':ids,'start':{'anchor':'use_start','offset_minutes':0},'end':{'anchor':'use_end','offset_minutes':0},'action':{'type':'state','state':'on'},'release':{'type':'state','state':'off'}})
            for lid in targets(aid,'hvac'):
                h=climate_settings(aid);c=config['loads'][lid]['capabilities'];power=h['mode'] in ('none','preserve','temperature')
                meal_rules.append({'id':'meal_hvac_'+str(len(meal_rules)),'targets':[lid],'start':{'anchor':'use_start','offset_minutes':-h['lead_minutes'],'not_before':'preparation_start'},'end':{'anchor':'use_end','offset_minutes':0},
                    'action':{'type':'hvac_power','state':'on'} if power else {'type':'hvac','mode':h['mode'],'temperature':h['temperature'],'unit':c['unit'],'fan_mode':h['fan_mode']},
                    'release':{'type':'hvac_power','state':'off'} if power else {'type':'hvac','mode':'off'}})
            for kind in ('evening', 'daytime'):
                if not (meal_binding(room,kind) or meal_binding(room,kind,True)): continue
                rules = [deepcopy(r) for r in meal_rules if meal_binding(room,kind,r['action']['type'] in ('hvac','hvac_power'))]
                if kind == 'evening' and phase['night'] == 'after_use' and meal_binding(room,kind):
                    ids = targets(aid, 'night_lights')
                    if ids: rules.append({'id':'meal_background','targets':ids,'start':{'anchor':'use_end','offset_minutes':0},
                        'end':{'anchor':'sunrise','offset_minutes':phase['night_end']},'action':{'type':'state','state':'on'},
                        'release':{'type':'state','state':'off'},'skip_empty':True})
                if rules: config['groups'][internal_id('meal_',aid+kind)]={'label':label(areas[aid]['name']), 'track_only':False,'rules':rules}
    # Daylight is an independent lighting mask, never an HVAC override.
    for aid, room in rooms.items():
        if bathroom_policy(room)['mode'] != 'daylight': continue
        daylight_room = deepcopy(room)
        daylight_room['setup']['lighting'] = {**bathroom_policy(room), 'night_enabled': False}
        allowed, notices = bathroom_windows(daylight_room, calendar)
        light_ids = {internal_id('load_', rid) for role in ('main_lights', 'night_lights') if not (role=='main_lights' and room_phases(room)['constant_main']) for rid in room['roles'][role]}
        for group in config['groups'].values():
            for rule in group['rules']:
                if rule.get('external_release') or rule['action'] != {'type': 'state', 'state': 'on'} or not light_ids.intersection(rule['targets']): continue
                require(set(rule['targets']) <= light_ids, 'invalid_mapping')
                windows = allowed['main_lights']
                if 'active_windows' in rule:
                    intersections = []
                    for a in rule['active_windows']:
                        for b in windows:
                            start = max(datetime.fromisoformat(a['start']), datetime.fromisoformat(b['start']))
                            end = min(datetime.fromisoformat(a['end']), datetime.fromisoformat(b['end']))
                            if start < end: intersections.append({'start': start.isoformat(), 'end': end.isoformat()})
                    windows = intersections
                rule['active_windows'] = windows
                rule['warnings'] = sorted(set(rule.get('warnings', []) + notices))
    # Keep mapped but unscheduled climate candidates available for local weekly overrides.
    for aid in rooms:
        if rooms[aid]['roles']['hvac']: targets(aid,'hvac')
    # Explicit zero-target groups are valid, but compiler requires at least one mapped load.
    require(bool(config['loads']), 'invalid_mapping')
    config = apply_climate_defaults(config, period_defaults(settings, snapshot))
    validate_configuration(config)
    plan = {'schema_version': 2, 'language': 'en', 'snapshot': deepcopy(snapshot),
            'availability': [{'id': 'home_1', 'start': snapshot['preparation_start'], 'end': snapshot['end'], 'state': 'unset'}],
            'room_uses': [], 'meals': [], 'groups': []}
    # Seed ordinary editable uses once. Never infer home availability from a default.
    shabbat_ids = {s['id'] for s in snapshot['segments'] if s['kind'] == 'shabbat'}
    for sid, seg in calendar['segments'].items():
        if sid in shabbat_ids:
            for pid in overnight_profiles:
                profile = config['profiles'][pid]
                times = {key: (seg[ref['anchor']] + timedelta(minutes=ref['offset_minutes']))
                         .astimezone(calendar['zone']).isoformat() for key, ref in profile['window'].items()}
                plan['room_uses'].append({'id': internal_id('use_', sid + ':' + pid), 'room': profile['room'],
                                          'purpose': 'sleeping', 'segment': sid, 'control': 'planner',
                                          'profile': pid, **times})
        for kind, anchor, delay, duration in [('evening', seg['candle_lighting'], 120, 180), ('daytime', seg['sunrise'], 300, 120)]:
            start = max(seg['start'], min(anchor + timedelta(minutes=delay), seg['end'] - timedelta(minutes=1)))
            end = min(start + timedelta(minutes=duration), seg['end'])
            plan['meals'].append({'id': sid + '_' + kind, 'segment': sid, 'kind': kind, 'choice': 'unset',
                                 'start': start.astimezone(calendar['zone']).isoformat(),
                                 'end': end.astimezone(calendar['zone']).isoformat(), 'groups': [internal_id('meal_',aid+kind) for aid,r in rooms.items() if (meal_binding(r,kind) or meal_binding(r,kind,True)) and internal_id('meal_',aid+kind) in config['groups']]})
    return {'config': config, 'plan': plan}



def common_area_catalog(settings, inv):
    """Read-only planning candidates, including incomplete and unscheduled areas."""
    areas = {a['id']: a for a in [*inv['areas'], *planning_areas(settings['rooms'])]}
    entities = {e['id']: e for e in inv['entities']}
    result = []
    for aid, room in settings['rooms'].items():
        setup = room.get('setup', {})
        if aid not in areas or not (setup.get('area_type') in ('common', 'hallway', 'bathroom') or setup.get('service') or 'recreation' in room.get('purposes', [])):
            continue
        lights = [{'id': internal_id('load_', rid), 'name': entities[rid]['name'], 'role': role}
                  for role in ('main_lights', 'night_lights') for rid in room['roles'].get(role, []) if rid in entities]
        result.append({'room': internal_id('room_', aid), 'area': aid, 'name': areas[aid]['name'],
                       'category': 'bathroom' if is_bathroom(room) else 'hallway' if setup.get('area_type') == 'hallway' else 'common',
                       'enabled': room['enabled'], 'ready': ready(room), 'lights': lights})
    return sorted(result, key=lambda area: area['name'].casefold())


def apply_common_lighting(bundle, area, settings, inv):
    """Project one area's saved lighting rules into a separate draft; no storage/control."""
    from .engine.schedule import compile_schedule, validate_configuration
    require(type(bundle) is dict and set(bundle) == {'config', 'plan'}, 'invalid_mapping')
    validate_configuration(bundle['config'])
    candidate = next((a for a in common_area_catalog(settings, inv) if a['area'] == area), None)
    require(candidate is not None and candidate['ready'], 'invalid_mapping')
    fresh = workspace(settings, inv, bundle['plan']['snapshot'])
    result = deepcopy(bundle); config = result['config']; room_id = candidate['room']
    lighting = lambda c: {lid for lid, l in c['loads'].items() if l.get('display', {}).get('room') == room_id and l.get('display', {}).get('role') in ('main_lights', 'night_lights')}
    old, new = lighting(config), lighting(fresh['config'])
    removed = old - new
    # Never silently orphan explicit weekly activities or load overrides.
    for window in result['plan'].get('flex', {}).get('windows', []):
        require(not removed.intersection(window['targets']), 'invalid_mapping')
    for override in result['plan'].get('flex', {}).get('overrides', []):
        require(override['load'] not in removed, 'invalid_mapping')
    for nap in result['plan'].get('naps', []):
        require(not removed.intersection(nap['bathroom_targets']), 'invalid_mapping')
    leave = bool(old) and all(config['loads'][lid].get('lighting_disabled') for lid in old)
    flags = {lid: config['loads'][lid].get('lighting_disabled', False) for lid in old}
    for group in config['groups'].values():
        for rule in group['rules']: rule['targets'] = [t for t in rule['targets'] if t not in old]
        group['rules'] = [r for r in group['rules'] if r['targets']]
    for lid in removed: del config['loads'][lid]
    for lid in new:
        config['loads'][lid] = deepcopy(fresh['config']['loads'][lid])
        if flags.get(lid, leave): config['loads'][lid]['lighting_disabled'] = True
    config['rooms'][room_id] = deepcopy(fresh['config']['rooms'][room_id])
    projected = set()
    for gid, source in fresh['config']['groups'].items():
        rules = []
        for rule in source['rules']:
            targets = [t for t in rule['targets'] if t in new]
            if targets:
                projected.add(gid)
                rules.append({**deepcopy(rule), 'targets': targets, 'id': internal_id('area_lights_', room_id + gid + rule['id'])})
        if not rules: continue
        if gid not in config['groups']: config['groups'][gid] = {**deepcopy(source), 'rules': []}
        target = config['groups'][gid]
        require(target.get('activation') == source.get('activation') and target['track_only'] == source['track_only'] and target.get('include_preparation', False) == source.get('include_preparation', False), 'invalid_mapping')
        target['rules'].extend(rules)
    for pid, source in fresh['config']['profiles'].items():
        gids = [g for g in source['groups'] if g in projected]
        if pid in config['profiles']:
            config['profiles'][pid]['groups'] = list(dict.fromkeys(config['profiles'][pid]['groups'] + gids))
        elif source['room'] == room_id and gids:
            config['profiles'][pid] = {**deepcopy(source), 'groups': gids}
    for meal in result['plan']['meals']:
        source = next((m for m in fresh['plan']['meals'] if m['segment'] == meal['segment'] and m['kind'] == meal['kind']), None)
        if source: meal['groups'] = list(dict.fromkeys(meal['groups'] + [g for g in source['groups'] if g in projected]))
    compile_schedule(config, result['plan'])  # Validate without persistence or activation.
    return result
