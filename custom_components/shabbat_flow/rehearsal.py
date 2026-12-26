"""Finite, explicit rehearsals of an unchanged plan; no auto-resume or auto-restore."""
import asyncio
from copy import deepcopy
from datetime import timedelta
import json
from pathlib import Path
from uuid import uuid4
from .activity import record as record_activity
from .execution import Executor, ACTIVE, DEFAULT_RECOVERY, now_utc, ordered_dispatch
from .ownership import instant
from .engine.schedule import digest
from .engine.rehearsal import catalog, project
from .rehearsal_devices import snapshot, power, eligible, active_baseline, command, matches
from .household import internal_id
from homeassistant.helpers import entity_registry as er
from .reminders import status as calendar_status
from . import platform_control


def on_only_nightlight(bundle,physical):
    aliases=[l for l in bundle['config']['loads'].values() if l['physical_id']==physical]
    external=[rule for group in bundle['config']['groups'].values() for rule in group['rules']
              if rule.get('external_release') and any(bundle['config']['loads'][t]['physical_id']==physical for t in rule['targets'])]
    return ({l.get('display',{}).get('role') for l in aliases}=={'night_lights'} and bool(external)
            and all(rule['action']=={'type':'state','state':'on'} and rule['end'] is None and rule['release'] is None for rule in external))


def read_store(path):
    if not path.exists():return {'schema_version':1,'runs':{}}
    if path.stat().st_size>50*1024*1024:raise ValueError('execute_store')
    envelope=json.loads(path.read_text());data=envelope['data']
    if digest(data)!=envelope['checksum'] or data['schema_version']!=1 or len(data['runs'])>20:raise ValueError('execute_store')
    if not isinstance(data.get('baselines',{}),dict) or len(data.get('baselines',{}))>100:raise ValueError('execute_store')
    for rid,r in data['runs'].items():
        if rid!=r['id'] or digest(r['bundle'])!=r['snapshot_hash'] or r['kind'] not in ('rehearsal','restore'):raise ValueError('execute_store')
        if r['status'] not in ACTIVE|{'completed','disarmed','interrupted'}:raise ValueError('execute_store')
        if not isinstance(r['ledger'],dict) or len(r['ledger'])>100:raise ValueError('execute_store')
    return data


