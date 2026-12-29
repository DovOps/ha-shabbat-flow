// Optional browser acceptance check. Run `node tests/usual.browser.cjs` in a
// development environment with Playwright Core and a local Chromium browser.
// PLAYWRIGHT_MODULE, CHROME_PATH and HA_PYTHON may override installed tools.
// Uses only an in-memory fictional gallery household. No HA server is started.
'use strict';
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright-core');
const root = path.resolve(__dirname,'..');
const web = path.join(root,'src/shabbat_flow/web');
const read = name => JSON.parse(fs.readFileSync(path.join(web,name),'utf8'));
const catalogs = read('i18n.json'), period = read('period-i18n.json');
for(const lang of ['en','he'])Object.assign(catalogs[lang],period[lang]);

function python(code,input){
  const script = "import json,sys;sys.path[:0]=['src','.']\n"+code;
  return JSON.parse(execFileSync(process.env.HA_PYTHON || 'python3',['-B','-c',script],
    {cwd:root,input:JSON.stringify(input),encoding:'utf8'}));
}

const {household,bundle,nextWeek,room} = python(String.raw`
import runpy
from copy import deepcopy
from datetime import datetime, timedelta
from custom_components.shabbat_flow.household import (
    common_area_catalog, empty_settings, internal_id, validate_settings, workspace
)
home = runpy.run_path('scripts/gallery_preview.py')['fixture']
inv, rooms = home['inventory'], home['settings']['rooms']
for r in rooms.values():
    if not r['shared_areas']:
        r['setup']['bathroom_timing'] = {}
bed = rooms['room_a']
bed['hvac'].update(mode='temperature', lead_minutes=15)
bed['setup'].update(shabbat_overnight='early', sleep_fan_defaults={bed['roles']['fans'][0]:'on'})
settings = {**empty_settings(), **home['settings'], 'bindings':validate_settings(rooms,inv)}
home['common_areas'] = common_area_catalog(settings,inv)
snap = json.load(open('examples/period-preview.json'))['plan']['snapshot']
day = snap['segments'][1]
day.update(kind='shabbat', candle_lighting='2027-01-08T16:40:00+02:00')
snap.update(segments=[day], preparation_start='2027-01-08T16:00:00+02:00', start=day['start'], end=day['end'])
later = deepcopy(snap)
later['period_id'] = 'illustrative_next'
for part in (later, later['segments'][0]):
    for key in ('preparation_start','start','end','candle_lighting','sunrise'):
        if key in part:
            shift = timedelta(days=7, minutes={'candle_lighting':10,'sunrise':-5}.get(key,0))
            part[key] = (datetime.fromisoformat(part[key])+shift).isoformat()
print(json.dumps(dict(household=home, bundle=workspace(settings,inv,snap),
    nextWeek=workspace(settings,inv,later), room=internal_id('room_','room_a'))))
`);

const compile = candidate => python(
  'from shabbat_flow.schedule import compile_schedule\nprint(json.dumps(compile_schedule(**json.load(sys.stdin))))',
  candidate
);

