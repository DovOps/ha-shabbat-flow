import {finishEditor} from './finish.mjs';
import {request} from './transport.mjs';
import {availableProfiles,daytimeChoices} from './period-model.mjs';
import {blankRoom,captureUsual,nightProfile} from './usual-model.mjs';
import {weekWords} from './usual-words.mjs';

export function el(tag,text,cls){
  const n=document.createElement(tag);
  if(text!=null)n.textContent=text;
  if(cls)n.className=cls;
  return n;
}
export function action(label,click,cls='',id=''){
  const button=el('button',label,cls);
  button.type='button';
  if(id)button.id=id;
  button.addEventListener('click',click);
  return button;
}
export function field(title,values,selected,update,id){
  const label=el('label',null,'field'),select=el('select');
  label.append(el('span',title),select);
  if(id)select.id=id;
  for(const [key,text] of values){
    const option=el('option',text);
    option.value=key;
    select.append(option);
  }
  select.value=selected;
  select.onchange=()=>update(select.value);
  return label;
}
export const mealOptions=t=>['unset','family','hosting','away','none'].map(k=>[k,t(k)]);
export const bedrooms=({config})=>Object.keys(config.rooms).filter(id=>availableProfiles(config,id,'sleeping').length);
export function sheet(title,subtitle,w){
  const dialog=el('dialog',null,'week-sheet');
  const heading=el('h2',title);heading.id='week-sheet-heading';
  dialog.setAttribute('aria-labelledby',heading.id);
  const header=el('div',null,'week-row');
  const cancel=action(w.cancel,()=>dialog.close(),'week-link');
  header.append(heading,cancel);
  dialog.append(header,el('p',subtitle,'week-note'));
  dialog.addEventListener('close',()=>dialog.remove(),{once:true});
  document.body.append(dialog);
  dialog.showModal();
  return dialog;
}

async function store(payload){
  const r=await request('/api/v2/usual',payload?{method:'POST',body:JSON.stringify(payload)}:{});
  if(!r.ok)throw Error(r.status===409?'stale':'failed');
  const value=await r.json();
  if(!Number.isInteger(value?.revision)||!Object.hasOwn(value,'pattern'))throw Error('failed');
  return value;
}

