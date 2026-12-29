"""Loopback development harness, not a production HA integration."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
from pathlib import Path
import sys

from .compiler import compile_plan, PlanError
from .schedule import compile_schedule

ROOT = Path(__file__).resolve().parents[2]
WEB = Path(__file__).parent / 'web'
MAX_BODY = 128 * 1024
STATIC = {'/':('index.html','text/html'),'/app.mjs':('app.mjs','text/javascript'),'/model.mjs':('model.mjs','text/javascript'),'/style.css':('style.css','text/css')}

for name in ('finish.mjs','usual-words.mjs','usual-model.mjs','usual-editor.mjs','usual-week.mjs','usual.css','home-week.css',
             'lighting-review.css', 'lighting-review.mjs', 'temporary-usage.mjs', 'climate-summary.mjs'):
    STATIC['/'+name]=(name,'text/css' if name.endswith('.css') else 'text/javascript')
STATIC['/guide.css']=('guide.css','text/css')
STATIC['/adoption-guide.json']=('adoption-guide.json','application/json')
for name in ('saved-rehearsal.html','saved-rehearsal.mjs','language.mjs','report-priority.mjs','loading.mjs','journey-words.mjs','home.html','home.mjs','armed-plans.html','armed-plans.mjs','ux-state.mjs','manage-plan.html','manage-plan.mjs','climate-settings.mjs','outdoor-climate.mjs','weekly-climate.mjs','climate-ui.mjs','guide.html','guide.mjs','rehearsal.mjs','execution.mjs','pdf-download.mjs','reports.html','reports.mjs','review-ui.mjs','navigation.mjs','observation.html','observation.mjs'):
    STATIC['/'+name]=(name,'text/html' if name.endswith('.html') else 'text/javascript')
STATIC['/flexible.mjs']=('flexible.mjs','text/javascript')
STATIC['/ha-icons.mjs']=('ha-icons.mjs','text/javascript')
STATIC['/time-input.mjs']=('time-input.mjs','text/javascript')
STATIC['/thermal-report.mjs']=('thermal-report.mjs','text/javascript')
STATIC['/observe.mjs']=('observe.mjs','text/javascript')
STATIC['/transport.mjs']=('transport.mjs','text/javascript')
STATIC.update({'/hvac-map.mjs': ('hvac-map.mjs', 'text/javascript'), '/lighting-map.mjs': ('lighting-map.mjs', 'text/javascript'), '/period-report.mjs': ('period-report.mjs', 'text/javascript'), '/v2': ('period.html', 'text/html'), '/period.mjs': ('period.mjs', 'text/javascript'), '/period-model.mjs': ('period-model.mjs', 'text/javascript')})

def reject_constant(_):
    raise ValueError('invalid_json')


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass  # Do not log request bodies, query strings or input values.

    def reply(self, status, data, content_type='application/json'):
        body=json.dumps(data,ensure_ascii=False).encode() if content_type=='application/json' else data
        self.send_response(status)
        self.send_header('Content-Type',content_type if content_type.startswith('image/') else content_type+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

    def permitted(self):
        host=f'127.0.0.1:{self.server.server_port}'
        if self.headers.get('Host')!=host or self.headers.get('Origin',f'http://{host}')!=f'http://{host}':
            self.reply(403,{'error':'forbidden'})
            return False
        return True

    def do_GET(self):
        if not self.permitted():
            return
        static_path=self.path.split('?',1)[0]
        if static_path in STATIC:
            filename,mime=STATIC[static_path]
            self.reply(200,(WEB/filename).read_bytes(),mime)
        elif self.path=='/logo.png':
            self.reply(200,(ROOT/'assets/logo.png').read_bytes(),'image/png')
        elif self.path=='/api/i18n':
            self.reply(200,json.loads((WEB/'i18n.json').read_text()))
        elif self.path=='/api/v2/i18n':
            base=json.loads((WEB/'i18n.json').read_text())
            extra=json.loads((WEB/'period-i18n.json').read_text())
            self.reply(200,{lang: {**base[lang], **extra[lang]} for lang in base})
        elif self.path=='/api/v2/calendar':
            self.reply(200,{'source':'standalone','values':{},'coverage':'manual_only'})
        elif self.path=='/api/v2/example':
            self.reply(200,json.loads((ROOT/'examples/period-preview.json').read_text()))
        elif self.path=='/api/example':
            self.reply(200,{'config':json.loads((ROOT/'examples/household.json').read_text()),'plan':json.loads((ROOT/'examples/plan.json').read_text())})
        else:
            self.reply(404,{'error':'not_found'})

    def do_POST(self):
        if not self.permitted():
            return
        if self.path not in ('/api/preview','/api/v2/preview'):
            self.reply(404,{'error':'not_found'})
            return
        try:
            length=int(self.headers.get('Content-Length','-1'))
            if length>MAX_BODY:
                self.reply(413,{'error':'too_large'})
                return
            if length<0 or self.headers.get('Content-Type')!='application/json' or self.headers.get('Transfer-Encoding'):
                raise ValueError('invalid_request')
            payload=json.loads(self.rfile.read(length),parse_constant=reject_constant)
            if self.path=='/api/v2/preview' and isinstance(payload,dict) and 'activity' in payload:
                activity=payload.pop('activity')
                if not isinstance(activity,dict) or set(activity)!={'id','language'} or activity['language'] not in ('en','he') or not isinstance(activity['id'],str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,100}',activity['id']):
                    raise ValueError('invalid_request')
                # Local preview accepts UI intent but has no HA Activity sink.
            if type(payload) is not dict or set(payload)!={'config','plan'}:
                raise ValueError('invalid_request')
            compiler=compile_schedule if self.path=='/api/v2/preview' else compile_plan
            result=compiler(payload['config'],payload['plan'])
        except PlanError as exc:
            self.reply(400,{'error':exc.code})
        except (ValueError,TypeError,UnicodeDecodeError,RecursionError):
            self.reply(400,{'error':'invalid_request'})
        else:
            self.reply(200,result)


def main():
    port=int(sys.argv[1]) if len(sys.argv)>1 else 8765
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    print(f'ShabbatFlow preview: http://127.0.0.1:{server.server_port}',flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__=='__main__':
    main()
