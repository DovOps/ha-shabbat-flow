// Coalesce automatic refreshes; manual retries bypass freshness, never an active request.
export function refreshGate(work,{interval=5000,now=()=>Date.now(),hidden=()=>document.hidden}={}){
 let pending=null,last=-Infinity;
 return function refresh(force=false,...args){
  if(pending)return force&&args.some(Boolean)?pending.then(()=>refresh(force,...args)):pending;
  if(!force&&(hidden()||now()-last<interval))return Promise.resolve();
  last=now();pending=Promise.resolve().then(()=>work(force,...args)).finally(()=>{pending=null;});return pending;
 };
}
export const loadingWords={en:{loading:'Loading your home…',refreshing:'Refreshing… You can keep using this page.',failed:'Could not connect. Your saved schedule has not been changed.',retry:'Try again',ready:'Up to date'},he:{loading:'טוען את הבית…',refreshing:'מרענן… אפשר להמשיך להשתמש בעמוד.',failed:'לא ניתן להתחבר. התוכנית השמורה לא שונתה.',retry:'ניסיון נוסף',ready:'מעודכן'}};
export function loadNotice(root,state,language='en',retry){
 const w=loadingWords[language==='he'?'he':'en'];root.replaceChildren();root.className='load-notice '+state;root.setAttribute('role','status');
 root.setAttribute('aria-live','polite');root.setAttribute('aria-busy',String(['loading','refreshing'].includes(state)));root.textContent=w[state]??'';root.hidden=state==='ready';
 if(state==='failed'&&retry){const b=document.createElement('button');b.type='button';b.textContent=w.retry;b.onclick=retry;root.append(b);}
}
