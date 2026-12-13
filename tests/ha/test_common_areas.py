from copy import deepcopy
import json
import pytest
from aiohttp import web
from test_integration import host,fixtures,room,wizard_room,Request,decoded,ROOT
from custom_components.shabbat_flow.const import DOMAIN
from custom_components.shabbat_flow.household import inventory,empty_settings,validate_settings,workspace,common_area_catalog,apply_common_lighting,internal_id
from custom_components.shabbat_flow.api import HouseholdPlanView,HouseholdView
from custom_components.shabbat_flow.engine.schedule import compile_schedule


def setup(hass):
    bed,hall,light,shared=fixtures(hass)
    hallway=wizard_room(room(lights=[shared.id]),service=True)
    hallway['setup']['area_type']='hallway'
    bedroom=wizard_room(room(['sleeping'],[light.id]))
    rooms={bed.id:bedroom,hall.id:hallway};inv=inventory(hass)
    saved={**empty_settings(),'rooms':rooms,'bindings':validate_settings(rooms,inv)}
    hass.data[DOMAIN]['household']=saved
    snap=json.loads((ROOT/'examples/period-preview.json').read_text())['plan']['snapshot']
    b=workspace(saved,inv,snap);b['plan']['availability'][0]['state']='home'
    for m in b['plan']['meals']:m['choice']='none'
    return hall,shared,saved,inv,b

@pytest.mark.asyncio
async def test_unscheduled_and_disabled_common_areas_stay_visible(host):
    hass,_=host;hall,shared,saved,inv,b=setup(hass)
    a=common_area_catalog(saved,inv)[0]
    assert a['ready'] and a['lights'][0]['id'] in b['config']['loads']
    assert not any(e['physical_id']==a['lights'][0]['id'] for e in compile_schedule(**b)['events'])
    saved['rooms'][hall.id]['enabled']=False
    result=decoded(await HouseholdView(hass).get(Request()))
    assert result['common_areas'][0]['enabled'] is False and result['common_areas'][0]['ready'] is False

@pytest.mark.asyncio
async def test_refresh_one_room_lighting_preserves_plan_and_exclusion(host):
    hass,_=host;hall,shared,saved,inv,b=setup(hass);original=deepcopy(b)
    saved['rooms'][hall.id]['setup']['home']=True
    saved_before=deepcopy(saved)
    updated=apply_common_lighting(b,hall.id,saved,inv)
    assert b==original and saved==saved_before and updated['plan']==b['plan']
    lid=internal_id('load_',shared.id)
    events=compile_schedule(**updated)['events'];assert any(e['physical_id']==lid for e in events)
    assert updated['config']['profiles']==b['config']['profiles']
    assert apply_common_lighting(updated,hall.id,saved,inv)==updated
    updated['config']['loads'][lid]['lighting_disabled']=True
    again=apply_common_lighting(updated,hall.id,saved,inv)
    assert again['config']['loads'][lid]['lighting_disabled']
    assert not any(e['physical_id']==lid for e in compile_schedule(**again)['events'])
    view=HouseholdPlanView(hass);body={'op':'apply_common_lighting','area':hall.id,'bundle':b}
    with pytest.raises(web.HTTPForbidden):await view.post(Request(json.dumps(body).encode(),admin=False))
    result=await view.post(Request(json.dumps(body).encode()));assert result.status==200
    assert hass.data[DOMAIN]['household']==saved_before
    assert hass.data[DOMAIN]['executor'].listing()['runs']==[]
    assert (await view.post(Request(json.dumps({**body,'area':'missing'}).encode()))).status==400

