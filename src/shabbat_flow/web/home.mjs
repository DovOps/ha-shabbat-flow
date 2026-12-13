import {roomProblems} from './household-model.mjs?v=planner-blockers-1';
import {initialLanguage} from './language.mjs';
import {request} from './transport.mjs';
import {journeyWords} from './journey-words.mjs';
import {activitySummary} from './activity-model.mjs';
import {setupPlanStatus} from './plan-status.mjs';
import {refreshGate,loadNotice} from './loading.mjs';
const $=id=>document.getElementById(id),node=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
let language=initialLanguage(),household=null,upcoming=null,houseFailed=false,calendarFailed=false,busy=false,lastCalendar=0;
const w=()=>journeyWords[language],date=(v,zone)=>new Intl.DateTimeFormat(language,{timeZone:zone,dateStyle:'medium',timeStyle:'short'}).format(new Date(v));
const link=(text,href)=>{const a=node('a',text,'command-link');a.href=href;return a;};
async function read(path){const r=await request('/api/v2/'+path);if(!r.ok)throw Error();return r.json();}
function draftView(){
 const root=$('draft'),t=w();let raw=null,error=false;
 try{raw=localStorage.getItem('shabbat-flow-household-draft-v2');}catch{error=true;}
 const signature=JSON.stringify([language,raw,error]);if(root.dataset.signature===signature)return;root.dataset.signature=signature;root.replaceChildren(node('h2',t.draft));
 const summary=activitySummary(null,raw);
 if(summary.draft){const d=summary.draft;root.append(node('p',d.past?t.draft_past:date(d.start,d.timezone)+' — '+date(d.end,d.timezone)),link(t.continue_draft,'./period.html?household=1&saved=1'));}
 else root.append(node('p',error||summary.draftError?t.draft_error:t.draft_none));
 root.append(node('p',t.draft_help,'hint'));
}
function draw(){
 const t=w();document.documentElement.lang=language;document.documentElement.dir=language==='he'?'rtl':'ltr';$('language').value=language;$('language').disabled=false;$('title').textContent=t.welcome;$('intro').textContent=t.intro;draftView();
 const root=$('upcoming'),signature=JSON.stringify([language,upcoming,busy,!!household,houseFailed,calendarFailed]);if(root.dataset.signature!==signature){root.dataset.signature=signature;root.replaceChildren(node('h2',t.calendar));
 if(upcoming?.status==='ready'){
  const s=upcoming.snapshot;root.append(node('p',date(s.start,s.timezone)+' — '+date(s.end,s.timezone),'period-dates'),node('p',s.timezone,'hint'));
  const anchors=node('div',undefined,'period-anchors');
  for(const segment of s.segments){const day=node('div');day.append(node('strong',date(segment.start,s.timezone)),node('p',t.candles+': '+date(segment.candle_lighting,s.timezone)),node('p',t.end+': '+date(segment.end,s.timezone)));anchors.append(day);}root.append(anchors);
  const b=node('button',busy?t.preparing:t.prepare,'planner-primary');b.type='button';b.disabled=busy||!household||houseFailed||calendarFailed||new Date(s.start)<=new Date();b.onclick=prepare;root.append(b);
 }else root.append(node('p',calendarFailed||upcoming?t.calendar_unavailable:(language==='he'?'טוען תאריכים…':'Loading dates…')));
 root.append(link(t.review_house,'./household.html#weekly-planning'));
 if(calendarFailed){const retry=node('button',t.retry);retry.onclick=()=>refresh(true);root.append(retry);}
 }
 const house=$('house-summary');house.replaceChildren(node('h2',t.house_ready));
 if(household){const rooms=Object.values(household.settings.rooms).filter(r=>r.enabled),ready=rooms.filter(r=>(r.setup?.status??'ready')==='ready'&&!roomProblems(r,household.settings.rooms).length);house.append(node('p',ready.length+' / '+rooms.length+' '+t.configured));if(household.issues.length)house.append(node('p',t.save_first,'error'));}
 if(houseFailed)house.append(node('p',t.failed,'error'));
 house.append(link(t.review_house,'./household.html'),link(t.climate_link,'./settings.html#climate-settings'));status.render();
}
async function prepare(){
 if(busy||!household||upcoming?.status!=='ready')return;busy=true;draw();
 try{const r=await request('/api/v2/household_plan',{method:'POST',body:JSON.stringify({revision:household.settings.revision,inventory_revision:household.inventory.revision,snapshot:upcoming.snapshot})}),bundle=await r.json();if(!r.ok||bundle.error)throw Error();bundle.plan.language=language;sessionStorage.setItem('shabbat-flow-household-workspace',JSON.stringify(bundle));location.href='./period.html?household=1';}
 catch{loadNotice($('home-loading'),'failed',language,()=>refresh(true));$('home-loading').prepend(node('p',w().opening_failed));}
 finally{busy=false;draw();}
}
const refresh=refreshGate(async(force=false)=>{
 loadNotice($('home-loading'),household?'refreshing':'loading',language);
 await Promise.all([
  read('household').then(value=>{household=value;houseFailed=false;draw();}).catch(()=>{houseFailed=true;draw();}),
  (force||Date.now()-lastCalendar>60000?read('upcoming').then(value=>{upcoming=value;lastCalendar=Date.now();calendarFailed=value.status!=='ready';draw();}).catch(()=>{calendarFailed=true;draw();}):Promise.resolve())
 ]);loadNotice($('home-loading'),houseFailed?'failed':'ready',language,()=>refresh(true));
},{interval:15000});
const status=setupPlanStatus({root:$('armed-status'),lang:()=>language,compact:true});
$('language').onchange=()=>{language=$('language').value;draw();};
const resume=()=>{if(!document.hidden){refresh();draftView();}};window.addEventListener('focus',resume);document.addEventListener('visibilitychange',resume);window.addEventListener('storage',draftView);setInterval(resume,30000);
draw();refresh(true);
