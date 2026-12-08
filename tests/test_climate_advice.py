from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import unittest
from shabbat_flow.climate_advice import analyze_forecast, period_defaults, period_choice
from shabbat_flow.compiler import PlanError

SNAP = json.loads((Path(__file__).parents[1]/'examples/period-preview.json').read_text())['plan']['snapshot']

def rows(snapshot=SNAP, temperature=15):
    at=datetime.fromisoformat(snapshot['preparation_start']).replace(minute=0,second=0)
    end=datetime.fromisoformat(snapshot['end']);result=[]
    while at < end:
        result.append({'datetime':at.isoformat(),'temperature':temperature});at+=timedelta(hours=1)
    return result

class AdviceTests(unittest.TestCase):
    def test_cold_warm_mild_boundaries_and_no_dynamic_selection(self):
        for temp,direction,reason in [(18.5,'heat','cold'),(18.6,'cool','bias'),(22,'cool','bias'),(22.1,'cool','warm')]:
            a=analyze_forecast(SNAP,rows(temperature=temp),'C',[21.5,22])
            self.assertEqual((a['direction'],a['reason']),(direction,reason))
            self.assertEqual(a['night']['coverage_percent'],100)
            self.assertEqual(a['day']['coverage_percent'],100)
        mixed=rows();mixed[len(mixed)//2]['temperature']=24
        self.assertEqual(analyze_forecast(SNAP,mixed,'C',[22])['direction'],'cool')
        self.assertEqual(analyze_forecast(SNAP,rows(temperature=66.2),'F',[22])['direction'],'heat')
        self.assertEqual(analyze_forecast(SNAP,rows(temperature=20),'C',[22],margin_c=1)['direction'],'heat')

    def test_missing_malformed_duplicate_and_partial_forecasts_never_recommend_heat(self):
        complete=rows()
        for samples in [[],complete[1:],complete[:-1],complete[:4]+complete[5:],[{'temperature':15,'datetime':'2027-01-08T15:00:00'}],complete+[dict(complete[0],temperature=26)]]:
            self.assertIsNone(analyze_forecast(SNAP,samples,'C',[22])['direction'])
        for bad in [float('nan'),True,'15',None,-100]:
            samples=deepcopy(complete);samples[2]['temperature']=bad
            self.assertIsNone(analyze_forecast(SNAP,samples,'C',[22])['direction'])
        for delta in [True,None,0,11,float('nan')]:
            with self.assertRaises(PlanError):analyze_forecast(SNAP,complete,'C',[22],margin_c=delta)
        self.assertIsNone(analyze_forecast(SNAP,complete,'unknown',[22])['direction'])

    def test_fallback_targets_and_future_dated_choice_preserve_defaults(self):
        advice=analyze_forecast(SNAP,rows(),'C',[],2)
        self.assertTrue(advice['fallback_targets']);self.assertEqual(advice['target_low_c'],21.5)
        now=datetime.fromisoformat(SNAP['start'])-timedelta(days=1)
        choice=period_choice(SNAP,'heat',now)
        settings={'climate_defaults':{'scope':'one_system','direction':'cool','conflict':'align'},'climate_period':choice}
        before=deepcopy(settings)
        self.assertEqual(period_defaults(settings,SNAP)['direction'],'heat');self.assertEqual(settings,before)
        self.assertEqual(period_defaults(settings,{**SNAP,'end':'another date'})['direction'],'cool')
        for mode in ['auto',None,'dry']:
            with self.assertRaises(PlanError):period_choice(SNAP,mode,now)
        with self.assertRaises(PlanError):period_choice(SNAP,'cool',datetime.fromisoformat(SNAP['start']))

    def test_timezone_day_night_ranges(self):
        samples=rows()
        for r in samples:r['temperature']=25 if 7<=datetime.fromisoformat(r['datetime']).hour<19 else 10
        a=analyze_forecast(SNAP,samples,'C',[22])
        self.assertEqual(a['day']['high_c'],25);self.assertEqual(a['night']['low_c'],10)

    def test_dst_period_covers_elapsed_hours_without_a_false_gap(self):
        snap={'schema_version':2,'period_id':'example_dst','timezone':'Europe/London','observance':'diaspora',
              'source':{'id':'fictional','version':'1'},'preparation_start':'2027-03-27T16:30:00+00:00',
              'start':'2027-03-27T17:00:00+00:00','end':'2027-03-28T18:00:00+01:00',
              'segments':[{'id':'day_1','kind':'shabbat','start':'2027-03-27T17:00:00+00:00',
                           'end':'2027-03-28T18:00:00+01:00','candle_lighting':'2027-03-27T17:00:00+00:00','sunrise':'2027-03-28T07:00:00+01:00'}]}
        a=analyze_forecast(snap,rows(snap),'C',[22])
        self.assertEqual(a['direction'],'heat');self.assertEqual(a['night']['coverage_percent'],100)