@pytest.mark.asyncio
async def test_common_lighting_refresh_keeps_unrelated_hvac_rules_and_rejects_orphans(host):
    hass,_=host;hall,shared,saved,inv,b=setup(hass)
    # A fictional extra weekly choice is preserved byte-for-byte.
    b['plan']['language']='he';b['plan']['meals'][0]['choice']='hosting'
    before=deepcopy(b['plan']);saved['rooms'][hall.id]['setup']['home']=True
    result=apply_common_lighting(b,hall.id,saved,inv)
    assert result['plan']==before
    lid=internal_id('load_',shared.id)
    b['plan']['flex']={'version':1,'windows':[],'meals':[],'overrides':[{'load':lid,'mode':'unchanged'}],'feedback':[]}
    saved['rooms'][hall.id]['roles']['main_lights']=[]
    with pytest.raises(ValueError):apply_common_lighting(b,hall.id,saved,inv)

@pytest.mark.asyncio
async def test_refresh_shared_lighting_preserves_weekly_hvac_and_room_times(host):
    from homeassistant.helpers import entity_registry as er
    hass,_=host;hall,shared,saved,inv,b=setup(hass)
    ac=er.async_get(hass).async_get_or_create('climate','test','fictional-room-ac')
    er.async_get(hass).async_update_entity(ac.entity_id,area_id=hall.id)
    hass.states.async_set(ac.entity_id,'off',{'hvac_modes':['off','cool','heat'],'temperature':22})
    r=saved['rooms'][hall.id];r['purposes']=['recreation'];r['roles']['hvac']=[ac.id];r['hvac']['mode']='preserve'
    inv=inventory(hass);saved['bindings']=validate_settings(saved['rooms'],inv)
    b=workspace(saved,inv,b['plan']['snapshot']);b['plan']['availability'][0]['state']='home'
    for m in b['plan']['meals']:m['choice']='none'
    rid=internal_id('room_',hall.id);pid=next(k for k,v in b['config']['profiles'].items() if v['room']==rid)
    seg=b['plan']['snapshot']['segments'][0]
    b['plan']['room_uses']=[{'id':'common_use','room':rid,'purpose':'recreation','control':'planner','profile':pid,'segment':seg['id'],'start':seg['candle_lighting'],'end':seg['sunrise']}]
    hvac_id=internal_id('load_',ac.id);b['config']['loads'][hvac_id]['climate_disabled']=True
    before=deepcopy(b);r['setup']['home']=True
    updated=apply_common_lighting(b,hall.id,saved,inv)
    assert b==before and updated['plan']==b['plan']
    assert updated['config']['loads'][hvac_id]==b['config']['loads'][hvac_id]
    old_events=compile_schedule(**b)['events'];new_events=compile_schedule(**updated)['events'];light_id=internal_id('load_',shared.id)
    assert [e for e in old_events if e['physical_id']!=light_id]==[e for e in new_events if e['physical_id']!=light_id]

@pytest.mark.asyncio
async def test_catalog_groups_use_configured_types_and_legacy_bathroom_semantics(host):
    hass,_=host;hall,shared,saved,inv,b=setup(hass)
    assert common_area_catalog(saved,inv)[0]['category']=='hallway'
    saved['rooms'][hall.id]['setup']['area_type']='bathroom'
    assert common_area_catalog(saved,inv)[0]['category']=='bathroom'
    saved['rooms'][hall.id]['setup']['area_type']='common'
    assert common_area_catalog(saved,inv)[0]['category']=='common'
    saved['rooms'][hall.id]['setup']['area_type']='legacy'
    assert common_area_catalog(saved,inv)[0]['category']=='bathroom'
    saved['rooms'][hall.id]['enabled']=False
    assert common_area_catalog(saved,inv)[0]['category']=='bathroom'

