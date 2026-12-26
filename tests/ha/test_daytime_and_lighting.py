"""Fictional bedrooms and bathrooms. No external calls."""
import asyncio
from copy import deepcopy
from datetime import timedelta
import json
from types import SimpleNamespace

from homeassistant.helpers import entity_registry as er
import pytest

from custom_components.shabbat_flow.armed_plan import project
from custom_components.shabbat_flow.engine.schedule import compile_schedule
from custom_components.shabbat_flow.execution import load_store
from custom_components.shabbat_flow.household import (
    bathroom_policy, empty_settings, internal_id, inventory, validate_settings, workspace,
)
from custom_components.shabbat_flow.ownership import instant
from test_integration import ROOT, fixtures, host, room, wizard_room


def setup_workspace(hass, rooms, days=1):
    inv = inventory(hass)
    saved = {**empty_settings(), 'rooms':rooms, 'bindings':validate_settings(rooms,inv), 'post_shutoff':True}
    hass.data['shabbat_flow']['household'] = saved
    snapshot = json.loads((ROOT/'examples/period-preview.json').read_text())['plan']['snapshot']
    snapshot['segments'] = snapshot['segments'][:days]
    snapshot['end'] = snapshot['segments'][-1]['end']
    bundle = workspace(saved, inv, snapshot)
    bundle['plan']['availability'][0]['state'] = 'home'
    for meal in bundle['plan']['meals']:
        meal['choice'] = 'none'
    return bundle


def device(hass, area, domain, name):
    reg = er.async_get(hass)
    entity = reg.async_get_or_create(domain, 'test', name)
    entity = reg.async_update_entity(entity.entity_id, area_id=area.id)
    hass.states.async_set(entity.entity_id, 'off')
    return entity


def bedroom(hass):
    bed, _, main, _ = fixtures(hass)
    fan = device(hass, bed, 'switch', 'fictional_fan')
    ac = device(hass, bed, 'climate', 'fictional_ac')
    r = wizard_room(room(['sleeping'], [main.id]))
    r['roles'].update(fans=[fan.id], hvac=[ac.id])
    r['hvac'].update(mode='temperature', lead_minutes=15)
    r['setup'].update(daytime_defaults={'hvac':True,'fans':True}, sleep_fan_defaults={fan.id:'on'})
    return bed, r, internal_id('load_',fan.id), internal_id('load_',ac.id)


def times(bundle, physical):
    result = compile_schedule(**bundle)
    assert result['complete']
    return [(e['local'][5:16], e['action']['state']) for e in result['events'] if e['physical_id']==physical]


@pytest.mark.asyncio
async def test_daytime_without_sleep_partial_home_multiday_and_override(host):
    hass, _ = host
    bed, r, fan, ac = bedroom(hass)
    b = setup_workspace(hass,{bed.id:r},2)
    rid = internal_id('room_',bed.id)
    p = b['plan']
    r['setup']['daytime_defaults'].clear()
    assert b['config']['daytime_defaults'][rid] == {'hvac':True,'fans':True}
    first, second = p['snapshot']['segments']
    p['daytime_overrides'] = {second['id']:{rid:{'fans':False}}}
    boundary = first['end'][5:16]
    p['availability'] = [
        dict(id='early', state='home', start=p['snapshot']['preparation_start'], end='2027-01-08T10:00:00+02:00'),
        dict(id='out', state='away', start='2027-01-08T10:00:00+02:00', end='2027-01-08T12:30:00+02:00'),
        dict(id='late', state='home', start='2027-01-08T12:30:00+02:00', end=second['end'])]
    expected = [('01-08T06:00','on'),('01-08T10:00','off'),('01-08T12:30','on'),(boundary,'off')]
    assert times(b, fan) == expected
    assert times(b, ac) == expected + [(second['sunrise'][5:16],'on'),(second['end'][5:16],'off')]
    events = compile_schedule(**b)['events']
    assert {e['physical_id'] for e in events} == {fan,ac}
    assert all(e['reasons'][0]['kind']=='daytime' for e in events)
    b['config']['loads'][ac]['climate_disabled'] = True
    assert times(b, ac) == []
    p['flex'] = dict(version=1,windows=[],meals=[],overrides=[dict(load=fan,mode='replace')],feedback=[])
    assert times(b, fan) == []


