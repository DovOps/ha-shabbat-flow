"""Bounded authenticated workflow API with native Activity outcomes."""
import asyncio
from datetime import datetime, timezone
import json
from zoneinfo import ZoneInfo
from aiohttp import web
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.http import HomeAssistantView
from homeassistant.helpers import entity_registry as er
from .const import DOMAIN, CALENDAR_FIELDS
from .engine.compiler import PlanError
from .engine.schedule import compile_schedule, digest
from .activity import record, request_context, preview_intent
from .usual import MAX_REVISION, valid_record

MAX_BODY = 128 * 1024


def invalid_constant(_):
    raise ValueError("invalid_request")


class BaseView(HomeAssistantView):
    requires_auth = True

    def __init__(self, hass):
        self.hass = hass

    def check(self, request):
        user = request.get("hass_user")
        if user is None or not user.is_admin:
            raise web.HTTPForbidden()
        if "entry" not in self.hass.data.get(DOMAIN, {}):
            raise web.HTTPServiceUnavailable()

    def response(self, value, status=200):
        return web.json_response(value, status=status, headers={"Cache-Control": "no-store"})


class SampleView(BaseView):
    url = "/api/shabbat_flow/sample"
    name = "api:shabbat_flow:sample"

    async def get(self, request):
        self.check(request)
        return self.response(self.hass.data[DOMAIN]["sample"])


class CatalogView(BaseView):
    url = "/api/shabbat_flow/catalog"
    name = "api:shabbat_flow:catalog"

    async def get(self, request):
        self.check(request)
        return self.response(self.hass.data[DOMAIN]["catalogs"])


class PreviewView(BaseView):
    url = "/api/shabbat_flow/preview"
    name = "api:shabbat_flow:preview"

    async def post(self, request):
        self.check(request)
        if request.content_type != "application/json":
            return self.response({"error": "invalid_request"}, 400)
        if request.content_length is not None and request.content_length > MAX_BODY:
            return self.response({"error": "too_large"}, 413)
        body = bytearray()
        async for chunk in request.content.iter_chunked(16384):
            body.extend(chunk)
            if len(body) > MAX_BODY:
                return self.response({"error": "too_large"}, 413)
        intent = None
        context = request_context(request)
        try:
            payload = json.loads(body, parse_constant=invalid_constant)
            if type(payload) is not dict or set(payload) not in ({"config", "plan"}, {"config", "plan", "activity"}):
                raise ValueError("invalid_request")
            if "activity" in payload:intent = preview_intent(payload.pop("activity"))
            result = await self.hass.async_add_executor_job(compile_schedule, payload["config"], payload["plan"])
        except PlanError as exc:
            if intent:record(self.hass,"preview_failed",context,language=intent["language"],request_id=intent["id"])
            return self.response({"error": exc.code}, 400)
        except (ValueError, TypeError, UnicodeDecodeError, RecursionError, OverflowError):
            if intent:record(self.hass,"preview_failed",context,language=intent["language"],request_id=intent["id"])
            return self.response({"error": "invalid_request"}, 400)
        if intent:record(self.hass,"preview_generated" if result["complete"] else "preview_incomplete",context,language=intent["language"],request_id=intent["id"],event_count=len(result["events"]),fingerprint=digest(payload))
        return self.response(result)


