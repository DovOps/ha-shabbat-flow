"""Fictional family-room sleepover acceptance tests."""
import copy
import json
from pathlib import Path
import unittest
from shabbat_flow.schedule import compile_schedule
from shabbat_flow.compiler import PlanError
from shabbat_flow.climate_policy import DEFAULT_THERMAL


def fixture():
    original=json.loads((Path(__file__).parents[1]/'examples/period-preview.json').read_text())
    p=original['plan'];p['room_uses']=[];p['groups']=[];p.pop('naps',None)
    for meal in p['meals']:meal.update(choice='none',groups=[])
    p['availability']=[{'id':'home','start':p['snapshot']['preparation_start'],'end':p['snapshot']['end'],'state':'home'}]
    label=lambda s:{'en':s,'he':s}
    c={'schema_version':2,'post_shutoff':True,'rooms':{r:label(r) for r in ['family','bedroom','study']},'loads':{},'groups':{},'profiles':{}}
    for name,room,role,kind in [('main','family','main_lights','binary'),('night','family','night_lights','binary'),('outlet','family','appliance','binary'),('ac','family','hvac','hvac_power'),('bed_ac','bedroom','hvac','hvac_power')]:
        c['loads'][name]={'label':label(name),'physical_id':name,'owner':'planner','kind':kind,'capabilities':{},'display':{'room':room,'area_type':'common' if room=='family' else 'room','role':role}}
    def rule(id,target,start,end):
        kind='hvac_power' if target.endswith('ac') else 'state'
        return {'id':id,'targets':[target],'start':{'at':start},'end':{'at':end} if end else None,'action':{'type':kind,'state':'on'},'release':{'type':kind,'state':'off'} if end else None}
    c['groups']['ordinary']={'label':label('Family room'),'track_only':False,'rules':[
        rule('evening','main','2027-01-07T18:00:00+02:00','2027-01-07T23:00:00+02:00'),
        rule('morning','main','2027-01-08T08:00:00+02:00','2027-01-08T12:00:00+02:00'),
        rule('night','night','2027-01-07T18:00:00+02:00','2027-01-08T10:00:00+02:00'),
        rule('climate','ac','2027-01-08T08:00:00+02:00','2027-01-08T12:00:00+02:00')]}
    p['groups']=[{'id':'ordinary','segment':'day_1','group':'ordinary','start':p['snapshot']['start'],'end':p['snapshot']['segments'][0]['end']}]
    c['groups']['sleep']={'label':label('Sleep'),'track_only':False,'rules':[{'id':'climate','targets':['bed_ac'],'start':{'anchor':'use_start','offset_minutes':-30,'not_before':'preparation_start'},'end':{'anchor':'use_end','offset_minutes':0},'action':{'type':'hvac_power','state':'on'},'release':{'type':'hvac_power','state':'off'}}]}
    c['profiles']['sleep']={'label':label('Standard'),'room':'bedroom','purpose':'sleeping','groups':['sleep'],'window':{'start':{'anchor':'candle_lighting','offset_minutes':360},'end':{'anchor':'sunrise','offset_minutes':120}}}
    return {'config':c,'plan':p}


def assignment(**changes):
    return {'id':'sleepover','room':'family','profile':'sleeping','segment':'day_1','start':'2027-01-07T22:30:00+02:00','end':'2027-01-08T09:00:00+02:00','lighting':'off','hvac':'sleeping','sleep_profile':'sleep','preserve_night':[],'note':'Fictional guests',**changes}


