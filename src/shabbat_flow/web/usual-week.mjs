import {dayHomeState,setDayHome,setMealChoice,availableProfiles,setRoomChoice,resolveWindowTime,
  daytimeChoices,daytimeAcExcluded,daytimeHomeWindows,setDaytimeChoice,addNap,sleepFanSummary} from './period-model.mjs';
import {weeklyClimateZones,roomPowerControls,weeklyClimateWords} from './weekly-climate.mjs';
import {effectiveMealEnd,mealFinishEditor} from './flexible.mjs';
import {weekWords} from './usual-words.mjs';
import {canUseUsual} from './usual-model.mjs';
import {action,bedrooms,editUsual,el,field,mealOptions,sheet} from './usual-editor.mjs';
import {itemIcon} from './ha-icons.mjs';

const $=id=>document.getElementById(id);
const note=(text,warning=false)=>el('p',text,warning?'week-warn':'week-note');
const segment=b=>b.plan.snapshot.segments[0];
const nights=(b,id)=>b.plan.room_uses.filter(u=>u.room===id&&u.purpose==='sleeping');
const naps=(b,id)=>(b.plan.naps??[]).filter(n=>n.room===id);
const zonesFor=(b,id)=>weeklyClimateZones(b).filter(z=>z.rooms.includes(id));
const roomState=(b,id)=>JSON.stringify([nights(b,id),naps(b,id),daytimeChoices(b,segment(b).id,id),
  zonesFor(b,id).map(z=>[z.physical,z.mode,z.load.thermal])]);
const changedRooms=(b,start)=>new Set(bedrooms(b).filter(id=>roomState(b,id)!==roomState(start,id)));
function dayText(b,c,t){
  const day=segment(b),state=dayHomeState(b.plan,day);
  let scope=t(c.enabled?'bedroom_daytime_all':'bedroom_daytime_usual');
  if(c.enabled&&['away','custom'].includes(state)){
    const times=daytimeHomeWindows(b.plan,day);
    scope=times.length?times.map(v=>interval(b,v)).join(', '):t('bedroom_daytime_no_home');
  }
  return t('bedroom_daytime_'+c.role)+' · '+scope;
}
const buttonRow=(...children)=>{const row=el('div',null,'week-row');row.append(...children);return row;};

export function weeklyContext(bundle,params,storage){
  const fallback={start:structuredClone(bundle),base:null,label:'startDraft'};
  if(params.has('saved'))return fallback;
  if(!params.has('usual'))return {...fallback,base:fallback.start,label:'startHouse'};
  // Comparison data never replaces the live draft and must match its exact seed.
  try{
    const previous=JSON.parse(storage.getItem('shabbat-flow-usual-base'));
    if(JSON.stringify(previous.applied)===JSON.stringify(bundle)&&
       JSON.stringify(previous.base.plan.snapshot)===JSON.stringify(bundle.plan.snapshot))
      return {...fallback,label:'startUsual',base:previous.base,revision:previous.revision};
  }catch{/* comparison is optional */}
  return fallback;
}

function timeText(iso,zone,lang,withDate=false){
  try{
    return new Intl.DateTimeFormat(lang,{timeZone:zone,hourCycle:'h23',hour:'2-digit',minute:'2-digit',
      ...(withDate?{weekday:'short',day:'numeric',month:'short'}:{})}).format(new Date(iso));
  }catch{return '—';}
}
function interval(bundle,item){
  const time=v=>timeText(v,bundle.plan.snapshot.timezone,bundle.plan.language);
  return '\u2066'+time(item.start)+'–'+time(item.end)+'\u2069';
}
function nightText(b,id,t,w){
  const stays=nights(b,id);
  if(!stays.length)return w.off;
  return stays.map(u=>(b.config.profiles[u.profile]?.label[b.plan.language]??t('existing_control'))+' · '+interval(b,u)).join(' / ');
}
function napText(b,nap,t,w){
  return [w.nap+' '+interval(b,nap),...sleepFanSummary(b.config,nap,b.plan.language,t,true)].join(' · ');
}