class CalendarView(BaseView):
    url = "/api/shabbat_flow/calendar"
    name = "api:shabbat_flow:calendar"

    async def get(self, request):
        self.check(request)
        entry = self.hass.data[DOMAIN]["entry"]
        zone = ZoneInfo(self.hass.config.time_zone)
        mode = entry.options.get("source_mode", "jewish_calendar")
        if mode == "manual":
            return self.response({"source": "manual", "timezone": str(zone), "values": {}, "coverage": "manual_only"})
        registry = er.async_get(self.hass)
        provider_present = bool(self.hass.config_entries.async_entries("jewish_calendar"))
        expected = {"candle_lighting": {"upcoming_candle_lighting"}, "sunrise": {"netz_hachama", "hanetz_hachama"},
                    "end": {"upcoming_havdalah"}, "active": {"issur_melacha_in_effect"}}
        values = {}
        for field in CALENDAR_FIELDS:
            entity_id = entry.options.get(field)
            if not entity_id and mode == "jewish_calendar":
                candidates = [e.entity_id for e in registry.entities.values()
                              if e.platform == "jewish_calendar" and e.disabled_by is None
                              and e.translation_key in expected[field]]
                if len(candidates) == 1:
                    entity_id = candidates[0]
                elif len(candidates) > 1:
                    values[field] = {"status": "ambiguous"}
                    continue
            if not entity_id:
                values[field] = {"status": "not_configured"}
                continue
            state = self.hass.states.get(entity_id)
            item = {"entity_id": entity_id, "status": "unavailable"}
            if state is not None:
                item["last_updated"] = state.last_updated.isoformat()
                if field == "active":
                    item["status"] = state.state if state.state in ("on", "off", "unknown", "unavailable") else "unknown"
                elif state.state in ("unknown", "unavailable"):
                    item["status"] = state.state
                else:
                    try:
                        value = datetime.fromisoformat(state.state)
                        if value.tzinfo is None or value.utcoffset() is None or value.microsecond:
                            raise ValueError("requires_explicit_time")
                        item.update(status="available", value=value.astimezone(zone).isoformat())
                    except (ValueError, OverflowError):
                        item["status"] = "invalid_time"
            values[field] = item
        return self.response({"source": mode, "provider_present": provider_present, "timezone": str(zone),
                              "observed_at": datetime.now(timezone.utc).isoformat(),
                              "coverage": "selected_values_only", "values": values})


async def read_body(request):
    if request.content_type != "application/json":
        raise ValueError("invalid_request")
    if request.content_length is not None and request.content_length > MAX_BODY:
        raise web.HTTPRequestEntityTooLarge(max_size=MAX_BODY, actual_size=request.content_length)
    body = bytearray()
    async for chunk in request.content.iter_chunked(16384):
        body.extend(chunk)
        if len(body) > MAX_BODY:
            raise web.HTTPRequestEntityTooLarge(max_size=MAX_BODY, actual_size=len(body))
    value = json.loads(body, parse_constant=invalid_constant)
    if type(value) is not dict:
        raise ValueError("invalid_request")
    return value


class HouseholdView(BaseView):
    url = "/api/shabbat_flow/household"
    name = "api:shabbat_flow:household"

    async def get(self, request):
        from .household import inventory, issues, common_area_catalog
        self.check(request)
        inv = inventory(self.hass)
        saved = self.hass.data[DOMAIN]["household"]
        return self.response({"inventory": inv, "settings": saved, "issues": issues(saved, inv), "common_areas": common_area_catalog(saved, inv),
                              "observed_at": datetime.now(timezone.utc).isoformat()})

    async def post(self, request):
        from .household import inventory, validate_settings, validate_label_filters, empty_label_filters
        self.check(request)
        try:
            payload = await read_body(request)
            if not {"revision", "inventory_revision", "rooms"} <= set(payload) or not set(payload) <= {"revision", "inventory_revision", "rooms", "label_filters", "post_shutoff"} or type(payload["revision"]) is not int:
                raise ValueError("invalid_request")
            data = self.hass.data[DOMAIN]
            async with data["household_lock"]:
                inv = inventory(self.hass)
                if payload["revision"] != data["household"]["revision"] or payload["inventory_revision"] != inv["revision"]:
                    return self.response({"error": "stale_household"}, 409)
                bindings = validate_settings(payload["rooms"], inv)
                previous_filters = data["household"].get("label_filters", empty_label_filters())
                filters = validate_label_filters(payload.get("label_filters", previous_filters), inv, previous_filters)
                post_shutoff = payload.get("post_shutoff", data["household"].get("post_shutoff", False))
                if type(post_shutoff) is not bool: raise ValueError("invalid_request")
                saved = {**{key: data["household"][key] for key in ("climate_defaults", "climate_period") if key in data["household"]}, "post_shutoff": post_shutoff, "label_filters": filters, "schema_version": 2, "revision": payload["revision"] + 1, "rooms": payload["rooms"], "bindings": bindings}
                await data["household_store"].async_save(saved)
                data["household"] = saved
        except PlanError as exc:
            return self.response({"error": exc.code}, 400)
        except (ValueError, TypeError, KeyError, UnicodeDecodeError, RecursionError):
            return self.response({"error": "invalid_request"}, 400)
        except OSError:
            return self.response({"error": "storage_failed"}, 500)
        return await self.get(request)


