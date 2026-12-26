import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {
  addNap, copyPreviousDay, sleepFans, sleepFanChoice, sleepFanSummary, setSleepFan,
} from '../src/shabbat_flow/web/period-model.mjs';

const read = name => JSON.parse(fs.readFileSync(new URL(name, import.meta.url)));
const catalogs = read('../src/shabbat_flow/web/period-i18n.json');

function withNap(){
  const b = read('../examples/period-preview.json');
  b.config.nap_sleep_fans = true;
  const ceiling = {
    kind:'binary', owner:'planner', physical_id:'ceiling', label:{en:'Ceiling',he:'תקרה'},
    display:{role:'fan',room:'room_a'}, sleep_fan_default:'on',
  };
  const desk = {...ceiling, physical_id:'desk', label:{en:'Desk',he:'שולחן'}};
  delete desk.sleep_fan_default;
  Object.assign(b.config.loads, {
    ceiling, desk, other:{...ceiling,physical_id:'other',display:{role:'fan',room:'other'}},
  });
  return addNap(b,'day_1','room_a');
}

test('nap fan defaults, exceptions and copy are independent of the night and other rooms',()=>{
  const b = withNap(), nap = b.plan.naps[0], night = b.plan.room_uses[0];
  setSleepFan(night,'ceiling','off');
  assert.deepEqual(sleepFans(b.config,nap,true).map(([id])=>id), ['ceiling','desk']);
  assert.equal(sleepFanChoice(nap,'ceiling'),'inherit');
  const summary = () => sleepFanSummary(b.config,nap,'en',key=>key,true);
  assert.deepEqual(summary(), ['Ceiling · sleep_fan_on','Desk · sleep_fan_none']);
  setSleepFan(nap,'ceiling','none');
  setSleepFan(nap,'desk','on');
  assert.deepEqual(summary(), ['Ceiling · sleep_fan_none','Desk · sleep_fan_on']);
  assert.equal(sleepFanChoice(night,'ceiling'),'off');
  const copied = copyPreviousDay(b,'day_2'), second = copied.plan.naps.find(n=>n.segment==='day_2');
  assert.deepEqual(second.sleep_fan_overrides, nap.sleep_fan_overrides);
  setSleepFan(second,'ceiling','inherit');
  assert.equal(sleepFanChoice(copied.plan.naps[0],'ceiling'),'none');
  assert.equal(sleepFanChoice(second,'ceiling'),'inherit');
});

test('English and Hebrew nap summaries preserve legacy choices until explicitly edited',()=>{
  const b = withNap(), nap = b.plan.naps[0];
  for(const lang of ['en','he']){
    const t = key => catalogs[lang][key];
    const summary = () => sleepFanSummary(b.config,nap,lang,t,true);
    for(const key of ['nap_fan','nap_fan_help','nap_fan_legacy'])assert.ok(t(key));
    delete b.config.nap_sleep_fans;
    assert.equal(summary()[0], b.config.loads.ceiling.label[lang]+' · '+t('sleep_fan_none'));
    setSleepFan(nap,'ceiling','on');
    assert.equal(summary()[0], b.config.loads.ceiling.label[lang]+' · '+t('sleep_fan_on'));
    setSleepFan(nap,'ceiling','inherit');
    assert.equal(summary()[0], b.config.loads.ceiling.label[lang]+' · '+t('sleep_fan_none'));
    b.config.nap_sleep_fans = true;
    assert.equal(summary()[0], b.config.loads.ceiling.label[lang]+' · '+t('sleep_fan_on'));
  }
});
