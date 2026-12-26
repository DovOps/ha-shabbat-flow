"""Read-only presentation of an exact frozen execution run; never recompiles."""
from copy import deepcopy
import re


def project(run):
    config=run['bundle']['config'];snapshot=run['bundle']['plan']['snapshot']
    loads={v['physical_id']:v for v in config['loads'].values()}
    devices=[]
    for physical in run['included']:
        load=loads.get(physical,{});display=load.get('display',{});room=display.get('room','')
        contract=run.get('contracts',{}).get(physical,{})
        domain=contract.get('domain',run['mapping'].get(physical,{}).get('entity_id','').split('.')[0])
        devices.append({'id':physical,'label':deepcopy(load.get('label',{'en':physical,'he':physical})),
                        'room':deepcopy(config.get('rooms',{}).get(room,{'en':'Other areas','he':'אזורים נוספים'})),
                        'room_id':room,'area_type':display.get('area_type','legacy'),'role':display.get('role'),
                        'category':'climate' if domain=='climate' else 'fan' if domain=='fan' or display.get('role')=='fan' else 'lighting',
                        'mode':contract.get('platform',{}).get('mode',contract.get('mode')),
                        'thermal':({**deepcopy(contract['thermal']),**({'target':contract['target']} if 'target' in contract else {})} if contract.get('thermal') else None),'suppressed':bool(contract.get('on_suppressed')),
                        'platform':{k:deepcopy(contract['platform'][k]) for k in ('name','mode','conflict','stop_conflicts') if k in contract.get('platform',{})},
                        'external_off':any(rule.get('external_release') and any(config['loads'][t]['physical_id']==physical for t in rule['targets']) for group in config['groups'].values() for rule in group['rules']),
                        'blocked':run.get('blocked',{}).get(physical)})
    by_id={d['id']:d for d in devices};events=[]
    for event in sorted(run['events'],key=lambda e:e['utc']):
        device=by_id[event['physical_id']];state=event['action'].get('state','off')
        kind='suppressed' if state=='on' and device['suppressed'] else ('window_on' if state=='on' else 'window_off') if device['thermal'] else state
        events.append({'id':event['id'],'device':event['physical_id'],'utc':event['utc'],'state':state,'kind':kind,
                       'reasons':deepcopy(event.get('reasons',[])),
                       'outcome':run.get('ledger',{}).get(event['id'],{}).get('status')})
    return {'id':run['id'],'status':run['status'],'revision':run['revision'],'snapshot_hash':run['snapshot_hash'],
            'start':run['start'],'end':run['end'],'timezone':snapshot['timezone'],
            'anchors':[{k:s[k] for k in ('id','kind','candle_lighting','sunrise','end') if k in s} for s in snapshot['segments']],
            'replaces':run.get('replaces'),'replaced_by':run.get('replaced_by'),'execution_policy':run.get('execution_policy'),
            'temporary_usage':[{**deepcopy(a),'room_label':deepcopy(config['rooms'][a['room']]), 'night_labels':{k:deepcopy(config['loads'][k]['label']) for k in a['preserve_night']}, 'sleep_source_label':deepcopy(config['rooms'][config['profiles'][a['sleep_profile']]['room']]) if a.get('sleep_profile') in config['profiles'] else None} for a in run.get('temporary_usage',{}).get('assignments',run['bundle']['plan'].get('temporary_usage',[]))],
            'temporary_reconciled':[{**deepcopy(e),'label':deepcopy(loads[e['physical_id']]['label'])} for e in run.get('temporary_usage',{}).get('reconciled',[])],
            'devices':devices,'events':events,'excluded_count':len(run.get('excluded',[])),
            'coverage':[{'id':physical,'label':deepcopy(load.get('label',{'en':physical,'he':physical})),
                         'room':deepcopy(config.get('rooms',{}).get(load.get('display',{}).get('room'),{'en':'Other areas','he':'אזורים נוספים'})),
                         'room_id':load.get('display',{}).get('room',''),'area_type':load.get('display',{}).get('area_type','legacy'),'role':load.get('display',{}).get('role'),
                         'category':'lighting' if load.get('kind')=='binary' and load.get('display',{}).get('role') in (None,'main_lights','night_lights') else 'other',
                         'included':physical in run['included']}
                        for physical,load in loads.items()]}


def read(hass,rid):
    if not isinstance(rid,str) or not re.fullmatch('[a-f0-9]{32}',rid):raise ValueError('execute_invalid')
    executor=hass.data['shabbat_flow']['executor']
    if executor.error:raise ValueError('execute_store')
    run=executor.data['runs'].get(rid)
    if not run or run.get('kind') in ('rehearsal','restore'):raise ValueError('execute_missing')
    return project(run)


def listing(executor):
    """Enrich only the copied API presentation with frozen friendly names."""
    result=executor.listing()
    for row in result['runs']:
        run=executor.data['runs'].get(row['id'],{})
        loads={v['physical_id']:v for v in run.get('bundle',{}).get('config',{}).get('loads',{}).values()}
        for physical,target in row.get('mapping',{}).items():
            if loads.get(physical,{}).get('label'):
                target['name']=deepcopy(loads[physical]['label'])
                if row.get('next_event') and row['next_event']['entity_id']==target.get('entity_id'):
                    row['next_event']['name']=deepcopy(target['name'])
    return result