class Rehearsal(Executor):
    def __init__(self,hass):
        super().__init__(hass)
        self.path=Path(hass.config.path('.storage','shabbat_flow.rehearsal'));self.tasks=set();self.reviews={};self.slots=asyncio.Semaphore(4)

    async def load(self):
        try:
            self.data=await self.hass.async_add_executor_job(read_store,self.path)
            data=deepcopy(self.data)
            for r in data['runs'].values():
                if r['status'] in ACTIVE:r['status']='interrupted'
            if data!=self.data:await self.commit(data)
        except Exception:self.error='execute_store'

    async def close(self):
        self.closed=True
        if self.tasks:await asyncio.gather(*self.tasks,return_exceptions=True)

    def overlaps(self,physical,start,end):
        return any((r['status'] in ACTIVE or any(k[0]==r['id'] for k in self.inflight)) and set(physical)&set(r['included']) and start<=instant(r['end']) and end>=instant(r['start']) for r in self.data['runs'].values())

    def public(self,r):
        return {**super().public(r),**{k:deepcopy(r[k]) for k in ('kind','selection','before','contracts','feedback','restore_of') if k in r}}

    def listing(self):
        result=super().listing()
        for row in result['runs']:
            run=self.data['runs'][row['id']]
            row.update({k:deepcopy(run[k]) for k in ('kind','selection','feedback','restore_of') if k in run})
        return result

    def export(self,rid):
        if rid not in self.data['runs']:raise ValueError('execute_missing')
        r=self.data['runs'][rid]
        return {**self.public(r),'bundle':deepcopy(r['bundle']),'limitations':['rehearsal_not_weekend_activation','point_observations_not_continuous_study','unselected_devices_not_failures']}

    def extra_role(self,bundle,physical,target):
        if not target:return None
        entry=er.async_get(self.hass).async_get(target['entity_id'])
        if not entry or entry.platform in ('group','template'):return None
        state=self.hass.states.get(entry.entity_id)
        if state and state.attributes.get('entity_id'):return None
        aliases=[l for l in bundle['config']['loads'].values() if l['physical_id']==physical]
        roles={l.get('display',{}).get('role') for l in aliases}
        role=next(iter(roles)) if len(roles)==1 else None
        if role not in ('hvac','fan') or (role=='hvac' and entry.domain!='climate') or (role=='fan' and entry.domain not in ('fan','switch')):return None
        if any(l['kind'] not in (('hvac','hvac_power') if role=='hvac' else ('binary',)) for l in aliases):return None
        return role if any(room.get('enabled') and room.get('setup',{}).get('status','ready')=='ready' and entry.id in room.get('roles',{}).get('hvac' if role=='hvac' else 'fans',[]) for room in self.hass.data['shabbat_flow']['household']['rooms'].values()) else None

    def valid_target(self,r,physical):
        target=r['mapping'][physical]
        if not self.extra_role(r['bundle'],physical,target):return super().valid_target(r,physical)
        entry=er.async_get(self.hass).async_get(target['entity_id'])
        return bool(entry and entry.id==target['registry_id'] and entry.disabled_by is None and entry.platform==target['platform'] and all(target.get(k)==v for k,v in self.target_identity(target).items()))

    def service_command(self,r,physical,wanted):
        contract=r.get('contracts',{}).get(physical)
        return command(contract,wanted,r['mapping'][physical]['entity_id']) if contract else super().service_command(r,physical,wanted)

    def satisfied(self,r,physical,wanted,observed):
        contract=r.get('contracts',{}).get(physical)
        return matches(contract,wanted,self.hass.states.get(r['mapping'][physical]['entity_id'])) if contract else super().satisfied(r,physical,wanted,observed)

    async def capture(self,bundle,physical):
        base=await self.hass.data['shabbat_flow']['executor'].review(bundle)
        target=base['mapping'].get(physical)
        if not self.extra_role(bundle,physical,target):raise ValueError('execute_unsupported')
        state=self.hass.states.get(target['entity_id']);baseline=active_baseline(state,target,now_utc())
        contract,reason=eligible(self.hass,target,baseline,now_utc(),'on')
        if reason:raise ValueError(reason)
        async with self.lock:
            if self.error or self.closed:raise ValueError('execute_store')
            data=deepcopy(self.data);baselines=data.setdefault('baselines',{})
            if physical not in baselines and len(baselines)>=100:del baselines[min(baselines,key=lambda k:instant(baselines[k]['at']))]
            baselines[physical]=baseline;await self.commit(data);self.reviews.clear()
        return {'captured':True,'settings':contract}

    def dispatch_guard(self,r,physical):
        if not calendar_status(self.hass)['issur_off']:return 'rehearsal_observance'
        state=self.hass.states.get(r['mapping'][physical]['entity_id'])
        before=r['before'][physical]
        if not state or state.state!=before['state'] or state.context.id!=before['context_id'] or snapshot(state)['settings']!=before.get('settings',{}):return 'rehearsal_intervened'
        executor=self.hass.data['shabbat_flow']['executor']
        if any((old['status'] in ACTIVE or any(k[0]==old['id'] for k in executor.inflight)) and physical in old['included'] and instant(old['start'])<=now_utc()+timedelta(minutes=2) and instant(old['end'])>=now_utc() for old in executor.data['runs'].values()):return 'execute_overlap'
        return None

    def source_export(self,rid):
        if not isinstance(rid,str):raise ValueError('rehearsal_invalid')
        executor=self.hass.data['shabbat_flow']['executor']
        if executor.error:raise ValueError('execute_store')
        run=executor.data['runs'].get(rid)
        if not run:raise ValueError('execute_missing')
        if run['status'] not in ('armed','running'):raise ValueError('execute_stale')
        return {'id':run['id'],'status':run['status'],'bundle':deepcopy(run['bundle'])}

    def saved_source(self,bundle,rid,restore=False):
        executor=self.hass.data['shabbat_flow']['executor']
        if executor.error:raise ValueError('execute_store')
        if not isinstance(rid,str):raise ValueError('rehearsal_invalid')
        run=executor.data['runs'].get(rid)
        if not run:raise ValueError('execute_missing')
        if digest(bundle)!=run['snapshot_hash'] or (not restore and run['status'] not in ('armed','running')):raise ValueError('execute_stale')
        return deepcopy(run)

    async def saved_catalog(self,bundle,rid):
        run=self.saved_source(bundle,rid)
        events=[e for e in run['events'] if e['physical_id'] in run['included']]
        return await self.hass.async_add_executor_job(catalog,bundle,events)

    async def review_test(self,bundle,selection,restore_of=None,issue=True):
        if self.error or self.closed:raise ValueError('execute_store')
        if not isinstance(selection,dict) or set(selection)-{'source_run'} not in ({'at','mode','areas'},{'at','mode','areas','settings_policy'}):raise ValueError('rehearsal_invalid')
        policy=selection.get('settings_policy','preserve')
        if policy not in ('preserve','remembered','scheduled'):raise ValueError('rehearsal_invalid')
        source=self.saved_source(bundle,selection['source_run'],bool(restore_of)) if 'source_run' in selection else None
        if policy=='scheduled' and source is None:raise ValueError('rehearsal_saved_mode_required')
        events=[e for e in source['events'] if e['physical_id'] in source['included']] if source else None
        projection=await self.hass.async_add_executor_job(project,bundle,selection['at'],selection['mode'],selection['areas'],events)
        base=await self.hass.data['shabbat_flow']['executor'].review(bundle)
        by_id={l['physical_id']:l for l in base['loads']}
        rows=[];original=self.data['runs'].get(restore_of) if restore_of else None
        if restore_of and (not original or original['status'] in ACTIVE or original['kind']!='rehearsal'):raise ValueError('rehearsal_restore')
        if original and (digest(bundle)!=original['snapshot_hash'] or selection!=original['selection']):raise ValueError('execute_stale')
        for row in projection['rows']:
            physical=row['physical_id'];load=by_id[physical];reasons=[reason for reason in load['reasons'] if reason!='execute_writer']
            information=[]
            if on_only_nightlight(bundle,physical):
                reasons=[reason for reason in reasons if reason!='execute_handoff']
                information.append('execute_external_off')
            if row['reason']:reasons.append(row['reason'])
            if source and physical not in source['included']:reasons.append('rehearsal_saved_excluded')
            if source and physical in source['included'] and base['mapping'].get(physical)!=source['mapping'].get(physical):reasons.append('execute_mapping')
            event=row['event'];state=self.hass.states.get(load['entity_id']) if load['entity_id'] else None
            before=snapshot(state);target=base['mapping'].get(physical);role=self.extra_role(bundle,physical,target)
            contract=None;capture_available=bool(role and state and power(state.state,state.domain)=='on')
            if role and event:
                wanted=event['action'].get('state') or ('off' if event['action'].get('mode')=='off' else 'on')
                if wanted in ('on','off') and event['action']['type'] in ('state','hvac','hvac_power'):
                    reasons=[r for r in reasons if r not in ('execute_unsupported','execute_no_events','execute_service')]
                    device=source.get('contracts',{}).get(physical,{}) if source else {}
                    mode=None
                    scheduled=policy=='scheduled' and role=='hvac' and not original
                    if scheduled and wanted=='on':
                        mode=device.get('mode')
                        if device.get('domain')!='climate' or mode not in ('heat','cool','heat_cool','auto','dry','fan_only') or (device.get('thermal',{}).get('direction')=='auto' and not device.get('platform')):
                            reasons.append('rehearsal_saved_mode_unknown')
                    contract,reason=eligible(self.hass,target,self.data.get('baselines',{}).get(physical),now_utc(),wanted,policy,mode_override=mode)
                    if contract and scheduled:
                        contract['policy']='scheduled'
                        if device.get('platform'):
                            contract['platform']=deepcopy(device['platform'])
                            contract['on_suppressed']=bool(device.get('on_suppressed') or (device['platform']['conflict']=='suppress' and device.get('thermal',{}).get('direction') not in (None,'auto',device['platform']['mode'])))
                    if reason:reasons.append(reason)
                    event={**event,'original_action':deepcopy(event['action']),'action':{'type':'state','state':wanted}}
            if not contract and not role and target:contract={'domain':target['entity_id'].split('.')[0],'settings':{}}

            if original:
                attempt=next((a for a in original['ledger'].values() if a.get('physical_id')==physical and a['status']=='confirmed'),None)
                if physical not in original['included'] or not attempt or not state or state.context.id!=attempt.get('context_id') or power(state.state,state.domain)!=attempt['wanted'] or not matches(original.get('contracts',{}).get(physical,{'domain':state.domain,'settings':{}}),attempt['wanted'],state) or base['mapping'].get(physical)!=original['mapping'].get(physical) or base['source_fingerprint']!=original['source_fingerprint']:
                    reasons.append('rehearsal_intervened')
                elif original.get('contracts',{}).get(physical,{}).get('policy')=='remembered' and snapshot(state)!=attempt.get('observed'):
                    reasons.append('rehearsal_intervened')
                elif power(original['before'][physical]['state'],state.domain) in ('on','off'):
                    wanted=power(original['before'][physical]['state'],state.domain)
                    event={**event,'action':{'type':'state','state':wanted}}
                    if role:
                        prior={**original['before'][physical],'target':target,'at':original['start']}
                        contract,reason=eligible(self.hass,target,prior if wanted=='on' else None,now_utc(),wanted,mode_override=prior['state'] if role=='hvac' and wanted=='on' else None)
                        previous=original.get('contracts',{}).get(physical,{})
                        if contract and previous.get('platform'):
                            contract['platform']=deepcopy(previous['platform'])
                            contract['on_suppressed']=wanted=='on' and contract.get('mode')!=previous['platform']['mode']
                        reasons=[r for r in reasons if r not in ('rehearsal_capture_on','rehearsal_settings_unknown')]
                        if reason:reasons.append(reason)
                else:reasons.append('rehearsal_unknown')
            if contract and contract.get('platform') and event:
                reason=platform_control.guard(self,{'contracts':{physical:contract}},physical,event['action']['state'],now_utc())
                if reason:reasons.append(reason)
            rows.append({**row,'writer_names':[self.hass.states.get(w).attributes.get('friendly_name',w) if self.hass.states.get(w) else w for w in load['writers']],'event':event,'entity_id':load['entity_id'],'before':before,'reasons':sorted(set(reasons)),'information':information,'writers':load['writers'],'contract':contract,'capture_available':capture_available})
        result={'snapshot_hash':digest(bundle),'selection':deepcopy(selection),'timezone':projection['timezone'],'related_areas':projection['related_areas'],'areas':projection['areas'],'rows':rows,'mapping':base['mapping'],'source_fingerprint':base['source_fingerprint'],'unknown_sources':base['unknown_sources'],'can_apply':calendar_status(self.hass)['issur_off'],'restore_of':restore_of}
        if source:result['saved_source']={'id':source['id'],'status':source['status'],'revision':source['revision']}
        result['review_digest']=digest(result)
        # Expiry is explicit but is not part of the digest (repeat read must remain comparable).
        result['reviewed_at']=now_utc().isoformat()
        if issue:
            self.reviews={k:v for k,v in self.reviews.items() if (now_utc()-instant(v)).total_seconds()<120}
            if len(self.reviews)>=20:self.reviews.pop(next(iter(self.reviews)))
            self.reviews[result['review_digest']]=result['reviewed_at']
        return result

    async def restore_review(self,rid):
        if rid not in self.data['runs']:raise ValueError('execute_missing')
        r=self.data['runs'][rid]
        return await self.review_test(r['bundle'],r['selection'],rid)

    async def apply(self,payload,actor,*,activity_context=None):
        required={'bundle','selection','review_digest','reviewed_at','included','qualifications','attestations','request_id','confirm','restore_of'}
        if not isinstance(payload,dict) or set(payload)!=required or payload['confirm'] is not True:raise ValueError('rehearsal_invalid')
        included=payload['included'];request=payload['request_id'];notes=payload['qualifications'];attest=payload['attestations']
        if not isinstance(included,list) or not 0<len(included)<=100 or any(not isinstance(p,str) for p in included) or len(set(included))!=len(included):raise ValueError('rehearsal_invalid')
        if not isinstance(request,str) or not 8<=len(request)<=100:raise ValueError('rehearsal_invalid')
        if not isinstance(notes,dict) or not set(notes)<=set(included) or any(not isinstance(n,str) or len(n)>1000 for n in notes.values()):raise ValueError('execute_qualification')
        if not isinstance(attest,dict) or len(attest)>200 or any(not isinstance(n,str) or not 10<=len(n)<=1000 for n in attest.values()):raise ValueError('execute_attestation')
        identity=digest({k:v for k,v in payload.items() if k!='reviewed_at'})
        executor=self.hass.data['shabbat_flow']['executor']
        async with executor.lock, self.lock:
            if self.error or self.closed:raise ValueError('execute_store')
            for old in self.data['runs'].values():
                if old['request_id']==request:
                    if old['identity']!=identity:raise ValueError('execute_stale')
                    return self.public(old)
            now=now_utc();age=(now-instant(payload['reviewed_at'])).total_seconds()
            if not 0<=age<=120 or self.reviews.get(payload['review_digest'])!=payload['reviewed_at']:raise ValueError('execute_stale')
            report=await self.review_test(payload['bundle'],payload['selection'],payload['restore_of'],issue=False)
            if report['review_digest']!=payload['review_digest']:raise ValueError('execute_stale')
            if not report['can_apply']:raise ValueError('rehearsal_observance')
            by_id={r['physical_id']:r for r in report['rows']}
            if any(p not in by_id or by_id[p]['reasons'] for p in included):raise ValueError('execute_blocked')
            end=now+timedelta(minutes=2)
            if self.overlaps(included,now,end) or any((r['status'] in ACTIVE or any(k[0]==r.get('id') for k in executor.inflight)) and set(included)&set(r['included']) and instant(r['start'])<=end and instant(r['end'])>=now for r in executor.data['runs'].values()):raise ValueError('execute_overlap')
            rid=uuid4().hex;data=deepcopy(self.data)
            data['runs']={k:r for k,r in data['runs'].items() if r['status'] in ACTIVE or (now-instant(r['end'])).days<90}
            if len(data['runs'])>=20:
                removable=[r for r in data['runs'].values() if r['status'] not in ACTIVE and r['id']!=payload['restore_of']]
                if not removable:raise ValueError('execute_limit')
                oldest=min(removable,key=lambda r:instant(r['start']));del data['runs'][oldest['id']]
            events=[{**deepcopy(by_id[p]['event']),'source_utc':by_id[p]['event']['utc'],'utc':now.isoformat()} for p in included]
            r={'id':rid,'kind':'restore' if payload['restore_of'] else 'rehearsal','restore_of':payload['restore_of'],'status':'running','revision':1,'request_id':request,'identity':identity,'actor':actor,'bundle':deepcopy(payload['bundle']),'snapshot_hash':report['snapshot_hash'],'selection':deepcopy(payload['selection']),'included':sorted(included),'excluded':sorted(set(by_id)-set(included)),'mapping':{p:report['mapping'][p] for p in included},'source_fingerprint':report['source_fingerprint'],'before':{p:by_id[p]['before'] for p in included},'contracts':{p:by_id[p]['contract'] for p in included},'events':events,'start':now.isoformat(),'end':end.isoformat(),'ledger':{},'blocked':{},'changed':{},'recovery':deepcopy(DEFAULT_RECOVERY),'observer_id':None,'feedback':'','automation_warnings':{p:by_id[p]['writers'] for p in included if by_id[p]['writers']},'unresolved_sources':deepcopy(report['unknown_sources']),'qualifications':deepcopy(notes),'attestations':deepcopy(attest)}
            data['runs'][rid]=r;await self.commit(data)
            record_activity(self.hass,'restore_started' if r['kind']=='restore' else 'rehearsal_started',activity_context,run=r)
            task=self.hass.async_create_background_task(self.run(rid),'shabbat_flow_rehearsal')
            self.tasks.add(task);task.add_done_callback(self.tasks.discard)
            return self.public(r)

    async def run(self,rid):
        async def one(event):
            async with self.slots:
                p=event['physical_id'];key=event['id']
                await self.dispatch(rid,p,event,key,now_utc())
                for _ in range(31):
                    async with self.lock:
                        if self.error:return
                        r=self.data['runs'][rid];record=r['ledger'].get(key)
                        if not record or record['status'] in ('already_correct','not_dispatched'):return
                        if self.closed or r['status'] not in ACTIVE:return
                        state=self.hass.states.get(r['mapping'][p]['entity_id'])
                        if state and power(state.state,state.domain)==record['wanted']:
                            data=deepcopy(self.data);attempt=data['runs'][rid]['ledger'][key]
                            contract=r.get('contracts',{}).get(p,{'domain':state.domain,'settings':{}})
                            attempt['observed']=snapshot(state)
                            if not matches(contract,record['wanted'],state):
                                attempt['status']='settings_changed';data['runs'][rid]['blocked'][p]='rehearsal_settings_changed';await self.commit(data);return
                            attempt['status']='confirmed' if record['status']=='acknowledged' and state.context.id==record.get('context_id') else 'satisfied_uncertain'
                            attempt['confirmed_at']=now_utc().isoformat()
                            if attempt['status']=='confirmed' and power(r['before'][p]['state'],state.domain)=='on' and self.extra_role(r['bundle'],p,r['mapping'][p]):
                                baselines=data.setdefault('baselines',{})
                                if p in baselines or len(baselines)<100:baselines[p]={**deepcopy(r['before'][p]),'target':deepcopy(r['mapping'][p]),'at':now_utc().isoformat()}
                            await self.commit(data);return
                        if (now_utc()-instant(record['at'])).total_seconds()>=30:break
                    await asyncio.sleep(1)
                async with self.lock:
                    if self.error:return
                    data=deepcopy(self.data);data['runs'][rid]['blocked'][p]='execute_unconfirmed';await self.commit(data)
        try:
            run = self.data['runs'][rid]
            await ordered_dispatch(run, run['events'], lambda event: event, one)
            async with self.lock:
                if self.error:return
                data=deepcopy(self.data);r=data['runs'][rid]
                if r['status'] in ACTIVE:r['status']='interrupted' if self.closed else 'completed'
                r['finished_at']=now_utc().isoformat();await self.commit(data)
        except Exception:self.error='execute_store'

    async def feedback(self,rid,value):
        if not isinstance(value,str) or len(value)>2000:raise ValueError('rehearsal_invalid')
        async with self.lock:
            if self.error or self.closed:raise ValueError('execute_store')
            if rid not in self.data['runs']:raise ValueError('execute_missing')
            data=deepcopy(self.data);data['runs'][rid]['feedback']=value;await self.commit(data)
            return self.public(data['runs'][rid])
