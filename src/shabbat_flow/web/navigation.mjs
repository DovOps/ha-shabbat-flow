import {request} from './transport.mjs';
import {refreshGate} from './loading.mjs';
import {journeyWords} from './journey-words.mjs';
// Keep legacy nodes for page-local bindings; expose a single consistent navigation landmark.
const badgeWords={en:{active:'armed or running schedules',unknown:'Schedule count unavailable'},he:{active:'תוכניות דרוכות או פעילות',unknown:'מספר התוכניות אינו זמין'}};
let count=null,failed=false,armedLink=null;
function drawBadge(){
 if(!armedLink)return;const language=document.documentElement.lang==='he'?'he':'en',label=journeyWords[language].armed,w=badgeWords[language];
 armedLink.replaceChildren(document.createTextNode(label));
 if(count>0){const badge=document.createElement('span');badge.className='nav-count';badge.textContent=String(count);badge.setAttribute('aria-hidden','true');armedLink.append(badge);}
 armedLink.setAttribute('aria-label',label+(count>0?' — '+count+' '+w.active:failed?' — '+w.unknown:''));armedLink.title=failed?w.unknown:count>0?count+' '+w.active:'';
}
let nav=document.querySelector('.journey-nav');
if(!nav){nav=document.createElement('nav');nav.className='journey-nav app-nav';nav.setAttribute('aria-label','Navigation / ניווט');document.querySelector('main')?.prepend(nav);}
for(const old of document.querySelectorAll('.app-nav:not(.journey-nav)'))old.hidden=true;
function update(){
 const language=document.documentElement.lang==='he'?'he':'en',w=journeyWords[language];nav.replaceChildren();
 const page=location.pathname.split('/').pop(),active=['period.html','home.html',''].includes(page)?'home':['armed-plans.html','armed-plan.html','manage-plan.html','saved-rehearsal.html'].includes(page)?'armed':page==='observation.html'?'reports':null;
 for(const [key,file]of [['home','home.html'],['armed','armed-plans.html'],['house','household.html'],['reports','reports.html'],['settings','settings.html'],['study','study.html'],['guide','guide.html']]){
  const a=document.createElement('a');a.textContent=w[key];a.href='./'+file+(key==='guide'?'?lang='+language:'');
  if(active===key||(!active&&page===file))a.setAttribute('aria-current','page');
  if(key==='armed')armedLink=a;
  if(key==='guide'){a.target='_blank';a.rel='noopener';}nav.append(a);
 }
 drawBadge();
 for(const logo of document.querySelectorAll('a:has(.brand-logo)'))logo.href='./home.html';
}
update();new MutationObserver(update).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});

document.querySelector('#language')?.addEventListener('change',event=>{try{sessionStorage.setItem('sf-ui-language',event.target.value);}catch{}});

const refreshCount=refreshGate(async()=>{
 try{const response=await request('/api/v2/execution'),data=await response.json();if(!response.ok||data.error||!Array.isArray(data.runs))throw Error();count=data.runs.filter(r=>['armed','running'].includes(r.status)).length;failed=false;}
 catch{count=null;failed=true;}drawBadge();
});
refreshCount();setInterval(()=>refreshCount(),30000);window.addEventListener('focus',()=>refreshCount());document.addEventListener('visibilitychange',()=>refreshCount());
