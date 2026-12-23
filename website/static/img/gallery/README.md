# Screenshot provenance

Original EN/HE pairs show the actual 0.16.0 local renderer with fictional fixtures, visually inspected before publication. No live household capture is used.

Run `python3 scripts/build_observation_example.py` and again with `--study`, then `PYTHONPATH=src python3 scripts/gallery_preview.py`. The loopback server at port 8773 serves production web sources, fictional room registry/settings and the repository sample plan. It never connects to HA.

- room-setup: `/household.html`, edit Room A; change language in the UI. Names are intentionally bilingual.
- planner, schedule, events: `/v2`, repository `examples/period-preview.json`, preview then capture each section in EN/HE. Dates are illustrative and are not genuine holiday predictions.
- climate-report: `/sample-climate.html?lang=en#sample-zone-first` (or he), generated standalone report.
- plan-observation: `/sample-plan.html?lang=en#sample-zone-first` (or he), generated plan-observation report.

Screens use decorative standalone icon fallbacks. HA-assigned icons render only with the HA frontend. Refresh both locale images and review all names, IDs and URLs for private data before publication. No browser chrome is included.

Settings EN/HE captures use the 0.16.2 production Settings renderer at `/settings.html` with fictional detected dependency statuses and disabled notification channels. No household screenshot, phone number, endpoint or device name is used. The fixture also offers 100 fictional climate zones and 2,000 activity signals for selection-performance verification; it refuses observation/settings writes.

0.16.4 home-overview and rooms-glance EN/HE captures: run `PYTHONPATH=src python3 scripts/gallery_preview.py --port 8774 --activity-examples`, open `/household.html` and change language using the UI. This opt-in fixture returns a fictional scheduled plan observation and observing climate study (fixed illustrative dates, not real collection). Rooms demonstrate Ready, Draft and Needs attention through actual setup validation. No browser draft is populated. Captures are unaltered browser crops of the production renderer; no household source or browser chrome is included.

## 0.39.0 workflow captures
The lighting review, saved schedule, rehearsal and Hebrew mobile examples are from the fictional 0.39.0 renderer. The application and published release have evolved since capture.

## 0.41.0 development visual review

The six `visual-*` captures show the Feature 041 working source before public release. They use an invented seven-room home, furniture plan, device assignments, dates and thermostat settings. Using a checkout that includes the Feature 041 development renderer, run `PYTHONPATH=src python3 scripts/visual_gallery.py`, open `http://127.0.0.1:8777/temporary-demo?lang=en` or `?lang=he`, and click Preview. The fixture extends the repository temporary sleeping example and uses the real compiler; the thermostat targets are synthetic.

- Rooms: choose Focus view, advance twice to 22:00 on the first evening and open Guest room to see its heating and fan details.
- Floorplan: open Filters → Open local layout and select `examples/visual-gallery-layout.json` for English or `examples/visual-gallery-layout-he.json` for Hebrew. Both layouts use identical invented architectural geometry and device markers, with localized room titles in the PNG furniture, landscaping, tile and wood artwork. Return to the room list and capture the complete view with the room key.
- HVAC: return from Focus view and capture the whole-observance HVAC section, including the target-reading note.

Rooms and Floorplan are 1265 × 1250 browser captures. HVAC is a crop of the rendered chart. Both languages use identical fictional data. No actual household layout, device commands or HA connection were used. The capture label refers to the development milestone and stays separate from the manifest and published release link.
