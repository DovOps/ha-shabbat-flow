import {draftLighting,renderLightingReview,lightingWords} from './lighting-review.mjs';
const lightingReviewState={};
import {renderTemporaryUsage,renderTemporarySummary,newTemporaryUsage,temporaryWords} from './temporary-usage.mjs';
import {loadNotice} from './loading.mjs';
import {setupReplacement,replacementApi,replacementDraftKey,replacementWords} from './replacement.mjs';
import {journeyWords} from './journey-words.mjs';
import {draftState,uxWords} from './ux-state.mjs';
import {renderCommonAreas} from './common-areas.mjs';
import {renderWeeklyClimate,renderWeeklyClimateSummary,weeklyClimateZones,roomPowerControls} from './weekly-climate.mjs';
import {thermalSummary,thermalAction} from './climate-ui.mjs';
import {setupPlanStatus,planStatusWords,commandBarOpen} from './plan-status.mjs';
import {setupRehearsal,rehearsalWords} from './rehearsal.mjs?v=supervised-rehearsal-1';
import {setupExecution,executionWords} from './execution.mjs';
import {savedPdf,pdfWords} from './pdf-download.mjs';
import {reviewWords} from './review-ui.mjs';
import {finishEditor,finishTime} from './finish.mjs';
import {renderFlexible,renderFlexibleSummary,effectiveMealEnd,mealFinishEditor} from './flexible.mjs';
import {formatOffset,offsetControl} from './time-input.mjs';
import {itemIcon,loadIcons} from './ha-icons.mjs';
import {renderObservationPrint} from './thermal-report.mjs';
import {setupObservation,renderUnmanaged} from './observe.mjs';
import {renderHvacMap} from './hvac-map.mjs';
import {renderLightingMap} from './lighting-map.mjs';
import {renderPrintReport} from './period-report.mjs';
import {request as fetch} from './transport.mjs';
import {translate,localeMetadata,localTime} from './model.mjs';
import {daytimeChoices,daytimeAcExcluded,daytimeSummary,setDaytimeChoice,replaceDaytimeChoices} from './period-model.mjs';
import {sleepFans,sleepFanDefault,sleepFanChoice,sleepFanSummary,setSleepFan,markDayHomeFromUse,setMealChoice,lateWakeTime,addNap,restDefaults,napBathroomTargets,afternoonActivity,zonedISO,actionBadge,PERIOD_DRAFT_KEY,parsePeriodDraft,availableProfiles,nextId,dayHomeState,setDayHome,setRoomChoice,copyPreviousDay,resolveWindowTime,localDateTimeValue,localDateTimeCandidates} from './period-model.mjs';
const replaceId=new URLSearchParams(location.search).get('replace');
const replacementMode=/^[a-f0-9]{32}$/.test(replaceId??'');
const householdMode=replacementMode||new URLSearchParams(location.search).get('household')==='1';
let replacementSource=null,leavingReplacement=false;
const temporaryEditor={item:null};
function openTemporary(room,item){temporaryEditor.item=item?structuredClone(item):newTemporaryUsage(bundle,room,activeDay);render();document.querySelector('.temporary-editor select')?.focus();document.getElementById('temporary-usage')?.scrollIntoView({block:'center'});}
let commonAreaCatalog=[],commonAreasLoaded=false;const commonAreaView={};
let observationUI=null,observationPrint=null,flexInventory=null,operationalStatus=null,executionUI=null,rehearsalUI=null,flowStep='plan';
let bundle,initial,catalogs,result=null,revision=0,lastMessage=null,activeDay=null,pendingCopy=null,calendarData=null;
let draftKey=householdMode?'shabbat-flow-household-draft-v2':PERIOD_DRAFT_KEY;
import {createWeek,weeklyContext} from './usual-week.mjs';
import {weekWords} from './usual-words.mjs';
let draftTracker,week;
// Unlike the status tracker, this only advances when this tab loads or saves.
let loadedDraft=null;
const $=id=>document.getElementById(id);
const lang=()=>bundle?.plan.language||'en';
const t=key=>translate(catalogs,lang(),key);
function node(tag,text,className){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(className)n.className=className;return n;}
function message(key,error=false){lastMessage={key,error};$('status').textContent=t(key);$('status').className=error?'error':'';}
function error(failure,focus=false){
  renderDraft();
  const key='error_'+failure.message;
  message(Object.hasOwn(catalogs[lang()],key)?key:'error_internal',true);
  if(focus){
    const status=$('status');
    status.focus({preventScroll:true});status.scrollIntoView({block:'start'});
  }
}
function renderDraft(){week?.status();if(!bundle||!draftTracker)return;const w=uxWords[lang()],state=draftTracker.status(bundle),root=$('draft-state');root.replaceChildren(node('h2',w.draft),node('strong',w[state.failed?'storage':state.saved?'saved':state.hasSavedDraft?'unsaved':'never']),node('p',w.local,'hint'));if(state.savedAt)root.append(node('p',w.saved_at+': '+new Date(state.savedAt).toLocaleString(lang()),'hint'));}
function discardAllowed(){return !draftTracker?.status(bundle).dirty||window.confirm(uxWords[lang()].leave);}
function changed(){
  for(const row of document.querySelectorAll('#period-form [data-finish-preview]'))row.refreshPreview();
  $('weekly-issues').hidden=true;document.querySelector('#period-form [aria-invalid=true]')?.removeAttribute('aria-invalid');if(replacementMode&&draftTracker){try{draftTracker.save(bundle);}catch{}}renderDraft();executionUI?.invalidate();pendingCopy=null;revision++;result=null;$('export').disabled=true;$('export-pdf').disabled=true;$('print-report').replaceChildren();$('timeline').replaceChildren();message('period_dirty');workflow();}
function button(key,fn){const n=node('button',t(key));n.type='button';n.addEventListener('click',fn);return n;}
function field(key,value,fn,options,sourceRole){
  const label=node('label',undefined,'field');label.append(node('span',t(key)));
  const input=node(options?'select':'input');
  label.dataset.timingField=key;
  const dateField=!options&&['window_start','window_end','preparation_start','candle_lighting','sunrise_anchor','wake_time'].includes(key);
  if(options)for(const [val,text] of options){const option=node('option',text);option.value=val;input.append(option);}
  else{input.type=dateField?'datetime-local':'text';input.maxLength=100;input.dir='ltr';if(dateField)input.step='1';}
  if(dateField){
    try{input.value=localDateTimeValue(value,bundle.plan.snapshot.timezone);}catch{input.value='';}
    input.required=true;
    const choices=node('select');choices.hidden=true;choices.setAttribute('aria-label',t('choose_clock_offset'));
    input.addEventListener('input',()=>{
      let matches=[];try{matches=localDateTimeCandidates(input.value,bundle.plan.snapshot.timezone);}catch{}
      choices.replaceChildren();choices.hidden=matches.length<2;
      if(matches.length===1){input.setCustomValidity('');fn(matches[0]);}
      else{
        fn('');input.setCustomValidity(t(matches.length?'choose_clock_offset':'invalid_local_clock'));
        if(matches.length>1){const first=node('option',t('choose_clock_offset'));first.value='';choices.append(first);for(const iso of matches){const option=node('option',iso.slice(-6));option.value=iso;choices.append(option);}}
      }
      changed();
    });
    choices.addEventListener('change',()=>{if(choices.value){input.setCustomValidity('');fn(choices.value);changed();}});
    label.append(input,node('small',bundle.plan.snapshot.timezone,'hint'),choices);
    const role=sourceRole??({candle_lighting:'candle_lighting',sunrise_anchor:'sunrise'}[key]);
    const source=calendarData?.values?.[role];
    if(source?.status==='available')label.append(button('use_calendar_value',()=>{fn(source.value);changed();render();}),node('small',`${safeTime(source.value)} · ${source.entity_id}`,'hint'));
  }else{
    input.value=value;input.addEventListener(options?'change':'input',()=>{
      if(key==='timezone'){
        try{new Intl.DateTimeFormat('en',{timeZone:input.value});input.setCustomValidity('');}
        catch{input.setCustomValidity(t('error_invalid_timezone'));}
      }
      fn(input.value);changed();
    });label.append(input);
  }
  return label;
}
function options(keys){return keys.map(k=>[k,t(k)]);}
function section(key){const n=node('section',undefined,'card');n.append(node('h2',t(key)));return n;}
function remove(items,item){
  if(items===bundle.plan.meals&&bundle.plan.flex){
    bundle.plan.flex.meals=bundle.plan.flex.meals.filter(entry=>entry.id!==item.id);
  }
  items.splice(items.indexOf(item),1);changed();render();}
