import {request} from './transport.mjs';
export const periodClimateWords={
 en:{title:'Cooling or heating for this Shabbat?',help:'Choose one direction for this entire dated period. Weather offers a suggestion; it never changes the direction automatically.',dates:'Choose valid upcoming dates to set the direction.',setup:'First declare the shared outdoor system in A/C system settings. This does not group devices automatically.',settings:'Open A/C system settings',direction:'Direction for these dates',cool:'Cooling',heat:'Heating',save:'Save direction for this Shabbat',saved:'Saved for these dates',default:'Instance default — no direction saved for these dates',effect:'New plans use this choice. In an existing weekly draft, use Apply A/C settings to this plan, then Preview again. Armed schedules and devices do not change.',source:'Forecast source for your home area',choose:'Choose a weather source',unsupported:'No hourly forecast available',fetch:'Check forecast and suggest',margin:'Suggest heating only when at least this far below targets (°C)',forecast:'Optional weather guidance',basis:'Forecast daytime: 07:00–19:00; nighttime: 19:00–07:00, in the plan timezone. Outdoor temperature does not predict room temperature.',day:'Daytime forecast',night:'Nighttime forecast',coverage:'Coverage',targets:'Room target comparison',fallback:'Unknown targets use the 21.5–22°C comfort band.',known:'Known A/C targets',unknown:'Unknown A/C targets',retrieved:'Forecast retrieved',suggestion:'Suggested direction',use:'Use this suggestion',cold:'Both day and night stay significantly below the targets.',warm:'The forecast rises above the target range.',bias:'Mild or mixed weather: the suggestion favors cooling.',incomplete:'The hourly forecast does not fully cover both day and night for these dates. No weather-based recommendation; you can still choose manually.',error:'Could not load or save this choice. Refresh the page and try again.',unavailable:'The selected source cannot provide an hourly forecast now. Try another source, or choose the direction yourself.',stale:'House settings changed elsewhere. Refresh before saving.',dirty:'Save your room setup changes first.',saving:'Saving…',loading:'Loading…',checking:'Checking forecast…',unsaved:'Choice changed — save to use it for these dates.',not_armed:'Saving this choice does not arm the schedule.',expired:'These dates have already started. Choose an upcoming period.',margin_error:'Use a heating margin from 1 to 10°C.'},
 he:{title:'קירור או חימום לשבת הזו?',help:'בחרו כיוון אחד לכל התקופה בתאריכים אלה. מזג האוויר מציע המלצה; הוא אינו משנה את הכיוון אוטומטית.',dates:'בחרו תאריכים עתידיים תקינים כדי לקבוע כיוון.',setup:'תחילה הגדירו מערכת חיצונית משותפת בהגדרות מערכת המיזוג. אין כאן קיבוץ אוטומטי של מכשירים.',settings:'פתיחת הגדרות מערכת המיזוג',direction:'כיוון לתאריכים אלה',cool:'קירור',heat:'חימום',save:'שמירת הכיוון לשבת הזו',saved:'נשמר לתאריכים אלה',default:'ברירת מחדל של הבית — לא נשמר כיוון לתאריכים אלה',effect:'תוכניות חדשות ישתמשו בבחירה זו. בטיוטה שבועית קיימת בחרו החלת הגדרות המיזוג על תוכנית זו, ואז הציגו תצוגה מקדימה חדשה. תוכניות שנדרכו ומכשירים אינם משתנים.',source:'מקור תחזית לאזור הבית',choose:'בחירת מקור מזג אוויר',unsupported:'אין תחזית שעתית זמינה',fetch:'בדיקת תחזית והצעת כיוון',margin:'הצעת חימום רק כשקר מיעדי הטמפרטורה לפחות בהפרש זה (°C)',forecast:'המלצה אופציונלית לפי מזג האוויר',basis:'שעות יום בתחזית: 07:00–19:00; שעות לילה: 19:00–07:00, באזור הזמן של התוכנית. טמפרטורת החוץ אינה מנבאת את הטמפרטורה בחדר.',day:'תחזית בשעות היום',night:'תחזית בשעות הלילה',coverage:'כיסוי',targets:'השוואה ליעדי הטמפרטורה בחדרים',fallback:'ליעדים שאינם ידועים משמש טווח נוחות של 21.5–22°C.',known:'יעדי מזגנים ידועים',unknown:'יעדי מזגנים לא ידועים',retrieved:'התחזית נשלפה',suggestion:'הכיוון המומלץ',use:'שימוש בהמלצה זו',cold:'גם ביום וגם בלילה התחזית נמוכה משמעותית מיעדי הטמפרטורה.',warm:'התחזית עולה מעל טווח היעדים.',bias:'מזג אוויר מתון או מעורב: ההמלצה נוטה לקירור.',incomplete:'התחזית השעתית אינה מכסה במלואה גם את היום וגם את הלילה בתאריכים אלה. אין המלצה לפי מזג האוויר; עדיין אפשר לבחור ידנית.',error:'לא ניתן לטעון או לשמור את הבחירה. רעננו את העמוד ונסו שוב.',unavailable:'המקור הנבחר אינו מספק כרגע תחזית שעתית. נסו מקור אחר או בחרו כיוון בעצמכם.',stale:'הגדרות הבית השתנו במקום אחר. רעננו לפני השמירה.',dirty:'שמרו תחילה את השינויים בהגדרות החדרים.',saving:'שומר…',loading:'טוען…',checking:'בודק תחזית…',unsaved:'הבחירה השתנתה — שמרו כדי להשתמש בה בתאריכים אלה.',not_armed:'שמירת הבחירה אינה דורכת את התוכנית.',expired:'התאריכים האלה כבר התחילו. בחרו תקופה עתידית.',margin_error:'בחרו הפרש לחימום בין 1 ל־10°C.'}
};
async function api(body){const r=await request('/api/v2/climate_direction',body?{method:'POST',body:JSON.stringify(body)}:undefined);const value=await r.json();if(!r.ok)throw Error(value.error??'invalid_request');return value;}
export function matchingDirection(choice,snapshot){return choice&&choice.start===snapshot?.preparation_start&&choice.end===snapshot?.end?choice.direction:null;}
const renders=new WeakMap();
export async function renderPeriodClimate({root,node,lang,snapshot,canSave=()=>true,onBusy=()=>{},onSaved=()=>{},send=api}){
 const token={},locale=lang(),t=k=>periodClimateWords[locale][k];renders.set(root,token);const current=()=>renders.get(root)===token;
 root.replaceChildren(node('h2',t('title')),node('p',t('help'),'hint'));
 if(!snapshot){root.append(node('p',t('dates')));return;}
 const format=v=>new Date(v).toLocaleString(locale==='he'?'he-IL':'en-GB',{timeZone:snapshot.timezone,dateStyle:'medium',timeStyle:'short'});
 root.append(node('p',`${format(snapshot.start)} — ${format(snapshot.end)}`));
 if(new Date(snapshot.start)<=new Date()){root.append(node('p',t('expired')));return;}
 const status=node('p',t('loading'));status.setAttribute('role','status');root.append(status);
 let saved;
 try{saved=await send();if(!current())return;}catch{if(current())status.textContent=t('error');return;}
 status.textContent='';
 const settings=node('a',t('settings'));settings.href='./settings.html#climate-settings';
 if(saved.defaults?.scope!=='one_system'&&!Object.keys(saved.defaults?.systems??{}).length){root.append(node('p',t('setup')),settings);return;}
 const chosen=matchingDirection(saved.choice,snapshot);
 const selected=node('p',`${t(chosen?'saved':'default')}: ${t(chosen??saved.defaults.direction)}`);root.append(selected);
 const label=node('label',undefined,'field'),direction=node('select');for(const mode of ['cool','heat']){const o=node('option',t(mode));o.value=mode;direction.append(o);}direction.value=chosen??saved.defaults.direction;direction.onchange=()=>{status.textContent=t('unsaved');};label.append(node('span',t('direction')),direction);root.append(label);
 const save=node('button',t('save'));save.type='button';
 save.onclick=async()=>{
  if(!canSave()){status.textContent=t('dirty');return;}
  save.disabled=direction.disabled=true;onBusy(true);status.textContent=t('saving');
  try{saved=await send({op:'save',revision:saved.revision,snapshot:structuredClone(snapshot),direction:direction.value});
   if(!current())return;selected.textContent=`${t('saved')}: ${t(saved.choice.direction)}`;status.textContent=t('not_armed');await onSaved();
  }catch(e){if(current())status.textContent=t(e.message==='stale_household'?'stale':e.message==='climate_period_invalid'?'expired':'error');}
  finally{save.disabled=direction.disabled=false;onBusy(false);}
 };root.append(save,node('p',t('effect'),'hint'),settings);
 const details=node('details'),summary=node('summary',t('forecast'));details.append(summary,node('p',t('basis'),'hint'));
 const sourceLabel=node('label',undefined,'field'),source=node('select');
 const empty=node('option',t('choose'));empty.value='';source.append(empty);
 for(const s of saved.sources){const o=node('option',s.name+(!s.hourly||!s.available?' — '+t('unsupported'):''));o.value=s.entity_id;o.disabled=!s.hourly||!s.available;source.append(o);}
 const usable=saved.sources.filter(s=>s.hourly&&s.available);source.value=usable.length===1?usable[0].entity_id:'';
 sourceLabel.append(node('span',t('source')),source);details.append(sourceLabel);
 const marginLabel=node('label',undefined,'field'),margin=node('input');margin.type='number';margin.min='1';margin.max='10';margin.step='0.5';margin.value='3';marginLabel.append(node('span',t('margin')),margin);details.append(marginLabel);
 const advice=node('div');advice.setAttribute('role','status');const fetch=node('button',t('fetch'));fetch.type='button';fetch.disabled=!source.value;
 const clear=()=>{advice.replaceChildren();fetch.disabled=!source.value;};source.onchange=clear;margin.oninput=clear;
 fetch.onclick=async()=>{
  const delta=Number(margin.value);if(!Number.isFinite(delta)||delta<1||delta>10){advice.replaceChildren(node('p',t('margin_error')));return;}
  fetch.disabled=source.disabled=margin.disabled=true;advice.replaceChildren(node('p',t('checking')));
  try{const a=await send({op:'forecast',snapshot:structuredClone(snapshot),entity_id:source.value,margin_c:delta});if(!current())return;
   advice.replaceChildren(node('p',`${a.source.name} · ${t('retrieved')}: ${format(a.retrieved_at)}`));
   const range=(low,high)=>low===null?'—':`${low}–${high}°C`;
   for(const k of ['day','night'])advice.append(node('p',`${t(k)}: ${range(a[k].low_c,a[k].high_c)} · ${t('coverage')}: ${a[k].coverage_percent}%`));
   advice.append(node('p',`${t('targets')}: ${range(a.target_low_c,a.target_high_c)} · ${t('known')}: ${a.known_targets} · ${t('unknown')}: ${a.unknown_targets}`));
   if(a.fallback_targets)advice.append(node('p',t('fallback'),'hint'));
   advice.append(node('p',t(a.reason)));
   if(a.direction){advice.append(node('strong',`${t('suggestion')}: ${t(a.direction)}`));const use=node('button',t('use'));use.type='button';use.onclick=()=>{if(direction.disabled)return;direction.value=a.direction;status.textContent=t('unsaved');};advice.append(use);}
  }catch{if(current())advice.replaceChildren(node('p',t('unavailable')));}
  finally{fetch.disabled=!source.value;source.disabled=margin.disabled=false;}
 };details.append(fetch,advice);root.append(details);
}