function roomSheet(bundle,id,t,update,full){
  const lang=bundle.plan.language,w=weekWords[lang],day=segment(bundle);
  const modal=sheet(bundle.config.rooms[id][lang],w.weekScope,w),fields=el('div'),info=el('div');
  const problem=note('',true);problem.hidden=true;problem.setAttribute('role','alert');
  info.setAttribute('aria-live','polite');
  let draft=structuredClone(bundle);
  function set(change){
    try{draft=change();problem.hidden=true;showInfo();}
    catch(e){problem.textContent=t('error_'+e.message);problem.hidden=false;draw();}
  }
  function showInfo(){
    info.replaceChildren();
    const stay=nights(draft,id)[0];
    if(stay){
      info.append(note(nightText(draft,id,t,w)));
      for(const line of sleepFanSummary(draft.config,stay,lang,t))info.append(note(line));
    }
    for(const n of naps(draft,id))info.append(note(napText(draft,n,t,w)));
    const active=daytimeChoices(draft,day.id,id).filter(c=>c.enabled);
    const windows=daytimeHomeWindows(draft.plan,day);
    if(active.length){
      if(dayHomeState(draft.plan,day)==='unset')info.append(note(w.chooseHome,true));
      else info.append(note(windows.length?t('bedroom_daytime')+' · '+windows.map(v=>interval(draft,v)).join(', '):t('bedroom_daytime_no_home'),!windows.length));
    }
    if(active.some(c=>c.role==='hvac')&&daytimeAcExcluded(draft,id))info.append(note(t('bedroom_daytime_no_ac'),true));
    if(windows.length&&!draft.config.post_shutoff&&active.some(c=>c.role==='fans'||zonesFor(draft,id).some(z=>z.mode==='scheduled')))
      info.append(note(w.continues,true));
  }
  function draw(){
    fields.replaceChildren();
    const stays=nights(draft,id),stay=stays[0];
    const p=stay&&draft.config.profiles[stay.profile];
    const custom=stay&&(stays.length>1||!p?.window||stay.control!=='planner'||stay.hvac_end||stay.sleep_fans||stay.sleep_fan_overrides||
      ['start','end'].some(k=>Date.parse(stay[k])!==Date.parse(resolveWindowTime(p.window[k],day,draft.plan.snapshot.timezone))));
    if(custom)fields.append(note(w.detailed));
    else {
      const choices=availableProfiles(draft.config,id,'sleeping').map(([key,p])=>[key,p.label[lang]]);
      fields.append(field(t('bedroom_sleep_profile'),[['off',w.off],...choices],stay?.profile??'off',
        value=>set(()=>setRoomChoice(draft,day.id,id,'sleeping',value)),'quick-night'));
    }
    for(const c of daytimeChoices(draft,day.id,id)){
      const options=[['inherit',t(c.inherited?'bedroom_daytime_default_all':'bedroom_daytime_default_usual')],
        ['all',t('bedroom_daytime_all')],['usual',t('bedroom_daytime_usual')]];
      fields.append(field(t('bedroom_daytime_'+c.role),options,c.choice,
        v=>set(()=>setDaytimeChoice(draft,day.id,id,c.role,v)),'quick-'+c.role));
    }
    const powers=roomPowerControls({zones:zonesFor(draft,id),room:id,node:el,lang:()=>lang,getBundle:()=>draft,
      onChange:(next,redraw,control)=>{
        const key=control.id;draft=next;draw();$(key)?.focus({preventScroll:true});
      }});
    for(const f of powers){
      const s=f.querySelector('select');s.id='quick-'+s.id;
      // The power picker invokes the existing weekly setter and can reject an invalid shared policy.
      const change=s.onchange;
      s.onchange=()=>{try{change();}catch(e){problem.hidden=false;problem.textContent=t('error_'+e.message);draw();}};
      fields.append(f);
    }
    if(powers.length)fields.append(note(w.powerHelp));
    const list=naps(draft,id);
    if(!list.length)fields.append(action(w.addNap,()=>{set(()=>addNap(draft,day.id,id));draw();},'week-link','quick-add-nap'));
    else if(list.length===1)fields.append(action(w.removeNap,()=>{
      draft.plan.naps=draft.plan.naps.filter(n=>n.id!==list[0].id);draw();
    },'week-link','quick-remove-nap'));
    showInfo();
  }
  function apply(target){
    modal.close();
    if(JSON.stringify(draft)!==JSON.stringify(bundle))update(draft,'quick-room-'+id);
    if(target)full(target);
  }
  modal.append(fields,problem,info,action(w.editFull,()=>apply('detail-room-'+id),'week-link'),
    action(w.napDetail,()=>apply('nap-room-'+id),'week-link'),
    action(w.apply,()=>apply(),'primary week-apply','quick-apply'));
  draw();
}

