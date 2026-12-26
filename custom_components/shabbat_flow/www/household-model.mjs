// Label filters only guide explicit selection; they never assign schedule targets.
export const labelRoles=['bathroom','main_lights','night_lights','bedroom','common_area','bathroom_area','hallway_area','fans'];
export const emptyLabelFilters=()=>Object.fromEntries(labelRoles.map(role=>[role,null]));
export const entityMatchesLabel=(entity,id)=>!id||[...(entity.labels??[]),...(entity.device_labels??[])].includes(id);
export function roleCandidates(inventory,room,area,role,filters,{allRoom=false,allAreas=false}={}){
 const selected=room.roles[role]??[];
 const label=role==='hvac'?null:role==='main_lights'&&isBathroom(room)?(filters.bathroom??filters.main_lights):filters[role];
 return inventory.entities.filter(e=>(role==='hvac'?e.domain==='climate':(role==='fans'?['fan','switch']:['light','switch']).includes(e.domain))&&
  (selected.includes(e.id)||((allAreas||e.area_id===area)&&(allRoom||entityMatchesLabel(e,label)))));
}
export function bathroomCandidates(inventory,area,linked,filters,all=false){
 const eligible=new Set(inventory.entities.filter(e=>['light','switch'].includes(e.domain)&&entityMatchesLabel(e,filters.bathroom)).map(e=>e.area_id));
 return inventory.areas.filter(a=>a.id!==area&&!linked.includes(a.id)&&(all||!filters.bathroom||eligible.has(a.id)));
}
export function suggestedPurposes(area,filters){
 return [['bedroom','sleeping']].filter(([role])=>filters[role]&&(area.labels??[]).includes(filters[role])).map(([,purpose])=>purpose);
}
export function filteredAreas(areas,rooms,filters,kind){
 if(kind==='all')return areas;
 return areas.filter(a=>rooms[a.id]?.enabled||(filters[kind]&&(a.labels??[]).includes(filters[kind])));
}

export function phases(r){const hall=r.setup?.area_type==='hallway'&&r.roles.night_lights.length&&!r.setup?.home&&!r.setup?.lighting?.night_enabled;return {night_main_off:false,constant_main:false,morning_end:null,night_release:'planner',evening_hvac:null,daytime_hvac:null,recreation_hvac:true,...(r.setup?.phases??{night:hall?'home':r.purposes.includes('recreation')&&r.roles.night_lights.length?'after_use':'none',night_start:hall?0:360,night_end:hall?0:-60,morning:false,morning_start:120,evening_main:false,evening_meal:false,daytime_meal:false})};}
export const mealHvac=(r,kind)=>phases(r)[kind+'_hvac']??phases(r)[kind+'_meal'];
export function roomProblems(r,rooms){
 const s=r.setup??{service:!r.purposes.length};const draft=rooms,errors=[];
  const phase=phases(r);
  if((phase.night!=='none'&&!r.roles.night_lights.length)||((phase.morning||phase.evening_main||phase.constant_main)&&!r.roles.main_lights.length))errors.push('phase_needs_lights');
  if(phase.night_release==='existing'&&!['home','entertaining'].includes(phase.night))errors.push('phase_external_mode');
  if(phase.constant_main&&(phase.morning||phase.evening_main||r.purposes.includes('sleeping')||s.lighting?.night_enabled))errors.push('phase_constant_conflict');
  if(phase.morning&&phase.morning_end!==null&&phase.morning_end<=phase.morning_start)errors.push('phase_morning_bounds');
  if(phase.night==='after_use'&&!r.purposes.includes('recreation')&&!phase.evening_meal)errors.push('phase_needs_recreation');
  if((phase.night!=='none'||phase.morning)&&s.lighting?.night_enabled)errors.push('phase_bathroom_conflict');
  if(!r.roles.main_lights.length&&!r.roles.night_lights.length&&!((r.roles.hvac.length||r.climate_source)&&r.hvac.mode!=='none')&&!(r.roles.fans??[]).length&&!r.shared_areas.length)errors.push('needs_roles');
  if(r.hvac.mode!=='none'&&!r.roles.hvac.length&&!r.climate_source)errors.push('needs_hvac_device');
  if(r.hvac.mode!=='none'&&!r.purposes.length&&!mealHvac(r,'evening')&&!mealHvac(r,'daytime'))errors.push('needs_hvac_use');
  if(s.lighting?.night_enabled&&(!r.roles.main_lights.length||!r.roles.night_lights.length))errors.push('bathroom_night_needs_lights');
  if(r.hvac.mode==='profile')errors.push('hvac_profile_required');
  if(!r.purposes.length&&!s.service)errors.push('needs_purpose');
  if(isBathroom(r)&&!r.roles.main_lights.length&&!r.roles.night_lights.length)errors.push('needs_roles');
  if(r.shared_areas.some(a=>!draft[a]?.enabled||draft[a].setup?.status!=='ready'))errors.push('missing_shared');
 if(r.climate_source&&(!rooms[r.climate_source]?.enabled||rooms[r.climate_source]?.climate_source||!rooms[r.climate_source]?.roles.hvac.length||r.roles.hvac.length))errors.push('climate_zone_invalid');
 if(r.hvac.mode==='temperature'&&r.hvac.thermal){const p=r.hvac.thermal;if(!(p.start_delta>p.stop_delta&&p.stop_delta>=0)||['minimum_on','minimum_off'].some(k=>!Number.isInteger(p[k])||p[k]<1||p[k]>60))errors.push('climate_policy_invalid');}
 return [...new Set(errors)];
}

