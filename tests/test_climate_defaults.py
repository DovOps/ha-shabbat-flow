"""Instance defaults and heating-only behavior use fictional plan snapshots."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from shabbat_flow.climate_policy import DEFAULT_THERMAL, desired_mode, validate_thermal, validate_climate_defaults, apply_climate_defaults
from shabbat_flow.schedule import validate_configuration
from shabbat_flow.compiler import PlanError

class ClimateDefaultsTests(unittest.TestCase):
    def test_new_and_saved_temperature_policy_thresholds(self):
        policy=validate_thermal(DEFAULT_THERMAL)
        self.assertEqual(policy,dict(direction='cool',start_delta=1.5,stop_delta=0.5,unit='C',
                                     minimum_on=60,minimum_off=30,target_source='live'))
        self.assertEqual(desired_mode(policy,'off',24.5,23,'C'),'off')
        self.assertEqual(desired_mode(policy,'off',24.6,23,'C'),'cool')
        self.assertEqual(desired_mode(policy,'cool',23.5,23,'C'),'off')
        saved=validate_thermal({**policy,'minimum_on':5,'minimum_off':5,'start_delta':2})
        self.assertEqual(desired_mode(saved,'off',24.6,23,'C'),'off')

    def test_heating_only_thresholds_units_and_no_cooling(self):
        p={**DEFAULT_THERMAL,'direction':'heat'}
        validate_thermal(p)
        for current,temp,wanted in [('off',20.5,'off'),('off',20.4,'heat'),('heat',21,'heat'),('heat',21.5,'off'),('off',28,'off'),('cool',28,'off')]:
            self.assertEqual(desired_mode(p,current,temp,22,'C'),wanted)
        self.assertEqual(desired_mode(p,'off',65,72,'F'),'heat')
        self.assertEqual(desired_mode(p,'heat',72,72,'F'),'off')

    def test_shared_defaults_no_implicit_dynamic_and_no_mutation(self):
        for value in [False,{}, {'scope':'one_system','direction':'auto','conflict':'align'}, {'scope':'per_plan','direction':'dry','conflict':'align'}]:
            with self.assertRaises(PlanError):validate_climate_defaults(value)
        b=json.loads((Path(__file__).parents[1]/'examples/period-preview.json').read_text());config=b['config']
        config['loads']['room_a_hvac'].update(kind='hvac_power',capabilities={},thermal=deepcopy(DEFAULT_THERMAL),climate_disabled=True)
        # Legacy profile actions must also be converted for a valid power-only fixture.
        for group in config['groups'].values():
            for rule in group['rules']:
                if rule['targets']==['room_a_hvac']:
                    for k in ['action','release']:
                        if rule[k]:rule[k]={'type':'hvac_power','state':'off' if rule[k]['mode']=='off' else 'on'}
        before=deepcopy(config);d={'scope':'one_system','direction':'heat','conflict':'align'}
        result=apply_climate_defaults(config,d);validate_configuration(result)
        self.assertEqual(config,before)
        self.assertEqual(result['groups'],config['groups']);self.assertEqual(result['profiles'],config['profiles'])
        self.assertTrue(result['loads']['room_a_hvac']['climate_disabled'])
        self.assertEqual(result['loads']['room_a_hvac']['thermal'],{**DEFAULT_THERMAL,'direction':'heat'})
        self.assertEqual(result['climate_platforms']['whole_home']['members'],['room_a_hvac','room_b_hvac'])
        self.assertEqual(apply_climate_defaults(config,None),config)
        independent=apply_climate_defaults(result,{'scope':'per_plan','direction':'auto','conflict':'suppress'})
        self.assertEqual(independent['climate_platforms'],result['climate_platforms'])
        self.assertEqual(independent['loads']['room_a_hvac']['thermal']['direction'],'auto')

    def test_persistent_topology_groups_keep_membership_and_validate_duplicates(self):
        config=json.loads((Path(__file__).parents[1]/'examples/period-preview.json').read_text())['config']
        value={'scope':'groups','direction':'heat','conflict':'align','systems':{'outdoor_a':{'name':'Example outdoor unit','members':['room_a_hvac','room_b_hvac']}}}
        result=apply_climate_defaults(config,value);validate_configuration(result)
        self.assertEqual(result['climate_platforms']['outdoor_a']['members'],['room_a_hvac','room_b_hvac'])
        self.assertEqual(result['climate_platforms']['outdoor_a']['strategy'],'heat')
        self.assertEqual(result['loads'],config['loads']);self.assertEqual(result['groups'],config['groups'])
        for invalid in [{**value,'direction':'auto'},{**value,'systems':{'a':{'name':'Empty','members':[]}}},{**value,'systems':{**value['systems'],'b':{'name':'Duplicate','members':['room_a_hvac']}}}]:
            with self.assertRaises(PlanError):validate_climate_defaults(invalid)
        validate_climate_defaults({'scope':'groups','direction':'auto','conflict':'align','systems':{}})
