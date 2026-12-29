import {localeMetadata} from './model.mjs';
import {DEFAULT_HVAC_LEAD_MINUTES} from './climate-ui.mjs';
export const PERIOD_DRAFT_KEY='shabbat-flow-draft-v2';
export function parsePeriodDraft(raw){
  if(!raw)throw new Error('no_draft');
  let value;try{value=JSON.parse(raw);}catch{throw new Error('bad_draft');}
  if(!value||Array.isArray(value)||!['config,plan','config,plan,preview'].includes(Object.keys(value).sort().join(','))||
     value.config?.schema_version!==2||value.plan?.schema_version!==2||
     !localeMetadata[value.plan.language])throw new Error('bad_draft');
  return normalizeAwayMeals({config:value.config,plan:value.plan}); // Discard exported preview; full validation uses the same server compiler before replacement.
}
export function sleepFans(config,use,nap=false){
  if(nap){
    const profile=config.profiles[use.profile];
    if(profile?.purpose!=='sleeping'||profile.room!==use.room)return [];
  }else if(use.purpose!=='sleeping'||use.control!=='planner')return [];
  return Object.entries(config.loads).filter(([,d])=>d.display?.role==='fan'&&d.display.room===use.room&&
    d.kind==='binary'&&d.owner==='planner');
}
export function sleepFanDefault(config,fan,nap=false){
  return nap&&!config.nap_sleep_fans?'none':fan.sleep_fan_default??'none';
}
export function sleepFanChoice(use,id){
  return use.sleep_fan_overrides?.[id]??(use.sleep_fans?.includes(id)?'on':'inherit');
}
export function setSleepFan(use,id,choice){
  // Convert earlier checked-list drafts only when someone edits a fan.
  const overrides=use.sleep_fan_overrides??Object.fromEntries((use.sleep_fans??[]).map(k=>[k,'on']));
  delete use.sleep_fans;
  if(choice==='inherit')delete overrides[id];
  else overrides[id]=choice;
  if(Object.keys(overrides).length)use.sleep_fan_overrides=overrides;
  else delete use.sleep_fan_overrides;
}
export function sleepFanSummary(config,use,lang,t,nap=false){
  return sleepFans(config,use,nap).map(([id,fan])=>{
    const choice=sleepFanChoice(use,id),mode=choice==='inherit'?sleepFanDefault(config,fan,nap):choice;
    return fan.label[lang]+' · '+t('sleep_fan_'+mode);
  });
}
export function availableProfiles(config,room,purpose){
  return Object.entries(config.profiles).filter(([,p])=>p.room===room&&p.purpose===purpose);
}

// The frozen room map supplies both the supported roles and their defaults.
export function daytimeChoices(bundle,segmentId,room){
  const base=bundle.config.daytime_defaults?.[room];
  const overrides=bundle.plan.daytime_overrides?.[segmentId]?.[room];
  return ['hvac','fans'].filter(role=>typeof base?.[role]==='boolean').map(role=>{
    const selected=overrides?.[role];
    return {role,inherited:base[role],enabled:selected??base[role],
      choice:selected===undefined?'inherit':selected?'all':'usual'};
  });
}

export function replaceDaytimeChoices(plan,segmentId,day){
  const overrides={...plan.daytime_overrides};
  if(day&&Object.keys(day).length)overrides[segmentId]=structuredClone(day);
  else delete overrides[segmentId];
  if(Object.keys(overrides).length)plan.daytime_overrides=overrides;
  else delete plan.daytime_overrides;
}

export function setDaytimeChoice(bundle,segmentId,room,role,choice){
  if(!bundle.plan.snapshot.segments.some(s=>s.id===segmentId)||
     !daytimeChoices(bundle,segmentId,room).some(c=>c.role===role)||
     !['inherit','all','usual'].includes(choice))throw Error('invalid_mapping');
  const next=structuredClone(bundle);
  const day=next.plan.daytime_overrides?.[segmentId]??{};
  const selected={...day[room]};
  if(choice==='inherit')delete selected[role];
  else selected[role]=choice==='all';
  if(Object.keys(selected).length)day[room]=selected;
  else delete day[room];
  replaceDaytimeChoices(next.plan,segmentId,day);
  return next;
}

