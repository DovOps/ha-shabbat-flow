from copy import deepcopy
from datetime import datetime,timedelta,timezone
import json
from unittest.mock import AsyncMock
import pytest
from aiohttp import web
from homeassistant.core import SupportsResponse
from homeassistant.components.weather import WeatherEntityFeature
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from test_integration import host, fixtures, room, Request, decoded, ROOT
from custom_components.shabbat_flow.api import ClimateDirectionView, ClimateSettingsView, HouseholdView
from custom_components.shabbat_flow.const import DOMAIN
from custom_components.shabbat_flow.household import inventory,validate_settings,workspace
from custom_components.shabbat_flow.climate_advice import target_values


def request(body,admin=True):return Request(json.dumps(body).encode(),admin=admin)
def snapshot():return json.loads((ROOT/'examples/period-preview.json').read_text())['plan']['snapshot']

def setup_targets(hass):
    bed,bath,light,shared=fixtures(hass)
    registry=er.async_get(hass);ac=registry.async_get_or_create('climate','test','fictional-indoor')
    ac=registry.async_update_entity(ac.entity_id,area_id=bed.id)
    hass.states.async_set(ac.entity_id,'off',{'temperature':22,'hvac_modes':['off','heat','cool'],'min_temp':16,'max_temp':30})
    r=room(['sleeping'],[light.id]);r['roles']['hvac']=[ac.id];r['hvac']['mode']='preserve'
    hass.data[DOMAIN]['household'].update(rooms={bed.id:r},bindings=validate_settings({bed.id:r},inventory(hass)))
    return ac

@pytest.mark.asyncio
@pytest.mark.parametrize("features", [2, WeatherEntityFeature.FORECAST_DAILY | WeatherEntityFeature.FORECAST_HOURLY])
async def test_forecast_is_admin_read_only_and_never_sets_a_direction(host, features):
    hass,_=host;ac=setup_targets(hass);view=ClimateDirectionView(hass);snap=snapshot();calls=[]
    hass.states.async_set('weather.example','sunny',{'temperature_unit':'°C','supported_features':features})
    async def forecasts(call):
        calls.append((call.domain,call.service,dict(call.data)))
        at=datetime.fromisoformat(snap['preparation_start']).replace(minute=0,second=0);rows=[]
        while at<datetime.fromisoformat(snap['end']):rows.append({'datetime':at.isoformat(),'temperature':15});at+=timedelta(hours=1)
        return {'weather.example':{'forecast':rows}}
    hass.services.async_register('weather','get_forecasts',forecasts,supports_response=SupportsResponse.ONLY)
    before=deepcopy(hass.data[DOMAIN]['household'])
    body={'op':'forecast','snapshot':snap,'entity_id':'weather.example','margin_c':3}
    with pytest.raises(web.HTTPForbidden):await view.post(request(body,False))
    with pytest.raises(web.HTTPForbidden):await view.get(Request(admin=False))
    listing=decoded(await view.get(Request()))
    assert listing['choice'] is None and listing['sources'][0]['hourly'] is True
    result=decoded(await view.post(request(body)))
    assert result['direction']=='heat' and result['known_targets']==1 and result['target_low_c']==22
    assert calls==[('weather','get_forecasts',{'entity_id':'weather.example','type':'hourly'})]
    assert hass.data[DOMAIN]['household']==before and hass.states.get(ac.entity_id).state=='off'
    assert hass.data[DOMAIN]['executor'].listing()['runs']==[]
    assert (await view.post(request({**body,'entity_id':'climate.example'}))).status==400
    assert (await view.post(request({**body,'margin_c':False}))).status==400
    assert len(calls)==1
    hass.services.async_remove('weather','get_forecasts')
    assert decoded(await view.post(request(body)))['error']=='climate_forecast_unavailable'

