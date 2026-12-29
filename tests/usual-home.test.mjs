import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import {activitySummary} from '../src/shabbat_flow/web/activity-model.mjs';
import {refreshGate,loadNotice} from '../src/shabbat_flow/web/loading.mjs';
import {journeyWords} from '../src/shabbat_flow/web/journey-words.mjs';
import {roomProblems} from '../src/shabbat_flow/web/household-model.mjs';
import {applyUsual} from '../src/shabbat_flow/web/usual-model.mjs';

const sessionKey='shabbat-flow-household-workspace',baseKey='shabbat-flow-usual-base';
const freshPath='./period.html?household=1',use='Use my usual Shabbat',prepare='Prepare this period';
const source=name=>readFileSync(new URL('../src/shabbat_flow/web/'+name+'.mjs',import.meta.url),'utf8')
 .replace(/^import .*;\n/gm,'').replace(/^export /gm,'');
const home=source('home'),status=source('plan-status');

function fixture(){
 const start='2099-01-09T16:45:00Z',end='2099-01-10T17:45:00Z',preparation_start='2099-01-09T16:15:00Z';
 const segment={id:'day_1',kind:'shabbat',start,end,candle_lighting:start,sunrise:'2099-01-10T06:30:00Z'};
 const snapshot={timezone:'UTC',start,end,preparation_start,segments:[segment]};
 const fresh={
  config:{schema_version:2,rooms:{},loads:{},groups:{},profiles:{}},
  plan:{schema_version:2,language:'en',snapshot,room_uses:[],availability:[{id:'home_1',start:preparation_start,end,state:'unset'}],
   meals:['evening','daytime'].map(kind=>({id:kind,segment:segment.id,kind,choice:'unset'}))}
 };
 return {
  household:{settings:{rooms:{},revision:5},inventory:{revision:'abc'},issues:[]},
  upcoming:{status:'ready',snapshot},
  usual:{revision:7,pattern:{schema_version:1,home:'home',meals:{evening:'family',daytime:'hosting'},rooms:{}}},
  household_plan:fresh,execution:{runs:[]}
 };
}
class Element{
 constructor(tag){this.tag=tag;this.children=[];this.dataset={};}
 append(...nodes){this.children.push(...nodes);}
 replaceChildren(...nodes){this.children=nodes;}
 setAttribute(key,value){this[key]=value;}
 all(){return [this,...this.children.flatMap(n=>n.all())];}
}
async function landing({api=fixture(),raw=null,session=new Map(),language='en',failStorage}={}){
 const nodes={},events={},calls=[],location={};
 const get=id=>nodes[id]??=new Element(id);
 const document={createElement:tag=>new Element(tag),getElementById:get,documentElement:{},addEventListener(){}};
 const window={addEventListener:(name,fn)=>{events[name]=fn;}};
 const request=async(path,options)=>{
  const key=path.split('/').at(-1);
  calls.push([key,options?.method??'GET',options?.body&&JSON.parse(options.body)]);
  const value=api[key];
  return {ok:!!value,json:async()=>structuredClone(value)};
 };
 const sessionStorage={
  getItem:key=>session.get(key)??null,
  setItem(key,value){if(failStorage===key)throw Error('quota');session.set(key,value);},
  removeItem(key){if(failStorage!=='ignore-remove')session.delete(key);}
 };
 const context={document,window,location,localStorage:{getItem:()=>raw},sessionStorage,setInterval(){},
  initialLanguage:()=>language,roomProblems,journeyWords,refreshGate,loadNotice,structuredClone,activitySummary,request,applyUsual};
 // Run the same status reader as the dashboard so a failed refresh cannot hide behind a stale armed link.
 context.setupPlanStatus=runInNewContext(status+'\nsetupPlanStatus',{...context});
 runInNewContext(home+'\nglobalThis.ui={refresh,status,words}',context);
 await new Promise(resolve=>setImmediate(resolve));
 const all=(id='upcoming')=>get(id).all();
 const find=(label,id)=>all(id).find(n=>n.textContent===label);
 return {get,all,find,location,session,api,calls,events,document,...context.ui,
  changeDraft:value=>{raw=value;},
  primary:()=>all().find(n=>n.className==='planner-primary'),
  text:id=>all(id).map(n=>n.textContent).join(' '),
  click:async label=>{const b=find(label);assert.ok(b,label);assert.ok(!b.disabled);await b.onclick();}
 };
}