async function fixture(browser,lang,width,fromHome=false){
  const phone = width < 600;
  const page = await browser.newPage({
    viewport:{width,height:844},isMobile:phone,hasTouch:phone,locale:lang,
    timezoneId:bundle.plan.snapshot.timezone,reducedMotion:'reduce',serviceWorkers:'block'
  });
  await page.clock.setFixedTime(new Date('2027-01-06T10:00:00Z'));
  page.setDefaultTimeout(5000);
  const errors = [], previews = [];
  page.on('pageerror',e=>errors.push(e.message));
  const seed = structuredClone(bundle);
  seed.plan.language = lang;
  const api = {workspace:seed,usual:{revision:0,pattern:null},writes:[],conflicts:0,readiness:0};
  if(!fromHome)await page.addInitScript(data=>{
    sessionStorage.setItem('shabbat-flow-household-workspace',JSON.stringify(data));
  },seed);
  await page.route('**/*',async route=>{
    const request = route.request(), {origin,pathname} = new URL(request.url());
    const reply = json => route.fulfill({json});
    const reject = () => {
      errors.push('Unexpected '+request.method()+' '+pathname);
      return route.abort();
    };
    if(origin !== 'https://fixture.invalid')return reject();
    if(request.method() === 'GET'){
      if(pathname === '/logo.png')return route.fulfill({path:path.join(root,'assets/logo.png')});
      if(/^\/[\w.-]+\.(html|css|mjs|json)$/.test(pathname))
        return route.fulfill({path:path.join(web,pathname.slice(1))});
      const fixtures = {household,example:api.workspace,i18n:catalogs,calendar:{values:{}},
        execution:{runs:[]},rehearsal:{runs:[]},observe:{runs:[]},usual:api.usual,
        upcoming:{status:'ready',snapshot:api.workspace.plan.snapshot}};
      const name = pathname.slice('/api/v2/'.length);
      if(pathname.startsWith('/api/v2/') && Object.hasOwn(fixtures,name))return reply(fixtures[name]);
      return reject();
    }
    if(request.method() !== 'POST')return reject();
    const body = request.postDataJSON();
    if(fromHome && pathname === '/api/v2/household_plan'){
      assert.deepEqual(body.snapshot,api.workspace.plan.snapshot);
      return reply(api.workspace);
    }
    if(fromHome && pathname === '/api/v2/usual'){
      if(body.revision !== api.usual.revision){
        api.conflicts++;
        return route.fulfill({status:409,json:{error:'stale_usual'}});
      }
      api.writes.push(structuredClone(body));
      api.usual = {revision:body.revision+1,pattern:body.pattern};
      return reply(api.usual);
    }
    if(pathname === '/api/v2/preview'){
      const candidate = {config:body.config,plan:body.plan};
      const result = compile(candidate);
      previews.push({candidate,result});
      return reply(result);
    }
    if(pathname === '/api/v2/observe' && body.op === 'forecast')return reply({runs:[]});
    if(pathname !== '/api/v2/execution' || body.op !== 'readiness')return reject();
    const {candidate,result} = previews.at(-1);
    assert.equal(result.complete,true);
    assert.deepEqual(body.bundle,candidate);
    api.readiness++;
    const loads = Object.values(candidate.config.loads).map(load=>({
      name:load.label,physical_id:load.physical_id,contract:{thermal:load.thermal},reasons:[],
      first_event:result.events.find(event=>event.physical_id === load.physical_id)
    }));
    const snapshot = candidate.plan.snapshot;
    return reply({loads,events:result.events,has_home:true,start:snapshot.preparation_start,
      end:snapshot.end,deadline:new Date(Date.parse(snapshot.preparation_start)-300000).toISOString()});
  });
  return {page,api,errors,previews};
}

async function exercise(browser,lang,width){
  const {page,api,errors,previews} = await fixture(browser,lang,width);
  const at = css => page.locator(css);
  const quick = '#quick-room-'+room, nap = '#nap-room-'+room;
  const issues = async (trigger,codes)=>{
    await at(trigger).click();
    await at('#weekly-issues button').first().waitFor();
    const messages = await at('#weekly-issues').innerText();
    const box = await at('#weekly-issues').boundingBox();
    assert.ok(box.y >= -1 && box.y < 844 && box.y+box.height > 0,'Warnings must be on screen');
    assert.deepEqual(previews.at(-1).result.issues.map(issue=>issue.code).sort(),codes);
    assert.equal(api.readiness,0);
    assert.doesNotMatch(messages,/undefined|day_2_|home_1/);
    return messages;
  };
  try {
    await page.goto('https://fixture.invalid/period.html?household=1');
    await at('#week-shell').waitFor();
    assert.equal(await at('html').getAttribute('dir'),lang === 'he' ? 'rtl' : 'ltr');
    assert.match(await at(quick).innerText(),/20:40.*07:00/);
    await at(quick).focus();
    await page.keyboard.press('Enter');
    await at('#quick-hvac').selectOption('all');
    assert.ok(await at('dialog .week-warn:visible').count());
    await at('#quick-apply').click();
    assert.match(await at(quick).innerText(),new RegExp(catalogs[lang].bedroom_daytime_all));
    const missing = await issues('#week-review',['availability_unset','meal_unset','meal_unset']);
    await at('#weekly-issues button').first().click();
    assert.ok(await at('#day-arrangements select').evaluate(el=>el === document.activeElement));
    await at('#day-arrangements select').selectOption('home');
    await at('#week-toggle').click();

    await at('#quick-nap-'+room).click();
    assert.match(await at(quick).innerText(),/14:00.*16:00/);
    await at(quick).click();
    await at('#quick-fans').selectOption('all');
    await at('#quick-remove-nap').click();
    assert.ok(await at('#quick-add-nap').isVisible(),'Can remove nap after another edit in the same room dialog');
    await page.keyboard.press('Escape');
    await at('dialog').waitFor({state:'detached'});
    assert.match(await at(quick).innerText(),/14:00.*16:00/);
    await at('#week-full').click();
    assert.equal(await at('#daytime-hvac-'+room).inputValue(),'all');
    const end = at(nap+' [data-timing-field=window_end] input');
    await end.fill('2027-01-09T15:30');
    await at(nap+' [data-sleep-fan]').selectOption('off');
    if(!await at('#preview').isVisible())await at('#plan-command-drawer>summary').click();
    const mealsOnly = await issues('#preview',['meal_unset','meal_unset']);
    await at('#weekly-issues button').filter({hasText:catalogs[lang].meal_daytime}).click();
    assert.equal(await page.evaluate(()=>document.activeElement.closest('[data-timing-kind=meal]')?.dataset.timingId),
      bundle.plan.meals.find(m=>m.kind === 'daytime').id);
    await at('#week-toggle').click();
    assert.match(await at(quick).innerText(),/14:00.*15:30/);
    await at('#quick-family').click();
    await at('#week-review').click();
    await at('#week-ready').waitFor();
    await at('.executable-timeline').first().waitFor({state:'attached'});
    await at('#weekly-ready-summary strong').waitFor();
    assert.match(await at('#weekly-ready-summary').innerText(),/15:55/);
    assert.equal(await at('.executable-timeline').first().isVisible(),false);
    await at('#week-ready').click();
    assert.equal(await page.evaluate(()=>document.activeElement.id),'execution-panel');
    const {plan} = previews.at(-1).candidate;
    assert.equal(api.readiness,1);
    assert.equal(plan.availability[0].state,'home');
    assert.deepEqual(plan.meals.map(m=>m.choice),['family','family']);
    assert.deepEqual(plan.daytime_overrides.day_2[room],{hvac:true});
    assert.equal(plan.naps.length,1);
    assert.equal(plan.naps[0].end,'2027-01-09T15:30:00+02:00');
    assert.deepEqual(Object.values(plan.naps[0].sleep_fan_overrides),['off']);
    assert.equal(await page.evaluate(()=>localStorage.getItem('shabbat-flow-household-draft-v2')),null);
    assert.deepEqual(errors,[]);
    console.log(lang,width,'passed',JSON.stringify({missing,mealsOnly,readiness:api.readiness}));
  } finally { await page.close(); }
}

