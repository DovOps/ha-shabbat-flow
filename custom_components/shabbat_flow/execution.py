"""Explicitly armed power sequences, retaining legacy lighting-run policies. Preview and observation never call this adapter."""
import asyncio
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from uuid import uuid4

from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er, device_registry as dr
from homeassistant.helpers.event import async_track_time_interval
from .engine.schedule import compile_schedule, digest, lighting_roles
from .observe import atomic_save, reading, resolve_mapping, DEFAULT_POLICY
from .ownership import automation_sources, instant
from .household import internal_id
from . import platform_control
from .activity import record as record_activity

CONTRACT = 1
ACTIVE = {'armed', 'running'}
TERMINAL = {'confirmed', 'already_correct', 'satisfied_uncertain', 'superseded'}
DEFAULT_RECOVERY = {'enabled': False, 'boot_delay_minutes': 5, 'interval_minutes': 30}


def now_utc(): return datetime.now(timezone.utc)


async def ordered_dispatch(run, work, event_of, send):
    """Complete the incoming light calls first, without occupying waiting slots."""
    lights = lighting_roles(run['bundle']['config'])
    batches, independent = {}, []
    for item in work:
        event = event_of(item)
        role = lights.get(event['physical_id'])
        if not role:
            independent.append(item)
            continue
        first, last = batches.setdefault(event['utc'], ([], []))
        (first if event['action'].get('state') == 'on' else last).append(item)

    async def handoff(first, last):
        await asyncio.gather(*(send(item) for item in first))
        await asyncio.gather(*(send(item) for item in last))

    # The barrier orders lighting calls at this instant only. State feedback
    # is checked separately per room and never holds an unrelated room open.
    await asyncio.gather(*(handoff(first, last) for first, last in batches.values()),
                         *(send(item) for item in independent))


def incoming_lights(run, event):
    """Only included, opposite-role On events at the same changeover count."""
    if event['action'].get('state') != 'off':
        return []
    lights = lighting_roles(run['bundle']['config'])
    outgoing = lights.get(event['physical_id'])
    if not outgoing:
        return []
    room, role = outgoing
    incoming = (room, 'night_lights' if role == 'main_lights' else 'main_lights')
    return [other for other in run['events'] if other['utc'] == event['utc']
            and lights.get(other['physical_id']) == incoming and other['action'].get('state') == 'on']


def recovery(value):
    if not isinstance(value, dict) or set(value) != set(DEFAULT_RECOVERY) or type(value['enabled']) is not bool:
        raise ValueError('execute_invalid')
    for key, lo, hi in [('boot_delay_minutes', 1, 60), ('interval_minutes', 5, 1440)]:
        if type(value[key]) is not int or not lo <= value[key] <= hi: raise ValueError('execute_invalid')
    return deepcopy(value)


def source_scope(hass):
    """Conservative write sets, including reactive automations omitted from the timeline."""
    from homeassistant.helpers.target import TargetSelection, async_extract_referenced_entity_ids
    sources, accessible = automation_sources(hass)
    result = []
    for source in sources:
        if source['available'] and not source['enabled']: continue
        targets, unknown = set(), []
        visited = 0
        raw = source['config']
        def walk(node, depth=0):
            nonlocal visited
            visited += 1
            if visited > 5000 or depth > 20: unknown.append(True); return
            if isinstance(node, list):
                for item in node: walk(item, depth+1)
                return
            if not isinstance(node, dict): unknown.append(True); return
            if node.get('enabled') is False: return
            # HA device actions carry a registry entry ID rather than a service target.
            if node.get('domain') in ('light','switch','climate','fan') and node.get('type') in ('turn_on','turn_off','toggle') and 'entity_id' in node:
                value=node['entity_id']
                registry=er.async_get(hass)
                entry=registry.async_get(value) if isinstance(value,str) else None
                if entry is None and isinstance(value,str):entry=next((e for e in registry.entities.values() if e.id==value),None)
                if entry and entry.domain==node['domain']:targets.add(entry.entity_id)
                else:unknown.append(True)
                return
            service = node.get('action', node.get('service'))
            if service is not None:
                # Resolve literal scripts recursively; templates, cycles and missing configs
                # stay unresolved. Expanded writes inherit the calling automation's scope.
                if isinstance(service, str) and service.startswith('script.'):
                    target, data = node.get('target', {}), node.get('data', {})
                    if not isinstance(target, dict) or not isinstance(data, dict):
                        unknown.append(True); return
                    ids = [service] if service != 'script.turn_on' else target.get('entity_id', data.get('entity_id', []))
                    ids = [ids] if isinstance(ids, str) else ids
                    component = hass.data.get('script')
                    if not isinstance(ids, list) or not ids:
                        unknown.append(True); return
                    for sid in ids:
                        entity = component.get_entity(sid) if isinstance(sid, str) and hasattr(component, 'get_entity') else None
                        config = getattr(entity, 'raw_config', None)
                        if not isinstance(config, dict) or not isinstance(config.get('sequence'), list):
                            unknown.append(True)
                        else: walk(config['sequence'], depth+1)
                    return
                if not isinstance(service, str) or service not in ({'climate.'+s for s in ('set_hvac_mode','set_temperature','set_fan_mode','set_preset_mode','set_swing_mode','set_swing_horizontal_mode')}|{'fan.'+s for s in ('set_percentage','set_preset_mode','set_direction','oscillate')}|{d+'.'+s for d in ('light','switch','climate','fan','homeassistant') for s in ('turn_on','turn_off','toggle')}):
                    unknown.append(True); return
                selection = node.get('target', {})
                data = node.get('data', node.get('service_data', {}))
                if not isinstance(selection, dict) or not isinstance(data, dict) or 'data_template' in node:
                    unknown.append(True); return
                selection = {**selection, **({'entity_id':data['entity_id']} if 'entity_id' in data else {})}
                if not selection or set(selection)-{'entity_id','device_id','area_id','floor_id','label_id'} or '{{' in json.dumps(selection):
                    unknown.append(True); return
                try:
                    found = async_extract_referenced_entity_ids(hass, TargetSelection(selection))
                    ids = found.referenced | found.indirectly_referenced
                    if not ids or any(getattr(found,k,set()) for k in ('missing_devices','missing_areas','missing_labels','missing_floors')): unknown.append(True)
                    targets.update(ids)
                except Exception: unknown.append(True)
                return
            handled = False
            for key in ('sequence','default','parallel'):
                if key in node: handled=True; walk(node[key],depth+1)
            if 'choose' in node:
                if not isinstance(node['choose'],list):unknown.append(True)
                handled=True
                for item in node['choose'] if isinstance(node['choose'],list) else []: walk(item,depth+1)
            if 'repeat' in node:
                handled=True; walk(node['repeat'],depth+1)
            if not handled and not set(node) & {'condition','delay','wait_template','wait_for_trigger','stop','variables'}:
                unknown.append(True)
        if not raw or not source['available']: unknown.append(True)
        else: walk(raw.get('actions',raw.get('action',[])))
        result.append({'id':source['id'],'name':source['name'],'targets':sorted(targets),'unknown':bool(unknown),
                       'unreadable':not raw or not source['available'], 'definition':digest(raw)})
    fingerprint = digest({'sources':sources,'resolved':result,'accessible':accessible})
    return {'accessible':accessible,'sources':result,'fingerprint':fingerprint}


