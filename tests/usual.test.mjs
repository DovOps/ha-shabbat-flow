import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import {
  addNap, setDayHome, setDaytimeChoice, setMealChoice, setRoomChoice, setSleepFan,
} from '../src/shabbat_flow/web/period-model.mjs';
import {setWeeklyClimate} from '../src/shabbat_flow/web/weekly-climate.mjs';
import {
  applyUsual, blankRoom, canUseUsual, captureUsual, nightChoice, nightProfile,
} from '../src/shabbat_flow/web/usual-model.mjs';

const first = 'room_'+'a'.repeat(20), second = 'room_'+'b'.repeat(20);
const read = () => JSON.parse(fs.readFileSync(new URL('../examples/period-preview.json',import.meta.url)));
const sid = 'this_week';

function house({later=false, language='en'}={}){
  // Reuse the fictional load and rule catalogs with opaque House room IDs.
  const {config,plan} = read();
  for(const [old,id] of [['room_a',first],['room_b',second]]){
    config.rooms[id] = config.rooms[old];
    delete config.rooms[old];
    for(const profile of Object.values(config.profiles))if(profile.room === old)profile.room = id;
  }
  config.nap_sleep_fans = true;
  config.daytime_defaults = {[first]:{hvac:false,fans:true}};
  config.loads.room_a_hvac.climate_rooms = [first];
  config.loads.desk = {kind:'binary',physical_id:'desk',owner:'planner',capabilities:{},
    label:{en:'Desk',he:'שולחן'},sleep_fan_default:'on',display:{room:first,role:'fan',area_type:'room'}};
  const friday = later ? '2027-01-15T' : '2027-01-08T';
  const saturday = later ? '2027-01-16T' : '2027-01-09T';
  const start = friday+'17:00:00+02:00', end = saturday+'17:00:00+02:00';
  const segment = {id:sid,kind:'shabbat',start,end,
    candle_lighting:friday+(later?'16:50':'16:40')+':00+02:00',
    sunrise:saturday+(later?'06:15':'06:00')+':00+02:00'};
  Object.assign(plan.snapshot,{segments:[segment],start,end,preparation_start:friday+'16:00:00+02:00'});
  plan.language = language;
  plan.availability = [{id:'home_1',start:plan.snapshot.preparation_start,end,state:'unset'}];
  plan.meals = [
    {id:'dinner',segment:sid,kind:'evening',choice:'unset',groups:['meal'],
      start:friday+'19:00:00+02:00',end:friday+'22:00:00+02:00'},
    {id:'lunch',segment:sid,kind:'daytime',choice:'unset',groups:['meal'],
      start:saturday+'12:00:00+02:00',end:saturday+'14:00:00+02:00'},
  ];
  plan.room_uses = [];
  const seed = setRoomChoice({config,plan},sid,second,'sleeping','room_b_standard');
  seed.plan.availability = plan.availability;
  return setWeeklyClimate(seed,'room_a_hvac','temperature');
}

const choices = () => ({
  schema_version:1, home:'home', meals:{evening:'family',daytime:'hosting'},
  rooms:{[first]:{overnight:'early',nap:true,hvac:'all',fans:'usual'},[second]:{...blankRoom(),overnight:'off'}},
});

function compile(bundle){
  const code = "import json,sys;sys.path.insert(0,'src');from shabbat_flow.schedule import compile_schedule;print(json.dumps(compile_schedule(**json.load(sys.stdin))))";
  return JSON.parse(execFileSync('python3',['-B','-c',code],{
    input:JSON.stringify(bundle),cwd:new URL('../',import.meta.url),encoding:'utf8'
  }));
}