function timingRow(el,kind,id=''){el.dataset.timingKind=kind;el.dataset.timingId=id;return el;}
function eveningFinish(parent,use){
  const zone=bundle.plan.snapshot.timezone;
  const editor=finishEditor({lang:lang(),rule:use.finish,start:use.start,end:use.end,zone,meal:false,
    onChange:rule=>{if(rule)use.finish=rule;else delete use.finish;changed();}});
  editor.dataset.finishPreview='';
  editor.refreshPreview=()=>editor.refreshFinish(use.start,use.end);
  parent.append(editor);
}
function windowFields(parent,item){parent.append(field('window_start',item.start,v=>item.start=v),field('window_end',item.end,v=>item.end=v));}
function groupPicker(parent,item){
  const details=node('details');details.append(node('summary',t('selected_groups')));
  for(const [id,group] of Object.entries(bundle.config.groups)){
    if(group.activation==='home')continue;
    const label=node('label',undefined,'toggle');label.append(node('span',group.label[lang()]));
    const input=node('input');input.type='checkbox';input.checked=item.groups.includes(id);
    input.addEventListener('change',()=>{item.groups=input.checked?[...item.groups,id]:item.groups.filter(v=>v!==id);changed();});
    label.append(input);details.append(label);
  }
  parent.append(details);
}
function daytimeControls(tile,segment,room,choices){
  for(const {role,inherited,choice,enabled} of choices){
    const inheritedLabel=t(inherited?'bedroom_daytime_default_all':'bedroom_daytime_default_usual');
    const label=field('bedroom_daytime_'+role,choice,
      value=>{bundle=setDaytimeChoice(bundle,segment.id,room,role,value);},
      [['inherit',inheritedLabel],['all',t('bedroom_daytime_all')],['usual',t('bedroom_daytime_usual')]]);
    const input=label.querySelector('select');
    input.id='daytime-'+role+'-'+room;
    input.addEventListener('change',()=>{render();$(input.id)?.focus({preventScroll:true});});
    tile.append(label);
    if(enabled&&dayHomeState(bundle.plan,segment)==='unset')tile.append(node('p',weekWords[lang()].chooseHome,'inline-issue'));
    if(role==='hvac'&&enabled&&daytimeAcExcluded(bundle,room))tile.append(node('p',t('bedroom_daytime_no_ac'),'inline-issue'));
  }
}
function fanControls(parent,use,nap=false){
  const fans=sleepFans(bundle.config,use,nap);
  if(!fans.length)return;
  const box=node('div');
  for(const [id,fan] of fans){
    const inherited=t('sleep_fan_'+sleepFanDefault(bundle.config,fan,nap));
    const source=t(nap&&!bundle.config.nap_sleep_fans?'nap_fan_legacy':'sleep_fan_inherit');
    const label=node('label',undefined,'field'),input=node('select');
    const options=[['inherit',source+' · '+inherited],
      ...['on','off','none'].map(mode=>[mode,t('sleep_fan_'+mode)])];
    for(const [value,name] of options){
      const option=node('option',name);option.value=value;input.append(option);
    }
    input.value=sleepFanChoice(use,id);
    input.dataset.sleepFan=(nap?'nap/':'')+use.id+'/'+id;
    input.addEventListener('change',()=>{
      setSleepFan(use,id,input.value);changed();render();
      for(const el of document.querySelectorAll('[data-sleep-fan]')){
        if(el.dataset.sleepFan===input.dataset.sleepFan&&el.offsetWidth)el.focus({preventScroll:true});
      }
    });
    label.append(node('span',t(nap?'nap_fan':'sleep_fan')+' · '+fan.label[lang()]),input);
    box.append(label);
  }
  box.append(node('p',t(nap?'nap_fan_help':'sleep_fan_help'),'hint'));parent.append(box);
}
function fanSummary(use,nap=false){
  return sleepFanSummary(bundle.config,use,lang(),t,nap).map(line=>' · '+line).join('');
}
function napSummary(nap){
  return `${t('naps_title')}: ${bundle.config.rooms[nap.room][lang()]} · ${safeTime(nap.start)} — ${safeTime(nap.end)}${fanSummary(nap,true)} · ${t('nap_lead')}: ${formatOffset(nap.lead_minutes)}`;
}
function roomRow(use){
  const row=timingRow(node('div',undefined,'period-item'),'room_use',use.id);
  row.append(field('room_label',use.room,v=>{
    delete use.sleep_fans;delete use.sleep_fan_overrides;delete use.hvac_end;
    delete use.finish;use.room=v;use.profile=availableProfiles(bundle.config,v,use.purpose)[0]?.[0]??null;
    use.control=use.profile?'planner':'existing';render();
  },Object.entries(bundle.config.rooms).map(([id,label])=>[id,label[lang()]])));
  const profiles=availableProfiles(bundle.config,use.room,use.purpose).map(([id,p])=>[id,p.label[lang()]]);
  row.append(field('profile_label',use.profile??'',v=>{use.profile=v||null;use.control=v?'planner':'existing';if(!v){delete use.finish;delete use.sleep_fans;delete use.sleep_fan_overrides;delete use.hvac_end;}render();},[['',t('existing_control')],...profiles]));
  windowFields(row,use);
  // Single evening uses already have a finish editor on the room tile.
  if(use.purpose==='recreation'&&use.control==='planner'&&bundle.plan.room_uses.some(other=>
    other!==use&&other.room===use.room&&other.purpose===use.purpose&&other.segment===use.segment))
    eveningFinish(row,use);
  fanControls(row,use);row.append(button('remove_item',()=>remove(bundle.plan.room_uses,use)));return row;
}
function addUse(segment,purpose){
  const room=Object.keys(bundle.config.rooms)[0],profile=availableProfiles(bundle.config,room,purpose)[0]?.[0]??null;
  bundle.plan.room_uses.push({id:nextId('use',bundle.plan.room_uses),room,purpose,control:profile?'planner':'existing',profile,segment:segment.id,start:segment.start,end:segment.end});
  bundle=markDayHomeFromUse(bundle,segment.id);changed();render();
}
function applyChange(next){bundle=next;changed();render();}
function safeTime(iso){try{return localTime(iso,lang(),bundle.plan.snapshot.timezone);}catch{return t('dates_needed');}}
function dayLabel(segment,index){
  try{return new Intl.DateTimeFormat(lang(),{timeZone:bundle.plan.snapshot.timezone,weekday:'short',month:'short',day:'numeric'}).format(new Date(segment.sunrise));}
  catch{return `${t('period_day')} ${index+1}`;}
}
function openAdvanced(){week?.full();const details=$('advanced-setup');details.open=true;details.scrollIntoView({block:'start',behavior:'smooth'});details.querySelector('summary').focus();}
const flowWords={en:{plan:'1 · Plan',preview:'2 · Preview',armed:'3 · Armed status',tests:'Devices & tests',observe:'Observe only',help:'Plan → Preview → Arm',note:'Review your visual schedule, then arm the ready actions below.',edit:'Edit your draft',preview_title:'Your schedule preview',status_title:'Saved control status',draft:'DRAFT — not armed',review:'PREVIEW — not armed'},he:{plan:'1 · תוכנית',preview:'2 · תצוגה',armed:'3 · מצב דריכה',tests:'מכשירים ובדיקות',observe:'מעקב בלבד',help:'תוכנית ← תצוגה ← דריכה',note:'בדקו את לוח הזמנים החזותי, ואז דרכו את הפעולות הכשירות למטה.',edit:'עריכת הטיוטה',preview_title:'תצוגת לוח הזמנים שלכם',status_title:'מצב השליטה השמור',draft:'טיוטה — לא דרוכה',review:'תצוגה — לא דרוכה'}};
function setFlow(step,focus=false){
 if(!householdMode)return;if(flowStep!==step){$('status').textContent='';lastMessage=null;}flowStep=step;document.body.dataset.householdFlow=step;const w=flowWords[lang()];
 const nav=$('flow-nav');nav.hidden=false;nav.replaceChildren();
 for(const key of (replacementMode?['plan','preview']:['plan','preview','armed','tests','observe'])){const b=node('button',w[key]);b.type='button';b.setAttribute('aria-current',key===step?'step':'false');
  b.onclick=async()=>{if(key==='preview'){await preview();}else if(key==='armed'){setFlow('armed',true);try{await executionUI?.showStatus();}catch(e){$('status').textContent=executionWords[lang()][e.message]??uxWords[lang()].unknown;}}else if(key==='tests'){await openRehearsal();}else setFlow(key,true);};nav.append(b);}
 $('period-form').hidden=step!=='plan';$('plan-command-drawer').hidden=step!=='plan';$('plan-operational-status').hidden=false;
 $('schedule-preview').hidden=step!=='preview';$('execution-panel').hidden=!['preview','armed'].includes(step);$('rehearsal-panel').hidden=step!=='tests';$('observe-panel').hidden=step!=='observe';
 $('workflow-title').textContent=w.help;$('workflow-help').textContent='';$('workflow-note').textContent=step==='armed'?executionWords[lang()].frozen_notice:'';$('workflow-state').textContent='';
 document.querySelector('.planner-intro p').textContent=step==='plan'?w.note:'';
 $('schedule-preview').querySelector('[data-i18n=period_limits]').textContent=executionWords[lang()].planned_notice;
 const badge=document.querySelector('.planner-intro .badge');badge.textContent=step==='preview'?w.review:step==='plan'?w.draft:w[keyForBadge(step)]??w.status_title;
 $('planner-title').textContent=step==='plan'?w.edit:step==='preview'?w.preview_title:step==='armed'?w.status_title:w[step];
 if(replacementMode){
  const r=replacementWords[lang()];$('workflow-title').textContent=r.title;$('planner-title').textContent=r[step==='plan'?'edit':'review_title'];badge.textContent=r.draft;
  document.querySelector('.planner-intro p').textContent=r.editing;
  $('plan-command-drawer').hidden=true;$('schedule-preview').hidden=true;$('rehearsal-panel').hidden=true;$('observe-panel').hidden=true;
  $('plan-operational-status').textContent=r.cutoff+': '+safeTime(replacementSource.deadline);
  if(executionUI?.hasPending?.()){$('period-form').hidden=true;$('schedule-preview').hidden=true;$('execution-panel').hidden=false;nav.hidden=true;badge.textContent=r[executionUI.resultStatus?.()==='committed'?'success':'unknown'];$('planner-title').textContent=r.title;document.querySelector('.planner-intro p').textContent='';$('draft-state').hidden=true;$('plan-operational-status').hidden=true;}else $('draft-state').hidden=false;
 }
 if(focus){const target=$(step==='preview'?(replacementMode?'execution-panel':'schedule-preview'):step==='armed'?'execution-panel':step==='tests'?'rehearsal-panel':step==='observe'?'observe-panel':document.body.dataset.week==='quick'?'week-shell':'period-form');target.tabIndex=-1;target.focus({preventScroll:true});target.scrollIntoView({block:'start',behavior:document.body.dataset.week==='quick'?'instant':'smooth'});}
}
function keyForBadge(step){return step==='armed'?'status_title':step;}
async function openRehearsal(){setFlow('tests',true);await rehearsalUI?.open();}
function setupControl(){
 if(replacementMode){executionUI=setupReplacement({root:$('execution-panel'),source:replacementSource,getBundle:()=>structuredClone(bundle),lang,storageKey:draftKey,onState:()=>setFlow('preview'),onEdit:()=>setFlow('plan',true),onCancel:()=>{leavingReplacement=true;location.href='./armed-plan.html?id='+replaceId+'&lang='+lang();}});return;}
 executionUI=setupExecution({integrated:true,week,onState:step=>setFlow(step),onEdit:()=>setFlow('plan',true),onRehearse:openRehearsal,onChange:()=>operationalStatus?.refresh(),root:$('execution-panel'),getBundle:()=>structuredClone(bundle),isReady:()=>!!result?.complete,lang});}