@pytest.mark.asyncio
async def test_hallway_default_is_night_only_home_clipped_and_preserves_explicit_choices(host):
    from homeassistant.helpers import entity_registry as er
    from custom_components.shabbat_flow.household import room_phases
    hass,_=host;hall,shared,saved,inv,b=setup(hass)
    night=er.async_get(hass).async_get_or_create('light','test','fictional-hall-night')
    er.async_get(hass).async_update_entity(night.entity_id,area_id=hall.id)
    hass.states.async_set(night.entity_id,'off',{})
    r=saved['rooms'][hall.id];r['roles']['night_lights']=[night.id]
    inv=inventory(hass);saved['bindings']=validate_settings(saved['rooms'],inv)
    original=deepcopy(saved);old_bundle=deepcopy(b)
    updated=apply_common_lighting(b,hall.id,saved,inv)
    assert saved==original and b==old_bundle
    policy=room_phases(r);assert policy['night']=='home' and policy['night_start']==policy['night_end']==0
    events=compile_schedule(**updated)['events'];nid=internal_id('load_',night.id);mid=internal_id('load_',shared.id)
    own=[e for e in events if e['physical_id']==nid]
    assert own and not any(e['physical_id']==mid for e in events)
    seg=b['plan']['snapshot']['segments'][0]
    from datetime import datetime
    assert datetime.fromisoformat(own[0]['utc'])==datetime.fromisoformat(seg['candle_lighting'])
    assert datetime.fromisoformat(own[1]['utc'])==datetime.fromisoformat(seg['sunrise'])
    away=deepcopy(updated)
    for a in away['plan']['availability']:a['state']='away'
    assert not any(e['physical_id']==nid for e in compile_schedule(**away)['events'])
    r['setup']['phases']={**policy,'night':'none','night_end':45}
    assert room_phases(r)['night']=='none' and room_phases(r)['night_end']==45
    del r['setup']['phases'];r['setup']['home']=True
    assert room_phases(r)['night']=='none'


@pytest.mark.asyncio
async def test_daytime_and_late_evening_profiles_are_independent(host):
    from datetime import datetime,timedelta
    hass,_=host
    bed,hall,light,shared=fixtures(hass)
    r=wizard_room(room(['recreation'],[light.id]),service=True)
    r['setup']['area_type']='common'
    r['roles']['night_lights']=[shared.id]
    rooms={bed.id:r};inv=inventory(hass)
    saved={**empty_settings(),'rooms':rooms,'bindings':validate_settings(rooms,inv)}
    snap=json.loads((ROOT/'examples/period-preview.json').read_text())['plan']['snapshot']
    b=workspace(saved,inv,snap);assert b['config']['nap_nightlights'] is True
    b['plan']['availability'][0]['state']='home'
    for m in b['plan']['meals']:m['choice']='none'
    profiles=b['config']['profiles'];seg=snap['segments'][0]
    evening_id,evening=next((k,v) for k,v in profiles.items() if v['label']['en']=='Late evening')
    assert evening['window']['end']['offset_minutes']==420
    ordinary=next(v for v in profiles.values() if v['label']['en']=='Evening')
    assert ordinary['window']['end']['offset_minutes']==360
    for title,offset in [('Morning',120),('Late morning',240),('All day',0)]:
        pid,p=next((k,v) for k,v in profiles.items() if v['label']['en']==title)
        assert p['purpose']=='other' and p['window']['start']['offset_minutes']==offset and p['window']['end']=={'anchor':'end','offset_minutes':0}
        start=(datetime.fromisoformat(seg['sunrise'])+timedelta(minutes=offset)).isoformat()
        b['plan']['room_uses']=[{'id':'daytime','room':p['room'],'purpose':'other','segment':seg['id'],'control':'planner','profile':pid,'start':start,'end':seg['end']},
            {'id':'evening','room':p['room'],'purpose':'recreation','segment':seg['id'],'control':'planner','profile':evening_id,'start':seg['candle_lighting'],'end':(datetime.fromisoformat(seg['candle_lighting'])+timedelta(minutes=420)).isoformat()}]
        compiled=compile_schedule(**b)
        assert not any(i['code']=='room_overlap' for i in compiled['issues'])
        events=[e for e in compiled['events'] if e['physical_id']==internal_id('load_',light.id)]
        assert any(e['local']==start and e['action']['state']=='on' for e in events)
        assert not any(e['physical_id']==internal_id('load_',shared.id) and any(r['id']=='daytime' for r in e['reasons']) for e in compiled['events'])
