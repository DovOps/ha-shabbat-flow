"""Opt-in overnight selection on fresh plans, using the fictional registry."""
from copy import deepcopy
import json

import pytest

from custom_components.shabbat_flow.engine.compiler import PlanError
from custom_components.shabbat_flow.engine.schedule import compile_schedule
from custom_components.shabbat_flow.household import (
    empty_settings, internal_id, inventory, validate_settings, workspace,
)
from test_integration import ROOT, fixtures, host, room, wizard_room


def example(host):
    hass, _ = host
    bed, other, main, other_light = fixtures(hass)
    inv = inventory(hass)
    rooms = {bed.id: wizard_room(room(['sleeping'], [main.id])),
             other.id: wizard_room(room(['sleeping'], [other_light.id]))}
    snap = json.loads((ROOT / 'examples/period-preview.json').read_text())['plan']['snapshot']
    saved = {**empty_settings(), 'rooms': rooms, 'bindings': validate_settings(rooms, inv)}
    return inv, saved, snap, bed.id, main.id


@pytest.mark.asyncio
@pytest.mark.parametrize('choice,start,end', [
    ('early', '20:40', '07:00'), ('standard', '22:40', '08:00'), ('late', '00:40', '09:00')
])
async def test_default_overnight_applies_only_to_selected_room_and_shabbat(host, choice, start, end):
    inv, saved, snap, aid, main = example(host)
    original = workspace(saved, inv, snap)
    saved['rooms'][aid]['setup']['shabbat_overnight'] = choice
    assert validate_settings(saved['rooms'], inv) == saved['bindings']
    baseline = deepcopy(saved)
    bundle = workspace(saved, inv, snap)
    assert saved == baseline and bundle == workspace(saved, inv, snap)
    assert original['plan']['room_uses'] == [] and bundle['config'] == original['config']
    plan = bundle['plan']
    assert plan['availability'][0]['state'] == 'unset'
    use, = plan['room_uses']
    assert use['room'] == internal_id('room_', aid) and use['segment'] == 'day_3'
    assert bundle['config']['profiles'][use['profile']]['label']['en'] == choice.title()
    day = '10' if choice == 'late' else '09'
    assert use['start'] == f'2027-01-{day}T{start}:00+02:00'
    assert use['end'] == f'2027-01-10T{end}:00+02:00'
    plan['availability'][0]['state'] = 'home'
    for meal in plan['meals']:
        meal['choice'] = 'none'
    result = compile_schedule(**bundle)
    assert result['complete']
    assert [(e['physical_id'], e['local'], e['action']['state']) for e in result['events']] == [
        (internal_id('load_', main), use['start'], 'off')]
    plan['room_uses'].clear()
    assert compile_schedule(**bundle)['events'] == []
    # A fresh plan follows the new candle lighting time and retains no manual edits.
    snap['segments'][-1]['candle_lighting'] = '2027-01-09T16:53:00+02:00'
    again, = workspace(saved, inv, snap)['plan']['room_uses']
    assert again['start'][14:16] == '53' and again['end'] == use['end']


@pytest.mark.asyncio
async def test_overnight_invalid_settings(host):
    inv, saved, _, aid, _ = example(host)
    rooms = saved['rooms']
    for value in ('', None, True, [], 'night', 'Early'):
        rooms[aid]['setup']['shabbat_overnight'] = value
        with pytest.raises(PlanError, match='invalid_mapping'):
            validate_settings(rooms, inv)
    rooms[aid]['setup']['shabbat_overnight'] = 'early'
    rooms[aid]['purposes'] = ['recreation']
    with pytest.raises(PlanError, match='invalid_mapping'):
        validate_settings(rooms, inv)


@pytest.mark.asyncio
async def test_overnight_skip_disabled_unfinished_and_holiday(host):
    inv, saved, snap, aid, _ = example(host)
    r = saved['rooms'][aid]
    r['setup']['shabbat_overnight'] = 'early'
    for enabled, status in ((False, 'ready'), (True, 'draft'), (True, 'ready')):
        r['enabled'], r['setup']['status'] = enabled, status
        if enabled and status == 'ready':
            snap['segments'][-1]['kind'] = 'yom_tov'
        saved['bindings'] = validate_settings(saved['rooms'], inv)
        assert workspace(saved, inv, snap)['plan']['room_uses'] == []
