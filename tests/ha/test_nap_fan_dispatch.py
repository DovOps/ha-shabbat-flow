"""Only the synthetic registry and service spies receive these events."""
from datetime import timedelta
import json
from types import SimpleNamespace

from homeassistant.helpers import entity_registry as er
import pytest

from custom_components.shabbat_flow.household import (
    empty_settings, internal_id, inventory, validate_settings, workspace,
)
from custom_components.shabbat_flow.ownership import instant
from test_integration import ROOT, fixtures, host, room, wizard_room


@pytest.mark.asyncio
@pytest.mark.parametrize('domain', ['fan', 'switch'])
async def test_approved_night_and_nap_fan_commands(host, monkeypatch, domain):
    hass, _ = host
    bed, _, _, _ = fixtures(hass)
    registry = er.async_get(hass)
    fan = registry.async_get_or_create(domain, 'test', 'bedroom-fan', suggested_object_id='ceiling_fan')
    fan = registry.async_update_entity(fan.entity_id, area_id=bed.id)
    hass.states.async_set(fan.entity_id, 'off')
    bedroom = wizard_room(room(['sleeping']))
    bedroom['roles']['fans'] = [fan.id]
    bedroom['setup']['sleep_fan_defaults'] = {fan.id: 'on'}
    inv = inventory(hass)
    rooms = {bed.id: bedroom}
    saved = {**empty_settings(), 'rooms': rooms, 'bindings': validate_settings(rooms, inv)}
    hass.data['shabbat_flow']['household'] = saved
    snapshot = json.loads((ROOT / 'examples/period-preview.json').read_text())['plan']['snapshot']
    bundle = workspace(saved, inv, snapshot)
    assert bundle['config']['nap_sleep_fans']
    plan = bundle['plan']
    for window in plan['availability']:
        window['state'] = 'home'
    for meal in plan['meals']:
        meal['choice'] = 'none'
    common = dict(room=internal_id('room_', bed.id), segment=snapshot['segments'][0]['id'],
                  profile=next(iter(bundle['config']['profiles'])))
    plan['room_uses'] = [dict(common, id='sleep_1', purpose='sleeping', control='planner',
                              start='2027-01-07T21:40:00+02:00', end='2027-01-08T08:00:00+02:00')]
    plan['naps'] = [dict(common, id='nap_1', lead_minutes=15, bathroom_targets=[],
                         start='2027-01-08T14:00:00+02:00', end='2027-01-08T16:00:00+02:00')]
    hass.data['automation'] = SimpleNamespace(get_entity=lambda eid: None)
    calls = []

    async def service(call):
        calls.append((call.service, dict(call.data)))
        hass.states.async_set(fan.entity_id, call.service.removeprefix('turn_'), context=call.context)

    for name in ('turn_on', 'turn_off'):
        hass.services.async_register(domain, name, service)
    executor = hass.data['shabbat_flow']['executor']
    now = instant(snapshot['preparation_start']) - timedelta(hours=1)
    monkeypatch.setattr('custom_components.shabbat_flow.execution.now_utc', lambda: now)
    review = await executor.readiness(bundle, now)
    assert not calls and not executor.data['runs']
    fid = internal_id('load_', fan.id)
    expected = [(v[k], action) for v in [*plan['room_uses'], *plan['naps']]
                for k, action in [('start','on'), ('end','off')]]
    assert [(e['local'], e['action']['state']) for e in review['events'] if e['physical_id']==fid] == expected
    run = await executor.activate(bundle, [fid], review['review_digest'], 'reviewed-sleep', 'fixture', True, now)
    assert not calls
    for date, _ in expected:
        now = instant(date)
        await executor.tick(now)
        await executor.tick(now + timedelta(seconds=1))
    assert calls == [('turn_'+action, {'entity_id':fan.entity_id}) for _, action in expected]
    assert {item['status'] for item in executor.data['runs'][run['id']]['ledger'].values()} == {'confirmed'}
