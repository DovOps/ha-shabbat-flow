"""Native forecast reading only; never calls a climate or switch service."""
import asyncio
from datetime import datetime, timezone
from homeassistant.components.weather import WeatherEntityFeature
from homeassistant.helpers import entity_registry as er
from .engine.climate_advice import analyze_forecast, celsius
from .household import ready


def sources(hass):
    return [{'entity_id': s.entity_id, 'name': s.attributes.get('friendly_name', s.entity_id),
             'hourly': bool((s.attributes.get('supported_features', 0) if isinstance(s.attributes.get('supported_features'), int) and not isinstance(s.attributes.get('supported_features'), bool) else 0) & WeatherEntityFeature.FORECAST_HOURLY),
             'available': s.state not in ('unknown','unavailable')}
            for s in hass.states.async_all('weather')]


def target_values(hass):
    """Distinct physical indoor units, including members left unchanged."""
    from .const import DOMAIN
    registry = er.async_get(hass); seen = set(); values = []; unknown = 0
    for room in hass.data[DOMAIN]['household']['rooms'].values():
        if not ready(room): continue
        for rid in room['roles']['hvac']:
            if rid in seen: continue
            seen.add(rid)
            entity = registry.async_get(rid)
            state = hass.states.get(entity.entity_id) if entity else None
            setting = room['hvac']
            # Explicit profile target wins; remembered/temperature modes use the thermostat target.
            value = setting.get('temperature') if setting.get('mode') in ('cool','heat') else state.attributes.get('temperature') if state and state.state not in ('unknown','unavailable') else None
            temp = celsius(value, hass.config.units.temperature_unit)
            if temp is not None and 5 <= temp <= 40: values.append(temp)
            else: unknown += 1
    return values, unknown


async def forecast_advice(hass, snapshot, entity_id, margin_c):
    from .engine.planning import validate_calendar
    from .engine.compiler import PlanError
    validate_calendar(snapshot)
    source = next((s for s in sources(hass) if s['entity_id'] == entity_id), None)
    if not source or not source['available'] or not source['hourly']:
        raise PlanError('climate_forecast_unavailable')
    targets, unknown = target_values(hass)
    # Validate policy inputs before any service access.
    analyze_forecast(snapshot, [], 'C', targets, unknown, margin_c)
    try:
        async with asyncio.timeout(15):
            response = await hass.services.async_call('weather', 'get_forecasts', {'entity_id': entity_id, 'type': 'hourly'}, blocking=True, return_response=True)
        rows = response.get(entity_id, {}).get('forecast', []) if isinstance(response, dict) else []
    except Exception as exc:
        raise PlanError('climate_forecast_unavailable') from exc
    state = hass.states.get(entity_id)
    result = analyze_forecast(snapshot, rows, state.attributes.get('temperature_unit') if state else None, targets, unknown, margin_c)
    return {**result, 'source': source, 'retrieved_at': datetime.now(timezone.utc).isoformat()}


def mapped_units(hass):
    from .const import DOMAIN
    from .household import internal_id
    registry = er.async_get(hass); result = {}
    for room in hass.data[DOMAIN]['household']['rooms'].values():
        if not ready(room): continue
        for rid in room['roles']['hvac']:
            entity = registry.async_get(rid)
            if not entity: continue
            state = hass.states.get(entity.entity_id)
            physical = internal_id('load_', rid)
            result[physical] = {'id': physical, 'name': entity.name or (state.attributes.get('friendly_name') if state else None) or entity.original_name or entity.entity_id}
    return sorted(result.values(), key=lambda v: v['id'])
