import {roomProblems} from './household-model.mjs?v=planner-blockers-1';
import {initialLanguage} from './language.mjs';
import {request} from './transport.mjs';
import {journeyWords} from './journey-words.mjs';
import {activitySummary} from './activity-model.mjs';
import {setupPlanStatus} from './plan-status.mjs';
import {refreshGate,loadNotice} from './loading.mjs';
import {applyUsual} from './usual-model.mjs';

const words={
 en:{
  week:'This Shabbat',use:'Use my usual Shabbat',resume:'Resume saved draft',
  checking:'Checking your usual Shabbat…',
  usualHelp:'Use this when someone will be home throughout. Your saved choices use this week’s times.',
  freshHelp:'Start fresh from House setup. Your saved draft stays unchanged.',
  newHelp:'Start from House setup. You can save your usual Shabbat choices in the planner.',
  resumeHelp:'Continue the choices saved for these dates in this browser.',
  previous:'Open earlier draft',other:'Open saved draft',differentDraft:'Saved for a different period',
  view:'View armed schedule',running:'View running schedule',
  edit:'To update this schedule, choose Make changes in Armed plans.',
  active:'This schedule is running. Draft edits cannot change it.',
  several:'More than one schedule covers these dates. Review them in Armed plans.',
  usualFailed:'My usual Shabbat could not load. You can still start from House setup.',
  incompatible:'Your usual choices no longer fit this setup. Prepare this period from House setup and review your usual choices in the planner.',
  revised:'Your usual choices changed. Review the options below before opening a draft.',
  storage:'This browser could not open a new draft. Check available browser storage and try again.',
  changed:'Your saved draft changed in another window. Check the dates and choose again.',
  stale:'The upcoming dates changed. Check the new dates before preparing a plan.',
  started:'This period has already started.'
 },
 he:{
  week:'השבת הקרובה',use:'שימוש בשבת הרגילה שלי',resume:'המשך הטיוטה השמורה',
  checking:'בודק את השבת הרגילה שלך…',
  usualHelp:'מתאים כשמישהו יהיה בבית לאורך כל התקופה. הבחירות השמורות יחולו לפי זמני השבוע.',
  freshHelp:'מתחילים מחדש לפי הגדרות הבית. הטיוטה השמורה נשארת ללא שינוי.',
  newHelp:'מתחילים מהגדרות הבית. בתכנון אפשר לשמור את הבחירות לשבת רגילה.',
  resumeHelp:'המשך עריכת הבחירות שנשמרו בדפדפן הזה לתאריכים האלה.',
  previous:'פתיחת טיוטה קודמת',other:'פתיחת טיוטה שמורה',differentDraft:'הטיוטה שמורה לתקופה אחרת',
  view:'הצגת התוכנית הדרוכה',running:'הצגת התוכנית הפעילה',
  edit:'כדי לעדכן את התוכנית יש לבחור הכנת שינויים במסך תוכניות דרוכות.',
  active:'התוכנית כבר פועלת. שינויים בטיוטה לא ישפיעו עליה.',
  several:'יש כמה תוכניות לתאריכים האלה. אפשר לבדוק אותן במסך תוכניות דרוכות.',
  usualFailed:'לא ניתן לטעון את השבת הרגילה שלי. אפשר להתחיל מהגדרות הבית.',
  incompatible:'הבחירות הרגילות אינן מתאימות עוד להגדרות הבית. יש להכין את התקופה מהגדרות הבית ולבדוק את הבחירות הרגילות בתכנון.',
  revised:'הבחירות הרגילות השתנו. יש לבדוק את האפשרויות לפני פתיחת טיוטה.',
  storage:'לא ניתן לפתוח טיוטה חדשה בדפדפן הזה. יש לבדוק את המקום הפנוי בדפדפן ולנסות שוב.',
  changed:'הטיוטה השמורה השתנתה בחלון אחר. יש לבדוק את התאריכים ולבחור שוב.',
  stale:'תאריכי התקופה הקרובה השתנו. יש לבדוק את התאריכים החדשים לפני התכנון.',
  started:'התקופה כבר התחילה.'
 }
};
const draftKey='shabbat-flow-household-draft-v2';
const workspaceKey='shabbat-flow-household-workspace';
const baseKey='shabbat-flow-usual-base';
const $=id=>document.getElementById(id);
function node(tag,text,cls){
 const n=document.createElement(tag);
 if(text!==undefined)n.textContent=text;
 if(cls)n.className=cls;
 return n;
}
function link(text,href,cls='command-link'){
 const a=node('a',text,cls);a.href=href;return a;
}
function button(text,click,cls){
 const b=node('button',text,cls);b.type='button';b.onclick=click;return b;
}
let language=initialLanguage(),household=null,upcoming=null,runs=null,usual=null;
let houseFailed=false,calendarFailed=false,usualFailed=false,busy=false,lastCalendar=0,problem=null;
let draftSignature,periodSignature,houseSignature;
const w=()=>({...journeyWords[language],...words[language]});
const single=s=>s?.segments?.length===1&&s.segments[0]?.kind==='shabbat';
const sameInstant=(a,b)=>Date.parse(a)===Date.parse(b);
function samePeriod(a,b){
 return Boolean(a&&b&&a.timezone===b.timezone&&sameInstant(a.start,b.start)&&sameInstant(a.end,b.end)&&
  Array.isArray(a.segments)&&a.segments.length===b.segments.length&&a.segments.every((day,i)=>
   day?.kind===b.segments[i].kind&&sameInstant(day.start,b.segments[i].start)&&sameInstant(day.end,b.segments[i].end)));
}
function calendarReady(s){
 if(!s?.timezone||!(Date.parse(s.start)<Date.parse(s.end))||!Array.isArray(s.segments)||!s.segments.length)return false;
 try{new Intl.DateTimeFormat('en',{timeZone:s.timezone});}catch{return false;}
 return s.segments.every(day=>day&&Number.isFinite(Date.parse(day.candle_lighting))&&Date.parse(day.start)<Date.parse(day.end));
}
const date=(v,zone)=>new Intl.DateTimeFormat(language,{timeZone:zone,dateStyle:'medium',timeStyle:'short'}).format(new Date(v));
async function read(path){
 const response=await request('/api/v2/'+path);
 if(!response.ok)throw Error();
 const value=await response.json();
 if(!value||value.error)throw Error();
 if(path==='usual'&&(!Number.isSafeInteger(value.revision)||value.revision<0||!Object.hasOwn(value,'pattern')))throw Error();
 return value;
}