export function daytimeAcExcluded({config,plan},room){
  return !Object.entries(config.loads).some(([id,d])=>
    ['hvac','hvac_power'].includes(d.kind)&&!d.climate_disabled&&
    (d.climate_rooms??[d.display?.room]).includes(room)&&
    !plan.flex?.overrides?.some(o=>o.load===id&&['replace','unchanged'].includes(o.mode)));
}

export function daytimeHomeWindows(plan,segment){
  const windows=[];
  for(const window of plan.availability){
    const start=Math.max(Date.parse(window.start),Date.parse(segment.sunrise));
    const end=Math.min(Date.parse(window.end),Date.parse(segment.end));
    if(window.state==='home'&&start<end)windows.push({start,end});
  }
  return windows;
}

// Show the requested scope separately from the actual compiled commands.
export function daytimeSummary(bundle,segment,lang,t,format,showAll=false){
  const lines=[];
  let active=false;
  for(const [room,label] of Object.entries(bundle.config.rooms)){
    const choices=daytimeChoices(bundle,segment.id,room);
    if(!choices.length||(!showAll&&!choices.some(c=>c.enabled||c.choice!=='inherit')))continue;
    const parts=[label[lang]];
    for(const {role,enabled} of choices){
      active||=enabled;
      parts.push(t('bedroom_daytime_'+role)+' — '+t(enabled?'bedroom_daytime_all':'bedroom_daytime_usual'));
      if(role==='hvac'&&enabled&&daytimeAcExcluded(bundle,room))parts.push(t('bedroom_daytime_no_ac'));
    }
    lines.push(parts.join(' · '));
  }
  if(active){
    const times=daytimeHomeWindows(bundle.plan,segment).map(({start,end})=>format(start)+' — '+format(end));
    lines.unshift(times.length?t('bedroom_daytime')+' · '+times.join(', '):t('bedroom_daytime_no_home'));
  }
  return lines;
}

export function nextId(prefix,items){
  let i=1;const used=new Set(items.map(v=>v.id));while(used.has(`${prefix}_${i}`))i++;
  return `${prefix}_${i}`;
}

