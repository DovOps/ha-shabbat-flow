import copy,json,unittest
from pathlib import Path
from shabbat_flow.schedule import compile_schedule
from shabbat_flow.flexible import gate
from shabbat_flow.compiler import PlanError

class FlexibleTests(unittest.TestCase):
 def setUp(self):
  self.b=json.loads((Path(__file__).parents[1]/'examples/period-preview.json').read_text())
  self.p={'mode':'cool','target':22,'tolerance':1,'hysteresis':.5,'minimum_on':15,'minimum_off':10,'sensor':'','unit':'C','signals':[]}
 def flex(self):
  f={'version':1,'windows':[],'meals':[],'overrides':[],'feedback':[]};self.b['plan']['flex']=f;return f
 def window(self):
  return {'id':'test','room':'room_a','segment':'day_1','category':'playtime','start':'2027-01-08T14:00:00+02:00','end':'2027-01-08T16:00:00+02:00','targets':['room_a_light'],'hvac':[],'policy':'none','comfort':self.p,'release':'off','home_only':True,'sleep_conflict':'review','initial_state':'review','resume':'unknown'}
 def test_sleep_fan_rejects_ambiguous_activity_and_overrides(self):
  self.b['config']['loads']['fan']={'physical_id':'fan','label':{'en':'Fan','he':'מאוורר'},
   'owner':'planner','kind':'binary','capabilities':{},'display':{'room':'room_a','role':'fan','area_type':'room'}}
  self.b['plan']['room_uses'][0]['sleep_fans']=['fan']
  f=self.flex()
  self.assertTrue(compile_schedule(**self.b)['complete'])
  for mode in ('unchanged','replace'):
   f['overrides']=[{'load':'fan','mode':mode}]
   with self.assertRaisesRegex(PlanError,'sleep_fan_conflict'):compile_schedule(**self.b)
  use=self.b['plan']['room_uses'][0]
  del use['sleep_fans']
  self.b['config']['loads']['fan']['sleep_fan_default']='off'
  with self.assertRaisesRegex(PlanError,'sleep_fan_conflict'):compile_schedule(**self.b)
  self.b['plan']['room_uses']=[use]
  use['sleep_fan_overrides']={'fan':'none'}
  self.assertTrue(compile_schedule(**self.b)['complete'])
  del use['sleep_fan_overrides']
  f['overrides']=[]
  f['windows']=[{**self.window(),'category':'fan','targets':['fan']}]
  with self.assertRaisesRegex(PlanError,'sleep_fan_conflict'):compile_schedule(**self.b)
 def test_gate_strict_direction_units_hysteresis(self):
  self.assertEqual(gate(self.p,23,'C',1000)['intent'],'off')
  on=gate(self.p,24,'C',1000);self.assertEqual(on['intent'],'on')
  self.assertEqual(gate(self.p,23,'C',2000,on)['intent'],'on')
  self.assertEqual(gate(self.p,22.4,'C',2000,on)['intent'],'off')
  self.assertEqual(gate(self.p,75.2,'F',1000)['intent'],'on')
  self.p['mode']='heat';self.assertEqual(gate(self.p,20,'C',1000)['intent'],'on')
 def test_dwell_gap_clock_and_activity(self):
  on=gate(self.p,24,'C',1000)
  self.assertEqual(gate(self.p,22,'C',1100,on)['reason'],'minimum_dwell')
  self.assertEqual(gate(self.p,24,'C',1100,on,gap=True)['intent'],'unknown')
  self.assertEqual(gate(self.p,24,'C',900,on)['reason'],'clock_rollback')
  self.assertEqual(gate(self.p,24,'C',2000,on,signal=False)['intent'],'off')
  self.assertEqual(gate(self.p,None,'C',2000,on)['intent'],'unknown')
  self.assertEqual(gate(self.p,24,'C',2000,on,eligible=False)['intent'],'off')
 def test_empty_extension_preserves_commands_and_input(self):
  original=compile_schedule(**self.b);self.flex();before=copy.deepcopy(self.b);result=compile_schedule(**self.b)
  self.assertEqual(original['events'],result['events']);self.assertEqual(before,self.b)
 def test_meal_preset_does_not_mutate_snapshot(self):
  m=self.b['plan']['meals'][0];f=self.flex();f['meals']=[{'id':m['id'],'preset':'early','duration':90,'cleanup':30}]
  old=copy.deepcopy(self.b);r=compile_schedule(**self.b);self.assertEqual(self.b,old);self.assertIn('flex',r)
 def test_replace_removes_existing_not_initial_off(self):
  f=self.flex();f['overrides']=[{'load':'room_a_hvac','mode':'unchanged'}];r=compile_schedule(**self.b)
  physical=self.b['config']['loads']['room_a_hvac']['physical_id'];self.assertFalse(any(e['physical_id']==physical for e in r['events']))
 def test_weekly_unchanged_suppresses_activity_and_final_off(self):
  c=self.b['config'];c['loads']['extra_hvac']={'label':{'en':'Extra HVAC','he':'מיזוג נוסף'},'physical_id':'extra_hvac','kind':'hvac_power','capabilities':{},'owner':'planner'}
  f=self.flex();w=self.window();w.update(targets=[next(k for k,v in c['loads'].items() if v['kind']=='binary')],hvac=['extra_hvac'],policy='scheduled');f['windows']=[w]
  before=compile_schedule(**self.b);self.assertTrue(any(e['physical_id']=='extra_hvac' for e in before['events']))
  c['loads']['extra_hvac']['climate_disabled']=True
  after=compile_schedule(**self.b)
  self.assertEqual(after['events'],[e for e in before['events'] if e['physical_id']!='extra_hvac'])
  del c['loads']['extra_hvac']['climate_disabled'];self.assertEqual(compile_schedule(**self.b)['events'],before['events'])
 def test_common_lighting_exclusion_suppresses_activity_and_final_off(self):
  c=self.b['config'];lid=next(k for k,v in c['loads'].items() if v['kind']=='binary');load=c['loads'][lid]
  load['display']={'room':'room_a','area_type':'hallway','role':'night_lights'}
  f=self.flex();w=self.window();w['targets']=[lid];f['windows']=[w]
  before=compile_schedule(**self.b);self.assertTrue(any(e['physical_id']==load['physical_id'] for e in before['events']))
  load['lighting_disabled']=True;after=compile_schedule(**self.b)
  self.assertEqual(after['events'],[e for e in before['events'] if e['physical_id']!=load['physical_id']])
  del load['lighting_disabled'];self.assertEqual(compile_schedule(**self.b)['events'],before['events'])
 def test_activity_uses_native_union(self):
  f=self.flex();w=self.window();w['targets']=[next(k for k,v in self.b['config']['loads'].items() if v['kind']=='binary')];f['windows']=[w]
  r=compile_schedule(**self.b);self.assertTrue(r['complete']);self.assertEqual(len(r['flex']['activities']),1)
 def test_gated_requires_replacement_and_no_fixed_on(self):
  c=self.b['config'];c['loads']['extra_hvac']={'label':{'en':'Extra HVAC','he':'מיזוג נוסף'},'physical_id':'extra_hvac','kind':'hvac_power','capabilities':{},'owner':'planner'}
  f=self.flex();w=self.window();w.update(targets=[],hvac=['extra_hvac'],policy='gated');f['windows']=[w]
  with self.assertRaises(PlanError):compile_schedule(**self.b)
  f['overrides']=[{'load':'extra_hvac','mode':'replace'}];r=compile_schedule(**self.b);self.assertEqual(len(r['flex']['conditions']),1);self.assertFalse(any(e['physical_id']=='extra_hvac' for e in r['events']))
 def test_feedback_is_bounded(self):
  self.flex()['feedback']=[{'category':'exceptional','room':'','note':'x'*2001}]
  with self.assertRaises(PlanError):compile_schedule(**self.b)
 def test_conditional_overlap_rejected(self):
  c=self.b['config'];c['loads']['extra_hvac']={'label':{'en':'Extra HVAC','he':'מיזוג נוסף'},'physical_id':'extra_hvac','kind':'hvac_power','capabilities':{},'owner':'planner'}
  f=self.flex();w=self.window();w.update(targets=[],hvac=['extra_hvac'],policy='gated');f['windows']=[w,{**copy.deepcopy(w),'id':'second'}];f['overrides']=[{'load':'extra_hvac','mode':'replace'}]
  with self.assertRaises(PlanError):compile_schedule(**self.b)
 def test_meal_bound_window_follows_cleanup_and_away(self):
  f=self.flex();m=self.b['plan']['meals'][1];w=self.window();w['category']='service';w['targets']=[next(k for k,v in self.b['config']['loads'].items() if v['kind']=='binary')];w['meal']=m['id'];f['windows']=[w];f['meals']=[{'id':m['id'],'preset':'early','duration':60,'cleanup':30}]
  r=compile_schedule(**self.b);self.assertTrue(r['complete']);self.assertEqual(r['flex']['activities'][0]['start'],m['start'])
  m['choice']='away';r=compile_schedule(**self.b);self.assertEqual(r['flex']['activities'],[])
 def test_sleep_overlap_blocks_and_explicit_allow(self):
  f=self.flex();w=self.window();use=self.b['plan']['room_uses'][0];w.update(start=use['start'],end=use['end']);w['targets']=[next(k for k,v in self.b['config']['loads'].items() if v['kind']=='binary')];f['windows']=[w]
  with self.assertRaises(PlanError):compile_schedule(**self.b)
 def test_fan_intent_is_track_only(self):
  c=self.b['config'];c['loads']['fan']={'label':{'en':'Fan','he':'מאוורר'},'physical_id':'fan','kind':'binary','capabilities':{},'owner':'planner','display':{'room':'room_a','area_type':'room','role':'fan'}}
  f=self.flex();w=self.window();w.update(category='fan',targets=['fan']);f['windows']=[w];r=compile_schedule(**self.b)
  self.assertTrue(all(e['intent']=='track_only' for e in r['events'] if e['physical_id']=='fan'))
 def test_activity_anchor_is_resolved_from_snapshot(self):
  f=self.flex();w=self.window();w['targets']=[next(k for k,v in self.b['config']['loads'].items() if v['kind']=='binary')];w['timing']={'start':{'anchor':'sunrise','offset_minutes':180},'end':{'anchor':'sunrise','offset_minutes':240}};f['windows']=[w];r=compile_schedule(**self.b)
  self.assertNotEqual(r['flex']['activities'][0]['start'],w['start']);self.assertEqual(w['start'],'2027-01-08T14:00:00+02:00')

 def test_scheduled_and_conditional_overlap_rejected(self):
  c=self.b['config'];c['loads']['extra_hvac']={'label':{'en':'Extra HVAC','he':'מיזוג נוסף'},'physical_id':'extra_hvac','kind':'hvac_power','capabilities':{},'owner':'planner'}
  f=self.flex();w=self.window();w.update(targets=[],hvac=['extra_hvac'],policy='gated');f['windows']=[w,{**copy.deepcopy(w),'id':'fixed','policy':'scheduled'}];f['overrides']=[{'load':'extra_hvac','mode':'replace'}]
  with self.assertRaises(PlanError):compile_schedule(**self.b)

 def test_finish_after_cleanup_and_linked_or_independent_activity(self):
  f=self.flex()
  meal=self.b['plan']['meals'][0]
  w=self.window()
  self.b['config']['loads']['extra']={'label':{'en':'Light','he':'מנורה'},'physical_id':'extra','kind':'binary','capabilities':{},'owner':'planner'}
  w.update(category='service',meal=meal['id'],targets=['extra'])
  f['windows']=[w]
  rules={'family':{'mode':'cap','clock':'22:30'},'hosting':{'mode':'fixed','clock':'23:30'}}
  f['meals']=[{'id':meal['id'],'preset':'family','duration':180,'cleanup':60,'finishes':rules}]
  def end():
   return compile_schedule(**self.b)['flex']['activities'][0]['end'][11:16]
  self.assertEqual(end(),'22:30')
  meal['choice']='hosting'
  self.assertEqual(end(),'23:30')
  del w['meal']
  w['timing']={'start':{'anchor':'candle_lighting','offset_minutes':120},
               'end':{'anchor':'candle_lighting','offset_minutes':420}}
  w['finish']={'mode':'cap','clock':'21:30'}
  self.assertEqual(end(),'21:30')
  w['finish']['clock']='16:00'
  with self.assertRaisesRegex(PlanError,'invalid_time'):end()

 def test_seasonal_dinner_and_invalid_wall_times(self):
  from datetime import datetime,UTC
  from zoneinfo import ZoneInfo
  from shabbat_flow.flexible import finish_time
  zone=ZoneInfo('America/New_York')
  for date,expected in [('2027-01-08T18:20','22:50'),('2027-06-04T20:30','23:00')]:
   start=datetime.fromisoformat(date).replace(tzinfo=zone).astimezone(UTC)
   actual=finish_time(start,start,{'mode':'cap','minutes':270,'clock':'23:00'},zone)
   self.assertEqual(actual.astimezone(zone).strftime('%H:%M'),expected)
  for date,clock in [('2027-03-14','02:30'),('2027-11-07','01:30')]:
   start=datetime.fromisoformat(date).replace(tzinfo=zone).astimezone(UTC)
   with self.assertRaises(PlanError):finish_time(start,start,{'mode':'fixed','clock':clock},zone)

 def test_evening_room_finish_precedes_overlap_and_release(self):
  plan=self.b['plan']
  use={'id':'evening_use','room':'room_a','purpose':'recreation','profile':'room_a_recreation',
       'control':'planner','segment':'day_1','start':'2027-01-07T18:30:00+02:00',
       'end':'2027-01-08T00:30:00+02:00','finish':{'mode':'cap','clock':'21:00'}}
  plan['room_uses'].append(use)
  actual=compile_schedule(**self.b)
  self.assertTrue(actual['complete'])
  self.assertEqual(use['end'][11:16],'00:30')
  manual=copy.deepcopy(self.b)
  room=manual['plan']['room_uses'][-1]
  del room['finish']
  room['end']='2027-01-07T21:00:00+02:00'
  self.assertEqual(actual['events'],compile_schedule(**manual)['events'])
  plan['room_uses'][0]['finish']=use['finish']
  with self.assertRaises(PlanError):compile_schedule(**self.b)
