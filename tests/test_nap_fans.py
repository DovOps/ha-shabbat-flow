"""Dated bedroom fans use sleep times, independent of the climate lead."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from shabbat_flow.compiler import PlanError
from shabbat_flow.rehearsal import catalog
from shabbat_flow.schedule import compile_schedule


class NapFanTests(unittest.TestCase):
    def setUp(self):
        bundle = json.loads((Path(__file__).parents[1] / 'examples/period-preview.json').read_text())
        self.config, self.plan = bundle['config'], bundle['plan']
        self.config['nap_sleep_fans'] = True
        self.fan = self.config['loads']['fan'] = {
            'label': {'en': 'Ceiling fan', 'he': 'מאוורר תקרה'},
            'physical_id': 'fan', 'kind': 'binary', 'capabilities': {}, 'owner': 'planner',
            'display': {'room': 'room_a', 'role': 'fan', 'area_type': 'room'},
            'sleep_fan_default': 'on',
        }
        self.overnight = self.plan['room_uses'][0]
        self.plan['room_uses'] = []
        self.nap = dict(id='nap_1', room='room_a', profile='room_a_standard', segment='day_1',
                        start='2027-01-08T14:00:00+02:00', end='2027-01-08T16:00:00+02:00',
                        lead_minutes=15, bathroom_targets=[])
        self.plan['naps'] = [self.nap]

    def compile(self):
        result = compile_schedule(self.config, self.plan)
        self.assertTrue(result['complete'])
        return result

    def actions(self):
        return [(e['local'], e['action']['state']) for e in self.compile()['events'] if e['physical_id']=='fan']

    def test_night_and_nap_restart_independently_of_climate(self):
        self.plan['room_uses'] = [self.overnight]
        self.overnight['hvac_end'] = '2027-01-08T14:30:00+02:00'
        expected = [(v[edge], state) for v in (self.overnight, self.nap)
                    for edge, state in [('start','on'), ('end','off')]]
        self.assertEqual(self.actions(), expected)
        self.overnight['sleep_fan_overrides'] = {'fan':'none'}
        self.assertEqual(self.actions(), expected[2:])
        self.plan['room_uses'] = []
        result = self.compile()
        hvac = self.config['loads']['room_a_hvac']['physical_id']
        self.assertEqual(next(e['local'] for e in result['events'] if e['physical_id']==hvac),
                         '2027-01-08T13:45:00+02:00')
        for event in result['events']:
            if event['physical_id']=='fan':
                self.assertEqual(event['intent'], 'set_state')
                self.assertEqual(event['reasons'][0]['kind'], 'nap')
        self.config['loads']['room_a_hvac']['climate_disabled'] = True
        self.assertEqual(self.actions(), expected[2:])
        self.assertIn('nap', {kind for m in catalog({'plan':self.plan,'config':self.config})['moments']
                              for kind in m['kinds']})

    def test_earlier_snapshots_and_one_nap_exceptions(self):
        del self.config['nap_sleep_fans']
        baseline = self.compile()
        self.assertEqual(self.actions(), [])
        self.nap['sleep_fan_overrides'] = {'fan':'on'}
        self.assertEqual(self.actions(), [(self.nap['start'], 'on'), (self.nap['end'], 'off')])
        del self.nap['sleep_fan_overrides']
        self.assertEqual(self.compile(), baseline)
        self.config['nap_sleep_fans'] = True
        before = deepcopy(self.plan)
        self.assertEqual([e for e in self.compile()['events'] if e['physical_id'] != 'fan'], baseline['events'])
        self.assertEqual(self.plan, before)
        self.nap['sleep_fan_overrides'] = {'fan':'none'}
        self.assertEqual(self.actions(), [])
        self.nap['sleep_fan_overrides'] = {'fan':'off'}
        self.assertEqual(self.actions(), [(self.nap['start'], 'off')])
        self.config['loads']['room_a_hvac']['climate_disabled'] = True
        moments = catalog({'plan':self.plan, 'config':self.config})['moments']
        self.assertTrue(any('nap' in m['kinds'] for m in moments))
        self.assertFalse(any('wake' in m['kinds'] for m in moments))
        del self.nap['sleep_fan_overrides']
        self.fan['sleep_fan_default'] = 'off'
        self.assertEqual(self.actions(), [(self.nap['start'], 'off')])
        del self.fan['sleep_fan_default']
        self.assertEqual(self.actions(), [])

    def test_adjacent_overlapping_and_disjoint_naps(self):
        second = dict(self.nap, id='nap_2', end='2027-01-08T16:30:00+02:00')
        self.plan['naps'].append(second)
        for hour in ('15:00', '16:00'):
            second['start'] = '2027-01-08T'+hour+':00+02:00'
            self.assertEqual(self.actions(), [(self.nap['start'], 'on'), (second['end'], 'off')])
        second['start'] = '2027-01-08T16:15:00+02:00'
        self.nap['sleep_fan_overrides'] = {'fan':'none'}
        self.assertEqual(self.actions(), [(second['start'], 'on'), (second['end'], 'off')])

    def test_strict_mapping_and_conflicts(self):
        for overrides in ([], None, {'room_a_hvac':'on'}, {'fan':'inherit'}, {'missing':'on'}):
            self.nap['sleep_fan_overrides'] = overrides
            with self.assertRaises(PlanError):
                self.compile()
        self.nap['sleep_fan_overrides'] = {'fan':'on'}
        self.fan['display']['room'] = next(room for room in self.config['rooms'] if room != 'room_a')
        with self.assertRaises(PlanError):
            self.compile()
        self.fan['display']['room'] = 'room_a'
        del self.nap['sleep_fan_overrides']
        self.config['loads']['alias'] = deepcopy(self.fan)
        with self.assertRaises(PlanError):
            self.compile()
        del self.config['loads']['alias']
        flex = self.plan['flex'] = dict(version=1, windows=[], overrides=[], meals=[], feedback=[])
        for mode in ('unchanged', 'replace'):
            flex['overrides'] = [{'load':'fan','mode':mode}]
            with self.assertRaisesRegex(PlanError, 'sleep_fan_conflict'):
                self.compile()
        self.nap['sleep_fan_overrides'] = {'fan':'none'}
        self.assertEqual(self.actions(), [])
        flex['overrides'] = []
        flex['windows'] = [dict(
            id='fan_watch', room='room_a', segment='day_1', category='fan', targets=['fan'],
            start=self.nap['start'], end=self.nap['end'], hvac=[], policy='none',
            comfort=dict(mode='cool', target=22, tolerance=1, hysteresis=.5, minimum_on=60,
                         minimum_off=30, sensor='', unit='C', signals=[]),
            release='off', home_only=True, sleep_conflict='allow', initial_state='review', resume='unknown')]
        del self.nap['sleep_fan_overrides']
        with self.assertRaisesRegex(PlanError, 'sleep_fan_conflict'):
            self.compile()