class ClimateSettingsView(BaseView):
    url = '/api/shabbat_flow/climate_settings'
    name = 'api:shabbat_flow:climate_settings'

    async def get(self, request):
        self.check(request)
        saved = self.hass.data[DOMAIN]['household']
        from .climate_advice import mapped_units
        return self.response({'revision':saved['revision'], 'defaults':saved.get('climate_defaults'), 'units':mapped_units(self.hass)})

    async def post(self, request):
        from copy import deepcopy
        from .engine.climate_policy import validate_climate_defaults, apply_climate_defaults
        from .engine.schedule import validate_configuration
        self.check(request)
        try:
            payload = await read_body(request)
            data = self.hass.data[DOMAIN]
            if payload.get('op') == 'apply' and set(payload) == {'op', 'bundle'}:
                bundle = deepcopy(payload['bundle'])
                if not isinstance(bundle, dict) or set(bundle) != {'config', 'plan'}:
                    raise ValueError('invalid_request')
                validate_configuration(bundle['config'])
                from .engine.climate_advice import period_defaults
                from .engine.planning import validate_calendar
                validate_calendar(bundle['plan']['snapshot'])
                defaults = period_defaults(data['household'], bundle['plan']['snapshot'])
                if defaults is None:
                    return self.response({'error':'climate_defaults_missing'}, 400)
                bundle['config'] = apply_climate_defaults(bundle['config'], defaults)
                validate_configuration(bundle['config'])
                return self.response({'bundle':bundle, 'defaults':defaults})
            if set(payload) != {'op','revision','defaults'} or payload['op'] != 'save' or type(payload['revision']) is not int:
                raise ValueError('invalid_request')
            validate_climate_defaults(payload['defaults'])
            from .climate_advice import mapped_units
            async with data['household_lock']:
                if payload['revision'] != data['household']['revision']:
                    return self.response({'error':'stale_household'}, 409)
                if payload['defaults'] and payload['defaults']['scope'] == 'groups':
                    known = {u['id'] for u in mapped_units(self.hass)}
                    if any(m not in known for group in payload['defaults'].get('systems', {}).values() for m in group['members']):
                        return self.response({'error':'climate_defaults_invalid'}, 400)
                saved = deepcopy(data['household'])
                saved.update(revision=saved['revision']+1, climate_defaults=payload['defaults'])
                await data['household_store'].async_save(saved)
                data['household'] = saved
        except PlanError as exc:
            return self.response({'error':exc.code}, 400)
        except (ValueError, TypeError, KeyError, UnicodeDecodeError, RecursionError):
            return self.response({'error':'invalid_request'}, 400)
        except OSError:
            return self.response({'error':'storage_failed'}, 500)
        return await self.get(request)


class ClimateDirectionView(BaseView):
    url = '/api/shabbat_flow/climate_direction'
    name = 'api:shabbat_flow:climate_direction'

    async def get(self, request):
        from .climate_advice import sources
        self.check(request)
        saved = self.hass.data[DOMAIN]['household']
        return self.response({'revision': saved['revision'], 'defaults': saved.get('climate_defaults'),
                              'choice': saved.get('climate_period'), 'sources': sources(self.hass)})

    async def post(self, request):
        from copy import deepcopy
        from .climate_advice import forecast_advice
        from .engine.climate_advice import period_choice
        self.check(request)
        try:
            payload = await read_body(request)
            if payload.get('op') == 'forecast' and set(payload) == {'op', 'snapshot', 'entity_id', 'margin_c'}:
                if not isinstance(payload['entity_id'], str): raise ValueError('invalid_request')
                return self.response(await forecast_advice(self.hass, payload['snapshot'], payload['entity_id'], payload['margin_c']))
            if set(payload) != {'op', 'snapshot', 'direction', 'revision'} or payload['op'] != 'save' or type(payload['revision']) is not int:
                raise ValueError('invalid_request')
            choice = period_choice(payload['snapshot'], payload['direction'], datetime.now(timezone.utc))
            data = self.hass.data[DOMAIN]
            async with data['household_lock']:
                if payload['revision'] != data['household']['revision']:
                    return self.response({'error': 'stale_household'}, 409)
                defaults = data['household'].get('climate_defaults') or {}
                if defaults.get('scope') != 'one_system' and not defaults.get('systems'):
                    return self.response({'error': 'climate_shared_required'}, 400)
                saved = deepcopy(data['household'])
                saved.update(revision=saved['revision']+1, climate_period=choice)
                await data['household_store'].async_save(saved)
                data['household'] = saved
        except PlanError as exc:
            return self.response({'error': exc.code}, 400)
        except (ValueError, TypeError, KeyError, UnicodeDecodeError, RecursionError, OverflowError):
            return self.response({'error': 'invalid_request'}, 400)
        except OSError:
            return self.response({'error': 'storage_failed'}, 500)
        return await self.get(request)


