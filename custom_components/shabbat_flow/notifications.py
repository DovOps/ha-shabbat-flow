"""Optional, explicit lifecycle SMS; never device control or public reports."""
import asyncio
from copy import deepcopy
from datetime import datetime, timezone, timedelta
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from .engine.schedule import digest

PHONE = re.compile(r'\+[1-9][0-9]{6,14}\Z')
ARMED_DEFAULT = {'armed_reminder_enabled':False,'armed_push_services':[],'armed_sms_recipients':[]}
DEFAULT = {**ARMED_DEFAULT,'enabled':False,'reminder_enabled':False,'reminder_offsets':[180,60,30],'push_enabled':False,'push_service':'','sender':'','recipient':'','language':'en','climate':True,'plan':True,'started':True,'stopped':True,'completed':True,'report_link':True}


NATIVE_SENDER = re.compile(r'notify\.[a-z0-9_]+\Z')


def native_sms_services(hass):
    """Use platform provenance, never a service-name guess or arbitrary notify action."""
    from homeassistant.components.notify.legacy import NOTIFY_SERVICES
    platforms = hass.data.get(NOTIFY_SERVICES, {})
    services = platforms.get('twilio_sms', []) if isinstance(platforms, dict) else []
    return sorted({f'notify.{name}' for provider in services
                   if isinstance(name := getattr(provider, '_service_name', None), str)
                   and re.fullmatch(r'[a-z0-9_]+', name)
                   and hass.services.has_service('notify', name)})


def capability(hass):
    providers=hass.data.get('twilio_sms_ui',{})
    senders=sorted({n for data in providers.values() if isinstance(data,dict) for n in data.get('phone_numbers',[]) if isinstance(n,str) and PHONE.fullmatch(n)}) if isinstance(providers,dict) else []
    ui_available=bool(senders and hass.services.has_service('twilio_sms_ui','send_message'))
    native=native_sms_services(hass)
    senders=(senders if ui_available else [])+native
    available=bool(senders)
    raw=getattr(hass.config,'external_url',None)
    if not raw and isinstance(providers,dict):
        urls={d.get('external_url') for d in providers.values() if isinstance(d,dict) and isinstance(d.get('external_url'),str) and d['external_url']}
        raw=next(iter(urls)) if len(urls)==1 else None
    url=None
    if isinstance(raw,str):
        try:
            parsed=urlsplit(raw)
            if parsed.scheme=='https' and parsed.hostname and not parsed.username and not parsed.password and not parsed.query and not parsed.fragment and not any(c in raw for c in ('{','}','\n','\r')): url=raw.rstrip('/')
        except ValueError: pass
    push=sorted(n for n in hass.services.async_services().get('notify',{}) if re.fullmatch(r'mobile_app_[a-z0-9_]+',n)) if hass.data.get('mobile_app') else []
    from homeassistant.util import slugify
    names={}
    for entry in hass.data.get('mobile_app',{}).get('config_entries',{}).values():
        name=getattr(entry,'data',{}).get('device_name')
        if isinstance(name,str):names[slugify('mobile_app_'+name)]=name
    devices=[{'service':service,'name':names.get(service,service.removeprefix('mobile_app_').replace('_',' '))} for service in push]
    from .reminders import status
    reminder=status(hass)
    return {'reminder_available':bool(push and reminder['available']),'issur_off':reminder['issur_off'],'push_available':bool(push),'push_services':push,'push_devices':devices,'available':available,'native_services':native,'senders':senders,'report_url_available':bool(url),'external_url':url,
            'reason':'available' if available else 'unavailable'}


