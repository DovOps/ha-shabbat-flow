"""Admin Settings persistence and explicit draft application; no physical devices."""
from copy import deepcopy
import json
from unittest.mock import AsyncMock
import pytest
from aiohttp import web
from homeassistant.helpers.storage import Store
from test_integration import host, fixtures, room, Request, decoded, ROOT
from custom_components.shabbat_flow.api import ClimateSettingsView, HouseholdView
from custom_components.shabbat_flow.const import DOMAIN
from custom_components.shabbat_flow.household import inventory, validate_settings, workspace

DEFAULTS={'scope':'one_system','direction':'heat','conflict':'align'}
def request(body,admin=True):return Request(json.dumps(body).encode(),admin=admin)

@pytest.mark.asyncio
async def test_defaults_auth_revision_persistence_and_room_save(host):
    hass,entry=host;view=ClimateSettingsView(hass);before=deepcopy(hass.data[DOMAIN]['household'])
    assert decoded(await view.get(Request()))=={'revision':0,'defaults':None,'units':[]}
    with pytest.raises(web.HTTPForbidden):await view.get(Request(admin=False))
    payload={'op':'save','revision':0,'defaults':DEFAULTS}
    with pytest.raises(web.HTTPForbidden):await view.post(request(payload,False))
    assert decoded(await view.post(request(payload)))=={'revision':1,'defaults':DEFAULTS,'units':[]}
    assert (await view.post(request(payload))).status==409
    assert hass.data[DOMAIN]['household']['rooms']==before['rooms']
    bed,bath,light,shared=fixtures(hass);inv=inventory(hass)
    result=await HouseholdView(hass).post(request({'revision':1,'inventory_revision':inv['revision'],'rooms':{bed.id:room(['sleeping'],[light.id])}}))
    assert result.status==200
    saved=await Store(hass,1,DOMAIN+'.household').async_load()
    assert saved['climate_defaults']==DEFAULTS and saved['revision']==2
    hass.data[DOMAIN]['household_store'].async_save=AsyncMock(side_effect=OSError())
    result=await view.post(request({'op':'save','revision':2,'defaults':None}))
    assert result.status==500 and hass.data[DOMAIN]['household']==saved

@pytest.mark.asyncio
async def test_apply_draft_and_new_workspace_without_mutating_any_run(host):
    hass,_=host;view=ClimateSettingsView(hass)
    b=json.loads((ROOT/'examples/period-preview.json').read_text());before=deepcopy(b)
    assert (await view.post(request({'op':'apply','bundle':b}))).status==400
    await view.post(request({'op':'save','revision':0,'defaults':DEFAULTS}))
    result=decoded(await view.post(request({'op':'apply','bundle':b})))['bundle']
    assert b==before and result['plan']==before['plan']
    assert result['config']['climate_platforms']['whole_home']['strategy']=='heat'
    assert hass.data[DOMAIN]['executor'].listing()['runs']==[]
    assert hass.data[DOMAIN]['household']['revision']==1
    bed,bath,light,shared=fixtures(hass)
    from homeassistant.helpers import entity_registry as er
    e=er.async_get(hass).async_get_or_create('climate','test','example-heat')
    e=er.async_get(hass).async_update_entity(e.entity_id,area_id=bed.id)
    hass.states.async_set(e.entity_id,'off',{'hvac_modes':['off','heat'],'min_temp':16,'max_temp':30})
    r=room(['sleeping'],[light.id]);r['roles']['hvac']=[e.id];r['hvac']['mode']='preserve'
    inv=inventory(hass);settings={**hass.data[DOMAIN]['household'],'rooms':{bed.id:r},'bindings':validate_settings({bed.id:r},inv)}
    generated=workspace(settings,inv,b['plan']['snapshot'])
    group=generated['config']['climate_platforms']['whole_home'];assert len(group['members'])==1 and group['strategy']=='heat'

@pytest.mark.asyncio
async def test_reject_dynamic_shared_and_malformed_settings(host):
    hass,_=host;view=ClimateSettingsView(hass)
    for value in [{**DEFAULTS,'direction':'auto'},True,{'extra':1}]:
        assert (await view.post(request({'op':'save','revision':0,'defaults':value}))).status==400
    for body in [{},[],None,{'op':'apply','bundle':{}},{'op':'save','revision':False,'defaults':None}]:
        assert (await view.post(request(body))).status==400
    assert hass.data[DOMAIN]['household']['revision']==0


@pytest.mark.asyncio
async def test_clearance_defaults_explicit_application_and_false_validation(host):
    hass,_=host;view=ClimateSettingsView(hass)
    value={**DEFAULTS,'stop_conflicts':True}
    assert decoded(await view.post(request({'op':'save','revision':0,'defaults':value})))['defaults']==value
    b=json.loads((ROOT/'examples/period-preview.json').read_text());before=deepcopy(b)
    result=decoded(await view.post(request({'op':'apply','bundle':b})))['bundle']
    assert result['config']['climate_platforms']['whole_home']['stop_conflicts'] is True
    assert b==before and result['plan']==b['plan']
    invalid={**value,'stop_conflicts':'yes'}
    assert (await view.post(request({'op':'save','revision':1,'defaults':invalid}))).status==400
    assert hass.data[DOMAIN]['household']['climate_defaults']==value