class UsualView(BaseView):
    url = "/api/shabbat_flow/usual"
    name = "api:shabbat_flow:usual"

    async def get(self, request):
        self.check(request)
        try:
            return self.response(await self.hass.data[DOMAIN]["usual"].read())
        except (HomeAssistantError, OSError, ValueError, TypeError, KeyError, RecursionError):
            return self.response({"error": "storage_failed"}, 500)

    async def post(self, request):
        self.check(request)
        try:
            payload = await read_body(request)
            if not valid_record(payload) or payload["revision"] == MAX_REVISION:
                raise ValueError("invalid_request")
        except (ValueError, TypeError, RecursionError):
            return self.response({"error": "invalid_request"}, 400)
        try:
            # A disconnected client cannot release the revision lock mid-write.
            saved = await asyncio.shield(self.hass.data[DOMAIN]["usual"].replace(payload))
        except (HomeAssistantError, OSError, ValueError, TypeError, KeyError, RecursionError):
            return self.response({"error": "storage_failed"}, 500)
        if saved is None:
            return self.response({"error": "stale_usual"}, 409)
        return self.response(saved)


class HouseholdPlanView(BaseView):
    url = "/api/shabbat_flow/household_plan"
    name = "api:shabbat_flow:household_plan"

    async def post(self, request):
        from .household import inventory, workspace
        self.check(request)
        try:
            payload = await read_body(request)
            if payload.get('op') == 'apply_common_lighting' and set(payload) == {'op', 'area', 'bundle'}:
                from .household import apply_common_lighting, common_area_catalog
                saved = self.hass.data[DOMAIN]['household']; inv = inventory(self.hass)
                return self.response({'bundle': apply_common_lighting(payload['bundle'], payload['area'], saved, inv), 'common_areas': common_area_catalog(saved, inv)})
            if set(payload) != {"revision", "inventory_revision", "snapshot"}:
                raise ValueError("invalid_request")
            saved = self.hass.data[DOMAIN]["household"]
            inv = inventory(self.hass)
            if payload["revision"] != saved["revision"] or payload["inventory_revision"] != inv["revision"]:
                return self.response({"error": "stale_household"}, 409)
            result = workspace(saved, inv, payload["snapshot"])
        except PlanError as exc:
            return self.response({"error": exc.code}, 400)
        except (ValueError, TypeError, KeyError, UnicodeDecodeError, RecursionError):
            return self.response({"error": "invalid_request"}, 400)
        return self.response(result)


class UpcomingView(BaseView):
    url = "/api/shabbat_flow/upcoming"
    name = "api:shabbat_flow:upcoming"

    async def get(self, request):
        from .upcoming import upcoming
        self.check(request)
        if self.hass.data[DOMAIN]["entry"].options.get("source_mode") == "manual":
            return self.response({"status": "unavailable", "error": "calendar_manual"})
        try:
            return self.response(await upcoming(self.hass))
        except PlanError as exc:
            code = exc.code if exc.code.startswith("calendar_") else "calendar_incomplete"
            return self.response({"status": "unavailable", "error": code})