test('usual Shabbat gives the same compiler output as manual decisions in either language',()=>{
  for(const language of ['en','he']){
    const fresh = house({language}), pattern = choices();
    const before = structuredClone({fresh,pattern});
    let manual = setDayHome(fresh,sid,'home');
    manual = setMealChoice(manual,'dinner','family');
    manual = setMealChoice(manual,'lunch','hosting');
    manual = setRoomChoice(manual,sid,first,'sleeping','room_a_early');
    manual = addNap(manual,sid,first);
    manual = setDaytimeChoice(manual,sid,first,'hvac','all');
    manual = setDaytimeChoice(manual,sid,first,'fans','usual');
    manual = setRoomChoice(manual,sid,second,'sleeping','off');
    const result = applyUsual(fresh,pattern);
    assert.deepEqual(result,manual);
    const preview = compile(result);
    assert.equal(preview.complete,true);
    assert.deepEqual(preview,compile(manual));
    assert.ok(preview.events.some(e=>e.physical_id === 'desk' && e.reasons.some(r=>r.kind === 'nap')));
    assert.ok(preview.events.some(e=>e.physical_id === 'room_a_hvac' && e.reasons.some(r=>r.kind === 'daytime')));
    assert.deepEqual(captureUsual(result,fresh),{pattern,notes:[]});
    assert.deepEqual({fresh,pattern},before);
    assert.equal(result.plan.language,language);
    assert.equal(nightChoice(fresh.config,result.plan.room_uses[0]),'early');
    assert.equal(nightProfile(fresh.config,first,'early'),'room_a_early');
  }
});

test('usual choices follow fresh calendar anchors, house profiles, rest settings and current devices',()=>{
  const fresh = house(), later = house({later:true});
  const pattern = choices();
  delete pattern.rooms[second];
  const old = applyUsual(fresh,pattern);
  later.config.profiles.room_a_standard.rest_defaults = {
    nap_after_sunrise:420,nap_duration:90,lead_minutes:0,late_wake_after_sunrise:240
  };
  later.config.profiles.new_early = later.config.profiles.room_a_early;
  delete later.config.profiles.room_a_early;
  later.config.loads.desk.physical_id = 'another_fan';
  later.config.loads.desk.sleep_fan_default = 'off';
  later.config.loads.room_a_hvac.thermal.minimum_off = 35;
  later.config.post_shutoff = false;
  const next = applyUsual(later,pattern);
  assert.deepEqual(next.config,later.config);
  assert.deepEqual(next.plan.snapshot,later.plan.snapshot);
  assert.deepEqual(next.plan.room_uses[0],later.plan.room_uses[0]);
  const night = next.plan.room_uses.find(u=>u.room === first);
  assert.equal(night.profile,'new_early');
  assert.equal(night.start,'2027-01-15T20:50:00+02:00');
  assert.equal(night.end,'2027-01-16T08:15:00+02:00');
  const nap = next.plan.naps[0];
  assert.deepEqual([nap.start,nap.end,nap.lead_minutes],['2027-01-16T13:15:00+02:00','2027-01-16T14:45:00+02:00',0]);
  assert.equal(old.plan.naps[0].start,'2027-01-09T14:00:00+02:00');
  assert.deepEqual(compile(next).events.filter(e=>e.physical_id === 'another_fan').map(e=>e.action.state),['off','off']);
  assert.deepEqual(captureUsual(next,later),{pattern,notes:[]});
});

test('capture distinguishes House defaults, explicit removal, absent baseline and incomplete meals',()=>{
  const fresh = house();
  const {pattern,notes} = captureUsual(fresh,fresh);
  assert.deepEqual(pattern,{schema_version:1,home:'home',meals:{evening:'unset',daytime:'unset'},rooms:{}});
  assert.deepEqual(notes,['home','meals']);
  assert.throws(()=>applyUsual(fresh,pattern),{code:'usual_invalid'});
  assert.deepEqual(captureUsual(fresh).pattern.rooms,{[second]:{...blankRoom(),overnight:'standard'}});
  const off = setRoomChoice(fresh,sid,second,'sleeping','off');
  assert.deepEqual(captureUsual(off,fresh).pattern.rooms,{[second]:{...blankRoom(),overnight:'off'}});
  assert.deepEqual(captureUsual(off).pattern.rooms,{});
  const away = setDayHome(off,sid,'away');
  assert.ok(captureUsual(away).notes.includes('home'));
  assert.equal(away.plan.availability[0].state,'away');
});

