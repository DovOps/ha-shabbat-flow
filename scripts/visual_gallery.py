"""Read-only fictional gallery for the visual home review development renderer."""
import argparse
import json
from copy import deepcopy

import temporary_usage_gallery as demo
from shabbat_flow.climate_policy import DEFAULT_THERMAL
from shabbat_flow.compiler import PlanError
from shabbat_flow.server import MAX_BODY

# Build a sample from the repository's fictional temporary sleeping plan.
sample = demo.sample
loads = sample['config']['loads']
for key, english, hebrew in [('main', 'Ceiling lights', 'תאורת תקרה'),
                              ('night', 'Night light', 'תאורת לילה'),
                              ('outlet', 'Outlet', 'שקע'),
                              ('ac', 'Family room A/C', 'מיזוג חדר משפחה'),
                              ('bed_ac', 'Guest room A/C', 'מיזוג חדר אורחים')]:
    loads[key]['label'] = {'en': english, 'he': hebrew}
loads['ac']['thermal'] = {**DEFAULT_THERMAL, 'direction': 'cool'}
loads['bed_ac']['thermal'] = {**DEFAULT_THERMAL, 'direction': 'heat'}
loads['fan'] = {'label': {'en': 'Ceiling fan', 'he': 'מאוורר תקרה'},
                'physical_id': 'fan', 'owner': 'planner', 'kind': 'binary',
                'capabilities': {}, 'display': {'room': 'bedroom', 'area_type': 'room', 'role': 'fan'}}
ordinary = sample['config']['groups']['ordinary']['rules']
for key, action_type in [('fan', 'state'), ('bed_ac', 'hvac_power')]:
    rule = deepcopy(ordinary[0])
    rule.update(id=key, targets=[key], start={'at': '2027-01-07T22:00:00+02:00'},
                end={'at': '2027-01-08T07:00:00+02:00'},
                action={'type': action_type, 'state': 'on'},
                release={'type': action_type, 'state': 'off'})
    ordinary.append(rule)

# Additional illustrative rooms give the public map a fuller range of planned states.
for room, english, hebrew, start, end in [
    ('kitchen', 'Kitchen', 'מטבח', '18:00', '22:30'),
    ('dining', 'Dining room', 'חדר אוכל', '18:00', '22:30'),
    ('hall', 'Hallway', 'מסדרון', '18:00', '23:00'),
    ('bath', 'Bathroom', 'חדר רחצה', '18:00', '22:00'),
]:
    sample['config']['rooms'][room] = {'en': english, 'he': hebrew}
    device = room + '_light'
    loads[device] = {'label': {'en': english + ' light', 'he': 'תאורת ' + hebrew},
                     'physical_id': device, 'owner': 'planner', 'kind': 'binary',
                     'capabilities': {}, 'display': {'room': room, 'area_type': 'common', 'role': 'main_lights'}}
    rule = deepcopy(ordinary[0])
    rule.update(id=device, targets=[device], start={'at': '2027-01-07T' + start + ':00+02:00'},
                end={'at': '2027-01-07T' + end + ':00+02:00'})
    ordinary.append(rule)


class Handler(demo.Handler):
    def send_header(self, keyword, value):
        if keyword == 'Content-Security-Policy':
            value = value.replace("img-src 'self'", "img-src 'self' data:")
        super().send_header(keyword, value)

    def do_POST(self):
        # The HA preview accepts an optional target-reading request. This fixture
        # returns synthetic thermostat readings and has no HA connection.
        if self.path == '/api/v2/preview':
            if not self.permitted():
                return
            try:
                length = int(self.headers.get('Content-Length', '-1'))
                if not 0 <= length <= MAX_BODY or self.headers.get('Content-Type') != 'application/json':
                    raise ValueError('invalid_request')
                body = json.loads(self.rfile.read(length))
                body.pop('activity', None)
                include_targets = body.pop('include_hvac_targets', False)
                result = demo.gallery.compile_schedule(**body)
            except PlanError as error:
                self.reply(400, {'error': error.code})
                return
            except (AttributeError, TypeError, ValueError):
                self.reply(400, {'error': 'invalid_request'})
                return
            if include_targets:
                result['hvac_targets'] = {'captured_at': '2027-01-07T15:00:00+02:00',
                                          'units': {'ac': {'target': 23, 'unit': 'C'},
                                                      'bed_ac': {'target': 22, 'unit': 'C'}}}
            self.reply(200, result)
            return
        super().do_POST()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8777)
    args = parser.parse_args()
    print(f'Fictional visual gallery: http://127.0.0.1:{args.port}/temporary-demo', flush=True)
    demo.gallery.ThreadingHTTPServer(('127.0.0.1', args.port), Handler).serve_forever()