function mealPanel(bundle,t,w,editing,change,draw,full,changed){
  const panel=el('section',null,'week-card'),day=segment(bundle),state=dayHomeState(bundle.plan,day);
  const meals=bundle.plan.meals.filter(m=>m.kind==='evening'||m.kind==='daytime');
  const ordinary=meals.length===2&&meals[0].kind!==meals[1].kind&&['home','unset'].includes(state);
  const missing=meals.some(m=>m.choice==='unset');
  if(meals.some(m=>['family','hosting'].includes(m.choice)&&!effectiveMealEnd(bundle,m)))editing=true;
  const h=buttonRow(el('h2',w.meals));
  panel.append(h);
  if(!ordinary){
    panel.append(note(state==='away'?t('away_state'):w.detailed),
      action(w.full,()=>full('day-arrangements'),'week-link','quick-arrangements'));
    return panel;
  }
  if(!editing&&meals.every(m=>m.choice==='unset')){
    panel.append(action(w.both,()=>{
      let next=bundle;
      for(const meal of meals)next=setMealChoice(next,meal.id,'family');
      change(next,'quick-meal-edit');
    },'week-usual','quick-family'),
      action(w.which,()=>draw(true,'quick-evening'),'week-link','quick-meal-edit'));
  }else if(editing||missing){
    const pair=el('div',null,'week-pair');
    for(const m of meals)pair.append(field(t('meal_'+m.kind),mealOptions(t),m.choice,
      v=>change(setMealChoice(bundle,m.id,v),'quick-'+m.kind,true),'quick-'+m.kind));
    panel.append(pair);
    for(const m of meals)if(['family','hosting'].includes(m.choice)){
      const editor=mealFinishEditor(bundle,m,changed,t('meal_'+m.kind)+' · '+t(m.choice));
      editor.id='quick-finish-'+m.kind;
      panel.append(editor);
    }
    if(!missing)h.append(action(w.done,()=>draw(false,'quick-meal-edit'),'week-link','quick-meals-done'));
  }else{
    h.append(action(w.edit,()=>draw(true,'quick-evening'),'week-link','quick-meal-edit'));
    for(const m of meals)panel.append(buttonRow(el('span',t('meal_'+m.kind)+' · '+interval(bundle,{...m,end:effectiveMealEnd(bundle,m)})),el('strong',t(m.choice))));
  }
  if(state==='unset'){
    if(Object.keys(bundle.config.daytime_defaults??{}).some(id=>daytimeChoices(bundle,day.id,id).some(c=>c.enabled)))
      panel.append(note(w.chooseHome,true));
    if(editing||!missing)panel.append(action(w.confirmHome,()=>change(setDayHome(bundle,day.id,'home'),'quick-meal-edit'),'week-link','quick-home'));
  }else panel.append(note(t('home_state')+' · '+w.homeHelp));
  if(editing)panel.append(action(w.partial,()=>full('day-arrangements'),'week-link','quick-hours'));
  if(bundle.plan.meals.length>meals.length)panel.append(action(t('additional_custom'),()=>full('day-meals'),'week-link'));
  return panel;
}

