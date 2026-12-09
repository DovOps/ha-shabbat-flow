"""Fictional frozen views; no physical device commands."""
import base64,json
from copy import deepcopy
from unittest.mock import Mock
import pytest
from aiohttp import web
from homeassistant.core import ServiceRegistry
from test_integration import host,Request,decoded
from test_execution import prepared,approved
from test_pdf import ready
from custom_components.shabbat_flow.api import ExecutionView,PdfView
from custom_components.shabbat_flow.armed_plan import project,read

@pytest.mark.asyncio
async def test_frozen_projection_draft_independence_admin_and_pdf_staleness(host,monkeypatch):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f;r=await approved(f);r=await x.arm(r['id'],r['revision'],r['approval_digest'],now)
    before=deepcopy(x.data);spy=Mock(side_effect=AssertionError('must not call devices'));monkeypatch.setattr(ServiceRegistry,'async_call',spy)
    b['config']['loads'].clear();b['plan']['availability'].clear()
    body={'op':'visual','id':r['id']};view=ExecutionView(hass)
    with pytest.raises(web.HTTPForbidden):await view.post(Request(json.dumps(body).encode(),admin=False))
    data=decoded(await view.post(Request(json.dumps(body).encode())))
    assert data['status']=='armed' and len(data['events'])==len(r['events'])
    assert {v['id'] for v in data['events']}=={v['id'] for v in r['events']}
    assert len(data['devices'])==len(r['included']) and data['devices'][0]['label']
    for bad in ('../secret','f'*32):
        assert (await view.post(Request(json.dumps({'op':'visual','id':bad}).encode()))).status==400
    store=hass.data['shabbat_flow']['pdf'];body={'op':'generate','kind':'armed','language':'he','id':r['id']}
    with pytest.raises(web.HTTPForbidden):await PdfView(hass).post(Request(json.dumps(body).encode(),admin=False))
    job=await store.start(body);assert (await ready(store,job['key']))['status']=='ready'
    file=await store.fetch(job['key'],True);assert base64.b64decode(file['base64']).startswith(b'%PDF-')
    assert x.data==before;spy.assert_not_called()
    x.data['runs'][r['id']]['status']='disarmed'
    assert read(hass,r['id'])['status']=='disarmed'
    with pytest.raises(ValueError,match='pdf_stale'):await store.fetch(job['key'],True)
    x.data['runs'].clear()
    with pytest.raises(ValueError,match='pdf_stale'):await store.fetch(job['key'],True)

@pytest.mark.asyncio
async def test_thermal_suppressed_targets_and_ledger_projection(host,monkeypatch):
    f=await prepared(host,monkeypatch);hass,x,b,p,e,c,now,report=f;r=await approved(f);run=x.data['runs'][r['id']]
    run['contracts']={p:{'domain':'climate','mode':'cool','target':22,'thermal':{'target_source':'frozen','direction':'cool','start_delta':2,'stop_delta':0.5,'minimum_on':5,'minimum_off':5,'unit':'C'}}}
    data=project(run);assert data['devices'][0]['thermal']['target']==22
    assert {e['kind'] for e in data['events']}=={'window_on','window_off'}
    run['contracts'][p]['on_suppressed']=True;run['ledger'][run['events'][0]['id']]={'status':'suppressed'}
    data=project(run);assert 'suppressed' in {e['kind'] for e in data['events']}
    assert data['events'][0]['outcome']=='suppressed'
    assert not c
