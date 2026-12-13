"""Bounded room intent inside the existing demand compiler. No control adapter."""
from datetime import timedelta
from .compiler import require, keys, identifier, parse_instant
from .planning import bounded_list, choice

LIGHTING = ('off', 'unchanged', 'ordinary')
HVAC = ('sleeping', 'scheduled', 'temperature', 'none', 'unchanged', 'ordinary')


def demand_room(config, plan, selected, target):
    """Retain the requesting area, including aliases of a shared climate zone."""
    if config['groups'][selected['group']].get('room'):
        return config['groups'][selected['group']]['room']
    for use in plan['room_uses'] + plan.get('naps', []):
        if use['id'] == selected['id'] and use['segment'] == selected['segment']:
            return use['room']
    rooms = {p['room'] for p in config['profiles'].values() if selected['group'] in p['groups']}
    if len(rooms) == 1:
        return next(iter(rooms))
    # Meal/home rules with no room-use selection belong to the mapped area.
    return config['loads'][target].get('display', {}).get('room')


def prepare(config, plan, calendar):
    assignments = plan.get('temporary_usage', [])
    bounded_list(assignments, 100)
    seen, intervals, overlays, summaries = set(), [], {}, []
    for item in sorted(assignments, key=lambda x: str(x.get('id', '')) if isinstance(x, dict) else ''):
        keys(item, {'id','room','profile','segment','start','end','lighting','hvac','sleep_profile','preserve_night','note'})
        identifier(item['id']); require(item['id'] not in seen, 'invalid_mapping'); seen.add(item['id'])
        require(isinstance(item['room'], str) and item['room'] in config['rooms'], 'temporary_mapping')
        require(isinstance(item['segment'], str) and item['segment'] in calendar['segments'], 'invalid_mapping')
        choice(item['profile'], ('sleeping',)); choice(item['lighting'], LIGHTING); choice(item['hvac'], HVAC)
        require(type(item['note']) is str and len(item['note']) <= 500)
        require(item['sleep_profile'] is None or type(item['sleep_profile']) is str)
        bounded_list(item['preserve_night'], 100)
        require(all(type(v) is str for v in item['preserve_night']) and len(set(item['preserve_night'])) == len(item['preserve_night']), 'temporary_mapping')
        a, b = [parse_instant(item[k], calendar['zone']) for k in ('start','end')]
        require(calendar['preparation_start'] <= a < b <= calendar['end'], 'invalid_sequence')
        seg = calendar['segments'][item['segment']]
        require(a < seg['end'] and b > seg['start'], 'invalid_sequence')
        require(not any(room == item['room'] and a < end and start < b for room,start,end in intervals), 'temporary_overlap')
        intervals.append((item['room'], a, b))
        require(not any(h['state'] != 'home' and parse_instant(h['start'],calendar['zone']) < b and a < parse_instant(h['end'],calendar['zone']) for h in plan['availability']), 'away_conflict')
        require(not any(u['room'] == item['room'] and u['control'] == 'existing' and parse_instant(u['start'],calendar['zone']) < b and a < parse_instant(u['end'],calendar['zone']) for u in plan['room_uses']), 'temporary_ownership')
        loads = config['loads']
        lights = {k:v for k,v in loads.items() if v.get('display',{}).get('room') == item['room'] and v.get('display',{}).get('role') in ('main_lights','night_lights') and v['kind'] == 'binary'}
        climate = {k:v for k,v in loads.items() if v['kind'] in ('hvac','hvac_power') and item['room'] in v.get('climate_rooms',[v.get('display',{}).get('room')])}
        require(all(k in lights and lights[k]['display']['role'] == 'night_lights' for k in item['preserve_night']), 'temporary_mapping')
        if item['lighting'] != 'ordinary': require(bool(lights), 'temporary_mapping')
        if item['hvac'] != 'ordinary': require(bool(climate), 'temporary_mapping')
        lead, release = 0, 0
        if item['hvac'] == 'sleeping':
            profile = config['profiles'].get(item['sleep_profile'])
            require(profile is not None and profile['purpose'] == 'sleeping', 'temporary_sleep_policy')
            rules = [r for g in profile['groups'] for r in config['groups'][g]['rules'] if not config['groups'][g]['track_only'] and r['action'].get('type') == 'hvac_power' and r['action'].get('state') == 'on' and any(config['loads'][t]['kind'] == 'hvac_power' and not config['loads'][t].get('climate_disabled') and config['loads'][t]['owner'] == 'planner' for t in r['targets'])]
            rules = [r for r in rules if r['start'].get('anchor') == 'use_start' and r['end'] and r['end'].get('anchor') == 'use_end' and r['release'] == {'type':'hvac_power','state':'off'} and not r.get('active_windows')]
            timing = {(r['start']['offset_minutes'], r['end']['offset_minutes']) for r in rules}
            require(len(timing) == 1, 'temporary_sleep_policy')
            lead, release = next(iter(timing))
            require(lead <= 0 and release >= 0, 'temporary_sleep_policy')
        affected, excluded = [], []
        preserved_physical = {lights[k]['physical_id'] for k in item['preserve_night']}
        for category, candidates, mode in [('lighting',lights,item['lighting']),('hvac',climate,item['hvac'])]:
            if mode == 'ordinary': continue
            for lid, load in candidates.items():
                if category == 'lighting' and load['physical_id'] in preserved_physical: continue
                physical = load['physical_id']; aliases = [v for v in loads.values() if v['physical_id'] == physical]
                if any(v.get('lighting_disabled') or v.get('climate_disabled') for v in aliases):
                    excluded.append(physical); continue
                require(all(v['owner'] == 'planner' for v in aliases), 'temporary_ownership')
                shared = {r for v in aliases for r in v.get('climate_rooms',[v.get('display',{}).get('room')])} - {None,item['room']}
                require(not shared or category == 'hvac' and mode != 'unchanged', 'temporary_shared')
                if category == 'hvac':
                    require(load['kind'] == 'hvac_power', 'temporary_climate_policy')
                    require(mode != 'temperature' or bool(load.get('thermal')), 'temporary_climate_policy')
                    require(mode not in ('scheduled','unchanged') or not load.get('thermal'), 'temporary_climate_policy')
                require(not any((g['track_only'] or r.get('external_release')) and any(loads[t]['physical_id'] == physical for t in r['targets']) for g in config['groups'].values() for r in g['rules']), 'temporary_ownership')
                start = max(calendar['preparation_start'], a + timedelta(minutes=lead)) if category == 'hvac' and mode == 'sleeping' else a
                end = min(calendar['end'], b + timedelta(minutes=release)) if category == 'hvac' and mode == 'sleeping' else b
                reason = {'id':item['id'],'kind':'temporary_usage','segment':item['segment'],'group':item['room'],'rule':category}
                overlay = {'id':item['id'],'room':item['room'],'start':start,'end':end,'mode':mode,'category':category,'reason':reason,'thermal':bool(load.get('thermal'))}
                existing = overlays.setdefault(physical, [])
                if not any(o['id'] == item['id'] for o in existing): existing.append(overlay)
                affected.append(physical)
        summaries.append({**item, 'affected':sorted(set(affected)), 'excluded':sorted(set(excluded)), 'hvac_start':max(calendar['preparation_start'], a+timedelta(minutes=lead)).astimezone(calendar['zone']).isoformat(), 'hvac_end':min(calendar['end'], b+timedelta(minutes=release)).astimezone(calendar['zone']).isoformat()})
    for values in overlays.values():
        for i,x in enumerate(values):
            for y in values[i+1:]:
                if x['start'] < y['end'] and y['start'] < x['end']:
                    compatible = x['category'] == y['category'] == 'hvac' and x['mode'] in ('sleeping','scheduled','temperature','none') and y['mode'] in ('sleeping','scheduled','temperature','none') and (x['room'] != y['room'] or 'none' not in (x['mode'],y['mode']))
                    require(compatible, 'temporary_overlap')
    return overlays, summaries