function savedDraft(){
 try{
  const raw=localStorage.getItem(draftKey);
  const {draft,draftError}=activitySummary(null,raw);
  return {raw,draft,draftError,snapshot:draft?JSON.parse(raw).plan.snapshot:null};
 }catch{return {draftError:true};}
}
function draftLink(text,raw,cls){
 const a=link(text,'./period.html?household=1&saved=1',cls);
 a.onclick=event=>{
  if(savedDraft().raw!==raw){
   event.preventDefault();problem='changed';drawPeriod();
  }
 };
 return a;
}
function draftView(saved,matching,earlier,primary){
 const {draft:d,draftError,raw}=saved,t=w();
 const known=upcoming?.status==='ready'&&!calendarFailed;
 const signature=JSON.stringify([language,raw,draftError,matching,earlier,primary,known]);
 if(signature===draftSignature)return;
 draftSignature=signature;
 const root=$('draft');
 root.replaceChildren(node('h2',t.draft));
 if(d){
  if(!matching&&(known||earlier))root.append(node('strong',earlier?t.draft_past:t.differentDraft));
  root.append(node('p',date(d.start,d.timezone)+' — '+date(d.end,d.timezone)));
  if(!primary)root.append(draftLink(matching?t.resume:earlier?t.previous:t.other,raw));
 }else root.append(node('p',draftError?t.draft_error:t.draft_none));
 root.append(node('p',t.draft_help,'hint'));
}

function calendar(snapshot,t){
 const root=node('div'),zone=snapshot.timezone;
 const format=new Intl.DateTimeFormat(language,{timeZone:zone,month:'long',day:'numeric',year:'numeric'});
 const anchor=new Intl.DateTimeFormat(language,{timeZone:zone,weekday:'short',hour:'numeric',minute:'2-digit'});
 root.append(node('h2',format.formatRange(new Date(snapshot.start),new Date(snapshot.end)),'week-dates'));
 for(const segment of snapshot.segments){
  const row=node('dl',undefined,'week-anchors');
  for(const [label,value] of [[t.candles,segment.candle_lighting],[t.end,segment.end]]){
   const group=node('div'),time=node('time',single(snapshot)?anchor.format(new Date(value)):date(value,zone));
   time.dateTime=value;
   const when=node('dd');when.append(time);
   group.append(node('dt',label),when);row.append(group);
  }
  root.append(row);
 }
 const tz=node('p',undefined,'week-zone');tz.append(node('bdi',zone));root.append(tz);
 return root;
}