def validate(value,hass,check_capability=True):
    if isinstance(value,dict) and set(value)==set(DEFAULT)-set(ARMED_DEFAULT):value={**deepcopy(ARMED_DEFAULT),**value}
    if not isinstance(value,dict) or set(value)!=set(DEFAULT): raise ValueError('observe_sms_settings')
    for key in ('enabled','push_enabled','reminder_enabled','armed_reminder_enabled','climate','plan','started','stopped','completed','report_link'):
        if type(value[key]) is not bool: raise ValueError('observe_sms_settings')
    if value['language'] not in ('en','he') or not isinstance(value['sender'],str) or not isinstance(value['recipient'],str): raise ValueError('observe_sms_settings')
    if value['recipient'] and not PHONE.fullmatch(value['recipient']): raise ValueError('observe_sms_settings')
    if value['sender'] and not (PHONE.fullmatch(value['sender']) or NATIVE_SENDER.fullmatch(value['sender'])): raise ValueError('observe_sms_settings')
    offsets=value['reminder_offsets']
    if not isinstance(offsets,list) or not 1<=len(offsets)<=8 or any(type(v) is not int or not 5<=v<=720 for v in offsets) or len(set(offsets))!=len(offsets): raise ValueError('observe_sms_settings')
    cap=capability(hass) if check_capability else {'available':False,'senders':[],'push_services':[],'reminder_available':False}
    if value['enabled'] and (not cap['available'] or value['sender'] not in cap['senders'] or not PHONE.fullmatch(value['recipient'])): raise ValueError('observe_sms_unavailable')
    if not isinstance(value['push_service'],str) or (value['push_service'] and not re.fullmatch(r'mobile_app_[a-z0-9_]+',value['push_service'])): raise ValueError('observe_sms_settings')
    if value['push_enabled'] and value['push_service'] not in cap['push_services']: raise ValueError('observe_sms_unavailable')
    if value['reminder_enabled'] and (not cap['reminder_available'] or value['push_service'] not in cap['push_services']): raise ValueError('observe_sms_unavailable')
    for key,pattern in [('armed_push_services',r'mobile_app_[a-z0-9_]+'),('armed_sms_recipients',PHONE.pattern)]:
        targets=value[key]
        if not isinstance(targets,list) or len(targets)>20 or any(not isinstance(v,str) or not re.fullmatch(pattern,v) for v in targets) or len(set(targets))!=len(targets):raise ValueError('observe_sms_settings')
    if value['armed_reminder_enabled']:
        if not value['armed_push_services'] and not value['armed_sms_recipients']:raise ValueError('observe_sms_settings')
        if any(v not in cap['push_services'] for v in value['armed_push_services']):raise ValueError('observe_sms_unavailable')
        if value['armed_sms_recipients'] and (not cap['available'] or value['sender'] not in cap['senders']):raise ValueError('observe_sms_unavailable')
    return deepcopy(value)