function workflow(){renderDraft();
 const actionWords=planStatusWords[lang()];$('command-drawer-title').textContent=actionWords.actions;$('command-drawer-state').textContent=actionWords[result?.complete?'ready':'draft'];$('run-menu').textContent=actionWords.run_menu;operationalStatus?.render();
 $('native-print').textContent=pdfWords[lang()].print;$('native-print').disabled=!result?.complete;
 for(const [id,key]of [['preview-save','save'],['preview-pdf','export_pdf'],['preview-export','export']]){$(id).textContent=t(key);$(id).disabled=id!=='preview-save'&&!result?.complete;}
 $('preview-pdf').textContent=uxWords[lang()].pdf;$('preview-export').textContent=uxWords[lang()].json;$('preview-more-exports').textContent=uxWords[lang()].more_exports;$('preview-export-scope').textContent=uxWords[lang()].export_scope;
 $('preview-print').textContent=uxWords[lang()].print;$('preview-print').disabled=!result?.complete;
 const words=reviewWords[lang()],ready=!!result?.complete;$('planner-title').textContent=words.plan_title;
 for(const [id,key]of [['workflow-title','next'],['workflow-help','guide'],['workflow-note','draft_note'],['more-menu','more'],['export-menu','exports']])$(id).textContent=words[key];
 $('rehearsal-jump').hidden=!householdMode;$('rehearsal-jump').textContent=rehearsalWords[lang()].title;
 $('execution-jump').hidden=!householdMode;$('execution-jump').textContent=actionWords.review_arm;
 $('workflow-state').textContent=actionWords.draft_help;$('observe-jump').textContent='◉ '+words.observe;$('observe-jump').hidden=!householdMode;
 if(householdMode)setFlow(flowStep);
 for(const [id,icon]of [['preview','▤'],['save','✓'],['export-pdf','▧'],['export','⇩']]){const b=$(id);b.textContent=icon+' '+t(b.dataset.i18n);}
}
function changeBedroomPower(next,redraw,active){
  // A new bundle needs fresh form handlers. Anchor the same control across the rebuild.
  const top=active?.getBoundingClientRect().top;
  bundle=next;changed();
  if(!redraw)return;
  render();
  const control=active?.id&&$(active.id);
  if(control){
    control.focus({preventScroll:true});
    window.scrollBy(0,control.getBoundingClientRect().top-top);
  }
}
function render(){
  document.documentElement.lang=lang();document.documentElement.dir=localeMetadata[lang()].direction;$('language').value=lang();
  document.querySelectorAll('[data-i18n]').forEach(n=>n.textContent=t(householdMode&&n.dataset.i18n==='period_notice'?'household_notice':n.dataset.i18n));
  workflow();if(lastMessage)message(lastMessage.key,lastMessage.error);
  const root=$('period-form');root.replaceChildren();
  const journey=journeyWords[lang()];const jump=node('nav',undefined,'section-jump');jump.setAttribute('aria-label',journey.jump);for(const [id,label]of [['day-arrangements',journey.daily],['day-meals',journey.meals],['period-wide',journey.whole]]){const a=node('a',label);a.href='#'+id;jump.append(a);}root.append(jump);
  const segments=bundle.plan.snapshot.segments;
  if(!segments.some(v=>v.id===activeDay))activeDay=segments[0].id;
  const segment=segments.find(v=>v.id===activeDay),index=segments.indexOf(segment);
  const nav=node('nav',undefined,'day-tabs');nav.setAttribute('aria-label',t('choose_day'));
  segments.forEach((day,i)=>{
    const tab=node('button',dayLabel(day,i));tab.type='button';tab.setAttribute('aria-pressed',String(day.id===activeDay));
    tab.addEventListener('click',()=>{activeDay=day.id;pendingCopy=null;render();});nav.append(tab);
  });root.append(nav);
  const main=section('family_plan');main.id='day-arrangements';main.querySelector('h2').textContent=`${t(segment.kind)} · ${dayLabel(segment,index)}`;
  main.append(node('p',`${t('candle_lighting')}: ${safeTime(segment.candle_lighting)}`,'hint'));
  if(segment.calendar_details?.length)main.append(node('p',segment.calendar_details.join(' · '),'calendar-details'));
  const state=dayHomeState(bundle.plan,segment),homeOptions=options(['home_state','away_state','unset']).map(([id,label])=>[id.replace('_state',''),label]);
  if(state==='custom')homeOptions.push(['custom',t('custom_windows')]);
  main.append(field('home_question',state,v=>{if(v!=='custom')applyChange(setDayHome(bundle,segment.id,v));},homeOptions),node('p',t(state==='custom'?'home_custom_help':'home_auto_help'),'hint'));
  const dayUses=bundle.plan.room_uses.filter(v=>v.segment===segment.id),meals=bundle.plan.meals.filter(v=>v.segment===segment.id);
  if(state==='custom')main.append(button('review_custom',openAdvanced));
  if(state==='away'&&(dayUses.length||(bundle.plan.naps??[]).some(n=>n.segment===segment.id)||meals.some(v=>['family','hosting'].includes(v.choice)))){
    const notice=node('div',undefined,'inline-issue');notice.append(node('p',t('away_selection_conflict')),button('clear_away_choices',()=>{
      const next=structuredClone(bundle);next.plan.room_uses=next.plan.room_uses.filter(v=>v.segment!==segment.id);if(next.plan.naps)next.plan.naps=next.plan.naps.filter(v=>v.segment!==segment.id);
      next.plan.meals.filter(v=>v.segment===segment.id&&v.choice!=='none').forEach(v=>v.choice='away');applyChange(next);
    }));main.append(notice);
  }
  if(index>0)main.append(button('copy_previous',async()=>{
    const token=revision;try{const candidate=copyPreviousDay(bundle,segment.id);const check=await validate(candidate);if(token!==revision||activeDay!==segment.id)return;pendingCopy={candidate,target:segment.id,check};render();}catch(e){if(token===revision)error(e);}
  }));
  if(pendingCopy?.target===segment.id){
    const review=node('div',undefined,'copy-review');review.append(node('h3',t('review_copy')),node('p',t('copy_explanation')));
    for(const use of pendingCopy.candidate.plan.room_uses.filter(v=>v.segment===segment.id))review.append(node('p',`${bundle.config.rooms[use.room][lang()]} · ${t(use.purpose)} · ${safeTime(use.start)} — ${safeTime(use.end)}${fanSummary(use)}`));
    for(const nap of (pendingCopy.candidate.plan.naps??[]).filter(n=>n.segment===segment.id))review.append(node('p',napSummary(nap)));
    for(const line of daytimeSummary(pendingCopy.candidate,segment,lang(),t,safeTime,true))review.append(node('p',line));
    for(const meal of pendingCopy.candidate.plan.meals.filter(v=>v.segment===segment.id))review.append(node('p',`${catalogs[lang()]['meal_'+meal.kind]??meal.kind}: ${t(meal.choice)} · ${safeTime(meal.start)}`));
    if(!pendingCopy.check.complete)review.append(node('p',t('period_incomplete'),'inline-issue'));
    review.append(button('apply_copy',()=>{const candidate=pendingCopy.candidate;candidate.plan.language=lang();applyChange(candidate);}),button('cancel_copy',()=>{pendingCopy=null;render();}));main.append(review);
  }
  root.append(main);

  const extra=node('details',undefined,'card optional-activities');extra.append(node('summary',reviewWords[lang()].optional),renderFlexible({bundle,segment,node,lang,changed,render,inventory:flexInventory}));
  const zones=weeklyClimateZones(bundle);
  for(const purpose of ['sleeping','recreation','other']){
    const daytime=purpose==='other';
    if(daytime&&!Object.values(bundle.config.profiles).some(p=>p.purpose==='other'&&p.window?.end?.anchor==='end'))continue;
    const panel=section(daytime?'daytime_common':purpose),tiles=node('div',undefined,'room-tiles');
    if(daytime)panel.append(node('p',t('daytime_help'),'hint'));
    if(purpose==='sleeping'&&Object.keys(bundle.config.daytime_defaults??{}).length)
      panel.append(node('p',t('bedroom_daytime_help'),'hint'));
    for(const [room,label] of Object.entries(bundle.config.rooms)){
      if(daytime&&!availableProfiles(bundle.config,room,purpose).some(([,p])=>p.window?.end?.anchor==='end'))continue;
      const matches=dayUses.filter(v=>v.room===room&&v.purpose===purpose),use=matches[0];
      if(!matches.length&&!availableProfiles(bundle.config,room,purpose).length)continue;
      const tile=node('div',undefined,'room-tile'+(use?' selected':''));if(use)timingRow(tile,'room_use',use.id);tile.append(node('h3',label[lang()]));tile.querySelector('h3').prepend(itemIcon(room));
      if(purpose==='sleeping')tile.id='detail-room-'+room;
      const dayChoices=purpose==='sleeping'?daytimeChoices(bundle,segment.id,room):[];
      const choices=[['off',t(dayChoices.length?'bedroom_no_sleep':'not_used')],...availableProfiles(bundle.config,room,purpose).map(([id,p])=>[id,p.label[lang()]]),['existing',t('existing_control')]];
      const select=field(dayChoices.length?'bedroom_sleep_profile':'profile_label',use?(use.profile??'existing'):'off',v=>{try{applyChange(setRoomChoice(bundle,segment.id,room,purpose,v));}catch(e){error(e);}},choices);
      if(matches.length>1){select.querySelector('select').disabled=true;tile.append(node('p',t('custom_windows'),'hint'),button('review_custom',openAdvanced));}
      tile.append(select);
      daytimeControls(tile,segment,room,dayChoices);
      if(dayChoices.some(c=>c.role==='hvac'))tile.append(...roomPowerControls({
        zones,room,node,lang,getBundle:()=>bundle,onChange:changeBedroomPower}));
      if(use){
        const range=node('p',undefined,'hint');
        range.dataset.finishPreview='';
        range.refreshPreview=()=>{
          const end=finishTime(use.start,use.end,use.finish,bundle.plan.snapshot.timezone);
          range.textContent=safeTime(use.start)+' — '+safeTime(end??'');
        };
        range.refreshPreview();
        tile.append(range);
        if(purpose==='recreation'&&use.control==='planner'&&matches.length===1)eveningFinish(tile,use);
        const custom=node('details');custom.append(node('summary',t('adjust_window')));windowFields(custom,use);tile.append(custom);

        if(purpose==='sleeping'&&use.control==='planner'){
          if(matches.length===1)fanControls(tile,use);
          const wake=node('details');wake.append(node('summary',t('wake_heading')),node('p',t('wake_help'),'hint'));
          wake.append(field('wake_choice',use.hvac_end?'custom':'default',v=>{try{if(v==='default')delete use.hvac_end;else if(v==='late')use.hvac_end=lateWakeTime(bundle.config.profiles[use.profile],segment,bundle.plan.snapshot.timezone);else use.hvac_end??=use.end;changed();render();}catch(e){error(e);}},[['default',t('wake_default')],['late',t('wake_late')],['custom',t('wake_custom')]]));
          if(use.hvac_end)wake.append(field('wake_time',use.hvac_end,v=>use.hvac_end=v));
          wake.append(node('p',`${t('wake_time')}: ${safeTime(use.hvac_end??use.end)}`,'hint'));tile.append(wake);
        }
        const overlap=bundle.plan.room_uses.some(v=>v.id!==use.id&&v.room===room&&new Date(v.start)<new Date(use.end)&&new Date(use.start)<new Date(v.end));
        if(overlap){const notice=node('div',undefined,'inline-issue');notice.append(node('p',t('room_overlap_help')),button('adjust_window',()=>{custom.open=true;custom.querySelector('input').focus();}));tile.append(notice);}
      }
      tiles.append(tile);
    }
    panel.append(tiles);root.append(panel);
  }
  const napsPanel=section('naps_title');napsPanel.id='week-naps';napsPanel.append(node('p',t(bundle.config.nap_nightlights?'naps_nightlights_help':'naps_help'),'hint'));
  const napRooms=Object.entries(bundle.config.rooms).filter(([room])=>availableProfiles(bundle.config,room,'sleeping').length);
  for(const [room,label] of napRooms){const row=node('div',undefined,'room-tile');row.id='nap-room-'+room;const issue=node('p',undefined,'error');issue.setAttribute('role','alert');row.append(node('h3',label[lang()]),button('add_nap',()=>{try{applyChange(addNap(bundle,segment.id,room));const target=document.getElementById('nap-room-'+room);target?.scrollIntoView({block:'center'});target?.querySelector('input')?.focus({preventScroll:true});}catch(e){issue.textContent=t('nap_add_error');error(e);}}),issue);
    for(const nap of (bundle.plan.naps??[]).filter(n=>n.segment===segment.id&&n.room===room)){
      const item=timingRow(node('div',undefined,'period-item'),'nap',nap.id);const defaults=restDefaults(bundle.config.profiles[nap.profile]);if((!defaults.nap_end_mode||defaults.nap_end_mode==='duration')&&+new Date(nap.end)===+new Date(segment.end)&&+new Date(nap.start)+defaults.nap_duration*60000>+new Date(nap.end))item.append(node('p',t('nap_clipped'),'hint'));item.append(field('profile_label',nap.profile,v=>{nap.profile=v;nap.bathroom_targets=[];changed();render();},availableProfiles(bundle.config,room,'sleeping').map(([id,p])=>[id,p.label[lang()]])));windowFields(item,nap);
      fanControls(item,nap,true);
      const lead=field('nap_lead',nap.lead_minutes,v=>nap.lead_minutes=Number(v));const input=lead.querySelector('input');offsetControl(input,nap.lead_minutes,0,240,v=>{nap.lead_minutes=v;changed();},t('offset_invalid'),changed);item.append(lead,button('nap_until_end',()=>{nap.end=segment.end;changed();render();}));
      const profile=bundle.config.profiles[nap.profile],hvac=profile.groups.some(g=>bundle.config.groups[g].rules.some(r=>['hvac','hvac_power'].includes(r.action.type)&&r.release&&r.action.mode!=='off'&&r.action.state!=='off'));
      if(!hvac)item.append(node('p',t('nap_no_hvac'),'inline-issue'));
      const bathrooms=node('details');bathrooms.append(node('summary',t('nap_bathroom')));
      for(const id of napBathroomTargets(bundle.config,nap)){const label=node('label',undefined,'toggle');label.append(node('span',bundle.config.loads[id].label[lang()]));const check=node('input');check.type='checkbox';check.checked=nap.bathroom_targets.includes(id);check.addEventListener('change',()=>{nap.bathroom_targets=check.checked?[...nap.bathroom_targets,id]:nap.bathroom_targets.filter(v=>v!==id);changed();});label.append(check);bathrooms.append(label);}item.append(bathrooms,button('remove_item',()=>remove(bundle.plan.naps,nap)));row.append(item);
    }napsPanel.append(row);
  }root.append(napsPanel);
  const mealPanel=section('meals_title'),mealTiles=node('div',undefined,'room-tiles');
  for(const meal of state==='away'?[]:meals){
    const range=node('p',undefined,'hint');
    const tile=timingRow(node('div',undefined,'room-tile'),'meal',meal.id);tile.append(node('h3',catalogs[lang()]['meal_'+meal.kind]??meal.kind),
      field('meal_choice',meal.choice,v=>applyChange(setMealChoice(bundle,meal.id,v)),options(meal.kind==='afternoon'?['none','hosting']:['away','family','hosting','none','unset'])),range);
    range.dataset.finishPreview='';
    range.refreshPreview=()=>{
      range.textContent=safeTime(meal.start)+' — '+safeTime(effectiveMealEnd(bundle,meal));
    };
    range.refreshPreview();
    if(['family','hosting'].includes(meal.choice))tile.append(mealFinishEditor(bundle,meal,changed));
    tile.append(node('p',`${t('meal_rooms')}: ${meal.groups.map(id=>bundle.config.groups[id]?.label[lang()]??id).join(', ')||t('meal_rooms_none')}`,'hint'));
    const custom=node('details');custom.append(node('summary',t('adjust_window')));windowFields(custom,meal);tile.append(custom);if(meal.kind==='afternoon'){tile.append(node('p',t(segment.id===bundle.plan.snapshot.segments.at(-1).id?'afternoon_help':'afternoon_manual'),'hint'));const groups=node('details');groups.append(node('summary',t('meal_rooms')));const candidates=[...new Set(bundle.plan.meals.filter(m=>m.kind==='daytime').flatMap(m=>m.groups))];for(const id of candidates){const label=node('label',undefined,'toggle');label.append(node('span',bundle.config.groups[id].label[lang()]));const input=node('input');input.type='checkbox';input.checked=meal.groups.includes(id);input.addEventListener('change',()=>{meal.groups=input.checked?[...meal.groups,id]:meal.groups.filter(v=>v!==id);changed();});label.append(input);groups.append(label);}tile.append(groups,button('remove_item',()=>remove(bundle.plan.meals,meal)));}mealTiles.append(tile);
  }
  if(state!=='away'&&segment.kind==='shabbat'&&!meals.some(m=>m.kind==='afternoon'))mealPanel.append(button('add_afternoon',()=>applyChange(afternoonActivity(bundle,segment.id))));
  if(state==='away')mealPanel.append(node('p',t('meals_away_auto'),'hint'));
  mealPanel.id='day-meals';mealPanel.append(mealTiles);if(state!=='away'&&!meals.length)mealPanel.append(node('p',t('issue_meals_missing'),'inline-issue'),button('review_custom',openAdvanced));root.append(mealPanel,extra);
  const timing=node('details',undefined,'card');timing.append(node('summary',t('family_timing')),node('p',t('timing_scope'),'hint'));
  const visited=new Set();
  for(const use of dayUses.filter(v=>v.purpose==='sleeping'&&v.control==='planner')){
    const profile=bundle.config.profiles[use.profile];
    for(const groupId of profile.groups)for(const rule of bundle.config.groups[groupId].rules){
      const kind=((rule.action.type==='hvac'&&rule.action.mode!=='off')||(rule.action.type==='hvac_power'&&rule.action.state==='on'))?'bedroom_hvac':rule.action.type==='state'&&rule.action.state==='off'&&rule.end===null?'bedroom_lights':null;
      if(!kind||rule.start.anchor!=='candle_lighting'||visited.has(groupId+'/'+rule.id))continue;visited.add(groupId+'/'+rule.id);
      const row=node('label',undefined,'field');row.append(node('span',`${bundle.config.rooms[use.room][lang()]} · ${t(kind)}`));
      const input=node('input');input.type='range';input.min='0';input.max='720';input.step='15';input.value=rule.start.offset_minutes;
      const output=node('output',safeTime(resolveWindowTime(rule.start,segment,bundle.plan.snapshot.timezone)));row.append(input,output);
      input.addEventListener('input',()=>{rule.start.offset_minutes=Number(input.value);output.textContent=safeTime(resolveWindowTime(rule.start,segment,bundle.plan.snapshot.timezone));changed();});timing.append(row);
    }
  }
  if(visited.size)root.append(timing);
  const summary=section('family_summary');
  const sleeping=dayUses.filter(v=>v.purpose==='sleeping'),recreation=dayUses.filter(v=>v.purpose==='recreation');
  summary.append(node('p',`${t('sleeping')}: ${sleeping.length? [...new Set(sleeping.map(v=>bundle.config.rooms[v.room][lang()]))].join(', '):t('not_used')}`),node('p',`${t('recreation')}: ${recreation.length?[...new Set(recreation.map(v=>bundle.config.rooms[v.room][lang()]))].join(', '):t('not_used')}`));
  for(const nap of (bundle.plan.naps??[]).filter(n=>n.segment===segment.id))summary.append(node('p',napSummary(nap)));
  for(const line of daytimeSummary(bundle,segment,lang(),t,safeTime))summary.append(node('p',line));
  for(const use of sleeping){
    const fans=fanSummary(use);
    if(fans)summary.append(node('p',bundle.config.rooms[use.room][lang()]+fans+' · '+safeTime(use.start)+' — '+safeTime(use.end)));
  }
  for(const use of sleeping.filter(u=>u.hvac_end))summary.append(node('p',`${bundle.config.rooms[use.room][lang()]} · ${t('wake_time')}: ${safeTime(use.hvac_end)}`));
  for(const meal of meals)summary.append(node('p',`${catalogs[lang()]['meal_'+meal.kind]??meal.kind}: ${t(meal.choice)}`));
  for(const use of dayUses.filter(v=>v.purpose==='other'&&bundle.config.profiles[v.profile]?.window?.end?.anchor==='end'))summary.append(node('p',`${t('daytime_common')}: ${bundle.config.rooms[use.room][lang()]} · ${safeTime(use.start)} — ${safeTime(use.end)}`));
  const extraUses=dayUses.some(v=>v.purpose==='other'&&bundle.config.profiles[v.profile]?.window?.end?.anchor!=='end'),manual=bundle.plan.groups.some(v=>v.segment===segment.id);
  if(extraUses||manual)summary.append(node('p',t('additional_custom'),'hint'),button('review_custom',openAdvanced));
  summary.append(node('p',t('summary_hint'),'hint'));root.append(summary);
  const advanced=node('details',undefined,'advanced-setup');advanced.id='advanced-setup';advanced.append(node('summary',t('advanced_setup')));
  const whole=node('section',undefined,'card period-wide');whole.id='period-wide';whole.append(node('h2',journey.whole),node('p',journey.scope_help,'hint'));
  if(householdMode)whole.append(renderCommonAreas({onTemporary:openTemporary,bundle,viewState:commonAreaView,catalog:commonAreaCatalog,loaded:commonAreasLoaded,node,lang,getBundle:()=>bundle,onChange:(next,catalog)=>{if(catalog)commonAreaCatalog=catalog;applyChange(next);}}));
  whole.append(renderTemporaryUsage({bundle,node,lang,state:temporaryEditor,getBundle:()=>bundle,onChange:applyChange,onOpen:openTemporary,onClose:()=>{temporaryEditor.item=null;render();document.querySelector('#temporary-usage button')?.focus();},validate,errorText:code=>catalogs[lang()]['error_'+code]??t('error_internal')}));
  whole.append(renderWeeklyClimateSummary({bundle,node,lang}));const climate=node('details');climate.append(node('summary',journey.climate),renderWeeklyClimate({bundle,node,lang,getBundle:()=>bundle,onChange:(next,redraw)=>{bundle=next;changed();if(redraw)render();}}));whole.append(climate);root.append(whole);
  const contents=node('div',undefined,'advanced-content');advanced.append(contents);root.append(advanced);renderAdvanced(contents);week?.render();renderTimeline();
}