class ObserveView(BaseView):
    url = '/api/shabbat_flow/observe'
    name = 'api:shabbat_flow:observe'

    async def get(self, request):
        self.check(request)
        return self.response(self.hass.data[DOMAIN]['observer'].listing())

    async def post(self, request):
        self.check(request)
        from .ownership import forecast_ha, ownership_report
        from .observe import resolve_mapping
        try:
            payload = await read_body(request)
            observer = self.hass.data[DOMAIN]['observer']
            op = payload.get('op')
            if op=='status' and set(payload)=={'op'}:
                return self.response(observer.listing(compact=True))
            if op=='reports' and set(payload)=={'op'}:
                return self.response(observer.reports())
            if op=='review' and set(payload)=={'op','id','revision','value'} and isinstance(payload['id'],str):
                return self.response(await observer.review(payload['id'],payload['revision'],payload['value']))
            if op=='dependencies' and set(payload)=={'op'}:
                from .dependencies import discover
                return self.response(discover(self.hass))
            if op=='sms_get' and set(payload)=={'op'}:
                return self.response(self.hass.data[DOMAIN]['notifications'].listing())
            if op=='sms_save' and set(payload)=={'op','settings'}:
                return self.response(await self.hass.data[DOMAIN]['notifications'].configure(payload['settings']))
            if op=='study_start' and set(payload)=={'op','selection','request_id'}:
                run=await observer.start_study(payload['selection'],payload['request_id'],getattr(request['hass_user'],'id',None),activity_context=request_context(request))
                return self.response({'id':run['id'],'status':run['status'],'mode':'observe'})
            if op in ('start','forecast'):
                allowed = {'op','bundle','policy','request_id'} if op == 'start' else {'op','bundle'}
                if set(payload) != allowed and not (op == 'start' and set(payload) == allowed | {'weather_entity_id'}): raise ValueError('invalid_request')
                bundle = payload['bundle']
                if not isinstance(bundle,dict) or set(bundle) != {'config','plan'}: raise ValueError('invalid_request')
                if op == 'start':
                    run = await observer.start(bundle,payload['policy'],payload['request_id'],getattr(request['hass_user'],'id',None),weather_entity_id=payload.get('weather_entity_id'),activity_context=request_context(request))
                    return self.response({'id':run['id'],'status':run['status'],'mode':'observe'})
                preview = await self.hass.async_add_executor_job(compile_schedule,bundle['config'],bundle['plan'])
                overlay = forecast_ha(self.hass,bundle['plan']['snapshot'])
                mapping, unresolved = resolve_mapping(self.hass,bundle)
                return self.response({'overlay':overlay,'ownership':ownership_report(preview['events'],mapping,overlay),'unmapped':unresolved})
            if op == 'configure' and set(payload)=={'op','id','policy'} and isinstance(payload['id'],str):
                return self.response(await observer.configure(payload['id'],payload['policy']))
            if op in ('stop','export') and set(payload)=={'op','id'} and isinstance(payload['id'],str):
                result = await observer.stop(payload['id'],activity_context=request_context(request)) if op=='stop' else observer.export(payload['id'])
                return self.response(result)
            raise ValueError('invalid_request')
        except PlanError as exc:
            return self.response({'error':exc.code},400)
        except (ValueError,TypeError,KeyError,UnicodeDecodeError,RecursionError) as exc:
            code=str(exc) if str(exc).startswith('observe_') else 'invalid_request'
            return self.response({'error':code},409 if code in ('observe_conflict','observe_review_conflict') else 400)


class PdfView(BaseView):
    url='/api/shabbat_flow/pdf'
    name='api:shabbat_flow:pdf'

    async def post(self,request):
        self.check(request)
        try:
            payload=await read_body(request);store=self.hass.data[DOMAIN]['pdf']
            if payload.get('op')=='generate':return self.response(await store.start(payload),202)
            if payload.get('op') in ('status','download') and set(payload)=={'op','key'}:
                return self.response(await store.fetch(payload['key'],payload['op']=='download'))
            raise ValueError('pdf_invalid')
        except OSError:
            return self.response({'error':'pdf_unavailable'},503)
        except (ValueError,TypeError,KeyError,PlanError) as exc:
            code=str(exc) if str(exc).startswith('pdf_') else 'pdf_invalid'
            return self.response({'error':code},409 if code=='pdf_stale' else 400)


