import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {overnightProfiles,setShabbatOvernight,setRoomPurpose,setRoomDaytime} from '../src/shabbat_flow/web/household-model.mjs';
import {parsePeriodDraft,setRoomChoice} from '../src/shabbat_flow/web/period-model.mjs';
const read=name=>JSON.parse(fs.readFileSync(new URL(name,import.meta.url)));

test('Shabbat overnight setup is optional, survives unrelated edits and clears with sleeping',()=>{
 const room={purposes:['sleeping'],roles:{fans:['fan']},setup:{status:'draft'}};
 assert.deepEqual(overnightProfiles,['early','standard','late']);
 for(const profile of overnightProfiles){
  setShabbatOvernight(room,profile);
  assert.equal(room.setup.shabbat_overnight,profile);
 }
 assert.throws(()=>setShabbatOvernight(room,'other'),/invalid_mapping/);
 setRoomPurpose(room,'recreation',true);
 setRoomDaytime(room,'fans',true);
 assert.equal(room.setup.shabbat_overnight,'late');
 setShabbatOvernight(room,'');
 assert.deepEqual(room.setup,{status:'draft',daytime_defaults:{fans:true}});
 setShabbatOvernight(room,'standard');
 setRoomPurpose(room,'sleeping',false);
 assert.deepEqual(room.setup,{status:'draft'});
 setShabbatOvernight(room,'early');
 assert.deepEqual(room.setup,{status:'draft'});
});

test('English and Hebrew include each profile and both time anchors',()=>{
 const words=read('../src/shabbat_flow/web/household-i18n.json');
 for(const lang of ['en','he']){
  const t=words[lang];
  assert.ok(t.shabbat_overnight&&t.shabbat_overnight_help&&t.overnight_unset&&t.overnight_times_unset);
  for(const [i,profile] of overnightProfiles.entries()){
   assert.ok(t['overnight_'+profile]);
   const times=t['overnight_times_'+profile];
   assert.ok(times.includes(String(4+2*i)));
   assert.match(times,lang==='en'?/candle lighting.*sunrise/:/הדלקת נרות.*הזריחה/);
   if(lang==='en')assert.ok(times.includes('Wake-up '+(i+1)+' hour'));
  }
 }
});

test('dated change and Off survive draft reopen without reseeding the Shabbat stay',()=>{
 const original=read('../examples/period-preview.json');
 const day=original.plan.snapshot.segments.find(s=>s.kind==='shabbat');
 const stay=b=>b.plan.room_uses.find(u=>u.segment===day.id&&u.room==='room_a');
 const reload=b=>parsePeriodDraft(JSON.stringify(b));
 const choose=(b,profile)=>setRoomChoice(b,day.id,'room_a','sleeping',profile);
 assert.equal(stay(original).profile,'room_a_standard');
 const changed=reload(choose(original,'room_a_late'));
 assert.equal(stay(changed).profile,'room_a_late');
 assert.notEqual(stay(changed).start,stay(original).start);
 stay(changed).start='2027-01-09T23:17:00+02:00';
 assert.equal(stay(reload(changed)).start,stay(changed).start);
 const removed=reload(choose(changed,'off'));
 assert.equal(stay(removed),undefined);
 assert.deepEqual(removed.plan.room_uses,original.plan.room_uses.filter(u=>u.segment!==day.id));
 assert.deepEqual(removed.config,original.config);
});

test('saving Early then clearing it without leaving the room updates the saved draft',async()=>{
 const {runInNewContext}=await import('node:vm');
 const source=fs.readFileSync(new URL('../src/shabbat_flow/web/household.mjs',import.meta.url),'utf8');
 const draft={bedroom:{purposes:['sleeping'],setup:{}}},saved=[];
 let choose;
 const context={draft,structuredClone,dirty:true,saving:false,needsReview:false,staleSettings:false,offline:false,
  postShutoff:false,labelFilters:{},emptyLabelFilters:()=>({}),data:{settings:{revision:1},inventory:{revision:'sample'}},
  document:{querySelector:()=>null,querySelectorAll:()=>[]},$:()=>({}),status(){},updateRoomFeedback(){},updatePlannerFeedback(){},
  renderRooms(){
   const room=context.draft.bedroom;
   choose=value=>setShabbatOvernight(room,value);
  },
  async api(path,{revision,rooms}){
   saved.push(rooms.bedroom.setup.shabbat_overnight);
   return {settings:{revision:revision+1,rooms},inventory:{revision:'sample'}};
  }};
 runInNewContext(source.slice(source.indexOf('async function save('),source.indexOf('function planProblems(')),context);
 context.renderRooms();
 choose('early');assert.equal(await context.save(),true);
 choose('');assert.equal(await context.save(),true);
 assert.deepEqual(saved,['early',undefined]);
});