def target_fingerprint(scope, entity_id):
    """Only proven relevant writers or unresolved reach can change ownership."""
    return digest({'accessible': scope['accessible'], 'sources': [s for s in scope['sources']
                   if s['unknown'] or s['unreadable'] or entity_id in s['targets']]})


def sealed_fields(run):
    keys = ('snapshot_hash','included','mapping','events','source_fingerprint','recovery','qualifications','attestations','start','end','contract')
    if 'execution_policy' in run:
        keys += ('execution_policy', 'target_fingerprints')
    if run.get('execution_policy')=='command_sequence':keys += ('contracts',)
    if 'temporary_usage' in run: keys += ('temporary_usage',)
    return {k: deepcopy(run[k]) for k in keys}


def load_store(path):
    if not path.exists(): return {'schema_version':CONTRACT,'runs':{}}
    if path.stat().st_size > 50*1024*1024: raise ValueError('execute_store')
    envelope=json.loads(path.read_text()); data=envelope['data']
    if digest(data)!=envelope['checksum'] or data['schema_version']!=CONTRACT or not isinstance(data['runs'],dict) or len(data['runs'])>20:
        raise ValueError('execute_store')
    for rid,r in data['runs'].items():
        if r['id']!=rid or r['contract']!=CONTRACT or digest(r['bundle'])!=r['snapshot_hash'] or r['status'] not in {'approved','armed','running','completed','disarmed','blocked','replaced'}:
            raise ValueError('execute_store')
        recovery(r['recovery'])
        if 'execution_policy' in r and (r['execution_policy'] not in ('scheduled_transitions','command_sequence') or set(r['target_fingerprints']) != set(r['included'])): raise ValueError('execute_store')
        compiled=compile_schedule(**r['bundle'])
        if r.get('temporary_usage') != compiled.get('temporary_usage'): raise ValueError('execute_store')
        expected=[e for e in compiled['events'] if e['physical_id'] in r['included'] and e['intent']!='track_only']
        if expected!=r['events'] or len(expected)>5000 or set(r['mapping'])!=set(r['included']): raise ValueError('execute_store')
        if r.get('execution_policy')=='command_sequence':
            from .rehearsal_devices import MODES
            if set(r['contracts'])!=set(r['included']):raise ValueError('execute_store')
            for physical,device in r['contracts'].items():
                domain=r['mapping'][physical]['entity_id'].split('.')[0]
                events=[e for e in expected if e['physical_id']==physical]
                if device.get('domain')!=domain or domain not in ('light','switch','fan','climate'):raise ValueError('execute_store')
                if any(e['action']['type']!=('hvac_power' if domain=='climate' else 'state') for e in events):raise ValueError('execute_store')
                if domain=='climate' and any(e['action']['state']=='on' for e in events) and device.get('mode') not in MODES:raise ValueError('execute_store')
                policies=[l.get('thermal') for l in r['bundle']['config']['loads'].values() if l['physical_id']==physical]
                if device.get('thermal') != policies[0] or any(p != policies[0] for p in policies):raise ValueError('execute_store')
                platform_control.validate_contract(r['bundle'],physical,device,r['mapping'])
                if device.get('thermal'):
                    from .engine.climate_policy import validate_thermal
                    validate_thermal(device['thermal'])
                    if device.get('temperature_unit') not in ('C','F'):raise ValueError('execute_store')
        if digest(r['sealed'])!=r['approval_digest'] or r['sealed']!=sealed_fields(r):
            raise ValueError('execute_store')
        if not isinstance(r['ledger'],dict) or len(r['ledger'])>5200: raise ValueError('execute_store')
    from .replacement import validate_receipts
    validate_receipts(data)
    return data