@pytest.mark.asyncio
async def test_daytime_joins_rest_and_respects_off_override_and_final_policy(host):
    hass, _ = host
    bed, r, fan, ac = bedroom(hass)
    b = setup_workspace(hass,{bed.id:r})
    p = b['plan']
    common = dict(room=internal_id('room_',bed.id), profile=next(iter(b['config']['profiles'])), segment='day_1')
    p['room_uses'] = [dict(common, id='overnight', control='planner', purpose='sleeping',
        start='2027-01-07T22:00:00+02:00', end='2027-01-08T08:00:00+02:00')]
    p['naps'] = [dict(common, id='rest', lead_minutes=15, bathroom_targets=[],
        start='2027-01-08T13:30:00+02:00', end='2027-01-08T15:00:00+02:00')]
    end = p['snapshot']['end'][5:16]
    assert times(b,fan) == [('01-07T22:00','on'),(end,'off')]
    assert times(b,ac) == [('01-07T21:45','on'),(end,'off')]
    p['naps'][0]['sleep_fan_overrides'] = {fan:'off'}
    b['config']['post_shutoff'] = False
    assert times(b,fan) == [('01-07T22:00','on'),('01-08T13:30','off'),('01-08T15:00','on')]
    assert times(b,ac)[-1] == (end,'off')
    p['daytime_overrides'] = {'day_1':{common['room']:{'fans':False}}}
    assert times(b,fan) == [('01-07T22:00','on'),('01-08T08:00','off'),('01-08T13:30','off')]


@pytest.mark.asyncio
async def test_daytime_shared_unit_and_strict_schema(host):
    from homeassistant.helpers import area_registry as ar
    hass, _ = host
    bed, r, fan, ac = bedroom(hass)
    second = ar.async_get(hass).async_create('Fictional annex')
    linked = wizard_room(room(['sleeping']))
    linked.update(climate_source=bed.id)
    linked['hvac']['mode'] = 'preserve'
    linked['setup']['daytime_defaults'] = {'hvac':True}
    rooms = {bed.id:r,second.id:linked}
    b = setup_workspace(hass, rooms)
    events = [e for e in compile_schedule(**b)['events'] if e['physical_id']==ac]
    assert len(events)==2 and len(events[0]['reasons'])==2
    assert {v['id'] for v in events[0]['reasons']} == set(b['config']['rooms'])
    rid = internal_id('room_',second.id)
    for value in ({'fans':True},{'hvac':1},{'lights':True}):
        linked['setup']['daytime_defaults'] = value
        with pytest.raises(ValueError):
            validate_settings(rooms, inventory(hass))
        b['plan']['daytime_overrides'] = {'day_1':{rid:value}}
        with pytest.raises(ValueError):
            compile_schedule(**b)
    b['plan']['daytime_overrides'] = {'day_1':{internal_id('room_',bed.id):{'hvac':False}}}
    assert len(times(b,ac))==2


def bathroom(host, monkeypatch, feedback):
    hass, _ = host
    bed, _, main, _ = fixtures(hass)
    night = device(hass, bed, 'light', 'fictional_night')
    # Force the old lexical order to put the outgoing light first.
    main, night = sorted([main, night],key=lambda d:internal_id('load_',d.id))
    hass.states.async_set(main.entity_id,'on')
    r = wizard_room(room(lights=[main.id]),service=True,home=True)
    r['roles']['night_lights'] = [night.id]
    r['setup'].update(area_type='bathroom',lighting={**bathroom_policy({}),'night_enabled':True,'mode':'always'})
    b = setup_workspace(hass,{bed.id:r})
    hass.data['automation'] = SimpleNamespace(get_entity=lambda eid:None)
    calls = []
    async def change(call):
        entity = call.data['entity_id']
        if call.service == 'turn_on':
            await asyncio.sleep(0.01)
        calls.append((call.service,entity))
        if feedback or call.service == 'turn_off':
            hass.states.async_set(entity,call.service.removeprefix('turn_'),context=call.context)
    for name in ('turn_on','turn_off'):
        hass.services.async_register('light',name,change)
    now = instant(b['plan']['snapshot']['preparation_start']) - timedelta(hours=1)
    monkeypatch.setattr('custom_components.shabbat_flow.execution.now_utc',lambda:now)
    return hass,b,calls,now,main,night


