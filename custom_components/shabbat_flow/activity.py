"""Small, best-effort native HA Activity entries; never calls device services."""
from collections import OrderedDict
from hashlib import sha256
import logging
import re
from time import monotonic
from homeassistant.core import Context
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)
WORDS = {
    'en': {'replaced':'Armed schedule replaced before execution; previous schedule retained in history.', 'preview_generated':'Schedule preview generated — not armed.', 'preview_incomplete':'Incomplete schedule preview generated — not armed.', 'preview_failed':'Schedule preview could not be generated.',
           'armed':'Schedule armed; linked observation enabled.', 'disarmed':'Schedule disarmed. Future commands canceled; devices left as they are. Linked observation continues. Already-dispatched commands may finish.',
           'observation_scheduled':'Observation scheduled — no device control.', 'observation_started':'Observation started — no device control.', 'observation_stopped':'Observation stopped. This does not disarm a schedule.',
           'study_started':'Climate study started — no device control.', 'study_stopped':'Climate study stopped.',
           'rehearsal_started':'Supervised rehearsal started; device changes are not yet confirmed.', 'restore_started':'Supervised restore started; device changes are not yet confirmed.',
           'rehearsal_stopped':'Rehearsal/restore stopped. Devices left as they are; already-dispatched commands may finish.',
           'run':'Run', 'period':'Period', 'events':'Planned events', 'devices':'Selected devices', 'plan':'Plan fingerprint'},
    'he': {'replaced':'התוכנית הדרוכה הוחלפה לפני הביצוע; התוכנית הקודמת נשמרת בהיסטוריה.', 'preview_generated':'נוצרה תצוגה מקדימה לתוכנית — לא נדרכה.', 'preview_incomplete':'נוצרה תצוגה מקדימה לא שלמה — לא נדרכה.', 'preview_failed':'לא ניתן היה ליצור תצוגה מקדימה לתוכנית.',
           'armed':'התוכנית נדרכה; המעקב המקושר הופעל.', 'disarmed':'דריכת התוכנית בוטלה. הפקודות העתידיות בוטלו ללא שינוי במכשירים. המעקב המקושר ממשיך. פקודות שכבר נשלחו עשויות להסתיים.',
           'observation_scheduled':'תוזמן מעקב — ללא שליטה במכשירים.', 'observation_started':'התחיל מעקב — ללא שליטה במכשירים.', 'observation_stopped':'המעקב נעצר. פעולה זו אינה מבטלת דריכת תוכנית.',
           'study_started':'התחיל מחקר אקלים — ללא שליטה במכשירים.', 'study_stopped':'מחקר האקלים נעצר.',
           'rehearsal_started':'התחילה חזרה בפיקוח; שינויים במכשירים טרם אומתו.', 'restore_started':'התחיל שחזור בפיקוח; שינויים במכשירים טרם אומתו.',
           'rehearsal_stopped':'החזרה או השחזור נעצרו ללא שינוי במכשירים; פקודות שכבר נשלחו עשויות להסתיים.',
           'run':'ריצה', 'period':'תקופה', 'events':'אירועים מתוכננים', 'devices':'מכשירים שנבחרו', 'plan':'מזהה תוכנית'}
}


def request_context(request):
    return Context(user_id=getattr(request['hass_user'], 'id', None))


def preview_intent(value):
    if not isinstance(value, dict) or set(value)!={'id','language'} or value['language'] not in ('en','he') or not isinstance(value['id'],str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,100}',value['id']):
        raise ValueError('invalid_request')
    return value


def record(hass, action, context, *, run=None, language=None, request_id=None, event_count=None, fingerprint=None):
    """Called only after confirmation, or explicit preview outcome; errors stay isolated."""
    if context is None:return  # Internal sampling/setup is not a user activity.
    try:
        state=hass.data.setdefault(DOMAIN,{}).setdefault('activity',{})
        if request_id:
            now=monotonic();cache=state.setdefault('recent',OrderedDict())
            for key,at in list(cache.items()):
                if now-at>=300:del cache[key]
            key=(context.user_id,action,sha256(request_id.encode()).hexdigest())
            if key in cache:return
            cache[key]=now
            while len(cache)>256:cache.popitem(last=False)
        run=run or {}
        language=language or run.get('bundle',{}).get('plan',{}).get('language') or getattr(hass.config,'language','en')
        words=WORDS['he' if language=='he' else 'en']
        message=words[action]
        rid=run.get('id')
        if isinstance(rid,str) and re.fullmatch(r'[a-f0-9]{32}',rid):message+=f" {words['run']}: {rid}."
        if run.get('start') and run.get('end'):message+=f" {words['period']}: {run['start']} — {run['end']}."
        if 'included' in run:message+=f" {words['devices']}: {len(run['included'])}."
        if type(event_count) is int:message+=f" {words['events']}: {event_count}."
        fingerprint=fingerprint or run.get('snapshot_hash')
        if isinstance(fingerprint,str) and re.fullmatch(r'[a-f0-9]{64}',fingerprint):message+=f" {words['plan']}: {fingerprint[:12]}."
        from homeassistant.components.logbook import async_log_entry
        async_log_entry(hass,'Shabbat Flow',message,domain=DOMAIN,context=context)
    except Exception:
        # Never turn a committed arm/disarm into an apparent failed action.
        state=hass.data.setdefault(DOMAIN,{}).setdefault('activity',{})
        if not state.get('warned'):
            state['warned']=True
            _LOGGER.warning('Shabbat Flow Activity entry could not be emitted; workflow state is unchanged')
