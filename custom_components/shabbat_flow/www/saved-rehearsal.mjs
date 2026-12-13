import {request} from './transport.mjs';
import {setupRehearsal,rehearsalWords} from './rehearsal.mjs';
import {executionWords} from './execution.mjs';
export const savedRehearsalWords={
 en:{notice:'Testing the frozen saved schedule, not your editable draft. Only devices included in that schedule can be tested. Your armed schedule stays unchanged. Real tests still require your confirmation and cannot overlap scheduled execution.',loading:'Loading saved schedule…',error:'Could not load this active saved schedule. It may have changed or the connection is unavailable. No devices changed.',retry:'Retry'},
 he:{notice:'בודקים את התוכנית השמורה והקפואה, ולא את הטיוטה הניתנת לעריכה. אפשר לבדוק רק מכשירים שנכללו בה. התוכנית הדרוכה אינה משתנה. בדיקות אמיתיות עדיין דורשות אישור ואינן יכולות לחפוף לביצוע מתוזמן.',loading:'טוען תוכנית שמורה…',error:'לא ניתן לטעון את התוכנית השמורה הפעילה. ייתכן שהשתנתה או שהחיבור אינו זמין. לא שונו מכשירים.',retry:'ניסיון חוזר'}
};
export async function loadSavedRehearsal(id){
 if(!/^[a-f0-9]{32}$/.test(id??''))throw Error('execute_missing');
 const response=await request('/api/v2/rehearsal',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({op:'source',id})});
 const run=await response.json();
 if(!response.ok||run.error||run.id!==id||!['armed','running'].includes(run.status)||!run.bundle)throw Error('execute_stale');
 return structuredClone(run.bundle);
}
const query=new URLSearchParams(location.search),id=query.get('id'),$=key=>document.getElementById(key);
let language=query.get('lang')==='he'?'he':'en',bundle=null,ui=null,state='loading',generation=0;
function draw(){
 document.documentElement.lang=language;document.documentElement.dir=language==='he'?'rtl':'ltr';$('language').value=language;
 $('title').textContent=executionWords[language].saved_rehearsal;$('notice').textContent=savedRehearsalWords[language].notice;
 $('back').textContent=rehearsalWords[language].back_saved;$('back').href='./armed-plan.html?id='+encodeURIComponent(id??'')+'&lang='+language;
 $('status').textContent=state==='ready'?'':savedRehearsalWords[language][state];$('retry').textContent=savedRehearsalWords[language].retry;$('retry').hidden=state!=='error';
}
async function load(){
 const token=++generation;bundle=null;ui=null;state='loading';$('rehearsal-panel').hidden=true;$('rehearsal-panel').replaceChildren();draw();
 try{const source=await loadSavedRehearsal(id);if(token!==generation)return;bundle=source;state='ready';draw();ui=setupRehearsal({root:$('rehearsal-panel'),getBundle:()=>structuredClone(bundle),isReady:()=>!!bundle,lang:()=>language,sourceRun:id,onPreview:()=>{location.href=$('back').href;}});let context=null;if(query.has('at')){let areas;try{areas=JSON.parse(query.get('areas')??'[]');}catch{areas=[];}if(Array.isArray(areas)&&areas.every(a=>typeof a==='string'))context={at:query.get('at'),areas};}await ui.open(context);}
 catch{if(token!==generation)return;state='error';draw();}
}
$('language').onchange=()=>{language=$('language').value;draw();if(ui)ui=ui.localize();};$('retry').onclick=load;load();