function drawPeriod(){
 const root=$('upcoming'),t=w();
 const s=upcoming?.status==='ready'&&!calendarFailed?upcoming.snapshot:null;
 const saved=savedDraft(),d=saved.draft;
 const matches=samePeriod(saved.snapshot,s);
 const earlier=Boolean(d&&(d.past||s&&Date.parse(d.end)<=Date.parse(s.start)));
 // Execution starts at the preparation boundary, before observance starts.
 const active=s?(runs??[]).filter(r=>['armed','running'].includes(r.status)&&r.timezone===s.timezone&&
   sameInstant(r.start,s.preparation_start)&&sameInstant(r.end,s.end)):[];
 const resume=matches&&!active.length;
 draftView(saved,matches,earlier,resume);
 const started=Boolean(s&&Date.parse(s.start)<=Date.now());
 const signature=JSON.stringify([language,s,calendarFailed,!!household,houseFailed,usual?.revision,usualFailed,
  active.map(r=>[r.id,r.status]),saved.raw,started,busy,problem]);
 if(signature===periodSignature)return;
 periodSignature=signature;
 $('title').textContent=single(s)?t.week:t.calendar;
 root.replaceChildren();
 if(!s){
  root.append(node('p',calendarFailed||upcoming?t.calendar_unavailable:(language==='he'?'טוען תאריכים…':'Loading dates…')));
  root.append(link(t.review_house,'./household.html#weekly-planning'));
  if(calendarFailed)root.append(button(t.retry,()=>refresh(true)));
  return;
 }
 const block=node('div',undefined,'week-content'),actions=node('div',undefined,'week-actions');
 const options=node('div',undefined,'week-options');
 const canUse=single(s)&&usual?.pattern&&!usualFailed&&problem!=='incompatible'&&!active.length&&!started;
 const start=(use,primary)=>{
  const b=button(busy&&primary?t.preparing:use?t.use:t.prepare,()=>prepare(use,s),primary?'planner-primary':undefined);
  b.disabled=busy||!household||houseFailed||started;
  return b;
 };
 if(problem)actions.append(node('p',t[problem],'error'));
 if(usualFailed)actions.append(node('p',t.usualFailed,'hint'),button(t.retry,()=>refresh(true)));
 if(active.length){
  if(active.length===1){
   const run=active[0],running=run.status==='running';
   actions.append(link(running?t.running:t.view,'./armed-plan.html?id='+encodeURIComponent(run.id)+'&lang='+language,'planner-primary'));
   actions.append(node('p',running?t.active:t.edit,'hint'),link(t.armed,'./armed-plans.html'));
  }else actions.append(node('p',t.several),link(t.armed,'./armed-plans.html','planner-primary'));
 }else if(resume){
  actions.append(draftLink(t.resume,saved.raw,'planner-primary'),node('p',t.resumeHelp,'hint'));
  if(canUse)options.append(start(true,false));
 }else if(canUse){
  actions.append(start(true,true),node('p',t.usualHelp,'hint'));
 }else if(single(s)&&!usual&&!usualFailed&&!started){
  actions.append(node('p',t.checking,'hint'));
 }else{
  actions.append(start(false,true));
  if(single(s)&&!started&&!usualFailed&&!problem)actions.append(node('p',t.newHelp,'hint'));
 }
 if(active.length||resume||canUse){
  options.append(start(false,false));actions.append(options);
  if(!started)actions.append(node('p',t.freshHelp,'hint'));
 }
 if(started)actions.append(node('p',t.started,'hint'));
 block.append(calendar(s,t),actions);root.append(block);
}

function draw(){
 const t=w();
 if(document.documentElement.lang!==language)document.documentElement.lang=language;
 document.documentElement.dir=language==='he'?'rtl':'ltr';
 $('language').value=language;$('language').disabled=busy;
 drawPeriod();
 const house=$('house-summary'),rooms=Object.values(household?.settings?.rooms??{}).filter(r=>r.enabled);
 const ready=rooms.filter(r=>(r.setup?.status??'ready')==='ready'&&!roomProblems(r,household.settings.rooms).length);
 const signature=JSON.stringify([language,!!household,houseFailed,rooms.length,ready.length,household?.issues?.length]);
 if(signature===houseSignature)return;
 houseSignature=signature;
 house.replaceChildren(node('h2',t.house_ready));
 if(household){
  house.append(node('p',ready.length+' / '+rooms.length+' '+t.configured));
  if(household.issues?.length)house.append(node('p',t.save_first,'error'));
 }
 if(houseFailed)house.append(node('p',t.failed,'error'));
 house.append(link(t.review_house,'./household.html'),link(t.climate_link,'./settings.html#climate-settings'));
}