export function createWeek({getBundle,t,changed,refreshFull,apply,preview,save,draftStatus,context}){
  let compact=true,editing=false;
  const shell=$('week-shell'),toggle=$('week-toggle');
  const redraw=(edit,focus)=>{editing=edit;render();$(focus)?.focus({preventScroll:true});};
  function change(value,focus,edit=false){
    editing=edit;apply(value);
    $(focus)?.focus({preventScroll:true});
  }
  function full(id){
    compact=false;refreshFull();
    const target=$(id||'period-form');
    if(target){
      for(let n=target;n;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true;
      target.tabIndex=-1;
      target.focus({preventScroll:true});
      target.scrollIntoView({block:id&&target.offsetHeight<window.innerHeight*.7?'center':'start'});
    }
  }
  function summary(){
    // The full editor may have a partially typed time. Keep the original
    // control and its validity feedback intact until the user resolves it.
    const bad=document.querySelector('#period-form input:invalid');
    if(bad){
      for(let n=bad.parentElement;n;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true;
      bad.reportValidity();bad.focus();return;
    }
    compact=true;redraw(false,'week-title');window.scrollTo(0,0);
  }
  function status(){
    if(!$('week-save-status'))return;
    const state=draftStatus(),w=weekWords[getBundle().plan.language];
    $('week-save-status').textContent=state.failed?t('error_internal'):state.saved?w.local:w.unsaved;
  }
  function render(){
    const b=getBundle(),lang=b.plan.language,w=weekWords[lang];
    const enabled=canUseUsual(b);
    shell.hidden=!enabled||!compact;
    toggle.hidden=!enabled||compact;
    document.body.dataset.week=enabled?(compact?'quick':'full'):'';
    if(!enabled)return;
    toggle.textContent=w.summary;toggle.onclick=summary;
    if(!compact)return;
    const day=segment(b),dayState=dayHomeState(b.plan,day);
    const clock=(v,d=false)=>timeText(v,b.plan.snapshot.timezone,lang,d);
    const heading=el('h1',w.title);heading.id='week-title';heading.tabIndex=-1;
    const date=el('div',null,'week-dates');
    date.append(el('bdi',clock(day.candle_lighting,true)+' – '+clock(day.end,true)),el('bdi',b.plan.snapshot.timezone));
    const top=buttonRow(heading,action(w.full,()=>full(),'week-link','week-full'));
    const source=el('p',w[context.label],'week-note week-origin');
    const main=el('div',null,'week-grid'),left=el('div',null,'week-stack');
    const meals=mealPanel(b,t,w,editing,change,redraw,full,changed);
    const rows=el('section',null,'week-card week-rooms'),ids=bedrooms(b);
    const updates=changedRooms(b,context.start);
    rows.append(el('h2',w.beds),note(w.bedHelp));
    for(const id of ids){
      const name=b.config.rooms[id][lang],list=naps(b,id);
      const button=action('',()=>dayState==='away'?full('day-arrangements'):roomSheet(b,id,t,change,full),'week-room','quick-room-'+id);
      const text=el('span'),title=el('strong',name);
      if(updates.has(id))title.append(el('small',' · '+w.updated,'week-change'));
      text.append(title,el('small',nightText(b,id,t,w)));
      const active=daytimeChoices(b,day.id,id).filter(c=>c.enabled||c.choice!=='inherit');
      for(const c of active)text.append(el('small',dayText(b,c,t)));
      if(active.some(c=>c.enabled&&c.role==='hvac')&&daytimeAcExcluded(b,id))text.append(el('small',t('bedroom_daytime_no_ac'),'week-warn'));
      for(const zone of zonesFor(b,id)){
        if(zone.mode==='scheduled'||(updates.has(id)&&zone.mode!=='profile'))
          text.append(el('small',zone.load.label[lang]+' · '+weeklyClimateWords[lang][zone.mode]));
      }
      for(const n of list)text.append(el('small',napText(b,n,t,w),'week-change'));
      button.append(itemIcon(id,'mdi:bed-outline'),text);
      const nap=action(list.length?w.editNap:w.addNap,()=>{
        if(dayState==='away')return full('day-arrangements');
        if(list.length)return full('nap-room-'+id);
        try{change(addNap(b,day.id,id),'quick-nap-'+id);}
        catch{full('nap-room-'+id);}
      },'week-mini','quick-nap-'+id);
      nap.setAttribute('aria-label',nap.textContent+' · '+name);
      const row=buttonRow(button,nap);row.classList.add('week-room-line');rows.append(row);
    }
    const regular=buttonRow(source);regular.classList.add('week-origin-row');
    const announce=el('p',null,'week-note');announce.setAttribute('role','status');
    const usual=action(w.usual,()=>editUsual({bundle:b,base:context.base,fromRevision:context.revision,lang,t,
      announce:(message,revision)=>{announce.textContent=message;context.revision=revision;}}),'week-link','week-usual');
    usual.title=w.usualHelp;regular.append(usual);
    const extras=el('section',null,'week-card week-extra');
    extras.append(action(w.full,()=>full(),'week-link'),note(w.fullHelp),
      action(t('naps_title'),()=>full('week-naps'),'week-link'),
      action(t('meals_title'),()=>full('day-meals'),'week-link'),
      action(t('daytime_common'),()=>full('period-wide'),'week-link'));
    left.append(meals,extras);main.append(left);
    if(ids.length)main.append(rows);
    const bar=el('div',null,'week-bar'),info=el('div',null,'week-progress');
    const state=note('');state.id='week-save-status';
    info.append(state);
    bar.append(info,action(w.saveDraft,save,'week-mini','week-save'),
      action(w.review,preview,'primary','week-review'));
    shell.replaceChildren(top,date,regular,announce,main,bar);
    status();
  }
  return {render,status,full,compactReview:()=>compact&&canUseUsual(getBundle()),
    readiness(report,rows){
      const root=$('weekly-ready-summary');
      if(!root)return;
      const b=getBundle(),lang=b.plan.language,w=weekWords[lang];
      const included=rows.filter(r=>r.included);
      const final=new Map(report.events.map(event=>[event.physical_id,event.action.state]));
      const contracts=new Map(report.loads.map(l=>[l.physical_id,l.contract]));
      const staysOn=included.filter(({id})=>final.get(id)==='on'&&!contracts.get(id)?.thermal&&!contracts.get(id)?.on_suppressed);
      root.replaceChildren(el('strong',w.deadline+' · '+timeText(report.deadline,b.plan.snapshot.timezone,lang,true)),
        note(w.included+' '+included.length+' · '+w.omitted+' '+(rows.length-included.length)));
      if(staysOn.length){
        const names=staysOn.map(row=>[row.room?.[lang],row.label[lang]].filter(Boolean).join(' · '));
        root.append(note(w.lastOn+' '+names.join(', '),true));
      }
    },
    reset(next){context=next;editing=false;},
    review(root){
      const b=getBundle(),lang=b.plan.language,w=weekWords[lang];
      if(!compact||!canUseUsual(b))return;
      const card=el('section',null,'week-card week-review'),day=segment(b);
      const summary=el('details'),diff=changedRooms(b,context.start);
      card.append(buttonRow(el('h2',w.title),action(w.editPlan,()=>$('flow-nav').querySelector('button').click(),'week-link')));
      card.append(note(timeText(day.candle_lighting,b.plan.snapshot.timezone,lang,true)+' – '+timeText(day.end,b.plan.snapshot.timezone,lang,true)+' · '+b.plan.snapshot.timezone));
      const home=dayHomeState(b.plan,day);
      card.append(note([home==='custom'?t('custom_windows'):t(home+'_state'),...b.plan.meals.map(m=>t('meal_'+m.kind)+' · '+t(m.choice)+
        (['family','hosting'].includes(m.choice)?' '+interval(b,{...m,end:effectiveMealEnd(b,m)}):''))].join(' / ')));
      summary.append(el('summary',w.beds+' · '+w.changedRooms+' '+diff.size));
      for(const id of bedrooms(b)){
        const row=el('p',b.config.rooms[id][lang]+' · '+nightText(b,id,t,w),'week-note');
        for(const n of naps(b,id))row.append(el('small',napText(b,n,t,w)));
        for(const c of daytimeChoices(b,day.id,id).filter(c=>c.enabled||c.choice!=='inherit'))row.append(el('small',dayText(b,c,t)));
        if(diff.has(id)){
          row.classList.add('week-highlight');card.append(row);
        }else summary.append(row);
      }
      if(summary.childElementCount>1)card.append(summary);
      const jump=action(w.readiness,()=>{
        const panel=$('execution-panel');panel.tabIndex=-1;panel.focus({preventScroll:true});panel.scrollIntoView({block:'start'});
      },'week-mini','week-ready');
      const readiness=el('div');readiness.id='weekly-ready-summary';readiness.setAttribute('aria-live','polite');
      card.append(readiness,jump);root.append(card);
    }};
}
