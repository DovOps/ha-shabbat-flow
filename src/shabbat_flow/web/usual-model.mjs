import {validFinishes,setFinish} from './finish.mjs';
// An undated set of suggestions. Only application to a fresh House workspace
// may turn those choices into ordinary dated room uses and meal decisions.
import {overnightProfiles} from './household-model.mjs';
import {
  addNap, availableProfiles, daytimeChoices, dayHomeState, resolveWindowTime,
  setDayHome, setDaytimeChoice, setMealChoice, setRoomChoice,
} from './period-model.mjs';

const slots = ['evening','daytime'];
const meals = ['family','hosting','away','none'];
const roles = ['hvac','fans'];
const roomId = /^room_[0-9a-f]{20}$/;
const record = value => value !== null && typeof value === 'object' && !Array.isArray(value) &&
  [Object.prototype,null].includes(Object.getPrototypeOf(value));
const exact = (obj,keys) => record(obj) && Object.keys(obj).length === keys.length &&
  keys.every(key=>Object.hasOwn(obj,key));

export function blankRoom(){
  return {overnight:'inherit',nap:false,hvac:'inherit',fans:'inherit'};
}

export function canUseUsual(bundle){
  const segments = bundle?.plan?.snapshot?.segments;
  if(!Array.isArray(segments) || segments.length !== 1 || segments[0]?.kind !== 'shabbat')return false;
  const timeZone=bundle.plan.snapshot.timezone;
  if(!timeZone)return false;
  try{new Intl.DateTimeFormat('en',{timeZone});return true;}catch{return false;}
}

// Generated profiles use the same canonical English keys as addNap, even
// when rendering in Hebrew. Never persist a label, a profile ID or an offset.
export function nightProfile(config,room,choice){
  if(!overnightProfiles.includes(choice))return null;
  const matches = availableProfiles(config,room,'sleeping')
    .filter(([,p])=>p.label?.en === choice[0].toUpperCase()+choice.slice(1));
  return matches.length === 1 ? matches[0][0] : null;
}

export function nightChoice(config,use){
  if(use?.purpose !== 'sleeping' || use.control !== 'planner' || !use.profile)return null;
  return overnightProfiles.find(key=>nightProfile(config,use.room,key) === use.profile) ?? null;
}

function ordinaryNight(bundle,use){
  const profile = bundle.config.profiles[use.profile];
  const {snapshot} = bundle.plan;
  const segment = snapshot.segments[0];
  return use.segment === segment.id && !use.hvac_end &&
    ['start','end'].every(key=>profile?.window?.[key] &&
      use[key] === resolveWindowTime(profile.window[key],segment,snapshot.timezone));
}

function fail(code){
  throw Object.assign(new Error(code),{code});
}

function checkPattern(pattern){
  if(!exact(pattern,['schema_version','home','meals','rooms',...(pattern&&Object.hasOwn(pattern,'dinner')?['dinner']:[])]) ||
     (Object.hasOwn(pattern,'dinner')&&!validFinishes(pattern.dinner)) || pattern.schema_version !== 1 ||
     pattern.home !== 'home' || !exact(pattern.meals,slots) ||
     slots.some(key=>!meals.includes(pattern.meals[key])) ||
     !record(pattern.rooms) || Object.keys(pattern.rooms).length > 40)fail('usual_invalid');
  for(const [id,room] of Object.entries(pattern.rooms)){
    if(!roomId.test(id) || !exact(room,Object.keys(blankRoom())) || typeof room.nap !== 'boolean' ||
       !['inherit','off',...overnightProfiles].includes(room.overnight) ||
       roles.some(role=>!['inherit','all','usual'].includes(room[role])))fail('usual_invalid');
  }
}

// Reject already edited plans. Only the caller that requested a new workspace
// knows its provenance. A resumed draft must never be passed here.
function checkFresh(bundle){
  const {config,plan} = bundle, segment = plan.snapshot.segments[0];
  if(!exact(bundle,['config','plan']) || config?.schema_version !== 2 || plan.schema_version !== 2 ||
     !record(config.rooms) || !record(config.profiles) || !record(config.loads) ||
     !Array.isArray(plan.availability) || plan.availability.length !== 1 ||
     plan.availability[0].state !== 'unset' || plan.availability[0].start !== plan.snapshot.preparation_start ||
     plan.availability[0].end !== plan.snapshot.end || plan.flex || plan.temporary_usage?.length ||
     plan.naps?.length || plan.groups?.length || Object.keys(plan.daytime_overrides ?? {}).length ||
     !Array.isArray(plan.room_uses) || !Array.isArray(plan.meals) || plan.meals.length !== 2 ||
     !slots.every(kind=>plan.meals.some(m=>m.kind === kind && m.choice === 'unset' && m.segment === segment.id)) ||
     plan.meals[0].id === plan.meals[1].id)fail('usual_not_fresh');
  const seen = new Set();
  for(const use of plan.room_uses){
    if(!nightChoice(config,use) || !Object.hasOwn(config.rooms,use.room))fail('usual_stale');
    if(seen.has(use.room) || !ordinaryNight(bundle,use) || use.sleep_fans || use.sleep_fan_overrides)
      fail('usual_not_fresh');
    seen.add(use.room);
  }
}