// Keep recurring preferences apart from the working draft. Fetch on open so
// another browser's edits are visible, then write against the reviewed revision.
export async function editUsual({bundle,base,fromRevision,lang,t,announce}){
  const w=weekWords[lang],dialog=sheet(w.usual,w.future,w);
  const body=el('div'),status=el('p',w.loading,'week-note');
  status.setAttribute('role','status');
  dialog.append(body,status);
  let saved;
  try{saved=await store();}
  catch{status.textContent=w.failed;status.className='error';return;}
  if(!dialog.open)return;
  status.textContent='';
  const suggested=captureUsual(bundle,base);
  const house=base??bundle;
  const available=bedrooms(house);
  const day=house.plan.snapshot.segments[0].id;
  const save=async pattern=>{
    const controls=[...dialog.querySelectorAll('button,select,input')];
    const wasDisabled=controls.map(x=>x.disabled);
    controls.forEach(x=>x.disabled=true);
    dialog.oncancel=e=>e.preventDefault();
    status.textContent=w.saving;
    try{
      const result=await store({revision:saved.revision,pattern});
      if(result.revision!==saved.revision+1)throw Error('failed');
      dialog.close();
      announce(pattern?w.saved:w.deleted,result.revision);
    }catch(error){
      dialog.oncancel=null;
      controls.forEach((x,i)=>x.disabled=wasDisabled[i]);
      // A timeout can leave the write outcome unknown. Always reopen to read it.
      for(const b of body.querySelectorAll('button'))b.disabled=true;
      status.className='error';status.textContent=error.message==='stale'?w.stale:w.failed;
      status.scrollIntoView({block:'nearest'});
    }
  };
  function render(pattern,fromDraft){
    body.replaceChildren();
    const form=el('form');
    const inputs=structuredClone(pattern);
    const missing=Object.keys(inputs.rooms).some(room=>!available.includes(room));
    let incompatible=missing;
    inputs.rooms={};
    if(saved.pattern&&!fromDraft)body.append(action(w.suggest,()=>render(suggested.pattern,true),'week-link','week-suggest'));
    if(fromDraft&&saved.pattern)body.append(action(w.changeUsual,()=>render(saved.pattern,false),'week-link'));
    if(fromRevision!=null&&saved.revision!==fromRevision)body.append(el('p',w.loadingDraft,'week-warn'));
    body.append(el('p',w.exclusions,'week-note'));
    if(fromDraft&&suggested.notes.length)body.append(el('p',w.patternOnly,'week-warn'));
    form.append(el('h3',w.meals),el('p',w.newHome,'week-note'));
    const meals=el('div',null,'week-pair');
    for(const key of ['evening','daytime']){
      const picker=field(t('meal_'+key),mealOptions(t),inputs.meals[key],v=>inputs.meals[key]=v,'usual-'+key);
      picker.querySelector('option[value=unset]').value='';
      picker.querySelector('select').required=true;
      meals.append(picker);
    }
    form.append(meals);
    // Suggestions may change meal choices, never promote weekly finish edits.
    if(saved.pattern?.dinner)inputs.dinner=structuredClone(saved.pattern.dinner);
    for(const choice of ['family','hosting']){
      const editor=finishEditor({lang,title:t('meal_evening')+' · '+t(choice),rule:inputs.dinner?.[choice],
        onChange:rule=>{
          if(rule)(inputs.dinner??={})[choice]=rule;
          else if(inputs.dinner){
            delete inputs.dinner[choice];
            if(!Object.keys(inputs.dinner).length)delete inputs.dinner;
          }
        }});
      editor.id='usual-finish-'+choice;
      form.append(editor);
    }
    form.append(el('h3',w.beds),el('p',w.keep,'week-note'));
    const choices=new Map();
    for(const room of available){
      const state=structuredClone(pattern.rooms[room]??blankRoom()),panel=el('details');
      const label=el('summary'),name=house.config.rooms[room][lang];
      const update=()=>{
        const selected=[choices.get(room).get(state.overnight)];
        if(state.nap)selected.push(w.nap);
        for(const role of ['hvac','fans'])if(state[role]!=='inherit')selected.push(t('bedroom_daytime_'+role)+' · '+w[state[role]==='all'?'all':'normalTimes']);
        label.textContent=name+' — '+selected.join(' · ');
        if(state.nap||[state.overnight,state.hvac,state.fans].some(v=>v!=='inherit'))inputs.rooms[room]=state;
        else delete inputs.rooms[room];
      };
      const night=new Map([['inherit',w.inherit],['off',w.off]]);
      for(const key of ['early','standard','late']){
        const id=nightProfile(house.config,room,key);
        if(id)night.set(key,house.config.profiles[id].label[lang]);
      }
      choices.set(room,night);
      if(!night.has(state.overnight)){incompatible=true;state.overnight='inherit';}
      panel.append(label,field(w.night,night,state.overnight,v=>{state.overnight=v;update();},'usual-night-'+room));
      const nap=el('label',null,'toggle'),check=el('input');
      check.type='checkbox';check.checked=state.nap;check.id='usual-nap-'+room;
      check.onchange=()=>{state.nap=check.checked;update();};
      nap.append(check,el('span',w.usualNap));panel.append(nap);
      for(const role of ['hvac','fans']){
        if(!daytimeChoices(house,day,room).some(c=>c.role===role)){
          if(state[role]!=='inherit'){state[role]='inherit';incompatible=true;}
          continue;
        }
        panel.append(field(t('bedroom_daytime_'+role),[['inherit',w.inherit],['all',w.all],['usual',w.normalTimes]],state[role],
          v=>{state[role]=v;update();},'usual-'+role+'-'+room));
      }
      update();form.append(panel);
    }
    if(incompatible&&!base){
      // A resumed draft can be older than the household preference. A missing
      // room here does not mean that room has been removed from House setup.
      body.replaceChildren(el('p',w.oldDraft,'week-warn'));
      return;
    }
    if(incompatible)body.append(el('p',w.missing,'week-warn'));
    const confirm=el('label',null,'toggle'),check=el('input');
    check.type='checkbox';check.required=true;check.id='usual-confirm';
    confirm.append(check,el('span',w.confirm));
    form.onchange=e=>{if(e.target!==check)check.checked=false;};
    const submit=el('button',w.saveUsual,'primary');submit.type='submit';submit.id='usual-save';
    form.append(confirm,submit);
    form.onsubmit=event=>{event.preventDefault();if(check.checked)save(inputs);};
    if(saved.pattern)form.append(action(w.forget,()=>{if(window.confirm(w.forgetAsk))save(null);},'week-link week-delete','usual-delete'));
    body.append(form);dialog.scrollTop=0;
  }
  render(saved.pattern??suggested.pattern,!saved.pattern);
}
