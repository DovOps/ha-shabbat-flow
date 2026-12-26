import {climateSettingsWords,renderApplyClimateSettings} from './climate-settings.mjs';
import {resolvePlatform,renderPlatforms} from './outdoor-climate.mjs';
import {climateWords,thermalDefaults,thermalSummary,convertThresholdUnit} from './climate-ui.mjs';
export const weeklyClimateWords={
 en:{title:'A/C behavior for this plan',help:'Applies to this whole weekly plan, across all days. House setup and existing armed schedules stay unchanged. Choose when to run each unit separately, including all-day windows. On by schedule skips the temperature check.',behavior:'A/C behavior',scheduled:'On by schedule',power:'A/C power · whole plan',powerHelp:'Power turns on at the scheduled start without a temperature check. The unit keeps its thermostat settings. Shared system rules and the plan’s final shutoff setting still apply.',unchanged:'Leave unchanged',temperature:'Temperature-triggered',profile:'Fixed settings from this draft',shared:'Shared A/C — one behavior for these rooms',none:'No A/C is mapped in this draft.',no_times:'No timing rules in this draft. Select a room use or add an A/C activity window to schedule it.',activity_only:'This A/C still uses only the activity windows selected under optional activities.',sensor:'Temperature source: this A/C’s own thermostat reading.',changed:'Preview again to review the updated behavior.'},
 he:{title:'התנהגות המזגן בתוכנית זו',help:'חל על כל התוכנית השבועית, בכל הימים. הגדרות הבית ותוכניות שכבר נדרכו אינן משתנות. קבעו בנפרד מתי כל מזגן יפעל, כולל חלונות לכל שעות היום. הפעלה לפי לוח זמנים מדלגת על בדיקת הטמפרטורה.',behavior:'התנהגות המזגן',scheduled:'הפעלה לפי לוח זמנים',power:'הפעלת מזגן · כל התוכנית',powerHelp:'המזגן נדלק בתחילת החלון המתוכנן ללא בדיקת טמפרטורה. הגדרות התרמוסטט נשמרות. כללי המערכת המשותפת והגדרת הכיבוי בסוף התוכנית עדיין חלים.',unchanged:'ללא שינוי',temperature:'הפעלה לפי טמפרטורה',profile:'הגדרות קבועות מהטיוטה',shared:'מזגן משותף — התנהגות אחת לחדרים אלה',none:'לא משויך מזגן בטיוטה זו.',no_times:'אין כללי תזמון בטיוטה. בחרו שימוש בחדר או הוסיפו חלון פעילות למזגן כדי לתזמן אותו.',activity_only:'מזגן זה עדיין משתמש רק בחלונות הפעילות שנבחרו בפעילויות לבחירה.',sensor:'מקור הטמפרטורה: קריאת התרמוסטט של מזגן זה.',changed:'הציגו שוב תצוגה מקדימה לבדיקת ההתנהגות המעודכנת.'}
};
export function weeklyClimateZones(bundle){
 const zones=new Map();
 for(const [id,load] of Object.entries(bundle.config.loads)){
  if(!['hvac','hvac_power'].includes(load.kind))continue;
  if(!zones.has(load.physical_id))zones.set(load.physical_id,{physical:load.physical_id,load,ids:[],rooms:new Set(),hasRules:false});
  const z=zones.get(load.physical_id);z.ids.push(id);
  for(const room of load.climate_rooms??(load.display?.room?[load.display.room]:[]))z.rooms.add(room);
  for(const profile of Object.values(bundle.config.profiles))if(profile.groups.some(g=>bundle.config.groups[g]?.rules.some(r=>r.targets.includes(id))))z.rooms.add(profile.room);
  if(Object.values(bundle.config.groups).some(g=>g.rules.some(r=>r.targets.includes(id))))z.hasRules=true;
 }
 return [...zones.values()].map(z=>({...z,rooms:[...z.rooms],mode:z.load.climate_disabled?'unchanged':z.load.thermal?'temperature':z.load.kind==='hvac'?'profile':'scheduled'}));
}
export function setWeeklyClimate(bundle,physical,mode,policy){
 if(!['scheduled','unchanged','temperature'].includes(mode))throw Error('climate_policy_invalid');
 const next=structuredClone(bundle),zone=weeklyClimateZones(next).find(z=>z.physical===physical);
 if(!zone)throw Error('invalid_mapping');
 const ids=new Set(zone.ids);
 // Keep ordinary timing and shared-zone demands; convert only this unit's legacy setting actions.
 if(mode!=='unchanged'&&zone.ids.some(id=>next.config.loads[id].kind==='hvac')){
  for(const group of Object.values(next.config.groups)){
   const used=new Set(group.rules.map(r=>r.id));let serial=0;
   group.rules=group.rules.flatMap(rule=>{
    const selected=rule.targets.filter(id=>ids.has(id));if(!selected.length)return [rule];
    const other=rule.targets.filter(id=>!ids.has(id));let id=rule.id;
    if(other.length){do{id='weekly_climate_'+(++serial);}while(used.has(id));used.add(id);}
    const power=a=>a===null?null:{type:'hvac_power',state:a.mode==='off'?'off':'on'};
    const converted={...rule,id,targets:selected,action:power(rule.action),release:power(rule.release)};
    return other.length?[{...rule,targets:other},converted]:[converted];
   });
  }
 }
 for(const id of ids){const load=next.config.loads[id];
  if(mode==='unchanged'){load.climate_disabled=true;continue;}
  delete load.climate_disabled;load.kind='hvac_power';load.capabilities={};
  if(mode==='temperature'){const group=Object.values(next.config.climate_platforms??{}).find(g=>g.members.includes(physical));const direction=group?resolvePlatform(group,next.plan.snapshot).mode:next.config.climate_defaults?.direction??'cool';load.thermal=structuredClone(policy??load.thermal??load.thermal_preset??{...thermalDefaults(),direction});
   delete load.thermal_preset;
  }else if(load.thermal){
   load.thermal_preset=load.thermal;
   delete load.thermal;
  }
 }
 // An explicit weekly behavior replaces an older leave-unchanged selection, but preserves activity-only timing.
 if(next.plan.flex&&mode!=='unchanged')next.plan.flex.overrides=next.plan.flex.overrides.filter(o=>!ids.has(o.load)||o.mode!=='unchanged');
 return next;
}
const behaviorModes=zone=>['scheduled','unchanged','temperature',...(zone.mode==='profile'?['profile']:[])];

