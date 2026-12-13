"""Pure projections and bounded owner reviews; never controls a device."""
from collections import Counter
from copy import deepcopy
from math import isfinite

FIELDS = {'overall','lighting','climate','period_type','worked','differed','next_change','destination','decision'}

def validate_review(value):
    if type(value) is not dict or set(value)!=FIELDS: raise ValueError('observe_review_invalid')
    for key in ('overall','lighting','climate'):
        v=value[key]
        if v is not None and v!='na' and not (type(v) is int and 1<=v<=5): raise ValueError('observe_review_invalid')
    for key,options in [('period_type',('ordinary','exceptional','uncertain')),('destination',('settings','app','uncertain')),('decision',('proposed','applied','deferred','dismissed'))]:
        if value[key] not in options: raise ValueError('observe_review_invalid')
    for key in ('worked','differed','next_change'):
        if type(value[key]) is not str or len(value[key])>2000: raise ValueError('observe_review_invalid')
    return deepcopy(value)

def performance(run):
    """Device-minutes are sampled evidence, never a measure of actuation success."""
    fields=('matched','mismatched','unknown','unplanned')
    totals={k:0.0 for k in fields}; rooms={}; config=run['bundle'].get('config',{})
    loads={l['physical_id']:l for l in config.get('loads',{}).values()}
    for physical,stats in run.get('summary',{}).items():
        room=loads.get(physical,{}).get('display',{}).get('room','unassigned')
        row=rooms.setdefault(room,{'room':room,'label':config.get('rooms',{}).get(room),'devices':0,**{k:0.0 for k in fields}})
        row['devices']+=1
        for key in fields:
            seconds=stats.get(key+'_seconds',0)
            if type(seconds) not in (int,float) or not isfinite(seconds) or seconds<0: seconds=0
            row[key]+=seconds/60;totals[key]+=seconds/60
    for row in [totals,*rooms.values()]:
        known=row['matched']+row['mismatched'];total=sum(row[k] for k in fields)
        row['agreement_percent']=round(100*row['matched']/known,1) if known and run.get('kind')!='climate_study' else None
        row['assessed_percent']=round(100*known/total,1) if total and run.get('kind')!='climate_study' else None
        for key in fields:row[key]=round(row[key],1)
    return {'version':1,'mode':'observe','partial':run['status']!='completed','device_commands_sent':0,'totals':totals,
            'rooms':sorted(rooms.values(),key=lambda r:(-r['mismatched'],-r['unknown'],r['room'])),
            'event_outcomes':dict(Counter(v.get('outcome','unknown') for v in run.get('event_checks',{}).values())),
            'gaps':len(run.get('gaps',[])),'truncated':bool(run.get('truncated')),'source_changed':bool(run.get('source_changed'))}

def review_state(run):
    return {'revision':run.get('review_revision',0),'updated_at':run.get('review_updated_at'),'value':deepcopy(run.get('review')),'history':deepcopy(run.get('review_history',[]))}


def climate_summary(run, execution=None):
    """Pure hourly evidence projection; never consult current state or infer gaps."""
    thermal = run.get('thermal') or {}
    frames = thermal.get('samples', [])
    config = run['bundle'].get('config', {})
    loads = config.get('loads', {})
    mapping = {**run.get('mapping', {}), **(execution or {}).get('mapping', {})}
    included = set((execution or {}).get('included', []))
    room_names = dict(config.get('rooms', {}))
    for area in thermal.get('areas', []):
        if area.get('planner_room_id'):
            room_names.setdefault(area['planner_room_id'], area['name'])
    covered = set()

    def stats(values):
        good = [(f.get('sampled_at') or f['due'], v) for f, v in values
                if f.get('status') == 'sampled' and type(v) in (int, float) and isfinite(v)]
        numbers = [v for _, v in good]
        return {'minimum': min(numbers) if numbers else None, 'maximum': max(numbers) if numbers else None,
                'mean': round(sum(numbers)/len(numbers), 2) if numbers else None,
                'latest': numbers[-1] if numbers else None, 'latest_at': good[-1][0] if good else None,
                'valid': len(numbers), 'expected': len(frames)}

    def readings(section, entity=None, field='current_temperature'):
        result = []
        for f in frames:
            sample = f.get(section, {}) if entity is None else f.get(section, {}).get(entity, {})
            value = sample.get(field, {}).get('celsius') if sample.get('status') == 'available' else None
            result.append((f, value))
        return result

    rows = []
    for kind, section, targets in [('unit', 'climates', thermal.get('climates', [])),
                                    ('sensor', 'temperature_sensors', thermal.get('temperature_sensors', []))]:
        for source in targets:
            eid = source['entity_id']
            matches = [(p, l) for l in loads.values() if (p := l['physical_id']) in mapping and mapping[p].get('entity_id') == eid]
            rooms = {source.get('planner_room_id')} - {None}
            for _, load in matches:
                rooms.update(load.get('climate_rooms', []))
                if load.get('display', {}).get('room'): rooms.add(load['display']['room'])
            covered.update(rooms)
            names = [room_names.get(r, source.get('area_name') or r) for r in sorted(rooms)]
            managed = any(p in included for p, _ in matches)
            row = {'entity_id': eid, 'name': source.get('name') or eid, 'rooms': names or [source.get('area_name') or eid],
                   'kind': kind, 'scope': 'managed' if managed else 'other' if execution and kind=='unit' else 'observed',
                   'temperature': stats(readings(section, eid))}
            policy = None
            for physical, _ in matches:
                device = (execution or {}).get('contracts', {}).get(physical, {})
                if physical not in included or not device.get('thermal'): continue
                p = device['thermal']
                target = device.get('target')
                if p['target_source'] == 'frozen':
                    target = (target-32)*5/9 if type(target) in (int,float) and device.get('temperature_unit') == 'F' else target
                else: target = stats(readings('climates', eid, 'target_temperature'))['latest']
                if type(target) not in (int,float) or not isfinite(target): target = None
                scale = 5/9 if p['unit'] == 'F' else 1
                policy = {'direction': device.get('platform', {}).get('mode', p['direction']),
                          'target': target, 'target_source': p['target_source'],
                          'start_delta': round(p['start_delta']*scale,4), 'stop_delta': round(p['stop_delta']*scale,4),
                          'minimum_on': p['minimum_on'], 'minimum_off': p['minimum_off']}
                break
            row['policy'] = policy
            rows.append(row)
    return {'version': 1, 'unit': 'C', 'interval_seconds': thermal.get('interval_seconds', 3600),
            'partial': run.get('status') != 'completed', 'rows': rows,
            'outdoor': {'source': deepcopy(thermal.get('outdoor')), 'status': thermal.get('outdoor_status', 'not_recorded'),
                        'temperature': stats(readings('outdoor'))},
            'missing_rooms': [room_names[r] for r in sorted(room_names) if r not in covered],
            'truncated': bool(thermal.get('climates_truncated') or thermal.get('temperature_sensors_truncated'))}


def replacement_summary(runs, rid):
    """Follow explicit retained lineage without modifying evidence or guessing by date."""
    current = runs[rid]
    if current.get('status') != 'replaced':
        return None
    seen = {rid}
    for _ in range(len(runs)):
        successor = current.get('replaced_by')
        if not successor or successor in seen or successor not in runs:
            return {'state': 'unavailable', 'id': None}
        seen.add(successor)
        current = runs[successor]
        if current.get('status') != 'replaced':
            return {'state': 'available', 'id': successor, 'status': current.get('status')}
    return {'state': 'unavailable', 'id': None}
