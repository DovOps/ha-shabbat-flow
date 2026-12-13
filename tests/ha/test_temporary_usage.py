"""Frozen temporary assignments use existing execution; synthetic devices only."""
from copy import deepcopy
import json
from datetime import timedelta
import pytest
from test_integration import host,ROOT
from test_execution import prepared,approved
from custom_components.shabbat_flow.engine.schedule import compile_schedule
from custom_components.shabbat_flow.execution import load_store
from custom_components.shabbat_flow.armed_plan import project
from custom_components.shabbat_flow.pdf_render import render_pdf

@pytest.mark.asyncio
async def test_temporary_preview_approval_frozen_reload_and_new_workspace(host,monkeypatch):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f
    room=next(iter(b['config']['rooms']));snapshot=b['plan']['snapshot'];seg=snapshot['segments'][0]
    b['plan']['temporary_usage']=[{'id':'overnight','room':room,'profile':'sleeping','segment':seg['id'],'start':'2027-01-07T22:30:00+02:00','end':'2027-01-08T09:00:00+02:00','lighting':'off','hvac':'ordinary','sleep_profile':None,'preserve_night':[],'note':'Fictional sleepover'}]
    preview=compile_schedule(**b);report=await x.review(b,now);r=await approved((*f[:-1],report))
    assert r['events']==[v for v in preview['events'] if v['physical_id']==p]
    r=await x.arm(r['id'],r['revision'],r['approval_digest'],now)
    before=deepcopy(x.data);b['plan']['temporary_usage'][0]['note']='Edited draft only';b['plan']['temporary_usage']=[]
    loaded=load_store(x.path);frozen=loaded['runs'][r['id']]
    assert frozen['bundle']['plan']['temporary_usage'][0]['note']=='Fictional sleepover'
    assert frozen['temporary_usage']==preview['temporary_usage']
    view=project(frozen);assert view['temporary_usage'][0]['room_label']==frozen['bundle']['config']['rooms'][room]
    assert [v['id'] for v in view['events']]==[v['id'] for v in r['events']]
    view['temporary_usage'][0]['note']='Projection only';assert x.data==before and not c
    from custom_components.shabbat_flow.household import workspace,inventory
    fresh=workspace(hass.data['shabbat_flow']['household'],inventory(hass),snapshot)
    assert 'temporary_usage' not in fresh['plan']

@pytest.mark.parametrize('lang',['en','he'])
def test_temporary_preview_and_frozen_pdf(lang):
    b=json.loads((ROOT/'examples/temporary-usage.json').read_text());result=compile_schedule(**b)
    run={'id':'a'*32,'revision':1,'snapshot_hash':'fictional','status':'approved','bundle':b,'included':sorted({e['physical_id'] for e in result['events']}),'excluded':[],'mapping':{l['physical_id']:{'entity_id':('climate.' if l['kind']=='hvac_power' else 'light.')+l['physical_id']} for l in b['config']['loads'].values()},'events':result['events'],'ledger':{},'blocked':{},'start':b['plan']['snapshot']['preparation_start'],'end':b['plan']['snapshot']['end']}
    run['temporary_usage']=deepcopy(result['temporary_usage'])
    before=deepcopy(run);assert render_pdf({'bundle':b},lang,'preview').startswith(b'%PDF-')
    projection=project(run);assert projection['temporary_usage']
    assert render_pdf(projection,lang,'armed').startswith(b'%PDF-')
    assert run==before

@pytest.mark.asyncio
async def test_replacement_retains_new_frozen_temporary_explanation(host,monkeypatch):
    from test_replacement import fixture
    from custom_components.shabbat_flow import replacement as rp
    f,old,review,payload=await fixture(host,monkeypatch);hass,x,b,p,e,c,now,_=f
    candidate=payload['bundle'];room=next(iter(candidate['config']['rooms']))
    candidate['plan']['temporary_usage']=[{'id':'overnight','room':room,'profile':'sleeping','segment':'day_1','start':'2027-01-07T22:30:00+02:00','end':'2027-01-08T09:00:00+02:00','lighting':'off','hvac':'ordinary','sleep_profile':None,'preserve_night':[],'note':'Fictional replacement'}]
    review=await rp.review(x,payload['source'],candidate,[p]);payload['review_digest']=review['review_digest']
    response=await rp.replace(x,payload,'owner');assert response['status']=='committed'
    run=x.data['runs'][response['successor_id']]
    assert run['temporary_usage']==compile_schedule(**candidate)['temporary_usage']
    assert load_store(x.path)==x.data
    assert x.data['runs'][old['id']]['sealed']==old['sealed'] and not c
