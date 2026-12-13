"""Fictional retained evidence, without any live device access."""
from copy import deepcopy
import pytest
from test_integration import host, observation_bundle
from test_pdf import report_fixture
from custom_components.shabbat_flow.reports import climate_summary


def summary_fixture():
    run=report_fixture()
    run['bundle']['config']['rooms']={'sleep':{'en':'Bedroom','he':'חדר שינה'},'shared':{'en':'Dining','he':'אוכל'},'unused':{'en':'Unmeasured room','he':'חדר ללא מדידה'}}
    run['bundle']['config']['loads']={'a':{'physical_id':'a','display':{'room':'sleep'},'climate_rooms':['sleep','shared']}}
    run['mapping']={'a':{'entity_id':'climate.bedroom'}}
    target={'entity_id':'climate.bedroom','name':'Bedroom A/C','planner_room_id':'sleep','area_name':'Bedroom'}
    other={'entity_id':'climate.study','name':'Study A/C','planner_room_id':'study','area_name':'Study'}
    run['thermal']={'climates':[target,other],'temperature_sensors':[{'entity_id':'sensor.room','name':'Room sensor','planner_room_id':'sleep'}],'outdoor':{'entity_id':'weather.example'},'outdoor_status':'selected','samples':[]}
    for i,value in enumerate([18,20,None]):
        def sample(v):return {'status':'available','current_temperature':{'celsius':v}}
        run['thermal']['samples'].append({'due':f'2027-01-08T{10+i}:00:00Z','status':'sampled','climates':{'climate.bedroom':sample(value),'climate.study':sample(0)},'temperature_sensors':{'sensor.room':sample(21)},'outdoor':sample(8+i)})
    execution={'included':['a'],'contracts':{'a':{'thermal':{'direction':'heat','target_source':'frozen','start_delta':1.8,'stop_delta':0,'unit':'F','minimum_on':5,'minimum_off':10},'target':68,'temperature_unit':'F'}}}
    return run,execution


def test_whole_house_summary_frozen_policy_missing_samples_and_shared_rooms():
    run,execution=summary_fixture();before=deepcopy((run,execution));s=climate_summary(run,execution)
    assert (run,execution)==before
    managed=s['rows'][0];assert managed['scope']=='managed' and len(managed['rooms'])==2
    assert managed['temperature']=={'minimum':18,'maximum':20,'mean':19,'latest':20,'latest_at':'2027-01-08T11:00:00Z','valid':2,'expected':3}
    assert managed['policy']['target']==20 and managed['policy']['start_delta']==1
    assert s['rows'][1]['scope']=='other' and s['rows'][1]['temperature']['minimum']==0
    assert s['rows'][2]['kind']=='sensor' and s['rows'][2]['temperature']['mean']==21
    assert s['outdoor']['temperature']['minimum']==8 and s['outdoor']['temperature']['maximum']==10
    assert s['missing_rooms']==[{'en':'Unmeasured room','he':'חדר ללא מדידה'}]


def test_missing_and_invalid_evidence_never_becomes_zero_or_new_history():
    run,execution=summary_fixture();run['thermal']['samples'][0]['status']='missing'
    run['thermal']['samples'][1]['climates']['climate.bedroom']['current_temperature']['celsius']=float('nan')
    run['thermal']['samples'][2]['climates']['climate.bedroom']['current_temperature']['celsius']=True
    row=climate_summary(run)['rows'][0]
    assert row['temperature']['valid']==0 and row['temperature']['minimum'] is None and row['scope']=='observed' and row['policy'] is None
    run.pop('thermal');s=climate_summary(run,execution)
    assert not s['rows'] and s['outdoor']['temperature']['valid']==0 and len(s['missing_rooms'])==3


@pytest.mark.asyncio
async def test_new_observations_freeze_area_sensors_and_preserve_source_gaps(host,monkeypatch):
    from unittest.mock import AsyncMock
    from homeassistant.helpers import area_registry as ar,entity_registry as er
    from custom_components.shabbat_flow.observe import DEFAULT_POLICY
    from custom_components.shabbat_flow.ownership import instant
    from datetime import timedelta
    hass,_=host;bundle,_=observation_bundle(hass);area=ar.async_get(hass).async_create('Fictional nursery')
    empty=ar.async_get(hass).async_create('Fictional storage')
    registry=er.async_get(hass);sensor=registry.async_get_or_create('sensor','fixture','independent_temperature')
    registry.async_update_entity(sensor.entity_id,area_id=area.id)
    hass.states.async_set(sensor.entity_id,'68',{'device_class':'temperature','unit_of_measurement':'°F'})
    spy=AsyncMock(side_effect=AssertionError('Read-only collection'));monkeypatch.setattr(type(hass.services),'async_call',spy)
    observer=hass.data['shabbat_flow']['observer'];start=instant(bundle['plan']['snapshot']['preparation_start'])
    run=await observer.start(bundle,DEFAULT_POLICY,'sensor-summary-001','admin',now=start)
    result=observer.export(run['id']);source=next(s for s in result['climate_summary']['rows'] if s['kind']=='sensor')
    assert source['temperature']['minimum']==20 and source['rooms']==['Fictional nursery']
    assert 'Fictional storage' in result['climate_summary']['missing_rooms']
    assert observer.reports()['runs'][0]['climate_summary']==result['climate_summary']
    hass.states.async_set(sensor.entity_id,'unavailable')
    await observer.tick(start+timedelta(hours=1))
    source=next(s for s in observer.export(run['id'])['climate_summary']['rows'] if s['kind']=='sensor')
    assert source['temperature']['valid']==1 and source['temperature']['expected']==2
    spy.assert_not_called()

@pytest.mark.parametrize('lang',['en','he'])
def test_pdf_climate_overview_precedes_execution_details_and_keeps_all_sources(monkeypatch,lang):
    import custom_components.shabbat_flow.pdf_render as module
    run,execution=summary_fixture();execution.update(id='b'*32,status='completed',mapping={},ledger={},thermal={})
    captured=[];original=module.Text
    class CapturedText(original):
        def __init__(self,text,*args,**kwargs):captured.append(str(text));super().__init__(text,*args,**kwargs)
    monkeypatch.setattr(module,'Text',CapturedText)
    pdf=module.render_pdf({'run':run,'execution':execution},lang,'report')
    assert pdf.startswith(b'%PDF-')
    assert captured.index('סיכום טמפרטורות בכל הבית' if lang=='he' else 'Whole-house climate summary') < captured.index('יומן ביצוע' if lang=='he' else 'Execution ledger')
    assert any('Study A/C' in s for s in captured) and any('Room sensor' in s for s in captured)
    assert any('2/3' in s for s in captured) and any('19.0' in s for s in captured)
