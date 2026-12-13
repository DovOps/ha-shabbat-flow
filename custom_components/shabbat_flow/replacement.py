"""Pre-execution replacement coordinator. No actuator or compiler policy changes."""
from copy import deepcopy
from datetime import timedelta
import asyncio
import re
from uuid import uuid4
from .engine.schedule import compile_schedule, digest
from .ownership import instant
from . import platform_control

MAX_OPERATIONS = 200


def source_identity(run):
    return {k: run[k] for k in ('id', 'revision', 'snapshot_hash', 'approval_digest')}


def clock():
    from .execution import now_utc
    return now_utc()


def eligible(ex, source, now):
    if ex.error or ex.closed:
        raise ValueError('execute_store')
    if not isinstance(source, dict) or set(source) != {'id','revision','snapshot_hash','approval_digest'}:
        raise ValueError('execute_invalid')
    run = ex.data['runs'].get(source['id'])
    if not run:
        raise ValueError('execute_missing')
    if source_identity(run) != source:
        raise ValueError('execute_stale')
    if run['status'] != 'armed' or run.get('execution_policy') != 'command_sequence' or run.get('kind'):
        raise ValueError('execute_replace_ineligible')
    if run['ledger'] or run.get('thermal') or run['blocked'] or any(rid == run['id'] for rid, _ in ex.inflight):
        raise ValueError('execute_replace_started')
    cutoff = min(instant(run['start']) - timedelta(minutes=5), *(instant(e['utc']) for e in run['events']))
    if now >= cutoff:
        raise ValueError('execute_deadline')
    return run, cutoff


def material_contracts(contracts):
    return {p: {k: v for k, v in c.items() if k != 'mode_source'} for p, c in contracts.items()}


def compare(old, new):
    """Only pair unambiguous single actions; preserve ambiguous additions/removals."""
    def key(e): return digest([e['physical_id'], e['action'], e['intent']])
    def value(e): return {k: deepcopy(e[k]) for k in ('physical_id','utc','action','intent')}
    left, right = {}, {}
    for e in old['events']: left.setdefault(key(e), []).append(value(e))
    for e in new['events']: right.setdefault(key(e), []).append(value(e))
    changes, unchanged = [], 0
    for k in sorted(set(left) | set(right)):
        a, b = left.get(k, [])[:], right.get(k, [])[:]
        for event in a[:]:
            if event in b: a.remove(event); b.remove(event); unchanged += 1
        if len(a) == len(b) == 1:
            changes.append({'kind':'retimed','before':a[0],'after':b[0]})
        else:
            changes.extend({'kind':'removed','before':e,'after':None} for e in a)
            changes.extend({'kind':'added','before':None,'after':e} for e in b)
    details = []
    from .armed_plan import project
    a = {d['id']:d for d in project(old)['devices']}; b = {d['id']:d for d in project(new)['devices']}
    for p in sorted(set(a) | set(b)):
        before={'device':a.get(p),'mapping':old['mapping'].get(p),'contract':material_contracts(old.get('contracts',{})).get(p)}
        after={'device':b.get(p),'mapping':new['mapping'].get(p),'contract':material_contracts(new.get('contracts',{})).get(p)}
        if before != after: details.append({'physical_id':p,'before':before,'after':after})
    return {'actions':changes,'devices':details,'unchanged_actions':unchanged,
            'included':new['included'],'excluded':new['excluded']}