function renderAdvanced(root){
  const calendar=section('period_calendar'),snapshot=bundle.plan.snapshot;
  calendar.append(node('p',t('calendar_supplied'),'hint'),field('timezone',snapshot.timezone,v=>snapshot.timezone=v),
    field('observance_region',snapshot.observance,v=>snapshot.observance=v,options(['israel','diaspora'])),
    field('preparation_start',snapshot.preparation_start,v=>snapshot.preparation_start=v),
    field('window_start',snapshot.start,v=>snapshot.start=v),field('window_end',snapshot.end,v=>snapshot.end=v,undefined,'end'));
  const addDay=button('add_day',()=>{const id=nextId('day',snapshot.segments);snapshot.segments.push({id,kind:'yom_tov',start:snapshot.end,end:'',candle_lighting:'',sunrise:''});changed();render();});addDay.disabled=snapshot.segments.length>=3;calendar.append(node('p',t('day_edit_hint'),'hint'),addDay);if(calendarData?.source!=='standalone'){const source=node('div',undefined,'calendar-source');source.append(node('h3',t('calendar_source')),node('p',t('calendar_coverage'),'hint'));for(const [key,item] of Object.entries(calendarData?.values??{})){const labelKey=({candle_lighting:'candle_lighting',sunrise:'sunrise_anchor',end:'end',active:'observance_active'})[key];source.append(node('p',`${t(labelKey)}: ${item.value?safeTime(item.value):(catalogs[lang()]['source_'+item.status]??item.status)}`));}calendar.append(source);}if(replacementMode)calendar.querySelectorAll('input,select,button').forEach(e=>e.disabled=true);root.append(calendar);
  const availability=section('availability_title');availability.id='timing-availability';availability.append(node('p',t('availability_hint'),'hint'));
  for(const item of bundle.plan.availability){const row=timingRow(node('div',undefined,'period-item'),'availability',item.id);windowFields(row,item);row.append(field('home_status',item.state,v=>item.state=v,options(['home_state','away_state','unset']).map(([key,text])=>[key.replace('_state',''),text])),button('remove_item',()=>remove(bundle.plan.availability,item)));availability.append(row);}
  availability.append(button('add_window',()=>{bundle.plan.availability.push({id:nextId('window',bundle.plan.availability),start:snapshot.start,end:snapshot.end,state:'unset'});changed();render();}));root.append(availability);
  for(const segment of snapshot.segments){
    const day=section('period_day');const removeDay=button('remove_day',()=>{snapshot.segments=snapshot.segments.filter(v=>v.id!==segment.id);replaceDaytimeChoices(bundle.plan,segment.id);for(const key of ['room_uses','meals','groups',...('naps' in bundle.plan?['naps']:[])])bundle.plan[key]=bundle.plan[key].filter(v=>v.segment!==segment.id);changed();render();});removeDay.disabled=snapshot.segments.length<=1;day.append(removeDay);day.querySelector('h2').append(node('bdi',' · '+segment.id));
    day.append(field('day_kind',segment.kind,v=>segment.kind=v,options(['shabbat','yom_tov'])));
    const anchors=node('details');anchors.append(node('summary',t('dated_anchors')));windowFields(anchors,segment);
    anchors.append(field('candle_lighting',segment.candle_lighting,v=>segment.candle_lighting=v),field('sunrise_anchor',segment.sunrise,v=>segment.sunrise=v));day.append(anchors);if(replacementMode)day.querySelectorAll('input,select,button').forEach(e=>e.disabled=true);
    const columns=node('div',undefined,'grid');
    for(const purpose of ['sleeping','recreation','other']){
      const uses=bundle.plan.room_uses.filter(v=>v.segment===segment.id&&v.purpose===purpose);
      if(purpose==='other'&&!uses.length)continue;
      const panel=node('div');panel.append(node('h3',t(purpose)),node('p',t('use_hint'),'hint'));
      for(const use of uses)panel.append(roomRow(use));
      panel.append(button('add_room_use',()=>addUse(segment,purpose)));columns.append(panel);
    }
    day.append(columns,node('h3',t('meals_title')));
    for(const meal of bundle.plan.meals.filter(v=>v.segment===segment.id)){
      const row=node('div',undefined,'period-item');row.append(field('meal_slot',meal.kind,v=>meal.kind=v),field('meal_choice',meal.choice,v=>applyChange(setMealChoice(bundle,meal.id,v)),options(['unset','none','away','family','hosting'])));windowFields(row,meal);groupPicker(row,meal);row.append(button('remove_item',()=>remove(bundle.plan.meals,meal)));day.append(row);
    }
    day.append(button('add_meal',()=>{bundle.plan.meals.push({id:nextId('meal',bundle.plan.meals),segment:segment.id,kind:'additional',choice:'unset',start:segment.start,end:segment.end,groups:[]});changed();render();}));root.append(day);
  }
  const manual=section('manual_groups');manual.append(node('p',t('manual_hint'),'hint'));
  for(const item of bundle.plan.groups){const row=node('div',undefined,'period-item');row.append(field('period_day',item.segment,v=>item.segment=v,snapshot.segments.map(s=>[s.id,s.id])),field('group_label',item.group,v=>item.group=v,Object.entries(bundle.config.groups).filter(([,g])=>g.activation!=='home').map(([id,g])=>[id,g.label[lang()]])));windowFields(row,item);row.append(button('remove_item',()=>remove(bundle.plan.groups,item)));manual.append(row);}
  manual.append(button('add_group',()=>{const group=Object.keys(bundle.config.groups).find(id=>bundle.config.groups[id].activation!=='home'),segment=snapshot.segments[0];if(!group)return;bundle.plan.groups.push({id:nextId('selection',bundle.plan.groups),segment:segment.id,group,start:segment.start,end:segment.end});changed();render();}));root.append(manual);
  const advanced=node('details',undefined,'card');advanced.append(node('summary',t('advanced_config')),node('p',t('advanced_hint'),'hint'));
  const label=node('label',undefined,'field');label.append(node('span',t('advanced_config')));
  const editor=node('textarea');editor.dir='ltr';editor.rows=12;editor.maxLength=120000;editor.value=JSON.stringify(bundle.config,null,2);label.append(editor);advanced.append(label,button('apply_config',async()=>{
    const token=revision;
    try{const candidate={config:JSON.parse(editor.value),plan:structuredClone(bundle.plan)};await validate(candidate);if(token!==revision)return;bundle=candidate;changed();render();message('config_applied');}catch(e){if(token===revision)error(e);}
  }));root.append(advanced);
}
function renderTimeline(){
  workflow();const root=$('timeline');root.replaceChildren();if(week)$('weekly-review').replaceChildren();if(!result)return;
  if(!result.complete){for(const issue of result.issues){const p=node('p',t('issue_'+issue.code));p.append(node('bdi',' · '+(issue.id??issue.room)));root.append(p);}return;}
  for(const warning of result.warnings??[]){const text=node('p',t(warning.code),'hint');text.append(node('bdi',' · '+(bundle.config.groups[warning.group]?.label[lang()]??warning.group)));root.append(text);}
  week?.review($('weekly-review'));
  root.append(renderWeeklyClimateSummary({bundle,node,lang}));
  root.append(renderTemporarySummary({bundle,result,node,lang}));
  root.append(renderFlexibleSummary({bundle,result,node,lang}));
  root.append(renderHvacMap({bundle,result,node,t,lang}));
  const lighting=node('section');root.append(lighting);renderLightingReview({root:lighting,data:draftLighting(bundle,result),lang:lang(),state:lightingReviewState,onRehearse:householdMode&&!replacementMode?async context=>{setFlow('tests',true);await rehearsalUI?.open(context);}:null});
  root.append(node('p',`${t('event_count')}: ${result.events.length}`));
  if(result.events.some(e=>e.action.type==='hvac_power'))root.append(node('p',t('power_support_notice'),'hint'));
  for(const event of result.events){
    const row=node('div',undefined,'event');const time=node('time',localTime(event.local,lang(),bundle.plan.snapshot.timezone));time.dateTime=event.local;
    const load=Object.values(bundle.config.loads).find(v=>v.physical_id===event.physical_id);
    const description=node('div',load?.label[lang()]??event.physical_id);description.prepend(itemIcon(event.physical_id,load?.display?.role==='fan'?'mdi:fan':load?.kind?.startsWith('hvac')?'mdi:thermostat':'mdi:lightbulb-outline'));
    const reasons=node('small');
    for(const reason of event.reasons){
      const day=dayLabel(bundle.plan.snapshot.segments.find(v=>v.id===reason.segment),0);
      const title=reason.kind==='daytime'?t('bedroom_daytime_'+reason.rule):
        reason.kind==='temporary_usage'?temporaryWords[lang()].sleeping:
        reason.kind==='temporary_restore'?temporaryWords[lang()].ordinary:
        reason.kind==='nap'?t('naps_title'):reason.kind==='sleep_fan'?t('sleep_fan'):
        reason.kind==='overnight_hvac'?t('wake_heading'):null;
      const source=reason.kind==='daytime'?bundle.config.rooms[reason.group]?.[lang()]:
        bundle.config.groups[reason.group]?.label[lang()]??bundle.config.rooms[load?.display?.room]?.[lang()]??reason.kind;
      reasons.append(node('bdi',[title,day,source].filter(Boolean).join(' · ')+' '));
    }
    description.append(reasons);
    const action=event.action,badge=actionBadge(event);let value=t(badge.key);
    if(load?.thermal){value=thermalAction(action.state,lang());description.append(node('small',thermalSummary(load.thermal,lang())));}
    else if(badge.preserve)description.append(node('small',t('power_only_preview')));
    if(action.temperature!==undefined)value+=` · ${action.temperature}°${action.unit} · ${catalogs[lang()]['fan_'+action.fan_mode]??action.fan_mode}`;
    if(event.intent==='track_only')description.append(node('small',t('track_only')));
    row.append(time,description,node('bdi',value,badge.className));root.append(row);
  }
  renderUnmanaged(root,result,bundle,{node,t,lang});
}
function printReport(){if(observationPrint){renderObservationPrint({report:$('print-report'),data:observationPrint,node,t,lang,logo:document.querySelector('.brand-logo')});return;}renderPrintReport({report:$('print-report'),bundle,result,t,lang,dayLabel,node,timeline:$('timeline'),logo:document.querySelector('.brand-logo')});}
async function validate(candidate,activity=null){
  const invalid=document.querySelector('input:invalid');
  if(invalid){
    if(invalid.closest('#period-form'))week?.full();
    for(let el=invalid.parentElement;el;el=el.parentElement)if(el.tagName==='DETAILS')el.open=true;
    invalid.reportValidity();
    const field=invalid.labels?.[0]?.querySelector('span')?.textContent??invalid.getAttribute('aria-label');
    throw Object.assign(new Error(invalid.closest('.weekly-climate')?'climate_policy_invalid':'offset_invalid'),
      {field,validationMessage:invalid.validationMessage});
  }
  const response=await fetch('/api/v2/preview',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(activity?{...candidate,activity}:candidate)});
  const value=await response.json();if(!response.ok)throw new Error(value.error);if(householdMode){try{const r=await fetch('/api/v2/observe',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({op:'forecast',bundle:candidate})});const extra=await r.json();if(r.ok)value.unmanaged=extra;else value.unmanaged={error:extra.error};}catch{value.unmanaged={error:'network'};}}return value;
}
async function preview(){const token=revision;try{const next=await validate(structuredClone(bundle),householdMode?{id:crypto.randomUUID(),language:lang()}:null);if(token!==revision)return;result=next;$('export').disabled=!next.complete;$('export-pdf').disabled=!next.complete;renderTimeline();message(next.complete?'preview_ready':'period_incomplete',!next.complete);
  if(householdMode&&!next.complete){showPlanIssues(next.issues);return;}
  if(householdMode&&next.complete){setFlow('preview',true);try{await executionUI.showPreview();}catch(e){$('status').textContent=executionWords[lang()][e.message]??uxWords[lang()].unknown;$('status').className='error';}}}catch(e){if(token===revision)error(e,true);}}
