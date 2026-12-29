"""US-FR-002/003. Only undated intent crosses the admin preference boundary."""
import asyncio
from copy import deepcopy
import json
from pathlib import Path
from unittest.mock import AsyncMock

from aiohttp import web
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
import pytest

from custom_components.shabbat_flow.api import MAX_BODY, UsualView
from custom_components.shabbat_flow.const import DOMAIN
from custom_components.shabbat_flow.household import internal_id
from custom_components.shabbat_flow.usual import STORE_KEY, UsualShabbat
from test_integration import ROOT, Request, decoded, host

ROOM = internal_id("room_", "fictional-bedroom")
CHOICES = {"overnight": "standard", "nap": True, "hvac": "inherit", "fans": "all"}
PATTERN = {"schema_version": 1, "home": "home", "meals": {"evening": "family", "daytime": "away"},
           "rooms": {ROOM: CHOICES}}
EMPTY = {"revision": 0, "pattern": None}


def request(revision=0, pattern=PATTERN):
    return Request(json.dumps({"revision": revision, "pattern": pattern}).encode())


@pytest.mark.asyncio
async def test_admin_routes_and_no_side_effects(host, monkeypatch):
    hass, _ = host
    data = hass.data[DOMAIN]
    view, = [c.args[0] for c in hass.http.register_view.call_args_list if isinstance(c.args[0], UsualView)]
    assert view.requires_auth and view.url == "/api/shabbat_flow/usual"
    panel = (ROOT / "src/shabbat_flow/ha_panel.js").read_text()
    for method in ("GET", "POST"):
        assert f"['{method} /api/v2/usual','shabbat_flow/usual']" in panel
    anonymous = request()
    anonymous.clear()
    for denied in (Request(admin=False), anonymous):
        for action in (view.get, view.post):
            with pytest.raises(web.HTTPForbidden):
                await action(denied)
    service = AsyncMock(side_effect=AssertionError("No services"))
    monkeypatch.setattr(type(hass.services), "async_call", service)
    before = deepcopy((data["household"], data["executor"].data, data["observer"].data))
    initial = await view.get(Request())
    assert initial.headers["Cache-Control"] == "no-store" and decoded(initial) == EMPTY
    assert not Path(data["usual"].store.path).exists()
    saved = {"revision": 1, "pattern": PATTERN}
    assert decoded(await view.post(request())) == saved
    assert decoded(await view.get(Request())) == saved
    assert await Store(hass, 1, STORE_KEY).async_load() == saved
    assert (data["household"], data["executor"].data, data["observer"].data) == before
    service.assert_not_awaited()


@pytest.mark.asyncio
async def test_revise_and_delete_survive_new_ha_instances(tmp_path):
    expected = EMPTY
    for pattern in (PATTERN, {**PATTERN, "rooms": {}}, None):
        hass = HomeAssistant(str(tmp_path))
        try:
            hass.data[DOMAIN] = {"entry": object(), "usual": UsualShabbat(hass)}
            view = UsualView(hass)
            assert decoded(await view.get(Request())) == expected
            response = await view.post(request(expected["revision"], pattern))
            expected = {"revision": expected["revision"] + 1, "pattern": pattern}
            assert decoded(response) == expected
        finally:
            await hass.async_stop(force=True)
    hass = HomeAssistant(str(tmp_path))
    try:
        hass.data[DOMAIN] = {"entry": object(), "usual": UsualShabbat(hass)}
        view = UsualView(hass)
        assert (await view.post(request())).status == 409
        assert decoded(await view.get(Request())) == {"revision": 3, "pattern": None}
    finally:
        await hass.async_stop(force=True)


@pytest.mark.asyncio
async def test_concurrent_browsers_and_stale_delete(host):
    hass, _ = host
    first, second = UsualView(hass), UsualView(hass)
    results = await asyncio.gather(first.post(request()), second.post(request(0, {**PATTERN, "rooms": {}})))
    assert sorted(r.status for r in results) == [200, 409]
    winner = next(decoded(r) for r in results if r.status == 200)
    assert winner["revision"] == 1
    stale = await second.post(request(0, None))
    assert stale.status == 409 and decoded(stale) == {"error": "stale_usual"}
    assert decoded(await first.get(Request())) == winner