async def prepare(ex, source, bundle, included):
    old, cutoff = eligible(ex, source, clock())
    if not isinstance(bundle, dict) or set(bundle) != {'config','plan'}:
        raise ValueError('execute_invalid')
    if bundle['plan']['snapshot'] != old['bundle']['plan']['snapshot']:
        raise ValueError('execute_replace_period')
    if not isinstance(included, list) or not 0 < len(included) <= 100 or any(not isinstance(p,str) for p in included) or len(set(included)) != len(included):
        raise ValueError('execute_invalid')
    report = await ex.readiness(bundle)
    old, cutoff = eligible(ex, source, clock())
    if not report['has_home']: raise ValueError('execute_away')
    by_id = {l['physical_id']:l for l in report['loads']}
    if any(p not in by_id or by_id[p]['reasons'] for p in included): raise ValueError('execute_blocked')
    compiled = compile_schedule(**bundle)
    events = [e for e in compiled['events'] if e['physical_id'] in included and e['intent'] != 'track_only']
    if not events or any(instant(e['utc']) < instant(report['start']) for e in events): raise ValueError('execute_invalid')
    cutoff = min(cutoff, instant(report['deadline']), *(instant(e['utc']) for e in events))
    candidate = {**deepcopy(old), 'bundle':deepcopy(bundle), 'included':sorted(included),
                 'excluded':sorted((set(by_id) | set(old['included']) | set(old['excluded'])) - set(included)),
                 'mapping':{p:deepcopy(report['mapping'][p]) for p in included}, 'events':events,
                 'contracts':{p:deepcopy(by_id[p]['contract']) for p in included}}
    candidate.pop('temporary_usage', None)
    if compiled.get('temporary_usage'):candidate['temporary_usage']=deepcopy(compiled['temporary_usage'])
    for run in ex.data['runs'].values():
        if run['id'] != old['id'] and run['status'] in ('armed','running') and instant(run['start']) < instant(old['end']) and instant(run['end']) > instant(old['start']) and platform_control.scope(run) & platform_control.scope(candidate):
            raise ValueError('execute_overlap')
    rehearsal = ex.hass.data['shabbat_flow'].get('rehearsal')
    if rehearsal and rehearsal.overlaps(sorted(platform_control.scope(candidate) | platform_control.scope(old)), instant(old['start']), instant(old['end'])):
        raise ValueError('execute_overlap')
    diff = compare(old, candidate)
    if not diff['actions'] and not diff['devices']: raise ValueError('execute_replace_noop')
    review = {'source':source_identity(old), 'deadline':cutoff.isoformat(), 'diff':diff,
              'readiness':report, 'candidate':candidate}
    review['review_digest'] = digest({'source':source,'bundle':bundle,'included':sorted(included),'excluded':candidate['excluded'],
                                      'readiness':report['review_digest'],'diff':diff,'deadline':review['deadline']})
    if clock() >= cutoff: raise ValueError('execute_deadline')
    return review


async def source(ex, rid):
    async with ex.lock:
        if ex.error or ex.closed: raise ValueError('execute_store')
        run = ex.data['runs'].get(rid)
        if not run: raise ValueError('execute_missing')
        reason = None
        cutoff = instant(run['start']) - timedelta(minutes=5)
        try: run, cutoff = eligible(ex, source_identity(run), clock())
        except ValueError as exc: reason = str(exc)
        return {'source':source_identity(run),'bundle':deepcopy(run['bundle']), 'included':run['included'][:],
                'excluded':run['excluded'][:], 'deadline':cutoff.isoformat(), 'run':ex.public(run), 'eligible':reason is None,'reason':reason}


async def review(ex, identity, bundle, included):
    async with ex.lock:
        result = await prepare(ex, identity, bundle, included)
        from .armed_plan import project
        return {k:v for k,v in result.items() if k != 'candidate'} | {'preview':project(result['candidate'])}


async def finish_before_cancelling(work):
    """Keep lifecycle locks until an outstanding durable operation has settled."""
    task = asyncio.ensure_future(work)
    cancelled = False
    while True:
        try:
            result = await asyncio.shield(task)
            break
        except asyncio.CancelledError:
            if task.cancelled(): raise
            cancelled = True
    if cancelled: raise asyncio.CancelledError
    return result


async def publish(ex, data, deadline=None):
    return await finish_before_cancelling(_publish(ex, data, deadline))


async def _publish(ex, data, deadline=None):
    """Resolve a failed file swap before memory/dispatch can use either authority."""
    from .execution import load_store, atomic_save
    previous = deepcopy(ex.data)
    try:
        if deadline is None: await ex.commit(data)
        else:
            await ex.hass.async_add_executor_job(lambda: atomic_save(ex.path, data, not_after=deadline, clock=clock))
            ex.data=data
    except Exception:
        ex.error='execute_store'
        try:
            saved = await ex.hass.async_add_executor_job(load_store, ex.path)
            if digest(saved) not in (digest(previous), digest(data)): raise ValueError('execute_store')
            # Re-establish durability after e.g. a directory-fsync failure.
            await ex.hass.async_add_executor_job(atomic_save, ex.path, saved)
            ex.data = saved; ex.error = None
            return digest(saved) == digest(data)
        except Exception:
            ex.error = 'execute_store'
            raise ValueError('execute_replace_unknown') from None
    return True


