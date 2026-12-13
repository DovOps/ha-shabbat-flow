"""Loopback-only fictional gallery fixture. Never connects to Home Assistant."""
import argparse
import time
import json
import importlib.util
from copy import deepcopy
from datetime import datetime, timezone
from shabbat_flow.server import Handler, ThreadingHTTPServer, ROOT, WEB

areas = [('room_a', 'Room A / חדר א׳', 'bedroom'), ('family_room', 'Family room / חדר משפחה', 'common_area'), ('bathroom', 'Bathroom / חדר רחצה', 'bathroom')]
entities=[]
rooms={}
for aid,name,kind in areas:
    roles={}
    for role,domain,label in [('main_lights','light','Main / ראשי'),('night_lights','light','Night / לילה'),('hvac','climate','HVAC / מיזוג'),('fans','fan','Ceiling fan / מאוורר תקרה')]:
        if role=='fans' and kind!='bedroom':roles[role]=[];continue
        if kind=='bathroom' and role=='hvac':roles[role]=[];continue
        eid=f'{domain}.{aid}_{role}'
        roles[role]=[eid]
        entities.append(dict(id=eid,entity_id=eid,name=label,domain=domain,area_id=aid,available=True,disabled=False,labels=[role],capabilities={'hvac_modes':['off','heat','cool'],'fan_modes':['auto']}))
    rooms[aid]={'enabled':True,'setup':{'status':'ready','area_type':{'bedroom':'room','common_area':'common'}.get(kind,kind),'service':kind!='bedroom','home':kind=='bathroom','bathroom_timing':{'bathroom':'use_window'}},'purposes':['sleeping'] if kind=='bedroom' else [],'roles':roles,'shared_areas':['bathroom'] if kind=='bedroom' else [],'hvac':{'mode':'none','temperature':None,'fan_mode':None,'lead_minutes':60}}
fixture={'observed_at':datetime.now(timezone.utc).isoformat(),'issues':[],'inventory':{'revision':'fictional','timezone':'Asia/Jerusalem','areas':[{'id':a,'name':n,'labels':[k],'floor_id':'floor'} for a,n,k in areas],'floors':[{'id':'floor','name':'Example floor / קומת הדגמה'}],'labels':[{'id':v,'name':v} for v in ['main_lights','night_lights','fans','bedroom','common_area','bathroom']],'entities':entities},'settings':{'revision':1,'rooms':rooms,'label_filters':{'main_lights':'main_lights','night_lights':'night_lights','bathroom':'main_lights'},'post_shutoff':False}}
# Public screenshots and performance checks use only fictional capabilities/devices.
dependencies=[{'id':i,'requirement':r,'hint':i,'ready':True,'detected':True,'status':'ready'} for i,r in [('core','required'),('areas','required_for_rooms'),('calendar','preferred'),('twilio','optional'),('push','optional'),('external_url','optional'),('climate','required_for_climate'),('weather','optional'),('temperature','optional'),('labels','optional'),('automations','optional'),('issur','optional')]]
study_sources={'climates':[{'entity_id':f'climate.zone_{i}','name':f'Zone {i}','area_id':f'area_{i}','area_name':f'Room {i}'} for i in range(100)],'lights':[{'entity_id':f'switch.signal_{i}','name':f'Signal {i}','area_id':f'area_{i%100}'} for i in range(2000)],'references':[],'weather':[]}
activity_examples = False
delay_ms = 0
calendar_delay_ms = 0
fail_household = False
example_runs = [
    {'id': 'a'*32, 'kind': 'plan', 'status': 'scheduled', 'start': '2027-01-08T15:30:00+02:00', 'end': '2027-01-09T18:00:00+02:00', 'timezone': 'Asia/Jerusalem'},
    {'id': 'b'*32, 'kind': 'climate_study', 'status': 'observing', 'start': '2027-01-08T09:00:00+02:00', 'end': '2027-01-09T09:00:00+02:00', 'timezone': 'Asia/Jerusalem'},
]
# Minimal, explicitly fictional report data for gallery and review UX checks.
spec=importlib.util.spec_from_file_location('sf_report_fixture',ROOT/'custom_components/shabbat_flow/reports.py')
report_model=importlib.util.module_from_spec(spec);spec.loader.exec_module(report_model)
report_run={'id':'c'*32,'kind':'plan','mode':'observe','status':'completed','start':'2027-01-08T14:20:00Z','end':'2027-01-09T15:30:00Z','snapshot_hash':'fictional-plan-revision','bundle':{'config':{'rooms':{'room_a':{'en':'Room A','he':'חדר א׳'}},'loads':{'main':{'physical_id':'p','display':{'room':'room_a'}}}},'plan':{'snapshot':{'timezone':'Asia/Jerusalem'}}},'summary':{'p':{'matched_seconds':42000,'mismatched_seconds':1800,'unknown_seconds':600,'unplanned_seconds':300}},'mapping':{'p':{'entity_id':'light.example'}},'preview':{'events':[]},'event_checks':{'one':{'outcome':'matched'},'two':{'outcome':'mismatched'}},'gaps':[]}
report_review={'revision':0,'value':None,'history':[]}
def report_fixture():return {'run':deepcopy(report_run),'climate_summary':report_model.climate_summary(report_run),'performance':report_model.performance(report_run),'review':deepcopy(report_review),'mode':'observe','device_commands_sent':0}
# Immutable fictional saved run for read-only UX verification (no actuator adapter).
from shabbat_flow.schedule import compile_schedule
frozen_bundle=json.loads((ROOT/'examples/period-preview.json').read_text())
for load in frozen_bundle['config']['loads'].values():
    load.setdefault('display',{'room':next(iter(frozen_bundle['config']['rooms'])),'role':'main_lights','area_type':'room'})