test('a nap without an overnight stay uses current defaults and keeps a disabled A/C excluded',()=>{
  const fresh = setWeeklyClimate(house(),'room_a_hvac','unchanged');
  const pattern = {schema_version:1,home:'home',meals:{evening:'away',daytime:'none'},
    rooms:{[first]:{...blankRoom(),nap:true,hvac:'all',fans:'usual'}}};
  const result = applyUsual(fresh,pattern);
  assert.deepEqual(result.plan.room_uses,fresh.plan.room_uses);
  assert.deepEqual(result.plan.meals.map(m=>m.choice),['away','none']);
  assert.deepEqual(result.plan.naps.map(n=>n.room),[first]);
  const preview = compile(result);
  assert.equal(preview.complete,true);
  assert.equal(preview.events.some(e=>e.physical_id === 'room_a_hvac'),false);
  assert.deepEqual(preview.events.filter(e=>e.physical_id === 'desk').map(e=>e.action.state),['on','off']);
  assert.deepEqual(captureUsual(result,fresh),{pattern,notes:[]});
});

test('capture excludes custom times, power, fan exceptions, guest assignments and extra activities',()=>{
  const fresh = house(), pattern = choices();
  const dated = setWeeklyClimate(applyUsual(fresh,pattern),'room_a_hvac','scheduled');
  const {plan} = dated, night = plan.room_uses[0], nap = plan.naps[0];
  night.hvac_end = '2027-01-09T07:10:00+02:00';
  night.start = '2027-01-08T21:05:00+02:00';
  nap.lead_minutes = 10;
  nap.bathroom_targets = ['example_lamp'];
  setSleepFan(night,'desk','off');
  setSleepFan(nap,'desk','none');
  plan.temporary_usage = [{id:'guest'}];
  plan.flex = {windows:[{id:'event'}]};
  plan.meals[0].start = '2027-01-08T19:10:00+02:00';
  const saved = structuredClone(dated);
  const suggestions = captureUsual(dated,fresh);
  assert.deepEqual(suggestions.pattern,pattern);
  assert.deepEqual(suggestions.notes.sort(),['advanced','fans','meals','nap','sleep']);
  assert.deepEqual(dated,saved);
  const result = applyUsual(fresh,suggestions.pattern);
  assert.deepEqual(result,applyUsual(fresh,pattern));
  assert.ok(result.config.loads.room_a_hvac.thermal);
  assert.equal(result.plan.naps[0].lead_minutes,15);
  plan.naps.push({...nap,id:'second_nap'});
  plan.room_uses.push({...night,id:'second_night'});
  assert.deepEqual(captureUsual(dated,fresh).pattern.rooms[first],{...blankRoom(),hvac:'all',fans:'usual'});
});

test('invalid pattern shapes, room keys and choices fail without applying any decisions',()=>{
  const fresh = house(), before = structuredClone(fresh), p = choices();
  for(const value of [
    null,{},[],{...p,schema_version:true},{...p,home:'away'},{...p,approval:true},
    {...p,meals:{evening:'family'}},{...p,meals:{...p.meals,daytime:'unset'}},
    {...p,meals:{...p.meals,afternoon:'none'}},{...p,rooms:[]},
    {...p,rooms:{room_name:blankRoom()}},{...p,rooms:{['__proto__']:blankRoom()}},
    {...p,rooms:Object.fromEntries(Array.from({length:41},(_,i)=>['room_'+String(i).padStart(20,'0'),blankRoom()]))},
    ...[{nap:1},{fans:'off'},{hvac:'scheduled'},{overnight:'unknown'},{end:'12:00'}].map(bad=>({
      ...p,rooms:{[first]:{...blankRoom(),...bad}}
    })),
  ])assert.throws(()=>applyUsual(fresh,value),{code:'usual_invalid'});
  assert.deepEqual(fresh,before);
});

test('missing rooms, conflicting profile names and changed roles reject the whole pattern',()=>{
  for(const change of [
    c=>delete c.rooms[second],
    c=>delete c.profiles.room_a_early,
    c=>delete c.profiles.room_a_standard,
    c=>c.profiles.duplicate = c.profiles.room_a_early,
    c=>c.profiles.room_a_early.window.start.offset_minutes = '240',
    c=>c.profiles.room_b_standard.purpose = 'recreation',
    c=>delete c.daytime_defaults[first].fans,
    c=>delete c.loads.desk,
    c=>c.loads.room_a_hvac.climate_rooms = [second],
    c=>c.profiles.room_a_standard.rest_defaults = {nap_after_sunrise:900,nap_duration:60,lead_minutes:0},
  ]){
    const fresh = house();
    change(fresh.config);
    const before = structuredClone(fresh);
    assert.throws(()=>applyUsual(fresh,choices()),{code:'usual_stale'});
    assert.deepEqual(fresh,before);
  }
});