@pytest.mark.asyncio
async def test_storage_failures_do_not_report_a_save_or_erase_prior_pattern(host, monkeypatch):
    hass, _ = host
    view = UsualView(hass)
    before = decoded(await view.post(request()))
    store = hass.data[DOMAIN]["usual"].store
    for write in (AsyncMock(side_effect=OSError("unavailable")), AsyncMock(return_value=None)):
        monkeypatch.setattr(store, "async_save", write)
        failed = await view.post(request(1, None))
        assert failed.status == 500 and decoded(failed) == {"error": "storage_failed"}
        assert decoded(await view.get(Request())) == before
    corrupt = {"revision": 1, "pattern": {**PATTERN, "snapshot": {}}}
    await Store(hass, 1, STORE_KEY).async_save(corrupt)
    for result in (await view.get(Request()), await view.post(request(1, None))):
        assert result.status == 500 and decoded(result) == {"error": "storage_failed"}
    assert await Store(hass, 1, STORE_KEY).async_load() == corrupt


@pytest.mark.asyncio
async def test_shape_bounds_and_excluded_data(host):
    hass, _ = host
    view = UsualView(hass)
    for body in (b"null", b"[]", b"{", b"{}", b'{"revision":0}', b'{"revision":0,"pattern":null,"armed":true}'):
        assert (await view.post(Request(body))).status == 400
    for length in (True, False):
        with pytest.raises(web.HTTPRequestEntityTooLarge):
            await view.post(Request(b"x" * (MAX_BODY + 1), length=length))
    for revision in (None, True, -1, 0.0, "0", 2**53):
        assert (await view.post(request(revision))).status == 400
    rooms = {f"room_{i:020x}": CHOICES for i in range(41)}
    bad_patterns = [
        True, [], {}, {**PATTERN, "schema_version": True}, {**PATTERN, "schema_version": 2},
        {**PATTERN, "home": "away"}, {**PATTERN, "meals": {"evening": "family"}},
        {**PATTERN, "meals": {"evening": "family", "daytime": "unset"}},
        {**PATTERN, "rooms": rooms}, {**PATTERN, "rooms": []},
        *({**PATTERN, key: "unexpected"} for key in ("name", "date", "snapshot", "armed", "devices")),
        *({**PATTERN, "rooms": {key: CHOICES}} for key in ("room_bad", "load_" + "a"*20, ROOM + "0")),
        *({**PATTERN, "rooms": {ROOM: changes}} for changes in (
            None, {}, {**CHOICES, "start": "12:00"}, {**CHOICES, "nap": 1},
            {**CHOICES, "overnight": "custom"}, {**CHOICES, "hvac": "scheduled"},
            {**CHOICES, "fans": ["all"]},
        )),
    ]
    for pattern in bad_patterns:
        failed = await view.post(request(0, pattern))
        assert failed.status == 400 and decoded(failed) == {"error": "invalid_request"}
    assert decoded(await view.get(Request())) == EMPTY
    rooms.popitem()
    assert (await view.post(request(0, {**PATTERN, "rooms": rooms}))).status == 200


@pytest.mark.asyncio
async def test_dinner_rules_are_undated_and_atomic(host):
    hass, _ = host
    view, = [c.args[0] for c in hass.http.register_view.call_args_list if isinstance(c.args[0], UsualView)]
    pattern = {**PATTERN, "dinner": {"family": {"mode": "cap", "clock": "23:00", "minutes": 270},
                                    "hosting": {"mode": "fixed", "clock": "23:30"}}}
    saved = {"revision": 1, "pattern": pattern}
    assert decoded(await view.post(request(0, pattern))) == saved
    for invalid in ({"mode": "cap", "clock": "24:00"}, {"mode": "duration", "minutes": True},
                    {"mode": "fixed", "clock": "23:00", "date": "2027-01-01"}):
        response = await view.post(request(1, {**pattern, "dinner": {"family": invalid}}))
        assert response.status == 400
        assert decoded(await view.get(Request())) == saved
