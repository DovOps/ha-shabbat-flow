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
                        'category':'climate' if domain=='climate' else 'fan' if domain=='fan' else 'lighting',
                        'mode':contract.get('platform',{}).get('mode',contract.get('mode')),
                        'thermal':({**deepcopy(contract['thermal']),**({'target':contract['target']} if 'target' in contract else {})} if contract.get('thermal') else None),'suppressed':bool(contract.get('on_suppressed')),
                        'platform':{k:deepcopy(contract['platform'][k]) for k in ('name','mode','conflict') if k in contract.get('platform',{})},
                        'external_off':any(rule.get('external_release') and any(config['loads'][t]['physical_id']==physical for t in rule['targets']) for group in config['groups'].values() for rule in group['rules']),
                        'blocked':run.get('blocked',{}).get(physical)})
    by_id={d['id']:d for d in devices};events=[]
    for event in sorted(run['events'],key=lambda e:(e['utc'],e['physical_id'],e['id'])):
        device=by_id[event['physical_id']];state=event['action'].get('state','off')
        kind='suppressed' if state=='on' and device['suppressed'] else ('window_on' if state=='on' else 'window_off') if device['thermal'] else state
        events.append({'id':event['id'],'device':event['physical_id'],'utc':event['utc'],'state':state,'kind':kind,
                       'outcome':run.get('ledger',{}).get(event['id'],{}).get('status')})
    return {'id':run['id'],'status':run['status'],'revision':run['revision'],'snapshot_hash':run['snapshot_hash'],
            'start':run['start'],'end':run['end'],'timezone':snapshot['timezone'],
            'anchors':[{k:s[k] for k in ('id','kind','candle_lighting','sunrise','end') if k in s} for s in snapshot['segments']],
            'devices':devices,'events':events,'excluded_count':len(run.get('excluded',[]))}


def read(hass,rid):
    if not isinstance(rid,str) or not re.fullmatch('[a-f0-9]{32}',rid):raise ValueError('execute_invalid')
    executor=hass.data['shabbat_flow']['executor']
    if executor.error:raise ValueError('execute_store')
    run=executor.data['runs'].get(rid)
    if not run or run.get('kind') in ('rehearsal','restore'):raise ValueError('execute_missing')
    return project(run)