async def reconcile(ex):
    """Caller owns executor lock. Observer effects never change execution authority."""
    observer = ex.hass.data['shabbat_flow']['observer']
    try:
        await observer.discard_staged({r['new_observer'] for r in ex.data.get('replacements',{}).values() if r['status']=='committed'})
    except Exception: return False
    for receipt in ex.data.get('replacements', {}).values():
        if receipt['status'] != 'committed' or receipt.get('effects') == 'done': continue
        try:
            await observer.replace_staged(receipt['old_observer'], receipt['new_observer'], receipt['at'])
            data = deepcopy(ex.data); data['replacements'][receipt['operation_id']]['effects'] = 'done'
            if not await publish(ex, data): raise ValueError('execute_replace_observer')
        except Exception:
            # Authority stays committed; dispatch remains gated on pending effects.
            return False
    return True


def validate_receipts(data):
    operations = data.get('replacements', {})
    if not isinstance(operations, dict) or len(operations) > MAX_OPERATIONS: raise ValueError('execute_store')
    sources, successors = set(), set()
    for key, r in operations.items():
        if not re.fullmatch(r'[A-Za-z0-9_-]{8,100}',key) or r['operation_id'] != key or r['status'] not in ('committed','rejected') or not re.fullmatch(r'[a-f0-9]{64}',r['identity']): raise ValueError('execute_store')
        instant(r['at'])
        if r['status'] == 'committed':
            if r['source_id'] in sources or r['successor_id'] in successors or r['source_id']==r['successor_id']: raise ValueError('execute_store')
            sources.add(r['source_id']); successors.add(r['successor_id'])
            if r['effects'] not in ('pending','done'): raise ValueError('execute_store')
            old, new = data['runs'].get(r['source_id']), data['runs'].get(r['successor_id'])
            if old and (old['status'] != 'replaced' or old.get('replaced_by') != r['successor_id']): raise ValueError('execute_store')
            if new and new.get('replaces') != r['source_id']: raise ValueError('execute_store')
            if old and new and new.get('lineage_id') != old.get('lineage_id',old['id']): raise ValueError('execute_store')
            if r['effects'] == 'pending' and (not old or not new): raise ValueError('execute_store')
    for run in data['runs'].values():
        if run['status']=='replaced' and run['id'] not in sources: raise ValueError('execute_store')
        if run.get('replaces') and run['id'] not in successors: raise ValueError('execute_store')
        seen=set(); current=run
        while current and current['status']=='replaced':
            if current['id'] in seen: raise ValueError('execute_store')
            seen.add(current['id']); current=data['runs'].get(current['replaced_by'])


async def outcome(ex, operation_id):
    if not isinstance(operation_id,str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,100}',operation_id): raise ValueError('execute_invalid')
    async with ex.lock:
        if ex.error: return {'status':'unknown','operation_id':operation_id}
        await reconcile(ex)
        receipt = ex.data.get('replacements',{}).get(operation_id)
        if not receipt: return {'status':'unknown','operation_id':operation_id}
        return result(ex, receipt)


def result(ex, receipt):
    value = deepcopy(receipt)
    if receipt['status'] == 'committed':
        run = ex.data['runs'].get(receipt['successor_id'])
        value['run'] = ex.public(run) if run else None
        from .armed_plan import listing
        row = next((r for r in listing(ex)['runs'] if r['id']==receipt['successor_id']), None)
        value['next_event'] = row['next_event'] if row else None
        if row: value['run']['mapping'] = row['mapping']
    return value


async def replace(ex, payload, actor, activity_context=None):
    # HTTP disconnect/cancellation must not release a lock around a worker's fsync.
    return await finish_before_cancelling(_replace(ex, payload, actor, activity_context))