class Notifications:
    def __init__(self,hass):
        self.hass=hass;self.path=Path(hass.config.path('.storage','shabbat_flow.notifications'))
        self.data={'settings':deepcopy(DEFAULT),'revision':0,'events':[]};self.error=None;self.lock=asyncio.Lock();self.worker=None;self.closed=False;self.unsubscribe=None;self.calendar_checked=None;self.calendar_snapshot=None;self.reminder_error=None

    async def load(self):
        def read():
            if not self.path.exists(): return self.data
            if self.path.stat().st_size>2*1024*1024: raise ValueError()
            wrapper=json.loads(self.path.read_text());data=wrapper['data']
            if digest(data)!=wrapper['checksum'] or not isinstance(data['events'],list) or len(data['events'])>500 or type(data['revision']) is not int or data['revision']<0: raise ValueError()
            if set(data['settings'])==set(DEFAULT)-set(ARMED_DEFAULT):data['settings']={**deepcopy(ARMED_DEFAULT),**data['settings']}
            settings=deepcopy(data['settings']);settings['armed_reminder_enabled']=False;settings['enabled']=False;settings['push_enabled']=False;settings['reminder_enabled']=False
            validate(settings,self.hass,check_capability=False)
            if type(data['settings']['armed_reminder_enabled']) is not bool or type(data['settings']['enabled']) is not bool or type(data['settings']['push_enabled']) is not bool or type(data['settings']['reminder_enabled']) is not bool: raise ValueError()
            keys=set()
            for e in data['events']:
                if not isinstance(e,dict) or not re.fullmatch('[a-f0-9]{32}',e['run_id']) or e['kind'] not in ('climate','plan','reminder','armed') or e['event'] not in ('started','stopped','completed','reminder','friday_morning','before_candles') or e['status'] not in ('pending','dispatching','interrupted_unknown','submitted_unconfirmed','cancelled','unavailable','failed') or type(e['revision']) is not int or e['revision']>data['revision'] or not isinstance(e['at'],str): raise ValueError()
                from .reminders import armed_key, validate_armed_event
                expected=armed_key(e) if e['kind']=='armed' else e['run_id']+':'+e['event']+':'+e['channel']
                if e.get('channel') not in ('sms','push') or e['key']!=expected or e['key'] in keys: raise ValueError()
                if e['kind']=='armed':validate_armed_event(e)
                elif e['event'] in ('friday_morning','before_candles'):raise ValueError()
                if e['kind']=='reminder':
                    if e['event']!='reminder' or e['channel']!='push':raise ValueError()
                    for k in ('due','candle'):
                        if datetime.fromisoformat(e[k]).tzinfo is None:raise ValueError()
                keys.add(e['key'])
            return data
        try: self.data=await self.hass.async_add_executor_job(read)
        except Exception: self.error='store'
        # A persisted claim has uncertain delivery; never replay it.
        for event in self.data['events']:
            if event['status']=='dispatching':event['status']='interrupted_unknown'
        self.kick()
        from homeassistant.helpers.event import async_track_time_interval
        self.unsubscribe=async_track_time_interval(self.hass,self.reminder_tick,timedelta(minutes=1))

    async def reminder_tick(self,now):
        from .reminders import tick, armed_tick
        try:
            await armed_tick(self,now)
            await tick(self,now);self.reminder_error=None
        except Exception:self.reminder_error='reminder_check'

    async def save(self,data):
        from .observe import atomic_save
        try: await self.hass.async_add_executor_job(atomic_save,self.path,data)
        except Exception:
            self.error='store';raise ValueError('observe_sms_store') from None
        self.data=data

    def listing(self):
        cap=capability(self.hass);cap.pop('external_url',None)
        return {'capability':cap,'settings':deepcopy(self.data['settings']),'error':self.error,'reminder_error':self.reminder_error,
                'events':[{k:e[k] for k in ('run_id','event','status','at','channel','target') if k in e} for e in self.data['events'][-20:]]}

    async def configure(self,value):
        if isinstance(value,dict) and set(value)==set(DEFAULT)-set(ARMED_DEFAULT):
            value={**{k:deepcopy(self.data['settings'][k]) for k in ARMED_DEFAULT},**value}
        value=validate(value,self.hass)
        async with self.lock:
            if self.error or self.closed:raise ValueError('observe_sms_store')
            data=deepcopy(self.data);data['settings']=value;data['revision']+=1
            for e in data['events']:
                if e['status']=='pending':e['status']='cancelled'
            await self.save(data)
        return self.listing()

    async def record(self,old,new):
        if self.error or self.closed:return
        async with self.lock:
            data=deepcopy(self.data);cfg=data['settings'];changed=False
            if not cfg['enabled'] and not cfg['push_enabled']:return
            for rid,run in new['runs'].items():
                previous=old['runs'].get(rid,{}).get('status');status=run['status']
                kind='climate' if run.get('kind')=='climate_study' else 'plan'
                event={'observing':'started','stopped':'stopped','completed':'completed'}.get(status)
                if previous==status or not event or not cfg[kind] or not cfg[event]:continue
                for channel,enabled in [('sms',cfg['enabled']),('push',cfg['push_enabled'])]:
                    key=rid+':'+event+':'+channel
                    if not enabled or any(e['key']==key for e in data['events']):continue
                    data['events'].append({'key':key,'channel':channel,'run_id':rid,'kind':kind,'event':event,'status':'pending','revision':data['revision'],'at':datetime.now(timezone.utc).isoformat()});changed=True
            if changed:
                data['events']=data['events'][-500:];await self.save(data)
        self.kick()

    def kick(self):
        if not self.closed and not self.error and (self.worker is None or self.worker.done()):
            self.worker=self.hass.async_create_task(self.flush())

    async def flush(self):
        while not self.closed and not self.error:
            async with self.lock:
                existing=next((e for e in self.data['events'] if e['status']=='pending'),None)
                if existing is None:return
                if existing['kind']=='armed' and self.hass.data.get('shabbat_flow',{}).get('executor') is None:return
                data=deepcopy(self.data);event=next(e for e in data['events'] if e['key']==existing['key']);cfg=data['settings'];cap=capability(self.hass)
                target=event.get('target') if event['kind']=='armed' else cfg['recipient' if event['channel']=='sms' else 'push_service']
                if not cfg['armed_reminder_enabled' if event['kind']=='armed' else 'reminder_enabled' if event['kind']=='reminder' else 'enabled' if event['channel']=='sms' else 'push_enabled'] or event['revision']!=data['revision']:event['status']='cancelled'
                elif (event['channel']=='sms' and (not cap['available'] or cfg['sender'] not in cap['senders'])) or (event['channel']=='push' and target not in cap['push_services']):event['status']='unavailable'
                else:event['status']='dispatching'
                if event['kind']=='reminder':
                    from .reminders import allowed
                    if not allowed(self.hass,event,datetime.now(timezone.utc)):event['status']='cancelled'
                if event['kind']=='armed':
                    from .reminders import armed_allowed
                    if not armed_allowed(self,event,datetime.now(timezone.utc)):event['status']='cancelled'
                try:await self.save(data)
                except ValueError:return
            if event['status']!='dispatching':continue
            if event['kind']=='armed':
                from .reminders import armed_allowed, current_run
                if not armed_allowed(self,event,datetime.now(timezone.utc)):
                    async with self.lock:
                        data=deepcopy(self.data)
                        next(e for e in data['events'] if e['key']==event['key'])['status']='cancelled'
                        await self.save(data)
                    continue
                # Retarget only this delivery copy; persisted claim/key/history stay intact.
                event=deepcopy(event)
                event['run_id']=current_run(self.hass.data['shabbat_flow']['executor'],event['run_id']).get('id',event['run_id'])
                from zoneinfo import ZoneInfo
                candle=datetime.fromisoformat(event['candle']).astimezone(ZoneInfo(event['timezone'])).strftime('%Y-%m-%d %H:%M')
                message=(f'ShabbatFlow: תזכורת — התוכנית דרוכה ותפעיל את הפעולות המתוזמנות. הדלקת נרות: {candle} ({event["timezone"]}). לעצירת פעולות עתידיות יש לבטל דריכה בתצוגה המקדימה.' if cfg['language']=='he' else f'ShabbatFlow: Reminder — your schedule is armed and will run its scheduled actions. Candle lighting: {candle} ({event["timezone"]}). To stop future actions, open Preview and disarm.')
            elif event['kind']=='reminder':
                message='ShabbatFlow: נא להכין ולבדוק את תוכנית השבת / החג לפני הדלקת נרות.' if cfg['language']=='he' else 'ShabbatFlow: Please prepare and review your Shabbat / Yom Tov plan before candle lighting.'
            elif cfg['language']=='he':
                kind='מחקר אקלים' if event['kind']=='climate' else 'מעקב שבת / חג'
                message='ShabbatFlow: '+kind+' '+{'started':'התחיל','stopped':'הופסק','completed':'הושלם'}[event['event']]+'.'
            else:message='ShabbatFlow: '+('Climate study' if event['kind']=='climate' else 'Shabbat / Yom Tov observation')+' '+event['event']+'.'
            if event['kind']=='armed' and event['channel']=='sms' and cap['external_url']:
                message+=' '+cap['external_url']+'/shabbat-flow?armed='+event['run_id']
            if event['channel']=='sms' and cfg['report_link'] and event['event'] in ('stopped','completed') and cap['external_url']:
                message+=' '+cap['external_url']+'/shabbat-flow?report='+event['run_id']
            outcome='submitted_unconfirmed'
            try:
                domain,service,payload='twilio_sms_ui','send_message',{'target':[target],'from_number':cfg['sender'],'message':message}
                if event['channel']=='sms' and NATIVE_SENDER.fullmatch(cfg['sender']):
                    domain,service,payload='notify',cfg['sender'].removeprefix('notify.'),{'target':[target],'message':message}
                if event['channel']=='push':
                    domain,service,payload='notify',target,{'title':'ShabbatFlow','message':message}
                    if event['kind'] in ('reminder','armed'):
                        path='/shabbat-flow'+('?armed='+event['run_id'] if event['kind']=='armed' else '')
                        payload['data']={'url':path,'clickAction':path}
                    if cfg['report_link'] and event['event'] in ('stopped','completed'):
                        path='/shabbat-flow?report='+event['run_id']
                        payload['data']={'url':path,'clickAction':path}
                await asyncio.wait_for(self.hass.services.async_call(domain,service,payload,blocking=True),timeout=10)
            except asyncio.CancelledError:raise
            except Exception:outcome='failed'
            async with self.lock:
                data=deepcopy(self.data)
                saved=next((e for e in data['events'] if e['key']==event['key']),None)
                if saved is not None:saved['status']=outcome
                try:await self.save(data)
                except ValueError:return

    def close(self):
        self.closed=True
        if self.unsubscribe:self.unsubscribe();self.unsubscribe=None
        if self.worker and not self.worker.done():self.worker.cancel()