// Never pair a new draft with a previous tab session’s comparison. Keep
// the browser's persistent draft untouched even if session storage fails.
function storeWorkspace(bundle,reference){
 try{
  sessionStorage.removeItem(baseKey);
  if(sessionStorage.getItem(baseKey)!==null)throw Error();
  if(reference){
   const value=JSON.stringify(reference);
   sessionStorage.setItem(baseKey,value);
   if(sessionStorage.getItem(baseKey)!==value)throw Error();
  }
  const value=JSON.stringify(bundle);
  sessionStorage.setItem(workspaceKey,value);
  if(sessionStorage.getItem(workspaceKey)!==value)throw Error();
 }catch{
  try{sessionStorage.removeItem(baseKey);}catch{}
  throw Error('storage');
 }
}
async function prepare(use,snapshot){
 const current=()=>!calendarFailed&&JSON.stringify(upcoming?.snapshot)===JSON.stringify(snapshot)&&Date.parse(snapshot.start)>Date.now();
 if(busy||!household||houseFailed||!current())return;
 const previous=usual;
 if(use&&(!single(snapshot)||!previous?.pattern||usualFailed))return;
 busy=true;problem=null;draw();
 try{
  const payload={revision:household.settings.revision,inventory_revision:household.inventory.revision,snapshot};
  // This POST is a read-only projection of current House setup.
  const response=await request('/api/v2/household_plan',{method:'POST',body:JSON.stringify(payload)});
  if(!response.ok)throw Error();
  const fresh=await response.json();
  if(fresh.error||!fresh.plan)throw Error();
  if(!current()||!samePeriod(fresh.plan.snapshot,snapshot)){problem='stale';return;}
  fresh.plan.language=language;
  if(use){
   let latest;
   try{latest=await read('usual');}
   catch{usual=null;usualFailed=true;return;}
   if(!current()){problem='stale';return;}
   if(!latest.pattern||latest.revision!==previous.revision){
    usual=latest;problem='revised';return;
   }
   let applied;
   try{applied=applyUsual(structuredClone(fresh),latest.pattern);}
   catch{problem='incompatible';return;}
   storeWorkspace(applied,{base:fresh,applied,revision:latest.revision});
  }else storeWorkspace(fresh,null);
  location.href='./period.html?household=1'+(use?'&usual=1':'');
 }catch(error){problem=error.message==='storage'?'storage':'opening_failed';}
 finally{busy=false;draw();}
}

const refresh=refreshGate(async(force=false)=>{
 loadNotice($('home-loading'),household?'refreshing':'loading',language);
 await Promise.all([
  read('household').then(value=>{household=value;houseFailed=false;draw();}).catch(()=>{houseFailed=true;draw();}),
  (async()=>{
   if(force||Date.now()-lastCalendar>60000){
    try{
     upcoming=await read('upcoming');
     lastCalendar=Date.now();calendarFailed=upcoming.status!=='ready'||!calendarReady(upcoming.snapshot);
     if(calendarFailed||!single(upcoming.snapshot))usual=null;
    }catch{calendarFailed=true;usual=null;}
    drawPeriod();
   }
   usualFailed=false;
   if(!calendarFailed&&single(upcoming?.snapshot)){
    try{
     const next=await read('usual');
     if(next.revision!==usual?.revision&&problem==='incompatible')problem=null;
     usual=next;
    }catch{usual=null;usualFailed=true;}
   }
   drawPeriod();
  })()
 ]);
 loadNotice($('home-loading'),houseFailed?'failed':'ready',language,()=>refresh(true));
},{interval:15000});
const status=setupPlanStatus({root:$('armed-status'),lang:()=>language,compact:true,onControl:value=>{runs=value;drawPeriod();}});
$('language').onchange=()=>{language=$('language').value;draw();status.render();};
const resume=()=>{if(!document.hidden){refresh();drawPeriod();}};
window.addEventListener('focus',resume);
document.addEventListener('visibilitychange',resume);
window.addEventListener('storage',drawPeriod);
setInterval(resume,30000);
draw();refresh(true);