@pytest.mark.asyncio
async def test_save_period_revision_defaults_workspace_and_apply_boundaries(host):
    hass,_=host;setup_targets(hass);view=ClimateDirectionView(hass);snap=snapshot()
    defaults={'scope':'one_system','direction':'cool','conflict':'align'}
    body={'op':'save','snapshot':snap,'direction':'heat','revision':0}
    assert decoded(await view.post(request(body)))['error']=='climate_shared_required'
    hass.data[DOMAIN]['household']['climate_defaults']=defaults
    before=deepcopy(hass.data[DOMAIN]['household']);result=decoded(await view.post(request(body)))
    assert result['choice']['direction']=='heat' and result['defaults']==defaults and result['revision']==1
    assert (await view.post(request(body))).status==409
    current=hass.data[DOMAIN]['household'];assert current['rooms']==before['rooms']
    generated=workspace(current,inventory(hass),snap)
    assert generated['config']['climate_platforms']['whole_home']['strategy']=='heat'
    bundle=json.loads((ROOT/'examples/period-preview.json').read_text());old=deepcopy(bundle)
    applied=decoded(await ClimateSettingsView(hass).post(request({'op':'apply','bundle':bundle})))['bundle']
    assert applied['config']['climate_platforms']['whole_home']['strategy']=='heat'
    assert bundle==old and applied['plan']==old['plan']
    inv=inventory(hass)
    saved=await HouseholdView(hass).post(request({'revision':1,'inventory_revision':inv['revision'],'rooms':current['rooms']}))
    assert saved.status==200 and hass.data[DOMAIN]['household']['climate_period']==result['choice']
    persisted=await Store(hass,1,DOMAIN+'.household').async_load()
    assert persisted['climate_period']==result['choice']
    hass.data[DOMAIN]['household_store'].async_save=AsyncMock(side_effect=OSError())
    assert (await view.post(request({**body,'revision':2,'direction':'cool'}))).status==500
    assert hass.data[DOMAIN]['household']==persisted
    for mode in ['auto','dry',True]:assert (await view.post(request({**body,'revision':2,'direction':mode}))).status==400
    assert hass.data[DOMAIN]['executor'].listing()['runs']==[]

@pytest.mark.asyncio
async def test_target_unknown_and_profile_priority(host):
    hass,_=host;ac=setup_targets(hass)
    assert target_values(hass)==([22],0)
    room=next(iter(hass.data[DOMAIN]['household']['rooms'].values()))
    room['hvac'].update(mode='cool',temperature=21.5)
    assert target_values(hass)==([21.5],0)
    room['hvac']['mode']='preserve';hass.states.async_set(ac.entity_id,'unavailable',{'temperature':22})
    assert target_values(hass)==([],1)

@pytest.mark.asyncio
async def test_settings_owns_topology_and_rejects_unknown_members(host):
    hass,_=host;setup_targets(hass);settings=ClimateSettingsView(hass)
    response=decoded(await settings.get(Request()));units=response['units'];assert len(units)==1
    defaults={'scope':'groups','direction':'cool','conflict':'align','systems':{'outdoor_1':{'name':'Example outdoor system','members':[units[0]['id']]}}}
    assert (await settings.post(request({'op':'save','revision':0,'defaults':defaults}))).status==200
    result=await ClimateDirectionView(hass).post(request({'op':'save','revision':1,'snapshot':snapshot(),'direction':'heat'}))
    assert result.status==200
    bundle=workspace(hass.data[DOMAIN]['household'],inventory(hass),snapshot())
    assert bundle['config']['climate_platforms']['outdoor_1']['strategy']=='heat'
    invalid=deepcopy(defaults);invalid['systems']['outdoor_1']['members'].append('unmapped')
    assert (await settings.post(request({'op':'save','revision':2,'defaults':invalid}))).status==400
    assert hass.data[DOMAIN]['household']['climate_defaults']==defaults


@pytest.mark.asyncio
@pytest.mark.parametrize("features", [None, True, "2", 2.0, {}, WeatherEntityFeature.FORECAST_DAILY])
async def test_forecast_capability_rejects_malformed_or_nonhourly_flags(host, features):
    hass,_=host
    hass.states.async_set('weather.example','sunny',{'supported_features':features})
    result=decoded(await ClimateDirectionView(hass).get(Request()))
    assert result['sources'][0]['hourly'] is False