function checkRoom(bundle,id,choice){
  const {config,plan} = bundle;
  if(!Object.hasOwn(config.rooms,id) || !availableProfiles(config,id,'sleeping').length)fail('usual_stale');
  for(const role of roles){
    if(choice[role] === 'inherit')continue;
    const supported = daytimeChoices(bundle,plan.snapshot.segments[0].id,id).some(c=>c.role === role);
    const mapped = Object.values(config.loads).some(load=>load.owner === 'planner' && (role === 'fans'
      ? load.kind === 'binary' && load.display?.role === 'fan' && load.display.room === id
      : ['hvac','hvac_power'].includes(load.kind) && (load.climate_rooms ?? [load.display?.room]).includes(id)));
    if(!supported || !mapped)fail('usual_stale');
  }
  for(const name of [choice.overnight,...(choice.nap ? ['standard'] : [])]){
    if(name === 'inherit' || name === 'off')continue;
    const pid = nightProfile(config,id,name);
    const window = pid && config.profiles[pid].window;
    if(window?.start?.anchor !== 'candle_lighting' || window.end?.anchor !== 'sunrise' ||
       !Number.isInteger(window.start.offset_minutes) || !Number.isInteger(window.end.offset_minutes))
      fail('usual_stale');
  }
}

export function applyUsual(fresh,pattern){
  if(!canUseUsual(fresh))fail('usual_period');
  checkPattern(pattern);
  const sid = fresh.plan.snapshot.segments[0].id;
  try {
    checkFresh(fresh);
    const ids = Object.keys(pattern.rooms).sort();
    for(const id of ids)checkRoom(fresh,id,pattern.rooms[id]);
    let next = setDayHome(fresh,sid,'home');
    for(const meal of fresh.plan.meals)next = setMealChoice(next,meal.id,pattern.meals[meal.kind]);
    if(pattern.dinner){
      const dinner=next.plan.meals.find(m=>m.kind==='evening');
      for(const [choice,rule] of Object.entries(pattern.dinner))setFinish(next.plan,dinner.id,choice,rule);
    }
    for(const id of ids){
      const room = pattern.rooms[id];
      if(room.overnight !== 'inherit'){
        const profile = room.overnight === 'off' ? 'off' : nightProfile(fresh.config,id,room.overnight);
        next = setRoomChoice(next,sid,id,'sleeping',profile);
      }
      if(room.nap)next = addNap(next,sid,id);
      for(const role of roles){
        if(room[role] !== 'inherit')next = setDaytimeChoice(next,sid,id,role,room[role]);
      }
    }
    return next;
  } catch(error) {
    if(error.code === 'usual_not_fresh')throw error;
    // This includes incompatible local times (a skipped or repeated clock hour).
    fail('usual_stale');
  }
}

// Suggestions still need review. In particular, 'unset' is an editor value
// only. The model and HA both reject it when applying or saving a pattern.
export function captureUsual(bundle,base){
  if(!canUseUsual(bundle))fail('usual_period');
  const {config,plan} = bundle, segment = plan.snapshot.segments[0];
  const pattern = {schema_version:1,home:'home',meals:{},rooms:{}};
  const notes = new Set();
  if(dayHomeState(plan,segment) !== 'home')notes.add('home');
  for(const kind of slots){
    const matches = plan.meals.filter(m=>m.kind === kind && m.segment === segment.id);
    const meal = matches.length === 1 ? matches[0] : null;
    const original = base?.plan.meals.find(m=>m.kind === kind);
    pattern.meals[kind] = meals.includes(meal?.choice) ? meal.choice : 'unset';
    if(pattern.meals[kind] === 'unset' || (original && (original.start !== meal.start || original.end !== meal.end)))
      notes.add('meals');
  }
  if(plan.meals.length !== 2)notes.add('meals');
  if(plan.groups?.length || plan.temporary_usage?.length || plan.flex ||
     plan.room_uses.some(use=>use.purpose !== 'sleeping') ||
     (base && JSON.stringify(config) !== JSON.stringify(base.config)) ||
     Object.values(config.loads).some(load=>load.thermal_preset))notes.add('advanced');
  if([...plan.room_uses,...(plan.naps ?? [])].some(use=>use.sleep_fans || use.sleep_fan_overrides))notes.add('fans');

  for(const room of Object.keys(config.rooms)){
    if(!roomId.test(room) || !availableProfiles(config,room,'sleeping').length)continue;
    const choice = blankRoom();
    const overnight = use=>use.room === room && use.purpose === 'sleeping';
    const original = base?.plan.room_uses.find(overnight);
    const uses = plan.room_uses.filter(overnight);
    if(uses.length === 0){
      // Absence is only known to be an explicit removal against the House seed.
      if(original)choice.overnight = 'off';
    } else {
      const name = uses.length === 1 && nightChoice(config,uses[0]);
      if(!name || !ordinaryNight(bundle,uses[0]))notes.add('sleep');
      if(name && (!original || nightChoice(base.config,original) !== name))choice.overnight = name;
    }
    const naps = (plan.naps ?? []).filter(n=>n.room === room);
    if(naps.length === 1){
      choice.nap = true;
      const nap = naps[0];
      try {
        const ordinary = addNap(bundle,segment.id,room).plan.naps.at(-1);
        if(nap.bathroom_targets?.length ||
           ['start','end','profile','lead_minutes'].some(key=>nap[key] !== ordinary[key]))notes.add('nap');
      } catch { notes.add('nap'); }
    } else if(naps.length)notes.add('nap');
    for(const {role,choice:value} of daytimeChoices(bundle,segment.id,room))choice[role] = value;
    if(choice.nap || choice.overnight !== 'inherit' || roles.some(role=>choice[role] !== 'inherit'))
      pattern.rooms[room] = choice;
  }
  return {pattern,notes:[...notes]};
}
