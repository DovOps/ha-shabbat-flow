"""Fictional outdoor systems; pure validation and thermal policy."""
import json
from copy import deepcopy
from pathlib import Path
import unittest
from shabbat_flow.climate_policy import DEFAULT_THERMAL, validate_platforms, resolve_platform, platform_desired_mode
from shabbat_flow.schedule import compile_schedule
from shabbat_flow.compiler import PlanError


def group(members):
    return dict(name='Example outdoor system',members=members,strategy='cool',conflict='suppress',threshold_c=20,fallback='cool',weather=None)


class PlatformPolicyTests(unittest.TestCase):
    def setUp(self):
        self.bundle=json.loads((Path(__file__).parents[1]/'examples/period-preview.json').read_text())

    def test_weather_boundary_units_and_dated_fallback(self):
        snapshot=self.bundle['plan']['snapshot'];g=group(['room_a_hvac']);g['strategy']='weather'
        self.assertEqual(resolve_platform(g,snapshot)['basis'],'fallback')
        g['weather']=dict(temperature=68,unit='F',start=snapshot['preparation_start'],end=snapshot['end'])
        self.assertEqual(resolve_platform(g,snapshot)['mode'],'heat')
        g['weather']['temperature']=69
        self.assertEqual(resolve_platform(g,snapshot)['mode'],'cool')
        g['weather']['end']='other period';g['fallback']='heat'
        self.assertEqual(resolve_platform(g,snapshot),dict(name=g['name'],mode='heat',basis='fallback',conflict='suppress'))

    def test_membership_validation_and_no_lighting_changes(self):
        before=compile_schedule(**self.bundle)
        self.bundle['config']['climate_platforms']={'system':group(['room_a_hvac','room_b_hvac'])}
        self.assertEqual(before['events'],compile_schedule(**self.bundle)['events'])
        for fault in ('duplicate','lighting','missing','nonfinite','weather','empty'):
            with self.subTest(fault=fault):
                b=deepcopy(self.bundle);g=b['config']['climate_platforms']['system']
                if fault=='duplicate':b['config']['climate_platforms']['another']=deepcopy(g)
                if fault=='lighting':g['members']=[next(l['physical_id'] for l in b['config']['loads'].values() if l['kind']=='binary')]
                if fault=='missing':g['members']=['not_mapped']
                if fault=='nonfinite':g['threshold_c']=float('nan')
                if fault=='weather':g['weather']={'temperature':12}
                if fault=='empty':g['members']=[]
                with self.assertRaises(PlanError):validate_platforms(b['config'])

    def test_thermal_alignment_does_not_convert_opposite_demand(self):
        d={'thermal':{**DEFAULT_THERMAL,'direction':'auto'},'platform':{'mode':'cool','conflict':'align'}}
        def wanted(current,temp):return platform_desired_mode(d,current,measured=temp,target=22,unit='C')
        self.assertEqual(wanted('off',18),'off')
        self.assertEqual(wanted('off',26),'cool')
        self.assertEqual(wanted('cool',22),'off')
        d['platform']['mode']='heat';d['thermal']['direction']='cool'
        self.assertEqual(wanted('off',18),'heat')
        self.assertEqual(wanted('off',26),'off')
        self.assertEqual(wanted('heat',21.8),'off')
        d['platform']['conflict']='suppress'
        self.assertEqual(wanted('off',18),'off')
        self.assertEqual(wanted('off',26),'off')
        d['thermal']['direction']='auto'
        self.assertEqual(wanted('off',18),'heat')
        self.assertEqual(wanted('off',26),'off')
