"""Loopback fictional sleepover fixture, reusing the existing read-only gallery."""
import argparse
import json
from copy import deepcopy
from urllib.parse import urlparse, parse_qs
import gallery_preview as gallery

sample=json.loads((gallery.ROOT/'examples/temporary-usage.json').read_text())
gallery.frozen_bundle=deepcopy(sample)
gallery.frozen_run['bundle']=deepcopy(sample)
compiled=gallery.compile_schedule(**sample)
gallery.frozen_run['included']=sorted({e['physical_id'] for e in compiled['events']})
gallery.frozen_run['excluded']=sorted({l['physical_id'] for l in sample['config']['loads'].values()}-set(gallery.frozen_run['included']))
gallery.frozen_run['events']=compiled['events']
gallery.frozen_run['temporary_usage']=compiled['temporary_usage']
gallery.frozen_run['mapping']={p:{'entity_id':('climate.' if p.endswith('ac') else 'light.')+p} for p in gallery.frozen_run['included']}
class Handler(gallery.GalleryHandler):
    def do_GET(self):
        path=urlparse(self.path)
        if path.path in ('/temporary-demo','/temporary-demo.mjs'):
            query=parse_qs(path.query);b=deepcopy(sample)
            if query.get('before')==['1']:b['plan'].pop('temporary_usage',None)
            b['plan']['language']='he' if query.get('lang')==['he'] else 'en'
            code='sessionStorage.setItem("shabbat-flow-household-workspace",'+json.dumps(json.dumps(b))+');location.replace("/period.html?household=1")'
            if path.path.endswith('.mjs'):self.reply(200,code.encode(),'text/javascript')
            else:self.reply(200,('<script type="module" src="/temporary-demo.mjs?'+path.query+'"></script>').encode(),'text/html; charset=utf-8')
            return
        super().do_GET()
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8776);args=parser.parse_args()
    print(f'Fictional temporary usage gallery: http://127.0.0.1:{args.port}/temporary-demo',flush=True)
    gallery.ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