class Executor:
    def __init__(self,hass):
        self.hass=hass; self.path=Path(hass.config.path('.storage','shabbat_flow.execution'))
        self.data={'schema_version':CONTRACT,'runs':{}};self.lock=asyncio.Lock();self.tick_lock=asyncio.Lock()
        self.platform_locks={}
        self.error=None;self.closed=False;self.cancel=None;self.boot=now_utc();self.resumed=set();self.inflight=set()

    async def load(self):
        try:
            self.data=await self.hass.async_add_executor_job(load_store,self.path)
            self.resumed={r['id'] for r in self.data['runs'].values() if r['status'] in ACTIVE}
            from .replacement import reconcile
            async with self.lock: await reconcile(self)
        except Exception: self.error='execute_store'
        self.cancel=async_track_time_interval(self.hass,self.tick,timedelta(seconds=1))

    async def close(self):
        self.closed=True
        if self.cancel:self.cancel();self.cancel=None
        async with self.tick_lock: pass  # Await bounded calls already dispatched; never start another.

    async def commit(self,data):
        try:await self.hass.async_add_executor_job(atomic_save,self.path,data)
        except Exception:self.error='execute_store';raise ValueError('execute_store') from None
        self.data=data

    def public(self,r):
        return {'timezone':r['bundle']['plan']['snapshot']['timezone'], **{k:deepcopy(r[k]) for k in ('id','status','revision','approval_digest','snapshot_hash','start','end','included','excluded','mapping','ledger','blocked','changed','recovery','observer_id','events','execution_policy','deviations','contracts','thermal','platform_clearance','replaces','replaced_by','lineage_id') if k in r}}

    def listing(self):
        runs=[]
        for r in self.data['runs'].values():
            row={'timezone':r['bundle']['plan']['snapshot']['timezone'],**{k:deepcopy(r[k]) for k in ('id','status','revision','approval_digest','snapshot_hash','start','end','included','excluded','mapping','blocked','recovery','observer_id','execution_policy','deviations','replaces','replaced_by','lineage_id') if k in r}}
            pending=[e for e in r['events'] if e['id'] not in r['ledger'] and e['physical_id'] not in r['blocked']] if r['status'] in ('approved','armed','running') else []
            event=min(pending,key=lambda e:e['utc']) if pending else None
            row['next_event']={'utc':event['utc'],'entity_id':r['mapping'][event['physical_id']]['entity_id'],'state':event['action'].get('state',event['action'].get('mode'))} if event else None
            if event and r.get('contracts',{}).get(event['physical_id'],{}).get('thermal'):row['next_event']['conditional']=True
            runs.append(row)
        return {'error':self.error,'runs':runs}

    async def review(self,bundle,now=None):
        now=now or now_utc()
        if self.error or self.closed:raise ValueError('execute_store')
        if not isinstance(bundle,dict) or set(bundle)!={'config','plan'}:raise ValueError('execute_invalid')
        preview=await self.hass.async_add_executor_job(compile_schedule,bundle['config'],bundle['plan'])
        if not preview['complete']:raise ValueError('execute_incomplete')
        snapshot=bundle['plan']['snapshot'];start,end=instant(snapshot['preparation_start']),instant(snapshot['end'])
        if not 0<(end-start).total_seconds()<=96*3600 or len(preview['events'])>5000:raise ValueError('execute_invalid')
        scope=source_scope(self.hass);mapping,_=resolve_mapping(self.hass,bundle)
        mapping={p:{**t,**self.target_identity(t)} for p,t in mapping.items()}
        household=self.hass.data['shabbat_flow']['household']
        approved_lighting={internal_id('load_',eid) for room in household['rooms'].values() if room.get('enabled') and room.get('setup',{}).get('status','ready')=='ready' for role in ('main_lights','night_lights') for eid in room['roles'][role]}
        loads=[]
        for physical in sorted({l['physical_id'] for l in bundle['config']['loads'].values()}):
            aliases=[l for l in bundle['config']['loads'].values() if l['physical_id']==physical]
            target=mapping.get(physical);events=[e for e in preview['events'] if e['physical_id']==physical];reasons=[]
            if not target: reasons.append('execute_mapping')
            if physical not in approved_lighting or any(l['kind']!='binary' or l.get('display',{}).get('role') not in ('main_lights','night_lights') for l in aliases) or not target or target['entity_id'].split('.')[0] not in ('light','switch'): reasons.append('execute_unsupported')
            if not events or any(e['intent']=='track_only' or e['action'].get('type')!='state' for e in events):reasons.append('execute_no_events')
            # Existing external releases cannot be reconciled or owned by this pilot.
            if any(rule.get('external_release') and any(bundle['config']['loads'][t]['physical_id']==physical for t in rule['targets']) for g in bundle['config']['groups'].values() for rule in g['rules']):reasons.append('execute_handoff')
            state=self.hass.states.get(target['entity_id']) if target else None
            if target and (target['platform'] in ('group','template') or state and state.attributes.get('entity_id')):reasons.append('execute_unsupported')
            observed=reading(self.hass,target) if target else {'state':'unknown'}
            if observed['state']=='unknown':reasons.append('execute_unavailable')
            if target and any(not self.hass.services.has_service(target['entity_id'].split('.')[0],s) for s in ('turn_on','turn_off')):reasons.append('execute_service')
            writers=[s['id'] for s in scope['sources'] if target and target['entity_id'] in s['targets']]
            if writers:reasons.append('execute_writer')
            if not scope['accessible'] or any(s['unreadable'] for s in scope['sources']):reasons.append('execute_source')
            loads.append({'physical_id':physical,'name':aliases[0]['label'],'entity_id':target['entity_id'] if target else None,'state':observed['state'],'first_event':events[0] if events else None,'last_event':events[-1] if events else None,'reasons':sorted(set(reasons)),'writers':writers})
        result={'snapshot_hash':digest(bundle),'source_fingerprint':scope['fingerprint'],'mapping':mapping,'loads':loads,'unknown_sources':[{'id':s['id'],'name':s['name']} for s in scope['sources'] if s['unknown'] and not s['unreadable']], 'start':start.isoformat(),'end':end.isoformat(),'deadline':(start-timedelta(minutes=5)).isoformat(),'has_home':any(a['state']=='home' for a in bundle['plan']['availability'])}
        result['review_digest']=digest(result);return result

    def rehearsal_evidence(self, physical, target, now):
        rehearsal = self.hass.data['shabbat_flow'].get('rehearsal')
        if not rehearsal or rehearsal.error or rehearsal.closed:
            return {}
        evidence = {}
        for run in rehearsal.data['runs'].values():
            if run.get('status') != 'completed' or run.get('mapping', {}).get(physical) != target:
                continue
            contract = run.get('contracts', {}).get(physical, {})
            if contract.get('domain') not in ('light', 'switch') or contract.get('settings'):
                continue
            if physical in run.get('blocked', {}):
                continue
            for attempt in run.get('ledger', {}).values():
                if attempt.get('physical_id') != physical or attempt.get('status') != 'confirmed':
                    continue
                wanted = attempt.get('wanted')
                at = attempt.get('confirmed_at')
                if wanted not in ('on', 'off') or not at or not attempt.get('context_id'):
                    continue
                if not 0 <= (now - instant(at)).total_seconds() <= 90 * 86400:
                    continue
                if wanted not in evidence or at > evidence[wanted]['at']:
                    evidence[wanted] = {'run_id': run['id'], 'at': at}
        return evidence

    async def sequence_review(self, bundle, now=None):
        from .sequence_devices import contract
        now=now or now_utc()
        report=await self.review(bundle,now)
        compiled=compile_schedule(**bundle)
        information={'execute_writer','execute_source','execute_unavailable'}
        for load in report['loads']:
            physical=load['physical_id'];target=report['mapping'].get(physical)
            events=[e for e in compiled['events'] if e['physical_id']==physical]
            load['information']=[r for r in load['reasons'] if r in information]
            load['reasons']=[r for r in load['reasons'] if r not in information]
            load['test_evidence']=self.rehearsal_evidence(physical,target,now)
            if set(load['test_evidence']) != {'on','off'}:load['information'].append('execute_test_missing')
            if report['unknown_sources']:load['information'].append('execute_unresolved')
            aliases=[l for l in bundle['config']['loads'].values() if l['physical_id']==physical]
            roles={l.get('display',{}).get('role') for l in aliases}
            role=next(iter(roles)) if len(roles)==1 else None
            external=[rule for group in bundle['config']['groups'].values() for rule in group['rules']
                      if rule.get('external_release') and any(bundle['config']['loads'][t]['physical_id']==physical for t in rule['targets'])]
            if role=='night_lights' and external and all(rule['action']=={'type':'state','state':'on'} and rule['end'] is None and rule['release'] is None for rule in external):
                load['reasons']=[r for r in load['reasons'] if r!='execute_handoff']
                load['information'].append('execute_external_off')
            load['planning_hint']='weekly_unchanged' if any(l.get('climate_disabled') for l in aliases) else 'schedule_fan' if role=='fan' else 'schedule_climate' if role=='hvac' else 'schedule_lighting'
            domain=target['entity_id'].split('.')[0] if target else None
            entry=er.async_get(self.hass).async_get(target['entity_id']) if target else None
            key={'hvac':'hvac','fan':'fans'}.get(role)
            approved=key and entry and any(room.get('enabled') and room.get('setup',{}).get('status','ready')=='ready' and entry.id in room.get('roles',{}).get(key,[]) for room in self.hass.data['shabbat_flow']['household']['rooms'].values())
            state=self.hass.states.get(target['entity_id']) if target else None
            native=entry and entry.platform not in ('group','template') and not (state and state.attributes.get('entity_id'))
            supported=all(e['intent']!='track_only' and e['action']['type']==('hvac_power' if role=='hvac' else 'state') for e in events)
            if approved and native and supported and ((role=='hvac' and domain=='climate') or (role=='fan' and domain in ('fan','switch'))):
                load['reasons']=[r for r in load['reasons'] if r not in ('execute_unsupported','execute_service') and (r!='execute_no_events' or not events)]
            if target and events and not load['reasons']:
                from .engine.climate_policy import resolve_platform
                group=next((g for g in bundle['config'].get('climate_platforms',{}).values() if physical in g['members']),None)
                platform=resolve_platform(group,bundle['plan']['snapshot']) if group else None
                thermal=next((l['thermal'] for l in aliases if 'thermal' in l),None)
                if thermal:
                    from .temperature_control import contract as thermal_contract
                    device,reason=thermal_contract(self.hass,target,thermal,platform)
                else:
                    fallback=platform['mode'] if platform and platform['conflict']=='align' else None
                    device,reason=await contract(self.hass,target,events,now,fallback_mode=fallback)
                if reason:load['reasons'].append(reason)
                else:load['contract']=device
        platform_control.attach(report,bundle)
        for row in report['loads']:
            device=row.get('contract',{}); policy=device.get('platform')
            state=self.hass.states.get(row['entity_id']) if row.get('entity_id') else None
            if policy and not device.get('on_suppressed') and policy['mode'] not in (state.attributes.get('hvac_modes',[]) if state else []):
                row['reasons'].append('platform_unsupported')
            if policy:
                reason=platform_control.guard(self,{'contracts':{row['physical_id']:device}},row['physical_id'],policy['mode'],now)
                if reason:row['information'].append(reason)
        eligible={l['physical_id'] for l in report['loads'] if not l['reasons']}
        report['events']=[e for e in compiled['events'] if e['physical_id'] in eligible and e['intent']!='track_only']
        report['execution_policy']='command_sequence'
        # Informational history/automation changes cannot invalidate an unchanged command plan.
        report['review_digest']=digest({k:report[k] for k in ('snapshot_hash','mapping','events','start','end','deadline','has_home')} | {
            'loads':[{'physical_id':l['physical_id'],'reasons':l['reasons'],'contract':{k:v for k,v in l.get('contract',{}).items() if k!='mode_source'}} for l in report['loads']]})
        return report

    async def readiness(self, bundle, now=None):
        report=await self.sequence_review(bundle,now)
        report['approval_review_digest']=report['review_digest']
        return report

    async def activate(self, bundle, included, review_digest, request_id, actor, confirmed, now=None, *, activity_context=None):
        now = now or now_utc()
        if confirmed is not True:
            raise ValueError('execute_exclusions')
        if not isinstance(included, list) or not included or any(not isinstance(i, str) for i in included) or len(set(included)) != len(included):
            raise ValueError('execute_invalid')
        # Retry the same frozen request after response loss, never create another run.
        for old in self.data['runs'].values():
            if old['request_id'] == request_id:
                if old.get('activation_review') != review_digest or old['snapshot_hash'] != digest(bundle) or old['included'] != sorted(included):
                    raise ValueError('execute_stale')
                if old['status'] in ACTIVE:
                    return self.public(old)
        report = await self.readiness(bundle, now)
        if report['review_digest'] != review_digest:
            raise ValueError('execute_stale')
        by_id = {load['physical_id']: load for load in report['loads']}
        if any(i not in by_id or by_id[i]['reasons'] for i in included):
            raise ValueError('execute_blocked')
        qualifications = {i: 'Owner confirmed scheduled command sequence; test evidence is informational.' for i in included}
        run = await self.approve(bundle, included, report['approval_review_digest'], qualifications, {}, DEFAULT_RECOVERY, request_id, actor, now, True, activation_review=review_digest)
        return await self.arm(run['id'], run['revision'], run['approval_digest'], now, activity_context=activity_context)

    async def approve(self,bundle,included,review_digest,qualifications,attestations,options,request_id,actor,now=None,acknowledge_exclusions=False,activation_review=None):
        now=now or now_utc();options=recovery(options)
        if acknowledge_exclusions is not True:raise ValueError('execute_exclusions')
        if not isinstance(request_id,str) or not 8<=len(request_id)<=100 or not isinstance(included,list) or not 0<len(included)<=100 or len(set(included))!=len(included):raise ValueError('execute_invalid')
        if not isinstance(qualifications,dict) or set(qualifications)!=set(included) or any(not isinstance(v,str) or not 10<=len(v)<=1000 for v in qualifications.values()):raise ValueError('execute_qualification')
        if not isinstance(attestations,dict) or len(attestations)>200 or any(not isinstance(v,str) or not 10<=len(v)<=1000 for v in attestations.values()):raise ValueError('execute_attestation')
        identity=digest([bundle,sorted(included),qualifications,attestations,options])
        async with self.lock:
            for r in self.data['runs'].values():
                if r['request_id']==request_id:
                    if r['identity']!=identity:raise ValueError('execute_stale')
                    return self.public(r)
            report=await (self.sequence_review(bundle,now) if activation_review is not None else self.review(bundle,now))
            if report['review_digest']!=review_digest:raise ValueError('execute_stale')
            if not report['has_home']:raise ValueError('execute_away')
            if now>=instant(report['deadline']):raise ValueError('execute_deadline')
            by_id={l['physical_id']:l for l in report['loads']}
            if any(i not in by_id or by_id[i]['reasons'] for i in included):raise ValueError('execute_blocked')
            required=set() if activation_review is not None else {s['id']+'|'+i for s in report['unknown_sources'] for i in included}
            if set(attestations)!=required:raise ValueError('execute_attestation')
            compiled=compile_schedule(**bundle);events=[e for e in compiled['events'] if e['physical_id'] in included and e['intent']!='track_only']
            if any(instant(e['utc'])<instant(report['start']) for e in events):raise ValueError('execute_invalid')
            data=deepcopy(self.data)
            active_lineages={r.get('lineage_id',r['id']) for r in data['runs'].values() if r['status'] in ACTIVE}
            data['runs']={k:r for k,r in data['runs'].items() if r.get('lineage_id',r['id']) in active_lineages or (now-instant(r['end'])).days<90}
            if len(data['runs'])>=20:raise ValueError('execute_limit')
            rid=uuid4().hex
            temporary_metadata=deepcopy(compiled.get('temporary_usage'))
            r={'id':rid,'contract':CONTRACT,'status':'approved','revision':1,'request_id':request_id,'identity':identity,'actor':actor,'bundle':deepcopy(bundle),'snapshot_hash':digest(bundle),'included':sorted(included),'excluded':sorted(set(by_id)-set(included)),'mapping':{i:report['mapping'][i] for i in included},'events':events,'source_fingerprint':report['source_fingerprint'],'recovery':options,'qualifications':deepcopy(qualifications),'attestations':deepcopy(attestations),'start':report['start'],'end':report['end'],'ledger':{},'blocked':{},'changed':{},'observer_id':None,'created_at':now.isoformat(),'last_tick':now.isoformat()}
            if activation_review is not None:
                r['activation_review']=activation_review
                r['execution_policy']='command_sequence'
                r['contracts']={i:deepcopy(by_id[i]['contract']) for i in included}
                scope=source_scope(self.hass)
                r['target_fingerprints']={i:target_fingerprint(scope,r['mapping'][i]['entity_id']) for i in included}
                r['deviations']={}
            if temporary_metadata is not None:r['temporary_usage']=temporary_metadata
            r['sealed']=sealed_fields(r);r['approval_digest']=digest(r['sealed']);data['runs'][rid]=r
            await self.commit(data);return self.public(r)

    async def arm(self,rid,revision,approval_digest,now=None,*,activity_context=None):
        now=now or now_utc()
        async with self.lock:
            if self.error or self.closed:raise ValueError('execute_store')
            r=self.data['runs'].get(rid)
            if not r:raise ValueError('execute_missing')
            if r['status'] in ACTIVE and r['approval_digest']==approval_digest and r.get('armed_revision')==revision:return self.public(r)
            if r['status']!='approved' or r['revision']!=revision or r['approval_digest']!=approval_digest:raise ValueError('execute_stale')
            report=await (self.sequence_review(r['bundle'],now) if r.get('execution_policy')=='command_sequence' else self.review(r['bundle'],now))
            if now>=instant(report['deadline']):raise ValueError('execute_deadline')
            if any(self.source_changed(r,i) for i in r['included']) or any(l['reasons'] for l in report['loads'] if l['physical_id'] in r['included']) or any(report['mapping'].get(i)!=r['mapping'][i] for i in r['included']):raise ValueError('execute_stale')
            if r.get('execution_policy')=='command_sequence' and any({k:v for k,v in l.get('contract',{}).items() if k!='mode_source'}!={k:v for k,v in r['contracts'][l['physical_id']].items() if k!='mode_source'} for l in report['loads'] if l['physical_id'] in r['included']):raise ValueError('execute_stale')
            for old in self.data['runs'].values():
                if old['status'] in ACTIVE and instant(old['start'])<instant(r['end']) and instant(old['end'])>instant(r['start']) and platform_control.scope(old)&platform_control.scope(r):raise ValueError('execute_overlap')
            rehearsal=self.hass.data['shabbat_flow'].get('rehearsal')
            if rehearsal and rehearsal.overlaps(sorted(platform_control.scope(r)),instant(r['start']),instant(r['end'])):raise ValueError('execute_overlap')
            observer=self.hass.data['shabbat_flow']['observer']
            observation=await observer.start(r['bundle'],DEFAULT_POLICY,'execution-'+rid,r['actor'],now)
            data=deepcopy(self.data);r=data['runs'][rid];r.update(status='armed',revision=revision+1,armed_revision=revision,observer_id=observation['id'],armed_at=now.isoformat())
            await self.commit(data)
            record_activity(self.hass,'armed',activity_context,run=r)
            return self.public(r)

    async def disarm(self,rid,revision,*,activity_context=None):
        async with self.lock:
            if self.error:raise ValueError('execute_store')
            r=self.data['runs'].get(rid)
            if not r:raise ValueError('execute_missing')
            if r['status']=='disarmed':return {**self.public(r),'inflight':sum(k[0]==rid for k in self.inflight)}
            if r['status'] == 'replaced': raise ValueError('execute_stale')
            if r['revision']!=revision:raise ValueError('execute_stale')
            data=deepcopy(self.data);r=data['runs'][rid];r.update(status='disarmed',revision=revision+1,disarmed_at=now_utc().isoformat());await self.commit(data)
            record_activity(self.hass,'rehearsal_stopped' if r.get('kind') in ('rehearsal','restore') else 'disarmed',activity_context,run=r)
            return {**self.public(r),'inflight':sum(k[0]==rid for k in self.inflight)}

    async def block(self,rid,physical,reason):
        async with self.lock:
            if self.error:return
            data=deepcopy(self.data);r=data['runs'][rid];r['blocked'][physical]=reason
            await self.commit(data)

    def target_identity(self,target):
        entry=er.async_get(self.hass).async_get(target['entity_id'])
        device=dr.async_get(self.hass).async_get(entry.device_id) if entry and entry.device_id else None
        return {'device_id':entry.device_id if entry else None,'config_entry_id':entry.config_entry_id if entry else None,'area_id':entry.area_id or (device.area_id if device else None) if entry else None}

    def valid_target(self,r,physical):
        target=r['mapping'][physical];entry=er.async_get(self.hass).async_get(target['entity_id'])
        rooms=self.hass.data['shabbat_flow']['household']['rooms'].values()
        roles=('main_lights','night_lights','hvac','fans') if r.get('execution_policy')=='command_sequence' else ('main_lights','night_lights')
        approved=any(room.get('enabled') and room.get('setup',{}).get('status','ready')=='ready' and any(entry and entry.id in room.get('roles',{}).get(role,[]) for role in roles) for room in rooms)
        return bool(approved and entry and entry.id==target['registry_id'] and entry.platform==target['platform'] and entry.disabled_by is None and all(target.get(k)==v for k,v in self.target_identity(target).items()))

    def source_changed(self, r, physical, scope=None):
        if r.get('execution_policy')=='command_sequence':return False
        scope = scope or source_scope(self.hass)
        if r.get('execution_policy') == 'scheduled_transitions':
            return target_fingerprint(scope, r['mapping'][physical]['entity_id']) != r['target_fingerprints'][physical]
        return scope['fingerprint'] != r['source_fingerprint']

    def satisfied(self,r,physical,wanted,observed):
        if observed['state']!=wanted:return False
        device=r.get('contracts',{}).get(physical,{})
        return not (r.get('execution_policy')=='command_sequence' and device.get('domain')=='climate' and wanted=='on') or observed.get('mode')==device['mode']

    def dispatch_guard(self,r,physical):
        if any(v['status']=='committed' and v.get('effects')!='done' and v['successor_id']==r['id'] for v in self.data.get('replacements',{}).values()):return 'execute_replace_observer'
        if r.get('execution_policy')=='command_sequence':
            domain=r['contracts'][physical]['domain'];state=self.hass.states.get(r['mapping'][physical]['entity_id'])
            if domain=='climate':
                mode=r['contracts'][physical].get('mode')
                if not r['contracts'][physical].get('platform') and r['contracts'][physical].get('thermal',{}).get('direction')=='auto' and (not state or 'heat' not in state.attributes.get('hvac_modes',[])):return 'execute_service'
                if not self.hass.services.has_service(domain,'set_hvac_mode') or state and (mode and mode not in state.attributes.get('hvac_modes',[]) or 'off' not in state.attributes.get('hvac_modes',[])):return 'execute_service'
            elif any(not self.hass.services.has_service(domain,s) for s in ('turn_on','turn_off')):return 'execute_service'
        return None

    def service_command(self,r,physical,wanted):
        if r.get('execution_policy')=='command_sequence':
            from .sequence_devices import command
            return command(r['contracts'][physical],wanted,r['mapping'][physical]['entity_id'])
        entity=r['mapping'][physical]['entity_id']
        return entity.split('.')[0],'turn_'+wanted,{'entity_id':entity}

    def light_ready(self, run, incoming):
        return any(self.valid_target(run, event['physical_id'])
                   and reading(self.hass, run['mapping'][event['physical_id']])['state'] == 'on'
                   for event in incoming)

    async def dispatch(self,rid,physical,event,key,now,correction=False):
        now=max(now,now_utc())
        async with self.lock:
            if self.error or self.closed:return
            observer=self.hass.data['shabbat_flow']['observer']
            if observer.error or observer.closed:self.error='execute_observer';return
            data=deepcopy(self.data);r=data['runs'][rid]
            if r['status'] not in ACTIVE or physical in r['blocked'] or (now>instant(r['end']) and not (not correction and instant(event['utc'])==instant(r['end']) and now<=instant(r['end'])+timedelta(seconds=120))):return
            if not self.valid_target(r,physical):
                r['blocked'][physical]='execute_mapping';await self.commit(data);return
            if not correction and (now-instant(event['utc'])).total_seconds()>120:
                if r.get('execution_policy')=='command_sequence':r['ledger'][key]={'event_id':event['id'],'physical_id':physical,'status':'missed','at':now.isoformat()}
                else:r['blocked'][physical]='execute_missed'
                await self.commit(data);return
            if self.source_changed(r,physical):
                r['blocked'][physical]='execute_source_changed';await self.commit(data);return
            guard=self.dispatch_guard(r,physical)
            if guard:r['blocked'][physical]=guard;await self.commit(data);return
            state=reading(self.hass,r['mapping'][physical]);wanted=event['action']['state']
            if state['state']=='unknown':
                if r.get('execution_policy')=='command_sequence':r['ledger'][key]={'event_id':event['id'],'physical_id':physical,'status':'unavailable','at':now.isoformat()}
                else:r['blocked'][physical]='execute_unavailable'
                await self.commit(data);return
            incoming = incoming_lights(r, event)
            if incoming and state['state'] != 'off' and not self.light_ready(r, incoming):
                # The next tick can see delayed state feedback. Never replay an
                # incoming call or hold the executor lock while waiting for it.
                since = max(instant(r['ledger'].get(e['id'], {}).get('at', e['utc'])) for e in incoming)
                if not r.get('kind') and not correction and now - since < timedelta(seconds=30):
                    return
                r['ledger'][key] = {'event_id': event['id'], 'physical_id': physical,
                    'wanted': wanted, 'scheduled_at': event['utc'], 'at': now.isoformat(),
                    'status': 'not_dispatched', 'reason': 'lighting_unconfirmed'}
                await self.commit(data)
                return
            platform_reason=platform_control.guard(self,r,physical,wanted,now)
            if platform_reason:
                r['ledger'][key]={'event_id':event['id'],'physical_id':physical,'wanted':wanted,'status':'suppressed','reason':platform_reason,'at':now.isoformat()}
                await self.commit(data);return
            record={'event_id':event['id'],'physical_id':physical,'wanted':wanted,'scheduled_at':event['utc'],'at':now.isoformat(),'correction':correction,'status':'already_correct' if self.satisfied(r,physical,wanted,state) else 'dispatching'}
            r['ledger'][key]=record
            if correction:
                changed=r['changed'][physical];changed['corrections']=changed.get('corrections',0)+1;changed['last_correction']=now.isoformat()
            if record['status']=='already_correct':await self.commit(data);return
            context=Context();record['context_id']=context.id
            await self.commit(data)  # Write-ahead: failure prevents the physical call.
            if self.closed:return
            if (max(now,now_utc())-instant(event['utc'])).total_seconds()>120 and not correction:
                data=deepcopy(self.data);late=data['runs'][rid];late['ledger'][key]['status']='missed'
                if late.get('execution_policy')!='command_sequence':late['blocked'][physical]='execute_missed'
                await self.commit(data);return
            guard=self.dispatch_guard(r,physical)
            if guard or not self.valid_target(r,physical) or self.source_changed(r,physical):
                data=deepcopy(self.data);data['runs'][rid]['ledger'][key]['status']='not_dispatched';data['runs'][rid]['blocked'][physical]=guard or 'execute_source_changed';await self.commit(data);return
            platform_reason=platform_control.guard(self,r,physical,wanted,max(now,now_utc()))
            if platform_reason:
                data=deepcopy(self.data);data['runs'][rid]['ledger'][key].update(status='suppressed',reason=platform_reason)
                await self.commit(data);return
            latest=reading(self.hass,r['mapping'][physical])
            if latest['state']!=state['state'] or latest.get('mode')!=state.get('mode'):
                data=deepcopy(self.data)
                if self.satisfied(r,physical,wanted,latest):data['runs'][rid]['ledger'][key]['status']='already_correct'
                else:
                    data['runs'][rid]['ledger'][key]['status']='unavailable'
                    if r.get('execution_policy')!='command_sequence':data['runs'][rid]['blocked'][physical]='execute_unavailable'
                await self.commit(data);return
            if incoming and not self.light_ready(r, incoming):
                data = deepcopy(self.data)
                data['runs'][rid]['ledger'][key].update(status='not_dispatched', reason='lighting_unconfirmed')
                await self.commit(data)
                return
            self.inflight.add((rid,key))
            domain,service,service_data=self.service_command(r,physical,wanted)
            # No yield between the final lifecycle check and starting the explicit service call.
            call=self.hass.services.async_call(domain,service,service_data,blocking=True,context=context)
        try:
            async with asyncio.timeout(10):await call
            outcome='acknowledged'
        except Exception:outcome='uncertain'
        finally:self.inflight.discard((rid,key))
        async with self.lock:
            if self.error:return
            data=deepcopy(self.data);record=data['runs'][rid]['ledger'][key];record.update(status=outcome,acknowledged_at=now_utc().isoformat());await self.commit(data)

    async def tick(self,now):
        if self.error or self.closed or self.tick_lock.locked():return
        async with self.tick_lock:
            try:
                from .replacement import reconcile
                async with self.lock:
                    await reconcile(self)
                    if self.error: return
                await self._tick(now)
            except Exception:self.error='execute_store'

    async def _tick(self,now):
        pending=[]; thermal_pending=[]
        from . import temperature_control
        async with self.lock:
            data=deepcopy(self.data)
            for rid,r in data['runs'].items():
                if r['status'] not in ACTIVE:continue
                if any(v['status']=='committed' and v.get('effects')!='done' and v['successor_id']==rid for v in data.get('replacements',{}).values()):continue
                start,end=instant(r['start']),instant(r['end'])
                if now<start:continue
                if now<instant(r['last_tick']):continue
                if rid in self.resumed and now<self.boot+timedelta(minutes=r['recovery']['boot_delay_minutes']):continue
                r['status']='running'
                scope=source_scope(self.hass) if r.get('execution_policy')!='command_sequence' else {}
                r['blocked'].update({p:'execute_source_changed' for p in r['included'] if self.source_changed(r,p,scope)})
                for physical in r['included']:
                    if physical in r['blocked']:continue
                    if not self.valid_target(r,physical):r['blocked'][physical]='execute_mapping';continue
                    if r.get('contracts',{}).get(physical,{}).get('thermal'):
                        guard=self.dispatch_guard(r,physical)
                        if guard:r['blocked'][physical]=guard;continue
                        action=temperature_control.prepare(self,r,physical,now)
                        if action:thermal_pending.append(action)
                        continue
                    events=[e for e in r['events'] if e['physical_id']==physical and instant(e['utc'])<=now]
                    if not events:continue
                    event=events[-1];key=event['id'];wanted=event['action']['state'];observed=reading(self.hass,r['mapping'][physical])
                    for old in events[:-1]:
                        if old['id'] not in r['ledger']:r['ledger'][old['id']]={'status':'superseded','event_id':old['id'],'physical_id':physical,'at':now.isoformat()}
                    # Confirm dispatch from fresh state; acknowledgment is not confirmation.
                    for attempt_key,attempt in list(r['ledger'].items()):
                        if attempt.get('physical_id')!=physical or attempt['status'] not in ('dispatching','acknowledged','uncertain') or (rid,attempt_key) in self.inflight:continue
                        if self.satisfied(r,physical,attempt['wanted'],observed):
                            current=self.hass.states.get(r['mapping'][physical]['entity_id'])
                            attempt['status']='confirmed' if attempt['status']=='acknowledged' and current and current.context.id==attempt.get('context_id') else 'satisfied_uncertain';attempt['confirmed_at']=now.isoformat()
                            if attempt['status']=='confirmed':r['changed'][physical]={**r['changed'].get(physical,{}),'state':attempt['wanted'],'at':now.isoformat()}
                        elif (now-instant(attempt['at'])).total_seconds()>=30:
                            attempt['status']='failed' if r.get('execution_policy')=='command_sequence' else 'uncertain'
                            if r.get('execution_policy')!='command_sequence':r['blocked'][physical]='execute_unconfirmed'
                    if physical in r['blocked']:continue
                    final_grace=instant(event['utc'])==end and now<=end+timedelta(seconds=120)
                    if now>end and not final_grace:continue
                    previous=r['ledger'].get(key)
                    if not previous or previous['status']=='platform_waiting':
                        if (now-instant(event['utc'])).total_seconds()>120:
                            if r.get('execution_policy')=='command_sequence':r['ledger'][key]={'event_id':key,'physical_id':physical,'status':'missed','at':now.isoformat()}
                            else:r['blocked'][physical]='execute_missed'
                        else:pending.append((rid,physical,event,key,now,False))
                        continue
                    if previous['status'] not in TERMINAL or now>end:continue
                    if r.get('execution_policy') in ('scheduled_transitions','command_sequence'):
                        if self.satisfied(r,physical,wanted,observed):
                            r['deviations'].pop(physical,None)
                        elif physical not in r['deviations'] or r['deviations'][physical]['observed'] != observed['state']:
                            r['deviations'][physical]={'at':now.isoformat(),'wanted':wanted,'observed':observed['state']}
                        # Monitoring between events never cancels the next scheduled transition.
                        continue
                    if observed['state']=='unknown':r['blocked'][physical]='execute_unavailable';continue
                    if observed['state']==wanted:continue
                    state=self.hass.states.get(r['mapping'][physical]['entity_id'])
                    if state and state.context.user_id:r['blocked'][physical]='execute_external_change';continue
                    changed=r['changed'].get(physical);options=r['recovery']
                    if not options['enabled'] or not changed:r['blocked'][physical]='execute_external_change';continue
                    if changed.get('corrections',0)>=2:r['blocked'][physical]='execute_recovery_budget';continue
                    last=instant(changed.get('last_correction',changed['at']))
                    if (now-last).total_seconds()>=options['interval_minutes']*60:
                        pending.append((rid,physical,event,key+'-recovery-'+str(changed.get('corrections',0)+1),now,True))
                final_pending=any(instant(e['utc'])==end and e['id'] not in r['ledger'] and e['physical_id'] not in r['blocked'] for e in r['events'])
                unconfirmed=any(a['status'] in ('dispatching','acknowledged') for a in r['ledger'].values()) or any(a[0]==rid for a in thermal_pending) or any(t.get('attempt',{}).get('status') in ('dispatching','acknowledged') for t in r.get('thermal',{}).values())
                if now>end and not any(k[0]==rid for k in self.inflight) and not unconfirmed and (not final_pending or now>end+timedelta(seconds=120)):r['status']='completed';r['finished_at']=now.isoformat()
                elif set(r['blocked'])==set(r['included']):r['status']='blocked'
            if data!=self.data:
                for r in data['runs'].values():
                    if r['status'] in ACTIVE:r['last_tick']=now.isoformat()
                await self.commit(data)
        semaphore=asyncio.Semaphore(4)
        async def one(args):
            async with semaphore:
                from .platform_clearance import ensure
                rid,physical,event,key,at,correction=args
                if not await ensure(self,rid,physical,event['id'],event['action']['state'],at):return
                # Recheck the real deadline after queued service calls; fixtures supply a frozen clock.
                await self.dispatch(*args)
        async def thermal_one(args):
            async with semaphore:
                from .platform_clearance import ensure
                rid,physical,window,wanted,before,at=args
                if await ensure(self,rid,physical,window,wanted,at,thermal=True):
                    if wanted!=before:await temperature_control.dispatch(self,*args)
        batches = {}
        for args in pending:
            batches.setdefault(args[0], []).append(args)
        await asyncio.gather(*(ordered_dispatch(self.data['runs'][rid], work, lambda row: row[2], one)
                               for rid, work in batches.items()),
                             *(thermal_one(args) for args in thermal_pending))

    def for_observation(self,observer_id):
        return next((self.public(r) for r in self.data['runs'].values() if r['observer_id']==observer_id),None)