export function roomPowerControls({zones,room,node,lang,getBundle,onChange}){
 const words=weeklyClimateWords[lang()],controls=[];
 for(const zone of zones.filter(z=>z.rooms.includes(room))){
  const label=node('label',undefined,'field'),input=node('select');
  input.id='room-power-'+room+'-'+zone.physical;
  label.append(node('span',words.power+' · '+zone.load.label[lang()]),input);
  for(const mode of behaviorModes(zone)){
   const option=node('option',words[mode]);option.value=mode;input.append(option);
  }
  input.value=zone.mode;
  input.onchange=()=>onChange(setWeeklyClimate(getBundle(),zone.physical,input.value),true,input);
  if(zone.rooms.length>1){
   const names=zone.rooms.map(id=>getBundle().config.rooms[id]?.[lang()]??id);
   label.append(node('small',words.shared+' · '+names.join(' + '),'hint'));
  }
  if(zone.mode==='scheduled')label.append(node('small',words.powerHelp,'hint'));
  controls.push(label);
 }
 return controls;
}

export function renderWeeklyClimate({bundle,node,lang,onChange,getBundle=()=>bundle}){
 const locale=lang(),t=k=>weeklyClimateWords[locale][k]??climateWords[locale][k],root=node('section',undefined,'card weekly-climate');
 root.append(node('h2',t('title')),node('p',t('help'),'hint'));
 root.append(renderApplyClimateSettings({node,lang,getBundle,onChange}));
 const zones=weeklyClimateZones(bundle);if(!zones.length){root.append(node('p',t('none')));return root;}
 for(const zone of zones){
  const box=node('fieldset',undefined,'card');const roomNames=zone.rooms.map(r=>bundle.config.rooms[r]?.[locale]??r);
  box.append(node('legend',roomNames.join(' + ')||zone.load.label[locale]),node('p',zone.load.label[locale]));
  if(roomNames.length>1)box.append(node('p',t('shared'),'hint'));
  const choose=(key,value,values,fn)=>{const label=node('label',undefined,'field'),input=node('select');label.append(node('span',t(key)));for(const [v,title] of values){const option=node('option',title);option.value=v;input.append(option);}input.value=value;input.onchange=()=>fn(input.value);label.append(input);return label;};
  box.append(choose('behavior',zone.mode,behaviorModes(zone).map(m=>[m,t(m)]),mode=>onChange(setWeeklyClimate(getBundle(),zone.physical,mode),true)));
  if(zone.mode==='scheduled')box.append(node('p',t('powerHelp'),'hint'));
  if(!zone.hasRules)box.append(node('p',t('no_times'),'hint'));
  if(bundle.plan.flex?.overrides.some(o=>zone.ids.includes(o.load)&&o.mode==='replace'))box.append(node('p',t('activity_only'),'hint'));
  if(zone.mode==='temperature'){
   const system=Object.values(bundle.config.climate_platforms??{}).find(g=>g.members.includes(zone.physical));
   const governed=system?.conflict==='align'?resolvePlatform(system,bundle.plan.snapshot).mode:null;
   let policy=structuredClone(zone.load.thermal);const summary=node('p',thermalSummary(governed?{...policy,direction:governed}:policy,locale));
   const change=(k,v,redraw=false)=>{policy={...policy,[k]:v};summary.textContent=thermalSummary(governed?{...policy,direction:governed}:policy,locale);onChange(setWeeklyClimate(getBundle(),zone.physical,'temperature',policy),redraw);};
   box.append(node('p',t('sensor'),'hint'),governed?node('p',`${climateSettingsWords[locale].effective}: ${climateSettingsWords[locale][governed]} · ${system.name}`):choose('thermal_direction',policy.direction,['cool','heat','auto'].map(v=>[v,t(v==='heat'?'thermal_heat_only':'thermal_'+v)]),v=>change('direction',v)),choose('thermal_target',policy.target_source,['live','frozen'].map(v=>[v,t('thermal_'+v)]),v=>change('target_source',v)),choose('thermal_unit',policy.unit,[['C','°C'],['F','°F']],v=>{policy=convertThresholdUnit(policy,v);onChange(setWeeklyClimate(getBundle(),zone.physical,'temperature',policy),true);}));
   for(const [key,label] of [['start_delta','thermal_start'],['stop_delta','thermal_stop'],['minimum_on','thermal_min_on'],['minimum_off','thermal_min_off']]){
    const field=node('label',undefined,'field'),input=node('input');input.type='number';input.required=true;input.value=policy[key];input.min=key.includes('delta')?'0':'1';input.max=key.includes('delta')?(policy.unit==='C'?'10':'18'):'60';input.step=key.includes('delta')?'any':'1';input.dir='ltr';
    field.append(node('span',t(label)),input);input.oninput=()=>change(key,input.value===''?NaN:Number(input.value));box.append(field);
   }
   box.append(summary,node('p',t('thermal_help'),'hint'));
  }
  root.append(box);
 }
 root.append(renderPlatforms({bundle,zones,node,lang,getBundle,onChange}));
 return root;
}

export function renderWeeklyClimateSummary({bundle,node,lang}){
 const t=k=>weeklyClimateWords[lang()][k],root=node('section');root.append(node('h3',t('title')));
 for(const zone of weeklyClimateZones(bundle))root.append(node('p',`${zone.rooms.map(r=>bundle.config.rooms[r]?.[lang()]??r).join(' + ')||zone.load.label[lang()]} · ${zone.load.label[lang()]}: ${t(zone.mode)}`));
 root.append(renderPlatforms({bundle,zones:weeklyClimateZones(bundle),node,lang,summary:true}));
 return root;
}