async function boot(){
  try{
    const householdJob=householdMode?fetch('/api/v2/household').then(r=>r.ok?r.json():null).catch(()=>null):Promise.resolve(null);
    const responses=await Promise.all([fetch('/api/v2/example'),fetch('/api/v2/i18n'),replacementMode?Promise.resolve({ok:true,json:async()=>null}):fetch('/api/v2/calendar')]);
    if(responses.some(r=>!r.ok))throw new Error('load_failed');
    [bundle,catalogs,calendarData]=await Promise.all(responses.map(r=>r.json()));
    if(replacementMode){replacementSource=await replacementApi({op:'replacement_source',id:replaceId});draftKey=replacementDraftKey(replacementSource.source);bundle=structuredClone(replacementSource.bundle);try{const raw=localStorage.getItem(draftKey);if(raw){const saved=JSON.parse(raw);if(JSON.stringify(saved.plan.snapshot)===JSON.stringify(bundle.plan.snapshot))bundle=saved;}}catch{}const requestedLanguage=new URLSearchParams(location.search).get('lang');if(['en','he'].includes(requestedLanguage))bundle.plan.language=requestedLanguage;calendarData=null;}
    else if(householdMode){
      const saved=new URLSearchParams(location.search).get('saved')==='1';
      if(saved)loadedDraft=localStorage.getItem(draftKey);
      bundle=parsePeriodDraft(saved?loadedDraft:sessionStorage.getItem('shabbat-flow-household-workspace'));
    }
    initial=structuredClone(bundle);
    draftTracker=draftState({getItem:key=>localStorage.getItem(key),setItem:(key,value)=>localStorage.setItem(key,value),removeItem:key=>localStorage.removeItem(key)},draftKey);
    if(householdMode&&!replacementMode)week=createWeek({
      getBundle:()=>bundle,t,changed,refreshFull:render,apply:applyChange,preview,save:()=>$('save').click(),
      draftStatus:()=>draftTracker.status(bundle),
      context:weeklyContext(initial,new URLSearchParams(location.search),sessionStorage),
    });
    window.addEventListener('beforeunload',event=>{if(!leavingReplacement&&!(replacementMode&&executionUI?.hasPending())&&draftTracker.status(bundle).dirty){event.preventDefault();event.returnValue='';}});
    $('language').addEventListener('change',async()=>{const step=flowStep;bundle.plan.language=$('language').value;revision++;executionUI?.invalidate();executionUI?.localize();render();if(rehearsalUI)rehearsalUI=rehearsalUI.localize();if(observationUI)observationUI=observationUI.localize();if(householdMode){setFlow(step);if(step==='preview'&&result?.complete)await executionUI.showPreview();else if(step==='armed')await executionUI.showStatus();}renderDraft();});
    const lightingJump=node('button',lightingWords[lang()].title);lightingJump.type='button';lightingJump.onclick=async()=>{await preview();document.getElementById('lighting-review')?.scrollIntoView({block:'start'});};$('preview').after(lightingJump);const previewLighting=node('button',lightingWords[lang()].title);previewLighting.type='button';previewLighting.onclick=()=>document.getElementById('lighting-review')?.scrollIntoView({block:'start'});$('preview-save').before(previewLighting);$('language').addEventListener('change',()=>{lightingJump.textContent=lightingWords[lang()].title;previewLighting.textContent=lightingWords[lang()].title;});
    $('preview').addEventListener('click',async()=>{await preview();if(result&&!householdMode){$('schedule-preview').focus({preventScroll:true});$('schedule-preview').scrollIntoView({block:'start',behavior:'smooth'});}});
    window.addEventListener('beforeprint',printReport);
    window.addEventListener('afterprint',()=>{observationPrint=null;});
    $('export-pdf').addEventListener('click',()=>{if(!result?.complete)return;if(householdMode)savedPdf({kind:'preview',bundle:structuredClone(bundle)},lang());else{observationPrint=null;printReport();window.print();}});
    $('save').addEventListener('click',async()=>{const token=revision;try{const candidate=structuredClone(bundle);await validate(candidate);if(token!==revision)return;
      if(week&&!confirmDraftWrite(candidate))return;
      draftTracker.save(candidate);loadedDraft=JSON.stringify(candidate);renderDraft();message('saved');}catch(e){if(token===revision)error(e);}});
    $('load').addEventListener('click',async()=>{if(!discardAllowed())return;const token=revision;try{const raw=localStorage.getItem(draftKey),candidate=parsePeriodDraft(raw);await validate(candidate);if(token!==revision)return;bundle=candidate;loadedDraft=raw;week?.reset(weeklyContext(candidate,new URLSearchParams('saved=1')));draftTracker.reload();changed();render();message('loaded');}catch(e){if(token===revision)error(e);}});
    $('rehearsal-jump').onclick=openRehearsal;
    $('execution-jump').onclick=preview;
    $('observe-jump').onclick=()=>{setFlow('observe');const target=$('observe-panel');target.scrollIntoView({block:'start',behavior:'smooth'});target.querySelector('button')?.focus();};
    $('delete').addEventListener('click',()=>{if(!discardAllowed())return;revision++;try{draftTracker.remove();loadedDraft=null;renderDraft();message('deleted');}catch(e){error(e);}});
    $('reset').addEventListener('click',()=>{if(!discardAllowed())return;const language=lang();bundle=structuredClone(initial);week?.reset(weeklyContext(initial,new URLSearchParams(location.search),sessionStorage));bundle.plan.language=language;changed();render();message('reset_done');});
    $('export').addEventListener('click',()=>{if(!result?.complete)return;const blob=new Blob([JSON.stringify({...bundle,preview:result},null,2)],{type:'application/json'});const url=URL.createObjectURL(blob);const link=node('a');link.href=url;link.download='shabbat-flow-period-preview.json';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
    const household=await householdJob;if(household){flexInventory=household.inventory;commonAreaCatalog=household.common_areas??[];commonAreasLoaded=Array.isArray(household.common_areas);loadIcons(household.inventory);}
    const drawer=$('plan-command-drawer'),mobile=()=>window.matchMedia('(max-width:600px)').matches;
    let savedBar=null;try{savedBar=sessionStorage.getItem('sf-command-bar');}catch{}
    drawer.open=commandBarOpen(savedBar,mobile());let explicitBarToggle=false;drawer.querySelector('summary').addEventListener('click',()=>{explicitBarToggle=true;});drawer.addEventListener('toggle',()=>{if(!explicitBarToggle)return;explicitBarToggle=false;try{sessionStorage.setItem('sf-command-bar',drawer.open?'open':'closed');}catch{}});
    $('plan-commands').addEventListener('click',event=>{if(mobile()&&['observe-jump','rehearsal-jump','execution-jump'].includes(event.target.closest('button')?.id)){explicitBarToggle=true;drawer.open=false;}});
    if(householdMode&&!replacementMode)operationalStatus=setupPlanStatus({root:$('plan-operational-status'),lang,compact:true});
    window.addEventListener('pagehide',()=>operationalStatus?.dispose());
    window.addEventListener('pageshow',event=>{if(event.persisted&&householdMode){if(replacementMode){executionUI?.showPreview().catch(error);}else{operationalStatus?.dispose();operationalStatus=setupPlanStatus({root:$('plan-operational-status'),lang,compact:true});}draftTracker.reload();renderDraft();}});
    window.addEventListener('storage',event=>{if(event.key===draftKey||event.key===draftKey+'-saved-at'){draftTracker.reload();renderDraft();}});
    document.querySelectorAll('[data-load-disabled]').forEach(b=>b.disabled=false);$('language').disabled=false;render();loadNotice($('planner-loading'),'ready',lang());
    if(householdMode){if(!replacementMode)rehearsalUI=setupRehearsal({root:$('rehearsal-panel'),getBundle:()=>structuredClone(bundle),isReady:()=>!!result?.complete,lang,onPreview:()=>setFlow('plan',true)});setupControl();setFlow('plan');}if(householdMode&&!replacementMode)observationUI=setupObservation({root:$('observe-panel'),fetch,node,t,getBundle:()=>structuredClone(bundle),isReady:()=>!!result?.complete,lang,onPrint:data=>{savedPdf({kind:'report',id:data.run.id},lang());}});
    if(householdMode)setFlow('plan');
    if(replacementMode&&executionUI.hasPending())await executionUI.showStatus();
  }catch(e){loadNotice($('planner-loading'),'failed',document.documentElement.lang,()=>location.reload());$('status').textContent='Unable to load preview. / לא ניתן לטעון תצוגה מקדימה.';}
}
boot();

$('native-print').onclick=()=>{if(result?.complete){observationPrint=null;printReport();window.print();}};

for(const [copy,source]of [['preview-save','save'],['preview-pdf','export-pdf'],['preview-export','export'],['preview-print','native-print']])$(copy).onclick=()=>$(source).click();

// Protect the single dated draft when a new week is opened separately.
function confirmDraftWrite(candidate){
  try{
    const raw=localStorage.getItem(draftKey);
    if(!raw||raw===JSON.stringify(candidate))return true;
    const previous=parsePeriodDraft(raw).plan.snapshot,current=candidate.plan.snapshot;
    if(raw===loadedDraft&&previous.start===current.start&&previous.end===current.end&&previous.timezone===current.timezone)return true;
    const format=v=>new Intl.DateTimeFormat(lang(),{timeZone:previous.timezone,dateStyle:'medium'}).format(new Date(v));
    return window.confirm(weekWords[lang()].replaceDraft+' '+format(previous.start)+' – '+format(previous.end));
  }catch{
    return window.confirm(weekWords[lang()].replaceDraft+' '+t('error_bad_draft'));
  }
}

function showPlanIssues(issues){
  if(flowStep!=='plan')setFlow('plan');
  const box=$('weekly-issues'),w=weekWords[lang()];
  box.replaceChildren(node('h2',w.needReview));
  for(const issue of issues){
    const meal=issue.code==='meal_unset'&&bundle.plan.meals.find(m=>m.id===issue.id);
    const room=issue.room&&bundle.config.rooms[issue.room]?.[lang()];
    const segmentId=meal?.segment??(issue.code==='meals_missing'?issue.id:
      [...bundle.plan.room_uses,...(bundle.plan.naps??[])].find(u=>issue.uses?.includes(u.id))?.segment);
    const day=bundle.plan.snapshot.segments.find(s=>s.id===segmentId);
    const link=node('button',[day&&dayLabel(meal?{sunrise:meal.start}:day),meal&&t('meal_'+meal.kind),room,t('issue_'+issue.code)].filter(Boolean).join(' · '));
    link.type='button';
    link.onclick=()=>{
      if(day&&activeDay!==day.id){activeDay=day.id;render();}
      week?.full();
      if(window.matchMedia('(max-width:600px)').matches)$('plan-command-drawer').open=false;
      let control;
      if(meal){
        const row=[...$('day-meals').querySelectorAll('[data-timing-kind=meal]')].find(el=>el.dataset.timingId===meal.id);
        control=row?.querySelector('select');
      }else if(issue.code==='availability_unset'){
        if(bundle.plan.availability.length===1)control=$('day-arrangements').querySelector('select');
        else control=[...$('timing-availability').querySelectorAll('[data-timing-kind=availability]')]
          .find(el=>el.dataset.timingId===issue.id)?.querySelector('[data-timing-field=home_status] select');
      }else if(room){
        const row=[...$('period-form').querySelectorAll('[data-timing-kind]')].find(el=>issue.uses?.includes(el.dataset.timingId));
        control=row?.querySelector('input[type=datetime-local]')??$('detail-room-'+issue.room)?.querySelector('select');
      }
      if(!control)return openAdvanced();
      for(let parent=control.parentElement;parent;parent=parent.parentElement)if(parent.tagName==='DETAILS')parent.open=true;
      control.setAttribute('aria-invalid','true');control.focus({preventScroll:true});
      control.scrollIntoView({block:'center'});
    };
    box.append(link);
  }
  box.hidden=false;box.focus({preventScroll:true});box.scrollIntoView({block:'start'});
}