export const areaType=r=>r.setup?.area_type??(r.setup?.service?'legacy':'room');
export const isBathroom=r=>['bathroom','legacy'].includes(areaType(r));
export function classifyRoom(room,kind){
 const result=structuredClone(room),s=result.setup;
 s.area_type=kind;s.service=kind!=='room';if(!s.service)s.home=false;
 if(['common','room','hallway'].includes(kind)&&s.lighting?.night_enabled){
  const p=phases(result);
  if(p.night==='none'&&!p.morning)s.phases={...p,night:'home',night_start:s.lighting.night_after_candles,night_end:s.lighting.morning_after_sunrise,morning:true,morning_start:s.lighting.morning_after_sunrise,evening_main:true};
  s.lighting.night_enabled=false;
 }
 return result;
}

export function suggestedAreaTypes(area,filters){
 return [['bedroom','room'],['common_area','common'],['bathroom_area','bathroom'],['hallway_area','hallway']].filter(([role])=>filters[role]&&(area.labels??[]).includes(filters[role])).map(([,kind])=>kind);
}

// Missing inventory entries still retain their saved room role references.
export function plannerIssueDetails(issues,inventory,rooms){
 return issues.map(issue=>{
  const entity=inventory.entities.find(e=>e.id===issue.id||e.entity_id===issue.id);
  const id=entity?.id??issue.id;
  const areas=Object.entries(rooms).filter(([aid,r])=>aid===id||r.shared_areas?.includes(id)||Object.values(r.roles??{}).some(ids=>ids.includes(id))).map(([aid])=>({id:aid,name:inventory.areas.find(a=>a.id===aid)?.name??aid}));
  return {...issue,name:entity?.name??entity?.entity_id??issue.id,entity_id:entity?.entity_id??issue.id,areas};
 });
}

export function setSleepFanDefault(room,id,mode){
 const preferences={...room.setup.sleep_fan_defaults};
 if(mode==='none')delete preferences[id];
 else preferences[id]=mode;
 if(Object.keys(preferences).length)room.setup.sleep_fan_defaults=preferences;
 else delete room.setup.sleep_fan_defaults;
}

export function roomDaytimeRoles(room){
 if(!room.purposes?.includes('sleeping'))return [];
 return ['hvac','fans'].filter(role=>room.roles[role]?.length||
  (role==='hvac'&&room.climate_source&&room.hvac.mode!=='none'));
}

export function setRoomDaytime(room,role,enabled){
 const prefs={...room.setup.daytime_defaults};
 if(enabled&&roomDaytimeRoles(room).includes(role))prefs[role]=true;
 else delete prefs[role];
 if(Object.keys(prefs).length)room.setup.daytime_defaults=prefs;
 else delete room.setup.daytime_defaults;
}

export const overnightProfiles=Object.freeze(['early','standard','late']);
export function setShabbatOvernight(room,profile){
 if(!room.purposes.includes('sleeping')||profile==='')delete room.setup.shabbat_overnight;
 else if(overnightProfiles.includes(profile))room.setup.shabbat_overnight=profile;
 else throw Error('invalid_mapping');
}

export function setRoomPurpose(room,purpose,enabled){
 room.purposes=enabled?[...room.purposes,purpose]:room.purposes.filter(p=>p!==purpose);
 if(purpose==='sleeping'&&!enabled){
  delete room.setup.sleep_fan_defaults;
  delete room.setup.daytime_defaults;
  delete room.setup.shabbat_overnight;
 }
}

export function setClimateSource(room,source){
 if(source){room.climate_source=source;room.hvac.mode='preserve';}
 else{
  delete room.climate_source;
  room.hvac.mode='none';
  if(!room.roles.hvac.length)setRoomDaytime(room,'hvac',false);
 }
}

export function setLinkedClimateMode(room,mode){
 room.hvac.mode=mode;
 if(mode==='none')setRoomDaytime(room,'hvac',false);
}

export function setRoomRole(room,role,id,enabled){
 const selected=room.roles[role]??[];
 room.roles[role]=enabled?[...selected,id]:selected.filter(k=>k!==id);
 if(role==='fans'&&!enabled)setSleepFanDefault(room,id,'none');
 if(!enabled&&Object.hasOwn(room.setup?.daytime_defaults??{},role)&&!roomDaytimeRoles(room).includes(role))
  setRoomDaytime(room,role,false);
}