test('refresh is read-only and a stable date still opens the current House projection with the chosen pattern',async()=>{
 const api=fixture(),raw=JSON.stringify(api.household_plan).replaceAll('2099','2098');
 const h=await landing({api,raw});
 assert.equal(h.primary().textContent,use);
 assert.ok(h.find('Open earlier draft','draft'));
 assert.match(h.text('draft'),/2098/);
 assert.ok(!h.find('Resume saved draft'));
 const before=h.primary();
 api.upcoming.observed_at='2099-01-01T12:00:00Z';
 await h.refresh(true);
 assert.equal(h.primary(),before);
 assert.ok(h.calls.every(([,method])=>method==='GET'));
 assert.equal(h.session.size,0);
 await h.click(use);
 assert.equal(h.location.href,freshPath+'&usual=1');
 const expected=applyUsual(api.household_plan,api.usual.pattern);
 assert.deepEqual(JSON.parse(h.session.get(sessionKey)),expected);
 assert.deepEqual(JSON.parse(h.session.get(baseKey)),{base:api.household_plan,applied:expected,revision:7});
 assert.deepEqual(h.calls.filter(([,method])=>method==='POST'),[
  ['household_plan','POST',{revision:5,inventory_revision:'abc',snapshot:api.upcoming.snapshot}]
 ]);
});

test('matching saved draft is primary and guarded against another tab changing its dates',async()=>{
 const api=fixture(),raw=JSON.stringify(api.household_plan);
 const h=await landing({api,raw});
 const a=h.primary();
 assert.equal(a.textContent,'Resume saved draft');
 assert.equal(a.href,freshPath+'&saved=1');
 assert.ok(h.find(use)&&h.find(prepare));
 let stopped=false;
 a.onclick({preventDefault(){stopped=true;}});
 assert.equal(stopped,false);
 h.changeDraft(raw.replaceAll('2099','2098'));
 a.onclick({preventDefault(){stopped=true;}});
 assert.equal(stopped,true);
 assert.equal(h.primary().textContent,use);
 assert.match(h.text(),/another window/);
 h.changeDraft(raw.replace('"shabbat"','"yom_tov"'));h.events.storage();
 assert.equal(h.primary().textContent,use);
 assert.ok(h.find('Open saved draft','draft'));
 assert.equal(h.session.size,0);
});

test('match scheduled control by preparation and end, prefer the armed view, clear stale status and keep edits separate',async()=>{
 const api=fixture(),s=api.upcoming.snapshot;
 const control={id:'this week',timezone:s.timezone,status:'armed',start:s.preparation_start,end:s.end};
 api.execution.runs=[{...control,id:'other',start:s.start},{...control,id:'old',status:'replaced'},control];
 const h=await landing({api,raw:JSON.stringify(api.household_plan)});
 assert.equal(h.primary().href,'./armed-plan.html?id=this%20week&lang=en');
 assert.ok(h.find('Resume saved draft','draft'));
 assert.ok(h.find(prepare));
 assert.ok(!h.find(use));
 assert.match(h.text(),/Make changes/);
 assert.equal(h.find('Armed plans').href,'./armed-plans.html');
 control.status='running';await h.status.refresh();
 assert.equal(h.primary().textContent,'View running schedule');
 api.execution.runs.push({...control,id:'duplicate'});await h.status.refresh();
 assert.equal(h.primary().href,'./armed-plans.html');
 api.execution=null;await h.status.refresh();
 assert.match(h.text('armed-status'),/out of date/);
 assert.equal(h.primary().textContent,'Resume saved draft');
 assert.ok(h.calls.every(([,method])=>method==='GET'));
});