class ExecutionView(BaseView):
    url='/api/shabbat_flow/execution'
    name='api:shabbat_flow:execution'

    async def get(self,request):
        self.check(request)
        from .armed_plan import listing
        return self.response(listing(self.hass.data[DOMAIN]['executor']))

    async def post(self,request):
        self.check(request)
        try:
            p=await read_body(request);ex=self.hass.data[DOMAIN]['executor'];op=p.get('op')
            from . import replacement
            if op=='replacement_source' and set(p)=={'op','id'} and isinstance(p['id'],str):
                return self.response(await replacement.source(ex,p['id']))
            if op=='replacement_review' and set(p)=={'op','source','bundle','included'}:
                return self.response(await replacement.review(ex,p['source'],p['bundle'],p['included']))
            if op=='replacement_result' and set(p)=={'op','operation_id'}:
                return self.response(await replacement.outcome(ex,p['operation_id']))
            if op=='replace' and set(p)=={'op','source','bundle','included','review_digest','operation_id','confirmed'}:
                return self.response(await replacement.replace(ex,p,getattr(request['hass_user'],'id',None),request_context(request)))
            if op=='visual' and set(p)=={'op','id'}:
                from .armed_plan import read
                return self.response(read(self.hass,p['id']))
            if op=='export' and set(p)=={'op','id'} and isinstance(p['id'],str):
                if p['id'] not in ex.data['runs']:raise ValueError('execute_missing')
                return self.response(ex.public(ex.data['runs'][p['id']]))
            if op=='review' and set(p)=={'op','bundle'}:return self.response(await ex.review(p['bundle']))
            if op=='readiness' and set(p)=={'op','bundle'}:return self.response(await ex.readiness(p['bundle']))
            if op=='activate' and set(p)=={'op','bundle','included','review_digest','request_id','confirmed'}:
                return self.response(await ex.activate(p['bundle'],p['included'],p['review_digest'],p['request_id'],getattr(request['hass_user'],'id',None),p['confirmed'],activity_context=request_context(request)))
            if op=='approve' and set(p)=={'op','bundle','included','review_digest','qualifications','attestations','recovery','request_id','acknowledge_exclusions'}:
                return self.response(await ex.approve(p['bundle'],p['included'],p['review_digest'],p['qualifications'],p['attestations'],p['recovery'],p['request_id'],getattr(request['hass_user'],'id',None),acknowledge_exclusions=p['acknowledge_exclusions']))
            if op=='arm' and set(p)=={'op','id','revision','approval_digest'} and isinstance(p['id'],str) and type(p['revision']) is int:
                return self.response(await ex.arm(p['id'],p['revision'],p['approval_digest'],activity_context=request_context(request)))
            if op=='disarm' and set(p)=={'op','id','revision'} and isinstance(p['id'],str) and type(p['revision']) is int:
                return self.response(await ex.disarm(p['id'],p['revision'],activity_context=request_context(request)))
            raise ValueError('execute_invalid')
        except (ValueError,TypeError,KeyError,PlanError) as exc:
            code=str(exc) if str(exc).startswith('execute_') else 'execute_invalid'
            return self.response({'error':code},409 if code in ('execute_stale','execute_overlap') else 400)


class RehearsalView(BaseView):
    url='/api/shabbat_flow/rehearsal'
    name='api:shabbat_flow:rehearsal'

    async def get(self,request):
        self.check(request)
        return self.response(self.hass.data[DOMAIN]['rehearsal'].listing())

    async def post(self,request):
        self.check(request)
        try:
            p=await read_body(request);service=self.hass.data[DOMAIN]['rehearsal'];op=p.get('op')
            if op=='source' and set(p)=={'op','id'}:return self.response(service.source_export(p['id']))
            if op=='capture' and set(p)=={'op','bundle','physical_id'}:return self.response(await service.capture(p['bundle'],p['physical_id']))
            if op=='catalog' and set(p)=={'op','bundle','source_run'}:return self.response(await service.saved_catalog(p['bundle'],p['source_run']))
            if op=='catalog' and set(p)=={'op','bundle'}:
                from .engine.rehearsal import catalog
                return self.response(await self.hass.async_add_executor_job(catalog,p['bundle']))
            if op=='review' and set(p)=={'op','bundle','selection'}:return self.response(await service.review_test(p['bundle'],p['selection']))
            if op=='apply' and set(p)=={'op','payload'}:return self.response(await service.apply(p['payload'],getattr(request['hass_user'],'id',None),activity_context=request_context(request)))
            if op in ('export','restore_review') and set(p)=={'op','id'} and isinstance(p['id'],str):
                return self.response(service.export(p['id']) if op=='export' else await service.restore_review(p['id']))
            if op=='stop' and set(p)=={'op','id','revision'} and isinstance(p['id'],str) and type(p['revision']) is int:return self.response(await service.disarm(p['id'],p['revision'],activity_context=request_context(request)))
            if op=='feedback' and set(p)=={'op','id','value'} and isinstance(p['id'],str):return self.response(await service.feedback(p['id'],p['value']))
            raise ValueError('rehearsal_invalid')
        except (ValueError,TypeError,KeyError,PlanError) as exc:
            code=str(exc) if str(exc).startswith(('rehearsal_','execute_')) else 'rehearsal_invalid'
            return self.response({'error':code},409 if code=='execute_stale' else 400)
