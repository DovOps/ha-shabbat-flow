"""Daytime request validation against synthetic schedules."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from shabbat_flow.compiler import PlanError
from shabbat_flow.schedule import compile_schedule


class DaytimeTests(unittest.TestCase):
    def setUp(self):
        example = json.loads((Path(__file__).parents[1]/'examples/period-preview.json').read_text())
        self.config, self.plan = example['config'], example['plan']
        self.plan['room_uses'] = []
        self.config['loads']['room_a_hvac']['display'] = dict(room='room_a',role='hvac',area_type='room')
        self.config['daytime_defaults'] = {'room_a':{'hvac':True}}

    def test_different_sleep_settings_need_explicit_resolution(self):
        c = self.config
        profile = deepcopy(c['profiles']['room_a_standard'])
        group = deepcopy(c['groups'][profile['groups'][0]])
        group['rules'][0]['action']['temperature'] = 24
        c['groups']['second'] = group
        c['profiles']['second'] = {**profile,'groups':['second']}
        for _ in range(2):
            with self.assertRaisesRegex(PlanError,'event_conflict'):
                compile_schedule(c,self.plan)
            c['profiles'] = dict(reversed(c['profiles'].items()))
        c['daytime_defaults']['room_a']['hvac'] = False
        self.assertTrue(compile_schedule(c,self.plan)['complete'])

    def test_unchanged_and_away_create_no_extra_commands(self):
        c,p = self.config,self.plan
        def actions():
            return [e for e in compile_schedule(c,p)['events'] if e['physical_id']=='room_a_hvac']
        self.assertTrue(actions())
        p['flex'] = dict(version=1, windows=[], meals=[], feedback=[],overrides=[dict(load='room_a_hvac',mode='unchanged')])
        self.assertEqual(actions(),[])
        del p['flex']
        p['groups'] = []
        for meal in p['meals']:
            meal['choice'] = 'away'
        for entry in p['availability']:
            entry['state'] = 'away'
        self.assertEqual(actions(),[])

    def test_existing_control_conflict(self):
        seg = self.plan['snapshot']['segments'][0]
        self.plan['room_uses'] = [dict(id='other',room='room_a',purpose='sleeping',profile=None,
            control='existing',segment=seg['id'],start=seg['sunrise'],end=seg['end'])]
        result = compile_schedule(self.config,self.plan)
        self.assertFalse(result['complete'])
        self.assertEqual(result['issues'][0]['code'],'room_overlap')