frozen_preview=compile_schedule(**frozen_bundle)
frozen_physical=next(e['physical_id'] for e in frozen_preview['events'])
frozen_events=[e for e in frozen_preview['events'] if e['physical_id']==frozen_physical]
frozen_run={'id':'d'*32,'status':'armed','revision':1,'snapshot_hash':'fictional-saved-snapshot','bundle':frozen_bundle,
            'start':frozen_bundle['plan']['snapshot']['preparation_start'],'end':frozen_bundle['plan']['snapshot']['end'],
            'timezone':frozen_bundle['plan']['snapshot']['timezone'],'included':[frozen_physical],
            'excluded':sorted({v['physical_id'] for v in frozen_bundle['config']['loads'].values()}-{frozen_physical}),
            'mapping':{frozen_physical:{'entity_id':'light.saved_fixture','name':{'en':'Saved fixture light','he':'תאורה שמורה להדגמה'}}},
            'events':frozen_events,'ledger':{},'blocked':{}}
spec=importlib.util.spec_from_file_location('sf_armed_fixture',ROOT/'custom_components/shabbat_flow/armed_plan.py')
armed_model=importlib.util.module_from_spec(spec);spec.loader.exec_module(armed_model)
class GalleryHandler(Handler):
    def do_POST(self):
        if not self.permitted(): return
        if self.path=='/api/v2/household_plan':
            self.rfile.read(int(self.headers.get('Content-Length','0')))
            self.reply(200,deepcopy(frozen_bundle));return
        if self.path=='/api/v2/rehearsal':
            body=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0'))))
            from shabbat_flow.rehearsal import catalog,project
            if body.get('op')=='source' and body.get('id')==frozen_run['id']:self.reply(200,{'id':frozen_run['id'],'status':frozen_run['status'],'bundle':frozen_run['bundle']});return
            if body.get('op')=='catalog':self.reply(200,catalog(body['bundle'],frozen_run['events'] if body.get('source_run')==frozen_run['id'] else None));return
            if body.get('op')=='review':
                b=body['bundle'];selection=body['selection'];r=project(b,selection['at'],selection['mode'],selection['areas'],frozen_run['events'] if selection.get('source_run')==frozen_run['id'] else None)
                r.update(selection=selection,review_digest='fictional-review',reviewed_at=datetime.now(timezone.utc).isoformat(),can_apply=False,restore_of=None,unknown_sources=[],mapping={},source_fingerprint='fictional')
                for row in r['rows']:row.update(entity_id='light.example',before={'state':'off','context_id':None},reasons=[row['reason']] if row['reason'] else [],writers=[])
                self.reply(200,r);return
            self.reply(400,{'error':'fixture_read_only'});return
        if self.path=='/api/v2/execution':
            body=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0'))))
            if body.get('op') in ('visual','export'):
                if body.get('id')!=frozen_run['id']:self.reply(400,{'error':'execute_missing'});return
                self.reply(200,armed_model.project(frozen_run) if body['op']=='visual' else frozen_run);return
            if body.get('op') not in ('review','readiness'):self.reply(400,{'error':'fixture_read_only'});return
            bundle=body['bundle'];preview=compile_schedule(**bundle);snap=bundle['plan']['snapshot']
            loads=[]
            for v in bundle['config']['loads'].values():
                physical=v['physical_id'];events=[e for e in preview['events'] if e['physical_id']==physical]
                loads.append({'physical_id':physical,'entity_id':'light.fixture','name':v['label'],'reasons':[] if v['kind']=='binary' else ['execute_unsupported'],'writers':[],'first_event':events[0] if events else None,'last_event':events[-1] if events else None})
            included={v['physical_id'] for v in loads if v['first_event'] and not v['reasons']}
            self.reply(200,{'has_home':any(a['state']=='home' for a in bundle['plan']['availability']),'start':snap['preparation_start'],'end':snap['end'],'deadline':snap['preparation_start'],'unknown_sources':[],'review_digest':'fictional','loads':loads,'events':[e for e in preview['events'] if e['physical_id'] in included]});return
        if self.path=='/api/v2/observe':
            body=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0'))))
            if body.get('op')=='status':self.reply(200,{'execution':{'error':None,'runs':[]},'runs':example_runs if activity_examples else []});return
            if body.get('op')=='reports':
                self.reply(200,{'runs':[{'id':report_run['id'],'kind':'plan','status':'completed','start':report_run['start'],'end':report_run['end'],'timezone':'Asia/Jerusalem','reviewed':report_review['value'] is not None,'performance':report_model.performance(report_run)['totals'],'climate_summary':report_model.climate_summary(report_run)},*example_runs]});return
            if body.get('op')=='export' and body.get('id')==report_run['id']:self.reply(200,report_fixture());return
            if body.get('op')=='review' and body.get('id')==report_run['id']:
                if body['revision']!=report_review['revision']:self.reply(409,{'error':'observe_review_conflict'});return
                report_review.update(value=body['value'],revision=report_review['revision']+1,updated_at='2027-01-10T12:00:00Z');self.reply(200,report_review);return
            if body.get('op')=='dependencies': self.reply(200,{'dependencies':dependencies});return
            if body.get('op')=='sms_get':
                self.reply(200,{'settings':{'enabled':False,'push_enabled':False,'climate':True,'plan':True,'started':True,'stopped':True,'completed':True,'report_link':True,'armed_reminder_enabled':False,'armed_push_services':[],'armed_sms_recipients':[],'reminder_enabled':False,'reminder_offsets':[180,60,30],'sender':'','push_service':'','recipient':'','language':'en'},'capability':{'available':True,'push_available':True,'report_url_available':True,'reminder_available':True,'senders':[],'push_services':[]},'events':[]});return
            self.reply(400,{'error':'fixture_read_only'});return
        super().do_POST()

    def do_GET(self):
        if not self.permitted(): return
        path=self.path.split('?')[0]
        if path.startswith('/api/') and delay_ms: time.sleep(delay_ms/1000)
        if path in ('/api/v2/calendar','/api/v2/upcoming') and calendar_delay_ms: time.sleep(calendar_delay_ms/1000)
        if path=='/api/v2/household' and fail_household: self.reply(503,{'error':'fictional_connection_failure'});return
        if path in ('/execution-demo','/execution-demo.mjs','/rehearsal-demo','/rehearsal-demo.mjs'):
            sample=json.loads((ROOT/'examples/period-preview.json').read_text())
            if path.startswith('/rehearsal-demo'):
                for profile in sample['config']['profiles'].values():profile['rest_defaults']={'nap_after_sunrise':480,'nap_duration':180,'lead_minutes':60,'late_wake_after_sunrise':240,'nap_start_mode':'clock','nap_start_time':'16:00'}
            room=next(iter(sample['config']['rooms']))
            for load in sample['config']['loads'].values():load.setdefault('display',{'room':room,'role':'main_lights','area_type':'room'})
            code='sessionStorage.setItem("shabbat-flow-household-workspace",'+json.dumps(json.dumps(sample))+');location.replace("/period.html?household=1")'
            self.reply(200,code.encode() if path.endswith('.mjs') else ('<script type="module" src="'+('/rehearsal-demo.mjs' if path.startswith('/rehearsal-demo') else '/execution-demo.mjs')+'"></script>').encode(),'text/javascript' if path.endswith('.mjs') else 'text/html; charset=utf-8');return
        if path=='/api/v2/rehearsal':self.reply(200,{'error':None,'runs':[]});return
        if path=='/api/v2/execution':self.reply(200,{'error':None,'runs':[frozen_run] if activity_examples else []});return
        if path=='/api/v2/observe':self.reply(200,{'execution':{'error':None,'runs':[]},'study_sources':study_sources,'runs':example_runs if activity_examples else [],'thermal_sources':{'climates':[],'weather':[]}})
        elif path=='/api/v2/household':self.reply(200,fixture)
        elif path=='/api/v2/climate_settings':self.reply(200,{'revision':1,'defaults':{'scope':'groups','direction':'cool','conflict':'align','systems':{}},'units':[]})
        elif path=='/api/v2/climate_period':self.reply(200,{'revision':1,'defaults':{'scope':'groups','direction':'cool','systems':{}},'choice':None,'sources':[]})
        elif path=='/api/v2/upcoming':self.reply(200,{'status':'ready','snapshot':frozen_bundle['plan']['snapshot']} if activity_examples else {'status':'unavailable','error':'calendar_unavailable'})
        elif path.startswith('/sample-'):
            file=ROOT/'dist'/('shabbat-flow-sample-climate-study.html' if path=='/sample-climate.html' else 'shabbat-flow-sample-observation-report.html')
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(file.read_bytes())
        elif path not in ('/','/v2') and (WEB/path.lstrip('/')).is_file() and '/' not in path.lstrip('/'):
            file=WEB/path.lstrip('/');mime={'.mjs':'text/javascript','.json':'application/json','.css':'text/css','.html':'text/html'}.get(file.suffix)
            if mime:self.reply(200,json.loads(file.read_text()) if mime=='application/json' else file.read_bytes(),mime)
            else:self.reply(404,{'error':'not_found'})
        else:super().do_GET()
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8773)
    parser.add_argument('--activity-examples',action='store_true')
    parser.add_argument('--missing-device',action='store_true')
    parser.add_argument('--delay-ms',type=int,default=0)
    parser.add_argument('--calendar-delay-ms',type=int,default=0)
    parser.add_argument('--fail-household',action='store_true')
    args=parser.parse_args()
    delay_ms=args.delay_ms
    calendar_delay_ms=args.calendar_delay_ms
    fail_household=args.fail_household
    activity_examples=args.activity_examples
    if args.missing_device:
        missing=rooms['room_a']['roles']['main_lights'][0]
        fixture['inventory']['entities']=[e for e in entities if e['id']!=missing]
        fixture['issues']=[{'code':'missing_entity','id':missing}]
    if activity_examples:
        rooms['family_room']['setup']['status']='draft'
        rooms['bathroom']['roles']['main_lights']=[]
        rooms['bathroom']['roles']['night_lights']=[]
    print(f'Fictional gallery fixture: http://127.0.0.1:{args.port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',args.port),GalleryHandler).serve_forever()