async function roundTrip(browser,lang,width){
  const {page,api,errors,previews} = await fixture(browser,lang,width,true);
  const at = css => page.locator(css);
  const quick = at('#quick-room-'+room);
  const draft = () => page.evaluate(()=>localStorage.getItem('shabbat-flow-household-draft-v2'));
  const start = async (source)=>{
    await page.goto('https://fixture.invalid/home.html?lang='+lang);
    await at('#upcoming '+(source === 'saved' ? 'a' : 'button')+'.planner-primary').click();
    await at('#week-shell').waitFor();
    assert.equal(new URL(page.url()).searchParams.get(source),'1');
    assert.equal(await at('html').getAttribute('dir'),lang === 'he' ? 'rtl' : 'ltr');
  };
  try {
    await start('household');
    await at('#quick-family').click();
    await quick.click();
    await at('#quick-hvac').selectOption('all');
    await at('#quick-add-nap').click();
    await at('#quick-apply').click();
    await at('#week-usual').click();
    await at('#usual-confirm').waitFor();
    assert.equal(await at('#usual-confirm').isChecked(),false);
    assert.equal(api.writes.length,0);
    for(const [choice,clock] of [['family','23:00'],['hosting','23:30']]){
      const details=at('#usual-finish-'+choice);
      await details.locator('summary').click();
      await details.locator('select').selectOption('cap');
      await details.locator('input[type=time]').fill(clock);
      await details.locator('input[type=number]').fill('270');
      await details.locator('summary').click();
    }
    await at('#usual-confirm').check();
    await at('#usual-save').click();
    await at('dialog').waitFor({state:'detached'});
    const pattern = {schema_version:1,home:'home',meals:{evening:'family',daytime:'family'},
      dinner:{family:{mode:'cap',clock:'23:00',minutes:270},hosting:{mode:'cap',clock:'23:30',minutes:270}},
      rooms:{[room]:{overnight:'inherit',nap:true,hvac:'all',fans:'inherit'}}};
    assert.deepEqual(api.writes,[{revision:0,pattern}]);
    assert.equal(await draft(),null);
    assert.equal(api.readiness,0);

    // Applying the usual choices and then saving a one-week exception has
    // different effects on the shared preference and the local dated draft.
    await start('usual');
    await at('#quick-meal-edit').click();
    await at('#quick-evening').selectOption('hosting');
    assert.match(await at('#quick-finish-evening summary').innerText(),/23:30/);
    await at('#quick-evening').selectOption('family');
    await at('#quick-finish-evening summary').click();
    await at('#quick-finish-evening input[type=time]').fill('22:45');
    await at('#quick-meals-done').click();
    await at('#week-full').click();
    assert.equal(await at('#day-meals .finish-editor input[type=time]').first().inputValue(),'22:45');
    await at('#week-toggle').click();
    assert.match(await quick.innerText(),/14:00.*16:00/);
    await quick.click();
    await at('#quick-remove-nap').click();
    await at('#quick-apply').click();
    await at('#week-review').click();
    await at('#week-ready').waitFor();
    assert.equal(previews.at(-1).candidate.plan.naps.length,0);
    assert.equal(api.readiness,1);
    await at('.week-review button.week-link').first().click();
    await at('#week-save').click();
    await page.waitForFunction(()=>!!localStorage.getItem('shabbat-flow-household-draft-v2'));
    const saved = await draft();
    assert.equal(JSON.parse(saved).plan.naps.length,0);
    assert.equal(JSON.parse(saved).plan.flex.meals[0].finishes.family.clock,'22:45');
    await start('saved');
    assert.doesNotMatch(await quick.innerText(),/14:00/);
    assert.deepEqual(api.usual,{revision:1,pattern});

    // A tab with older settings cannot prune a newer household preference.
    const missing = 'room_'+'0'.repeat(20);
    const current = structuredClone(api.usual);
    api.usual.pattern.rooms[missing] = {...pattern.rooms[room]};
    await at('#week-usual').click();
    await at('dialog .week-warn').waitFor();
    assert.equal(await at('#usual-save').count(),0);
    await page.keyboard.press('Escape');
    await at('dialog').waitFor({state:'detached'});
    api.usual = current;
    // A second tab edits the dated draft between opening and saving.
    const changed = JSON.parse(saved);
    changed.plan.meals[0].choice='hosting';
    const setDraft=value=>page.evaluate(v=>localStorage.setItem('shabbat-flow-household-draft-v2',v),value);
    await setDraft(JSON.stringify(changed));
    await at('#quick-nap-'+room).click();
    const confirm = page.waitForEvent('dialog');
    const saving = at('#week-save').click();
    const prompt = await confirm;
    assert.equal(prompt.type(),'confirm');
    await prompt.dismiss();await saving;
    assert.deepEqual(JSON.parse(await draft()),changed);
    await setDraft(saved);

    // A fresh week uses its own candle lighting, sunrise and default nap.
    api.workspace = nextWeek;
    await page.clock.setFixedTime(new Date('2027-01-13T10:00:00Z'));
    await start('usual');
    assert.match(await quick.innerText(),/20:50.*06:55/);
    assert.match(await quick.innerText(),/13:55.*15:55/);
    assert.equal(await draft(),saved);
    await at('#week-review').click();
    await at('#week-ready').waitFor();
    const {plan} = previews.at(-1).candidate;
    assert.deepEqual(plan.snapshot,nextWeek.plan.snapshot);
    assert.equal(plan.naps[0].start,'2027-01-16T13:55:00+02:00');
    assert.deepEqual(plan.daytime_overrides.day_2[room],{hvac:true});
    assert.deepEqual(plan.meals.map(m=>m.choice),['family','family']);
    assert.equal(api.readiness,2);
    assert.deepEqual(api.writes,[{revision:0,pattern}]);

    // A second browser saves while this editor has the previous revision.
    await at('.week-review button.week-link').first().click();
    await at('#week-usual').click();
    await at('#usual-daytime').selectOption('none');
    await at('#usual-confirm').check();
    const other = {revision:2,pattern:{...pattern,meals:{evening:'family',daytime:'hosting'}}};
    api.usual = structuredClone(other);
    await at('#usual-save').click();
    await at('dialog .error[role=status]').waitFor();
    assert.equal(await at('#usual-save').isDisabled(),true);
    assert.equal(api.conflicts,1);
    assert.deepEqual(api.usual,other);
    await page.keyboard.press('Escape');
    await at('dialog').waitFor({state:'detached'});
    await at('#week-usual').click();
    assert.equal(await at('#usual-daytime').inputValue(),'hosting');
    page.once('dialog',d=>d.accept());
    await at('#usual-delete').click();
    await at('dialog').waitFor({state:'detached'});
    assert.deepEqual(api.writes,[{revision:0,pattern},{revision:2,pattern:null}]);
    assert.deepEqual(api.usual,{revision:3,pattern:null});
    assert.equal(await draft(),saved);
    assert.equal(api.readiness,2);
    assert.deepEqual(errors,[]);
    console.log(lang,width,'passed usual save, weekly exception, next week, conflict and delete');
  } finally { await page.close(); }
}

(async()=>{
  const browser = await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH,
    args:['--disable-background-networking','--disable-sync']});
  try {
    for(const lang of ['en','he'])for(const width of [390,1280])await exercise(browser,lang,width);
    for(const lang of ['en','he'])for(const width of [390,1280])await roundTrip(browser,lang,width);
  } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1;});