class TemporaryUsageTests(unittest.TestCase):
    def setUp(self):self.b=fixture()
    def run_plan(self, *items):
        self.b['plan']['temporary_usage']=list(items)
        return compile_schedule(**self.b)
    def actions(self,result,physical='main'):
        return [(e['local'],e['action']['state']) for e in result['events'] if e['physical_id']==physical]
    def test_absent_empty_and_remove_exact_identity(self):
        before=compile_schedule(**self.b)
        self.assertEqual(self.run_plan(),before)
        self.run_plan(assignment())
        self.assertEqual(self.run_plan(),before)
    def test_overnight_lighting_defer_restore_and_nonmutation(self):
        original=copy.deepcopy(self.b['config']);result=self.run_plan(assignment())
        self.assertEqual(self.b['config'],original)
        self.assertEqual(self.actions(result), [('2027-01-07T18:00:00+02:00','on'),('2027-01-07T22:30:00+02:00','off'),('2027-01-08T09:00:00+02:00','on'),('2027-01-08T12:00:00+02:00','off')])
        self.assertTrue(result['temporary_usage']['reconciled'])
        self.assertTrue(any(r['kind']=='temporary_restore' for e in result['events'] for r in e['reasons']))
    def test_off_underlying_and_unknown_do_not_invent_on(self):
        self.b['config']['groups']['ordinary']['rules']=[r for r in self.b['config']['groups']['ordinary']['rules'] if r['id']!='morning']
        self.assertEqual([x[1] for x in self.actions(self.run_plan(assignment()))],['on','off'])
        self.b['config']['groups']['ordinary']['rules']=[]
        self.assertEqual([x[1] for x in self.actions(self.run_plan(assignment()))],['off'])
    def test_point_on_during_sleep_resumes(self):
        self.b['config']['groups']['ordinary']['rules'][1].update(end=None,release=None)
        self.assertIn(('2027-01-08T09:00:00+02:00','on'),self.actions(self.run_plan(assignment())))
    def test_inherit_lead_and_destination_thermal_without_copying_targets(self):
        policy={**DEFAULT_THERMAL,'direction':'heat','start_delta':1.7,'minimum_on':17}
        self.b['config']['loads']['ac']['thermal']=policy
        result=self.run_plan(assignment())
        self.assertEqual(self.actions(result,'ac'),[('2027-01-07T22:00:00+02:00','on'),('2027-01-08T12:00:00+02:00','off')])
        self.assertEqual(self.b['config']['loads']['ac']['thermal'],policy)
        self.assertEqual(result['temporary_usage']['assignments'][0]['hvac_start'],'2027-01-07T22:00:00+02:00')
    def test_categories_independent_and_preserve_night(self):
        baseline=compile_schedule(**self.b)
        r=self.run_plan(assignment(hvac='ordinary',preserve_night=['night']))
        self.assertEqual(self.actions(r,'ac'),self.actions(baseline,'ac'))
        self.assertEqual(self.actions(r,'night'),self.actions(baseline,'night'))
        r=self.run_plan(assignment(lighting='ordinary'))
        self.assertEqual(self.actions(r),self.actions(baseline))
        self.assertFalse(self.actions(r,'outlet'))
    def test_unchanged_sends_no_entry_off_and_restores_known_state(self):
        r=self.run_plan(assignment(lighting='unchanged',hvac='unchanged'))
        self.assertNotIn(('2027-01-07T22:30:00+02:00','off'),self.actions(r))
        self.assertIn(('2027-01-08T09:00:00+02:00','on'),self.actions(r))
        self.assertEqual(self.actions(r,'ac')[0],('2027-01-08T09:00:00+02:00','on'))
    def test_none_removes_only_room_demand_and_preserves_shared(self):
        c=self.b['config'];c['loads']['ac']['climate_rooms']=['family','bedroom']
        c['groups']['sleep']['rules'][0]['targets']=['ac']
        self.b['plan']['room_uses']=[{'id':'guest','room':'bedroom','purpose':'sleeping','control':'planner','profile':'sleep','segment':'day_1','start':'2027-01-07T22:30:00+02:00','end':'2027-01-08T10:00:00+02:00'}]
        r=self.run_plan(assignment(hvac='none'))
        self.assertEqual(self.actions(r,'ac'),[('2027-01-07T22:00:00+02:00','on'),('2027-01-08T12:00:00+02:00','off')])
        self.b['plan']['room_uses']=[]
        r=self.run_plan(assignment(hvac='none'))
        self.assertNotIn(('2027-01-08T08:00:00+02:00','on'),self.actions(r,'ac'))
        self.assertIn(('2027-01-08T09:00:00+02:00','on'),self.actions(r,'ac'))
    def test_overlap_rejected_adjacent_and_order_deterministic(self):
        with self.assertRaisesRegex(PlanError,'temporary_overlap'):self.run_plan(assignment(),assignment(id='other'))
        a=assignment(hvac='ordinary');b=assignment(id='later',start=a['end'],end='2027-01-08T10:00:00+02:00',hvac='ordinary')
        first=self.run_plan(a,b);self.assertEqual(first,self.run_plan(b,a))
    def test_multiple_rooms(self):
        self.b['config']['loads']['study_main']={**copy.deepcopy(self.b['config']['loads']['main']),'physical_id':'study_main','display':{'room':'study','area_type':'common','role':'main_lights'}}
        r=self.run_plan(assignment(),assignment(id='study_sleep',room='study',hvac='ordinary'))
        self.assertEqual(self.actions(r,'study_main'),[('2027-01-07T22:30:00+02:00','off')])
    def test_missing_policy_mappings_and_ownership(self):
        for changes,code in [({'sleep_profile':None},'temporary_sleep_policy'),({'room':'missing'},'temporary_mapping'),({'preserve_night':['outlet']},'temporary_mapping'),({'hvac':'temperature'},'temporary_climate_policy')]:
            with self.subTest(changes=changes),self.assertRaisesRegex(PlanError,code):self.run_plan(assignment(**changes))
        self.b['config']['loads']['main']['owner']='external'
        with self.assertRaisesRegex(PlanError,'temporary_ownership'):self.run_plan(assignment())
    def test_shared_lighting_or_handoff_needs_review(self):
        c=self.b['config'];c['loads']['alias']={**copy.deepcopy(c['loads']['main']),'display':{'room':'study','area_type':'common','role':'main_lights'}}
        with self.assertRaisesRegex(PlanError,'temporary_shared'):self.run_plan(assignment())
        del c['loads']['alias'];c['groups']['ordinary']['rules'][0].update(end=None,release=None,external_release=True)
        with self.assertRaisesRegex(PlanError,'temporary_ownership'):self.run_plan(assignment())
    def test_exclusions_and_flexible_windows(self):
        c=self.b['config'];c['loads']['main']['lighting_disabled']=True
        self.assertFalse(self.actions(self.run_plan(assignment())))
        del c['loads']['main']['lighting_disabled']
        self.b['plan']['flex']={'version':1,'windows':[],'meals':[],'feedback':[],'overrides':[{'load':'main','mode':'unchanged'}]}
        self.assertFalse(self.actions(self.run_plan(assignment())))
    def test_thermal_incompatible_choices_are_explicit(self):
        self.b['config']['loads']['ac']['thermal']=dict(DEFAULT_THERMAL)
        for mode in ('scheduled','unchanged'):
            with self.assertRaisesRegex(PlanError,'temporary_climate_policy'):self.run_plan(assignment(hvac=mode))
        self.assertTrue(self.run_plan(assignment(hvac='temperature'))['complete'])
    def test_invalid_times_and_multiday(self):
        with self.assertRaises(PlanError):self.run_plan(assignment(start='2027-01-07T22:30:00'))
        with self.assertRaises(PlanError):self.run_plan(assignment(start='2027-01-07T22:30:00+03:00'))
        p=self.b['plan'];r=self.run_plan(assignment(end=p['snapshot']['end']))
        self.assertTrue(r['complete'])
    def test_draft_export_roundtrip_and_note_digest(self):
        r=self.run_plan(assignment());b=json.loads(json.dumps(self.b))
        self.assertEqual(r,compile_schedule(**b))
        self.assertNotEqual(r['digest'],self.run_plan(assignment(note='Different dated note'))['digest'])
        self.assertNotIn('temporary_usage',fixture()['plan'])