def compile_physical(items, overlays, calendar, post_shutoff, event, physical):
    """One UTC sweep; ordinary command state continues beneath bounded overlays."""
    for overlay in overlays:
        if overlay['category'] == 'lighting':
            require(not any(v.get('room') not in (None,overlay['room']) and v['start'] < overlay['end'] and (v['end'] is None or v['end'] > overlay['start']) for v in items), 'temporary_shared')
        if overlay['mode'] == 'none':
            require(not any(v['end'] is None and v.get('room') != overlay['room'] and v['start'] < overlay['end'] for v in items), 'temporary_shared')
    thermal = any(o['thermal'] for o in overlays)
    times = sorted({v[k] for v in items + overlays for k in ('start','end') if v[k] is not None})
    ordinary, last, output, reconciled = None, None, [], []
    ordinary_reasons = []
    was_unchanged = False
    for when in times:
        active = [v for v in items if v['end'] is not None and v['start'] <= when < v['end']]
        points = [v for v in items if v['end'] is None and v['start'] == when]
        ending = [v for v in items if v['end'] == when and (when != calendar['end'] or post_shutoff or thermal)]
        current = [o for o in overlays if o['start'] <= when < o['end']]
        finished = [o for o in overlays if o['end'] == when]
        wanted = [(v['action'],v['reason']) for v in active+points] or [(v['release'],v['reason']) for v in ending]
        prior_ordinary = ordinary
        if wanted:
            require(all(a == wanted[0][0] for a,_ in wanted), 'event_conflict')
            ordinary, ordinary_reasons = wanted[0][0], [r for _,r in wanted]
        action, reasons = ordinary, ordinary_reasons
        light = next((o for o in current if o['category'] == 'lighting'), None)
        unchanged = any(o['mode'] == 'unchanged' for o in current)
        if light and light['mode'] == 'off':
            action, reasons = {'type':'state','state':'off'}, [light['reason']]
        elif current or finished:
            added = [o for o in current if o['mode'] in ('sleeping','scheduled','temperature')]
            removed = {o['room'] for o in current if o['mode'] == 'none'}
            retained = [v for v in active+points if v.get('room') not in removed]
            if added:
                action = {'type':'hvac_power','state':'on'}
                require(all(v['action'] == action for v in retained), 'event_conflict')
                reasons = [o['reason'] for o in added] + [v['reason'] for v in retained]
            elif removed:
                if retained:
                    action, reasons = retained[0]['action'], [v['reason'] for v in retained]
                elif last is not None or prior_ordinary is not None:
                    action, reasons = {'type':'hvac_power','state':'off'}, [o['reason'] for o in current]
                else:
                    action, reasons = None, []
            elif finished and not wanted and ordinary is None and any(o['mode'] in ('sleeping','scheduled','temperature') for o in finished):
                if when != calendar['end'] or post_shutoff or thermal:
                    action, reasons = {'type':'hvac_power','state':'off'}, [o['reason'] for o in finished]
        if wanted and current and (ordinary != prior_ordinary or any(v.get('repeat') for v in points)) and (unchanged or action != ordinary):
            reconciled.append({'physical_id':physical,'utc':when.isoformat(),'assignment':current[0]['id'],'ordinary_action':ordinary,'resolution':'suppressed'})
        if unchanged:
            was_unchanged = True
            continue
        if finished and action is not None:
            reasons = reasons + [{**o['reason'],'kind':'temporary_restore'} for o in finished]
        if action is not None and (action != last or was_unchanged or not current and any(v.get('repeat') for v in points)):
            output.append(event(physical, when, action, reasons, 'set_state')); last = action
        was_unchanged = False
    return output, reconciled