test('no saved pattern or unavailable usual settings leaves a fresh start, clearing the comparison',async()=>{
 for(const usual of [{revision:0,pattern:null},null,{error:'access_denied'}]){
  const api=fixture();api.usual=usual;
  const session=new Map([[baseKey,'old baseline'],[sessionKey,'old workspace']]);
  const h=await landing({api,session,raw:'{broken'});
  assert.equal(h.primary().textContent,prepare);
  assert.equal(h.session.get(baseKey),'old baseline');
  assert.ok(h.find(journeyWords.en.draft_error,'draft'));
  if(!usual||usual.error)assert.match(h.text(),/could not load/);
  await h.click(prepare);
  assert.equal(h.location.href,freshPath);
  assert.equal(session.has(baseKey),false);
  assert.deepEqual(JSON.parse(session.get(sessionKey)),api.household_plan);
 }
});

test('removed, revised, unavailable and incompatible settings never implicitly open a draft',async()=>{
 for(const scenario of ['removed','revised','unavailable','incompatible','different_dates']){
  const api=fixture();
  if(scenario==='incompatible')api.usual.pattern.rooms['room_'+'d'.repeat(20)]={overnight:'early',nap:false,fans:'inherit',hvac:'inherit'};
  const h=await landing({api});
  if(scenario==='removed')api.usual={revision:8,pattern:null};
  if(scenario==='revised')api.usual.revision++;
  if(scenario==='unavailable')api.usual=null;
  if(scenario==='different_dates')api.household_plan=JSON.parse(JSON.stringify(api.household_plan).replaceAll('2099','2098'));
  await h.click(use);
  assert.equal(h.location.href,undefined);
  assert.equal(h.session.size,0);
  assert.ok(h.find(prepare));
  if(scenario==='incompatible'){
   assert.match(h.text(),/no longer fit/);
   assert.ok(!h.find(use));
   await h.click(prepare);
   assert.equal(h.location.href,freshPath);
  }
 }
});

test('storage errors cannot pair a previous comparison with a fresh or usual workspace',async()=>{
 for(const [action,failStorage] of [[prepare,'ignore-remove'],[prepare,sessionKey],[use,baseKey],[use,sessionKey]]){
  const session=new Map([[baseKey,'previous baseline'],[sessionKey,'previous workspace']]);
  const h=await landing({session,failStorage});
  await h.click(action);
  assert.match(h.text(),/browser storage/);
  assert.equal(h.location.href,undefined);
  assert.equal(session.get(sessionKey),'previous workspace');
  if(failStorage!=='ignore-remove')assert.equal(session.has(baseKey),false);
 }
});

test('holidays, multi-day and unavailable dates never consult or apply the pattern',async()=>{
 for(const kind of ['yom_tov','multi','unavailable','invalid']){
  const api=fixture(),s=api.upcoming.snapshot;
  if(kind==='yom_tov')s.segments[0].kind=kind;
  if(kind==='multi'){
   const end='2099-01-11T17:45:00Z';
   s.segments.push({id:'day_2',kind:'yom_tov',start:s.end,candle_lighting:s.end,end});s.end=end;
  }
  if(kind==='unavailable')api.upcoming={status:'unavailable'};
  if(kind==='invalid')s.timezone='Unknown/Zone';
  const h=await landing({api});
  assert.ok(!h.calls.some(([key])=>key==='usual'));
  assert.ok(!h.find(use));
  if(['unavailable','invalid'].includes(kind)){
   assert.ok(!h.find(prepare));
   assert.equal(h.find('Review House setup').href,'./household.html#weekly-planning');
  }else{
   assert.equal(h.all().filter(n=>n.tag==='time').length,s.segments.length*2);
   await h.click(prepare);
   assert.equal(h.location.href,freshPath);
  }
 }
});

test('language and keyboard targets persist in both directions without altering stored drafts',async()=>{
 const h=await landing({language:'he'});
 assert.deepEqual(Object.keys(h.words.en).sort(),Object.keys(h.words.he).sort());
 assert.equal(h.document.documentElement.dir,'rtl');
 assert.equal(h.primary().textContent,h.words.he.use);
 h.get('language').value='en';h.get('language').onchange();
 assert.equal(h.document.documentElement.dir,'ltr');
 assert.equal(h.primary().textContent,use);
 h.get('language').value='he';h.get('language').onchange();
 assert.equal(h.session.size,0);
 await h.click(h.words.he.use);
 assert.equal(JSON.parse(h.session.get(sessionKey)).plan.language,'he');
});