if __name__=='__main__':unittest.main()

class TemporaryEdgeTests(unittest.TestCase):
    setUp = TemporaryUsageTests.setUp
    run_plan = TemporaryUsageTests.run_plan
    actions = TemporaryUsageTests.actions
    def test_shared_assignments_preserve_another_rooms_sleep_demand(self):
        self.b['config']['loads']['ac']['climate_rooms']=['family','study']
        r=self.run_plan(assignment(),assignment(id='study_unused',room='study',lighting='ordinary',hvac='none'))
        self.assertEqual(self.actions(r,'ac'),[('2027-01-07T22:00:00+02:00','on'),('2027-01-08T12:00:00+02:00','off')])
    def test_malformed_assignments_are_validation_errors(self):
        for value in (None, {}, False, 'invalid', [None]):
            self.b['plan']['temporary_usage']=value
            with self.subTest(value=value), self.assertRaises(PlanError):compile_schedule(**self.b)
    def test_disabled_sleep_source_is_not_silently_inherited(self):
        self.b['config']['loads']['bed_ac']['climate_disabled']=True
        with self.assertRaisesRegex(PlanError,'temporary_sleep_policy'):self.run_plan(assignment())
    def test_digest_includes_effective_room_device_mapping(self):
        a=self.run_plan(assignment(hvac='ordinary'))
        self.b['config']['loads']['night']['display']['role']='appliance'
        b=self.run_plan(assignment(hvac='ordinary'))
        self.assertNotEqual(a['events'],b['events']);self.assertNotEqual(a['digest'],b['digest'])
    def test_flexible_activity_is_suppressed_only_inside_interval(self):
        p=self.b['plan'];p['flex']={'version':1,'windows':[{'id':'play','room':'family','segment':'day_1','category':'recreation','start':'2027-01-08T08:30:00+02:00','end':'2027-01-08T10:30:00+02:00','targets':['main'],'hvac':[],'policy':'none','comfort':{'mode':'cool','target':23,'tolerance':1,'hysteresis':.5,'minimum_on':15,'minimum_off':10,'sensor':'','unit':'C','signals':[]},'release':'off','home_only':True,'sleep_conflict':'allow','initial_state':'review','resume':'unknown'}],'meals':[],'overrides':[],'feedback':[]}
        r=self.run_plan(assignment());self.assertNotIn(('2027-01-08T08:30:00+02:00','on'),self.actions(r));self.assertIn(('2027-01-08T09:00:00+02:00','on'),self.actions(r))
    def test_shared_dependency_lighting_rejected(self):
        self.b['config']['groups']['sleep']['rules'].append({'id':'dependency','targets':['main'],'start':{'anchor':'use_start','offset_minutes':0},'end':{'anchor':'use_end','offset_minutes':0},'action':{'type':'state','state':'on'},'release':{'type':'state','state':'off'}})
        self.b['plan']['room_uses']=[{'id':'bed','room':'bedroom','purpose':'sleeping','control':'planner','profile':'sleep','segment':'day_1','start':'2027-01-07T22:00:00+02:00','end':'2027-01-08T08:00:00+02:00'}]
        with self.assertRaisesRegex(PlanError,'temporary_shared'):self.run_plan(assignment())
    def test_dst_elapsed_interval_and_ambiguous_offsets(self):
        p=self.b['plan'];p['snapshot']={'schema_version':2,'period_id':'dst','timezone':'America/New_York','observance':'diaspora','source':{'id':'fixture','version':'1'},'preparation_start':'2027-11-06T15:00:00-04:00','start':'2027-11-06T17:00:00-04:00','end':'2027-11-07T18:00:00-05:00','segments':[{'id':'day_1','kind':'yom_tov','start':'2027-11-06T17:00:00-04:00','end':'2027-11-07T18:00:00-05:00','candle_lighting':'2027-11-06T16:40:00-04:00','sunrise':'2027-11-07T06:00:00-05:00'}]}
        p['availability']=[{'id':'home','start':p['snapshot']['preparation_start'],'end':p['snapshot']['end'],'state':'home'}];p['groups']=[];p['meals']=[{'id':'none','segment':'day_1','kind':'daytime','choice':'none','groups':[],'start':'2027-11-07T12:00:00-05:00','end':'2027-11-07T13:00:00-05:00'}]
        self.b['config']['groups'].pop('ordinary')
        r=self.run_plan(assignment(start='2027-11-07T01:30:00-04:00',end='2027-11-07T01:30:00-05:00'))
        self.assertTrue(r['complete']);self.assertEqual(self.actions(r,'ac'),[('2027-11-07T01:00:00-04:00','on'),('2027-11-07T01:30:00-05:00','off')])
    def test_final_thermal_release_and_scheduled_no_shutoff(self):
        self.b['config']['post_shutoff']=False;self.b['config']['groups']['ordinary']['rules']=[]
        end=self.b['plan']['snapshot']['end'];a=assignment(end=end)
        self.assertEqual(len(self.actions(self.run_plan(a),'ac')),1)
        self.b['config']['loads']['ac']['thermal']=dict(DEFAULT_THERMAL)
        self.assertEqual(self.actions(self.run_plan(a),'ac')[-1],(end,'off'))