@pytest.mark.asyncio
@pytest.mark.parametrize('feedback',['immediate','delayed','absent','excluded'])
async def test_handoff_order_state_retry_and_continuous_daylight(host,monkeypatch,feedback):
    hass,b,calls,now,main,night = bathroom(host,monkeypatch,feedback=='immediate')
    executor = hass.data['shabbat_flow']['executor']
    review = await executor.readiness(b, now)
    m,n = [internal_id('load_',d.id) for d in (main,night)]
    selected = [m] if feedback=='excluded' else [m,n]
    run = await executor.activate(b,selected,review['review_digest'],'fictional-swap','fixture',True,now)
    def stored():
        return executor.data['runs'][run['id']]
    events = compile_schedule(**b)['events']
    assert len(events)==6  # No midday gap and no linked use required.
    assert [e['physical_id'] for e in events]==[m,n,m,m,n,m]
    old=deepcopy(b)
    del old['config']['lighting_handoff']
    assert [e['physical_id'] for e in compile_schedule(**old)['events']][1:3]==[m,n]
    if feedback!='excluded':
        assert [e['device'] for e in project(stored())['events']]==[m,n,m,m,n,m]
    await executor.tick(instant(events[0]['utc']))
    at = instant(events[1]['utc'])
    await executor.tick(at)
    assert not executor.error
    if feedback=='excluded':
        assert calls == [('turn_off',main.entity_id)]
        return
    if feedback!='immediate':
        assert calls==[('turn_on',night.entity_id)]
        # Simulate a restart between incoming feedback and outgoing Off.
        executor.data = load_store(executor.path)
        if feedback=='delayed':
            hass.states.async_set(night.entity_id,'on')
            await executor.tick(at+timedelta(seconds=3))
        else:
            await executor.tick(at+timedelta(seconds=31))
            assert calls==[('turn_on',night.entity_id)]
            assert stored()['ledger'][events[2]['id']]['reason']=='lighting_unconfirmed'
            assert hass.states.get(main.entity_id).state=='on'
            return
    assert calls==[('turn_on',night.entity_id),('turn_off',main.entity_id)]
    if feedback=='immediate':
        await executor.tick(instant(events[3]['utc']))
        assert calls[2:]==[('turn_on',main.entity_id),('turn_off',night.entity_id)]


@pytest.mark.asyncio
async def test_rehearsal_changeover_uses_same_service_order(host,monkeypatch):
    hass,b,calls,now,main,night = bathroom(host,monkeypatch,True)
    monkeypatch.setattr('custom_components.shabbat_flow.rehearsal.now_utc',lambda:now)
    monkeypatch.setattr('custom_components.shabbat_flow.rehearsal.calendar_status',lambda hass:{'issur_off':True})
    service = hass.data['shabbat_flow']['rehearsal']
    at = instant(compile_schedule(**b)['events'][1]['utc'])
    selection = dict(at=at.isoformat(), mode='transition', areas=list(b['config']['rooms']))
    report = await service.review_test(b,selection)
    included = sorted(b['config']['loads'])
    payload = dict(bundle=b,selection=selection,review_digest=report['review_digest'],reviewed_at=report['reviewed_at'],
                   included=included,qualifications={},attestations={},request_id='fictional-review',confirm=True,restore_of=None)
    await service.apply(payload,'owner')
    await asyncio.gather(*list(service.tasks))
    assert calls==[('turn_on',night.entity_id),('turn_off',main.entity_id)]


@pytest.mark.asyncio
async def test_daytime_power_at_target_ignores_inactive_temperature_preset(host,monkeypatch):
    hass,_ = host
    bed,r,_,ac = bedroom(hass)
    b = setup_workspace(hass,{bed.id:r})
    load = b['config']['loads'][ac]
    load['thermal_preset'] = load.pop('thermal')
    with pytest.raises(ValueError, match='climate_policy_invalid'):
        compile_schedule(**{**b,'config':{**b['config'],'loads':{**b['config']['loads'],
            ac:{**load,'thermal':load['thermal_preset']}}}})
    entity = next(e for e in inventory(hass)['entities'] if e['id']==r['roles']['hvac'][0])
    attrs = dict(temperature=22, current_temperature=22, hvac_modes=['off','cool','heat'])
    hass.states.async_set(entity['entity_id'],'off',attrs)
    hass.data['automation'] = SimpleNamespace(get_entity=lambda eid:None)
    calls = []
    async def apply(call):
        calls.append(dict(call.data))
        hass.states.async_set(entity['entity_id'], call.data['hvac_mode'], attrs, context=call.context)
    hass.services.async_register('climate','set_hvac_mode',apply)
    executor = hass.data['shabbat_flow']['executor']
    now = instant(b['plan']['snapshot']['preparation_start']) - timedelta(hours=1)
    monkeypatch.setattr('custom_components.shabbat_flow.execution.now_utc',lambda:now)
    report = await executor.readiness(b,now)
    assert not calls
    run = await executor.activate(b,[ac],report['review_digest'],'scheduled-allday','fixture',True,now)
    assert 'thermal' not in run['contracts'][ac]
    await executor.tick(instant(b['plan']['snapshot']['segments'][0]['sunrise']))
    assert calls == [{'entity_id':entity['entity_id'],'hvac_mode':'cool'}]
    assert hass.states.get(entity['entity_id']).attributes['temperature']==22