export function zonedParts(instant,zone){
  const parts=new Intl.DateTimeFormat('en-CA',{timeZone:zone,year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'}).formatToParts(new Date(instant));
  return Object.fromEntries(parts.filter(v=>v.type!=='literal').map(v=>[v.type,v.value]));
}
export function zonedISO(instant,zone){
  const p=zonedParts(instant,zone),ms=+new Date(instant);
  const local=Date.UTC(+p.year,+p.month-1,+p.day,+p.hour,+p.minute,+p.second);
  const offset=Math.round((local-ms)/60000),sign=offset<0?'-':'+';
  const abs=Math.abs(offset);
  return `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}:${p.second}${sign}${String(Math.floor(abs/60)).padStart(2,'0')}:${String(abs%60).padStart(2,'0')}`;
}
export function resolveWindowTime(value,segment,zone){
  if(value.at)return zonedISO(value.at,zone);
  if(!['candle_lighting','sunrise','end'].includes(value.anchor))throw new Error('invalid_time');
  return zonedISO(+new Date(segment[value.anchor])+value.offset_minutes*60000,zone);
}
export function dayBounds(plan,segment){
  return {start:plan.snapshot.segments[0].id===segment.id?plan.snapshot.preparation_start:segment.start,end:segment.end};
}
export function dayHomeState(plan,segment){
  const bounds=dayBounds(plan,segment),start=+new Date(bounds.start),end=+new Date(bounds.end);
  let cursor=start;const states=new Set();
  for(const item of plan.availability){
    const a=Math.max(start,+new Date(item.start)),b=Math.min(end,+new Date(item.end));
    if(a>=b)continue;if(a!==cursor)return 'custom';cursor=b;states.add(item.state);
  }
  return cursor===end&&states.size===1?[...states][0]:'custom';
}
export function setDayHome(bundle,segmentId,state){
  const next=structuredClone(bundle),plan=next.plan,segment=plan.snapshot.segments.find(v=>v.id===segmentId);
  const bounds=dayBounds(plan,segment),start=+new Date(bounds.start),end=+new Date(bounds.end),items=[];
  for(const item of plan.availability){
    const a=+new Date(item.start),b=+new Date(item.end);
    if(b<=start||a>=end){items.push({...item});continue;}
    if(a<start)items.push({...item,end:bounds.start});
    if(b>end)items.push({...item,start:bounds.end});
  }
  items.push({id:'replacement',...bounds,state});items.sort((a,b)=>new Date(a.start)-new Date(b.start));
  plan.availability=items.map((v,i)=>({...v,id:`availability_${i+1}`}));
  for(const meal of plan.meals.filter(m=>m.segment===segmentId)){
    if(state==='away')meal.choice=meal.kind==='afternoon'?'none':'away';
    else if(state==='home'&&dayHomeState(bundle.plan,segment)==='away'&&meal.choice==='away')meal.choice='unset';
  }
  return next;
}
// Explicit household selections imply the simple day-level home default. Preserve
// advanced partial-day availability for deliberate review rather than erasing it.
export function markDayHomeFromUse(bundle,segmentId){
 const segment=bundle.plan.snapshot.segments.find(s=>s.id===segmentId);
 return dayHomeState(bundle.plan,segment)==='custom'?bundle:setDayHome(bundle,segmentId,'home');
}
export function setMealChoice(bundle,mealId,choice){
 const next=structuredClone(bundle),meal=next.plan.meals.find(m=>m.id===mealId);
 if(!meal)throw new Error('invalid_mapping');
 meal.choice=choice;
 return ['family','hosting'].includes(choice)?markDayHomeFromUse(next,meal.segment):next;
}
export function setRoomChoice(bundle,segmentId,room,purpose,profileId){
  const next=structuredClone(bundle),plan=next.plan,segment=plan.snapshot.segments.find(v=>v.id===segmentId);
  const matches=plan.room_uses.filter(v=>v.segment===segmentId&&v.room===room&&v.purpose===purpose);
  if(matches.length>1)throw new Error('custom_room');
  const existing=matches[0];plan.room_uses=plan.room_uses.filter(v=>!matches.includes(v));
  if(profileId==='off')return next;
  const profile=next.config.profiles[profileId];
  if(profileId!=='existing'&&(!profile||profile.room!==room||profile.purpose!==purpose))throw new Error('invalid_mapping');
  let window=existing?{start:existing.start,end:existing.end}:{start:segment.start,end:segment.end};
  const oldProfile=existing&&next.config.profiles[existing.profile];
  const oldDefault=oldProfile?.window&&Object.fromEntries(['start','end'].map(k=>[k,resolveWindowTime(oldProfile.window[k],segment,plan.snapshot.timezone)]));
  if(profile?.window&&(!existing||(oldDefault&&existing.start===oldDefault.start&&existing.end===oldDefault.end))){
    window=Object.fromEntries(['start','end'].map(k=>[k,resolveWindowTime(profile.window[k],segment,plan.snapshot.timezone)]));
  }
  plan.room_uses.push({id:existing?.id??nextId('use',plan.room_uses),room,purpose,segment:segmentId,
    control:profileId==='existing'?'existing':'planner',profile:profileId==='existing'?null:profileId,...window,
    ...(existing?.finish&&profileId!=='existing'?{finish:existing.finish}:{}),
    ...(existing?.sleep_fan_overrides&&profileId!=='existing'?{sleep_fan_overrides:existing.sleep_fan_overrides}:{}),
    ...(existing?.sleep_fans&&profileId!=='existing'?{sleep_fans:existing.sleep_fans}:{}),
    ...(existing?.hvac_end&&profileId!=='existing'?{hvac_end:existing.hvac_end}:{})});
  return markDayHomeFromUse(next,segmentId);
}
function wallDate(iso,zone){const p=zonedParts(iso,zone);return Date.UTC(+p.year,+p.month-1,+p.day);}
export function localDateTimeValue(iso,zone){
  const p=zonedParts(iso,zone);return `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}:${p.second}`;
}
export function localDateTimeCandidates(value,zone){
  if(!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?$/.test(value))return [];
  const desired=value.length===16?value+':00':value,wall=+new Date(desired+'Z'),matches=[];
  if(!Number.isFinite(wall))return [];
  for(let offset=-14*60;offset<=14*60;offset+=15){
    const candidate=wall-offset*60000;
    if(localDateTimeValue(candidate,zone)===desired)matches.push(zonedISO(candidate,zone));
  }
  return matches.sort((a,b)=>new Date(a)-new Date(b));
}
export function shiftWallDays(iso,days,zone){
  const p=zonedParts(iso,zone),wall=Date.UTC(+p.year,+p.month-1,+p.day+days,+p.hour,+p.minute,+p.second);
  const matches=localDateTimeCandidates(new Date(wall).toISOString().slice(0,19),zone);
  if(matches.length!==1)throw new Error('copy_time');return matches[0];
}
export function copyPreviousDay(bundle,targetId){
  let next=structuredClone(bundle),plan=next.plan,index=plan.snapshot.segments.findIndex(v=>v.id===targetId);
  if(index<=0)throw new Error('invalid_mapping');
  const source=plan.snapshot.segments[index-1],target=plan.snapshot.segments[index],zone=plan.snapshot.timezone;
  const state=dayHomeState(plan,source);if(state==='custom')throw new Error('copy_custom');
  replaceDaytimeChoices(plan,targetId,plan.daytime_overrides?.[source.id]);
  const days=(wallDate(target.start,zone)-wallDate(source.start,zone))/86400000;
  for(const field of ['room_uses','meals',...('naps' in plan?['naps']:[])]){
    const sourceItems=plan[field].filter(v=>v.segment===source.id);
    plan[field]=plan[field].filter(v=>v.segment!==targetId);
    for(const item of sourceItems){
      const copy={...item,id:nextId(field==='meals'?'meal':field==='naps'?'nap':'use',plan[field]),segment:targetId,
        start:shiftWallDays(item.start,days,zone),end:shiftWallDays(item.end,days,zone)};
      if(item.sleep_fan_overrides)copy.sleep_fan_overrides={...item.sleep_fan_overrides};
      if(item.sleep_fans)copy.sleep_fans=[...item.sleep_fans];
      if(item.hvac_end)copy.hvac_end=shiftWallDays(item.hvac_end,days,zone);
      if(copy.kind==='afternoon'&&target.kind!=='shabbat')continue;
      if(new Date(copy.start)<new Date(plan.snapshot.preparation_start)||new Date(copy.end)>new Date(plan.snapshot.end))throw new Error('copy_bounds');
      plan[field].push(copy);
    }
  }
  if(plan.flex){
    const f=plan.flex,sourceWindows=f.windows.filter(w=>w.segment===source.id);
    f.windows=f.windows.filter(w=>w.segment!==targetId);
    for(const w of sourceWindows){const copy={...structuredClone(w),id:nextId('activity',f.windows),segment:targetId,start:shiftWallDays(w.start,days,zone),end:shiftWallDays(w.end,days,zone)};
      if(w.meal){const original=bundle.plan.meals.find(m=>m.id===w.meal),targetMeal=plan.meals.find(m=>m.segment===targetId&&m.kind===original?.kind);if(!targetMeal)continue;copy.meal=targetMeal.id;}f.windows.push(copy);}
    f.meals=f.meals.filter(m=>plan.meals.some(x=>x.id===m.id));
    for(const setting of bundle.plan.flex.meals){const original=bundle.plan.meals.find(m=>m.id===setting.id);if(original?.segment!==source.id)continue;const targetMeal=plan.meals.find(m=>m.segment===targetId&&m.kind===original.kind);if(targetMeal){f.meals=f.meals.filter(m=>m.id!==targetMeal.id);f.meals.push({...structuredClone(setting),id:targetMeal.id});}}
  }
  next=setDayHome(next,targetId,state);return next;
}


// Presentation only: never modify the planned action or infer live device state.
export function actionBadge(event){
  const a=event.action,tracked=event.intent==='track_only';
  let key='action_unknown',semantic='neutral';
  if(['state','hvac_power'].includes(a.type)&&['on','off'].includes(a.state)){key=a.state;semantic=a.state;}
  else if(a.type==='hvac'&&['heat','cool','off'].includes(a.mode)){key='mode_'+a.mode;semantic=a.mode;}
  return {key,className:'state '+(tracked?'tracked':semantic),preserve:a.type==='hvac_power',tracked};
}

export function restDefaults(profile){return profile?.rest_defaults??{nap_after_sunrise:480,nap_duration:120,lead_minutes:DEFAULT_HVAC_LEAD_MINUTES,late_wake_after_sunrise:240};}
export function restClockTime(segment,clock,zone){
 const date=localDateTimeValue(segment.sunrise,zone).slice(0,10);const values=localDateTimeCandidates(date+'T'+clock,zone);
 if(values.length!==1)throw new Error('invalid_time');return values[0];
}
export function lateWakeTime(profile,segment,zone){const d=restDefaults(profile);return d.wake_mode==='clock'?restClockTime(segment,d.wake_time,zone):zonedISO(+new Date(segment.sunrise)+d.late_wake_after_sunrise*60000,zone);}
export function addNap(bundle,segmentId,room){
 const next=structuredClone(bundle),seg=next.plan.snapshot.segments.find(v=>v.id===segmentId),profiles=availableProfiles(next.config,room,'sleeping');
 if(!profiles.length)throw new Error('invalid_mapping');
 const [id,profile]=profiles.find(([,p])=>p.label.en==='Standard')??profiles[0],d=restDefaults(profile),zone=next.plan.snapshot.timezone;
 const start=d.nap_start_mode==='clock'?+new Date(restClockTime(seg,d.nap_start_time,zone)):+new Date(seg.sunrise)+d.nap_after_sunrise*60000;
 let end=d.nap_end_mode==='period_end'?+new Date(seg.end):d.nap_end_mode==='clock'?+new Date(restClockTime(seg,d.nap_end_time,zone)):start+d.nap_duration*60000;
 if(!d.nap_end_mode||d.nap_end_mode==='duration')end=Math.min(end,+new Date(seg.end));
 if(!(start<end&&start>=+new Date(seg.start)&&end<=+new Date(seg.end)))throw new Error('invalid_time');
 const naps=next.plan.naps??=[];naps.push({id:nextId('nap',naps),room,profile:id,segment:segmentId,start:zonedISO(start,zone),end:zonedISO(end,zone),lead_minutes:d.lead_minutes,bathroom_targets:[]});return markDayHomeFromUse(next,segmentId);
}
export function napBathroomTargets(config,nap){
 const profile=config.profiles[nap.profile];
 return [...new Set(profile.groups.flatMap(g=>config.groups[g].rules.filter(r=>r.release&&r.action.type==='state'&&r.action.state==='on').flatMap(r=>r.targets)))].filter(id=>config.loads[id].display?.room&&config.loads[id].display.room!==nap.room);
}
export function afternoonActivity(bundle,segmentId){
 const next=structuredClone(bundle),seg=next.plan.snapshot.segments.find(v=>v.id===segmentId);
 if(seg.kind!=='shabbat'||next.plan.meals.some(m=>m.segment===segmentId&&m.kind==='afternoon'))return next;
 const final=seg.id===next.plan.snapshot.segments.at(-1).id,zone=next.plan.snapshot.timezone;
 next.plan.meals.push({id:nextId('afternoon',next.plan.meals),segment:segmentId,kind:'afternoon',choice:'none',start:final?zonedISO(+new Date(seg.end)-150*60000,zone):'',end:final?seg.end:'',groups:[...new Set(next.plan.meals.filter(m=>m.segment===segmentId&&m.kind==='daytime').flatMap(m=>m.groups))]});return next;
}

export function normalizeAwayMeals(bundle){
 const next=structuredClone(bundle);
 for(const segment of next.plan.snapshot?.segments??[])if(dayHomeState(next.plan,segment)==='away')
  for(const meal of next.plan.meals.filter(m=>m.segment===segment.id&&m.choice==='unset'))meal.choice=meal.kind==='afternoon'?'none':'away';
 return next;
}