test('only an unedited single Shabbat can receive the usual pattern',()=>{
  const holiday = house();
  holiday.plan.snapshot.segments[0].kind = 'yom_tov';
  const invalidZone = house();
  invalidZone.plan.snapshot.timezone = 'Not/AZone';
  for(const other of [holiday,invalidZone,read(),{},null]){
    assert.equal(canUseUsual(other),false);
    assert.throws(()=>applyUsual(other,choices()),{code:'usual_period'});
    assert.throws(()=>captureUsual(other),{code:'usual_period'});
  }
  const fresh = house();
  assert.equal(canUseUsual(fresh),true);
  for(const edited of [
    setDayHome(fresh,sid,'away'),setMealChoice(fresh,'lunch','none'),applyUsual(fresh,choices()),
    setDaytimeChoice(fresh,sid,first,'fans','usual'),
    {...fresh,preview:{}},{...fresh,plan:{...fresh.plan,temporary_usage:[{id:'example'}]}},
  ])assert.throws(()=>applyUsual(edited,choices()),{code:'usual_not_fresh'});
  fresh.plan.room_uses[0].hvac_end = '2027-01-09T10:10:00+02:00';
  assert.throws(()=>applyUsual(fresh,choices()),{code:'usual_not_fresh'});
});

test('a saved pattern follows the installation time zone across seasonal clock changes',()=>{
  const pattern=choices();
  for(const [friday,saturday,offset] of [['01-08','01-09','-05:00'],['07-09','07-10','-04:00']]){
    const fresh=house();
    fresh.plan=JSON.parse(JSON.stringify(fresh.plan)
      .replaceAll('2027-01-08T', '2027-'+friday+'T')
      .replaceAll('2027-01-09T', '2027-'+saturday+'T')
      .replaceAll('+02:00',offset));
    fresh.plan.snapshot.timezone='America/New_York';
    fresh.config.rooms[first]={en:'Upper room',he:'החדר העליון'};
    const dated=applyUsual(fresh,pattern);
    assert.equal(dated.plan.room_uses[0].start,'2027-'+friday+'T20:40:00'+offset);
    assert.equal(dated.plan.naps[0].start,'2027-'+saturday+'T14:00:00'+offset);
    assert.deepEqual(captureUsual(dated,fresh).pattern,pattern);
    assert.equal(compile(dated).complete,true);
  }
});

test('dinner choices carry separate finishes and weekly changes stay in the draft',async()=>{
  const {setFinish,finishTime}=await import('../src/shabbat_flow/web/finish.mjs');
  const {effectiveMealEnd,mealPreset}=await import('../src/shabbat_flow/web/flexible.mjs');
  const pattern=choices();
  pattern.dinner={family:{mode:'cap',minutes:270,clock:'23:00'},hosting:{mode:'fixed',clock:'23:30'}};
  const draft=applyUsual(house(),pattern);
  const {localDateTimeValue}=await import('../src/shabbat_flow/web/period-model.mjs');
  const end=b=>localDateTimeValue(effectiveMealEnd(b,b.plan.meals[0]),b.plan.snapshot.timezone).slice(11,16);
  assert.equal(end(draft),'23:00');
  const host=setMealChoice(draft,'dinner','hosting');
  assert.equal(end(host),'23:30');
  setFinish(host.plan,'dinner','hosting',{mode:'duration',minutes:180});
  assert.equal(end(host),'22:00');
  assert.equal(end(setMealChoice(host,'dinner','family')),'23:00');
  assert.equal(pattern.dinner.hosting.clock,'23:30');
  assert.equal(captureUsual(host).pattern.dinner,undefined);
  setFinish(host.plan,'dinner','hosting',null);
  assert.equal(end(mealPreset(host,'dinner','early')),'21:00');
  assert.equal(finishTime('2027-03-14T00:00:00-05:00',null,{mode:'fixed',clock:'02:30'},'America/New_York'),null);
  assert.equal(finishTime('2027-11-07T00:00:00-04:00',null,{mode:'fixed',clock:'01:30'},'America/New_York'),null);
});