async def _replace(ex, payload, actor, activity_context=None):
    from .execution import CONTRACT, sealed_fields, source_scope, target_fingerprint
    from .observe import DEFAULT_POLICY
    from .activity import record
    op = payload['operation_id']
    if not isinstance(op,str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,100}',op): raise ValueError('execute_invalid')
    identity = digest({k:v for k,v in payload.items() if k != 'op'} | {'actor':actor})
    async with ex.tick_lock, ex.lock:
        if ex.error or ex.closed: raise ValueError('execute_replace_unknown')
        previous = ex.data.get('replacements',{}).get(op)
        if previous:
            if previous['identity'] != identity: raise ValueError('execute_stale')
            await reconcile(ex)
            return result(ex, ex.data['replacements'][op])
        if len(ex.data.get('replacements',{})) >= MAX_OPERATIONS: raise ValueError('execute_limit')
        observer = ex.hass.data['shabbat_flow']['observer']
        try:
            if payload['confirmed'] is not True: raise ValueError('execute_exclusions')
            reviewed = await prepare(ex, payload['source'], payload['bundle'], payload['included'])
            if reviewed['review_digest'] != payload['review_digest']: raise ValueError('execute_stale')
            old = ex.data['runs'][payload['source']['id']]
            # Preserve history; no pruning inside replacement.
            if len(ex.data['runs']) >= 20: raise ValueError('execute_limit')
            rid = uuid4().hex
            observation = await observer.start(payload['bundle'],DEFAULT_POLICY,'replacement-'+digest(op),actor,clock(),
                                               staged_for=old['observer_id'])
            # Every awaited stage may cross the cutoff or allow a registry edit.
            fresh = await prepare(ex, payload['source'], payload['bundle'], payload['included'])
            if fresh['review_digest'] != reviewed['review_digest']: raise ValueError('execute_stale')
            now = clock(); eligible(ex, payload['source'], now)
            if now >= instant(reviewed['deadline']): raise ValueError('execute_deadline')
            candidate = reviewed['candidate']; scope = source_scope(ex.hass)
            run = {k:deepcopy(candidate[k]) for k in ('bundle','included','excluded','mapping','events','contracts','start','end','recovery')}
            run.update(id=rid,contract=CONTRACT,status='armed',revision=2,armed_revision=1,request_id=op,identity=identity,actor=actor,
                       snapshot_hash=digest(run['bundle']),source_fingerprint=scope['fingerprint'],
                       qualifications={p:'Owner confirmed reviewed schedule replacement.' for p in run['included']},attestations={},
                       ledger={},blocked={},changed={},deviations={},observer_id=observation['id'],execution_policy='command_sequence',
                       target_fingerprints={p:target_fingerprint(scope,run['mapping'][p]['entity_id']) for p in run['included']},
                       created_at=now.isoformat(),armed_at=now.isoformat(),last_tick=now.isoformat(),
                       replaces=old['id'],lineage_id=old.get('lineage_id',old['id']))
            if candidate.get('temporary_usage'):run['temporary_usage']=deepcopy(candidate['temporary_usage'])
            run['sealed']=sealed_fields(run); run['approval_digest']=digest(run['sealed'])
            receipt={'operation_id':op,'identity':identity,'status':'committed','source_id':old['id'],'successor_id':rid,
                     'at':now.isoformat(),'diff':reviewed['diff'],'effects':'pending',
                     'old_observer':old['observer_id'],'new_observer':observation['id']}
            data=deepcopy(ex.data)
            data['runs'][old['id']].update(status='replaced',revision=old['revision']+1,replaced_by=rid,replaced_at=now.isoformat())
            data['runs'][rid]=run; data.setdefault('replacements',{})[op]=receipt
            async with observer.lock:
                eligible(ex,payload['source'],clock())
                if observer.closed or observer.error or observer.data['runs'][old['observer_id']]['status']!='scheduled' or observer.data['runs'][observation['id']]['status']!='staged':
                    raise ValueError('execute_replace_observer')
                if not await publish(ex,data,instant(reviewed['deadline'])): raise ValueError('execute_replace_save')
        except (ValueError,KeyError,TypeError) as exc:
            if ex.error: raise ValueError('execute_replace_unknown') from None
            code=str(exc) if str(exc).startswith('execute_') else 'execute_replace_observer'
            receipt={'operation_id':op,'identity':identity,'status':'rejected','reason':code,'at':clock().isoformat()}
            data=deepcopy(ex.data);data.setdefault('replacements',{})[op]=receipt
            if not await publish(ex,data): raise ValueError('execute_replace_unknown')
            await reconcile(ex)
            return result(ex,receipt)
        await reconcile(ex)
        record(ex.hass,'replaced',activity_context,run=run,request_id=op)
        return result(ex,ex.data['replacements'][op])
