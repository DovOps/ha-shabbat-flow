# Feature 041 — Verification record

**21 December 2026 · Phase 1 private development deployment.** The following checks cover the [acceptance scenarios](acceptance.md). Partial evidence is identified explicitly. The original lighting reader, standard saved PDFs and observation reporting remain separate.

## Reproducible tests

| Check | Result |
| --- | --- |
| `PYTHONPATH=src python3 -m unittest discover -s tests -v` | 146 passed |
| `node --test tests/web.test.mjs` including [visual tests](../../tests/visual-review.test.mjs) | 144 passed |
| Staged development build on Home Assistant 2026.12.2, `python -m pytest tests/ha -q -o asyncio_default_fixture_loop_scope=function` | 428 passed with five dependency deprecation warnings |
| `python3 scripts/build_ha.py --check`, repository hygiene and diff whitespace checks | Passed |

## Scenario evidence

| Cases | Result and limits |
| --- | --- |
| A01–A03 | Draft and archived adapters distinguish commands, missing schedules and exclusions. The saved-page refresh test checks a lifecycle transition and clearance on failed refresh. Frozen snapshot and authorization checks are in [test_armed_plan.py](../../tests/ha/test_armed_plan.py). |
| A04–A05 | The synthetic overnight test checks every minute and one millisecond either side of each transition, including observation-only events, preparation and end. DST tests check both occurrences, gaps and bounds. A multi-observance browser walkthrough remains open. |
| A06–A09 | Lighting, external release, independent switch-backed fans, suppression, shared thermal windows and direct power use the plan model. Exercised a room under temporary usage against the frozen source. Full manual restoration and shared-platform variants remain open. |
| A10–A12 | Tests cover multi-floor, point and outline geometry, unmatched controls, wrong scope, oversized data, remote references, active content and regular-file restrictions. Local browser review used the private layout with no plugin dependency. Independent plugin coexistence and all malformed PNG variants have not been exhaustively tested. |
| A13–A14 | Synthetic retiming distinguishes current and later changes. Incompatible periods suppress comparison. [Replacement tests](../../tests/ha/test_replacement.py) check source identity and existing eligibility, removal, deadline and transaction protections. No live replacement attempted. |
| A15–A16 | Local isolated browser checks covered a 360 CSS pixel viewport, RTL language switch, focus view, floorplan and layers. DOM checks covered room selection and all primary layers. Server access tests and source equality checks covered non-mutation. Full keyboard and assistive-technology acceptance remains open. |
| A17–A18 | Opened a linked archived report in an isolated browser and compared the exact source with its report at every scheduled boundary. Changing the display zone preserved the instant. Preview-only sources were checked at model level. |
| A19 | Rendered English and Hebrew A4 Rooms and Floorplan PDF files and inspected rasterized pages, headers, map, key, room details and page numbering. Verified PDF offsets and browser preview links. Embedded browser download completion and physical printer output remain unverified. |

## Private rollout

An owner-authorized development package was installed with a distinct 0.41.0 development version and matching static path. The private layout was supplied separately. A verified pre-install backup contains the previous component and all five saved stores. No active execution or rehearsal was present. Following the restart, Home Assistant 2026.12.3 reported running. All 130 installed files and 80 served assets matched the tested package. Saved stores were byte-identical. Retained execution and rehearsal exports, settings and report listings matched preflight. Checked every retained schedule's source identity, membership and event list and verified the authenticated layout response.

The execution export omits derived temporary-usage fields. For exact projection comparison those fields came from the backed-up frozen run. The resulting projection matched the installed API. Private inputs, artifacts, logs and backup locations stay outside the repository. No public tag, release or Phase 2–4 operation was performed.

## Compact review revision

- A20 — Passed on the isolated draft page with the packaged scripts and styles. At a 750-pixel iframe width the drawing started 195 CSS pixels below the review top. The slider input ended 11 pixels above the canvas. At 360 pixels, both English and Hebrew controls fit without horizontal page overflow, with the same 11-pixel gap. The drawing can pan independently. Checked the clock editor, display zone, previous and next controls, filters and export menu.
- A21 — Passed mixed group, independent selection, empty selection, shared counting, comparison and bilingual scope assertions in the web suite. In the browser, checked a mixed lighting group with fans, PDF preview scope, resetting all, switching views, arrow-key time adjustment and preserving horizontal scroll on a zoomed map.
- The compact revision was installed as a separate private development build. Only five visual assets and the two version declarations changed. The post-restart comparison matched all installed and served files, the separate layout, saved schedule projections and retained data. A combination of night lights and fans produced an explicitly scoped three-page PDF in each language in the isolated output harness. No changes were made to any future draft, scheduled actions or runtime device configuration.

## Playback, hints and room cards

- A22. The timer tests cover three-second holds, combined instants, empty scope, filtering, stopping at the end and replay. Checked playback against a private copy in an isolated browser. A DOM harness checked fan changes, slider synchronization, pause and resume, replay, manual scrub, opening controls, source redraw, backgrounding and detachment. Both views use the same in-memory timeline.
- A23. Browser checks covered English and Hebrew icon names, keyboard focus, hover and Escape at desktop and phone widths. Touch hold and click suppression were exercised using synthetic pointer events. A physical touchscreen was not tested.
- A24. Checked the room outline and numbered marker, updated time during playback, climate eligibility and next change, plus a room tile without a drawing. Fixed wrapping of the climate status on a 360-pixel viewport. Checked room-specific conditional status, selected layers, translated times and display zone conversion in the model suite.
- The packaged build passed 148 core tests, 148 web tests and 430 Home Assistant tests. Verified generated assets and repository hygiene. The new dated sleep option is covered in [Feature 017](../017-room-fan-bindings/verification.md).
- Private deployment verified after one restart. All 131 installed files and 81 versioned assets matched the build. All five stores, the private layout, eight schedule exports, twenty rehearsal exports and retained settings matched the pre-install checks. Saved and archived projections agreed across the checked boundaries. Isolated English and Hebrew PDF and print preparation passed. Physical printing and touchscreen testing are still outstanding.

## A25 · HVAC ranges in room cards

- [Room card tests](../../tests/visual-review.test.mjs) cover physical-unit lookup, shared rooms, more than one unit, aligned and suppressed policies, both directions, display-zone conversion, direct power, closed windows, filtering, missing capture and stale-source isolation. The [saved projection test](../../tests/ha/test_armed_plan.py) checks the thermostat target unit separately from the policy unit, including a legacy contract without a target unit.
- In an isolated browser, hovered the room tile, outline and marker and checked keyboard focus and Escape. Verified the heating arrow and separate target timestamp in English and reversed cooling direction and Hebrew labelling in a 360 CSS pixel frame. Checked automatic mode, closed and offset-only cases. An isolated DOM check compared the full strip and accessible description with the matching chart row, crossed the close boundary in both directions, tested touch hold with click suppression and checked input equality in both languages. The browser print DOM retained its chart and single target notice. No physical touch device or printer was tested.
- Passed 149 core tests, 154 web tests and 432 Home Assistant tests on the staged build with five dependency warnings. Asset regeneration, whitespace and repository hygiene checks passed.
- Private development deployment verified with a pre-install backup and one restart. Home Assistant returned to running and all installed files and versioned assets matched the staged package. All saved stores, layout, settings, schedules and rehearsal exports were unchanged. An unsaved authenticated preview returned matching commands with and without the target capture. Repeated the card-to-chart comparison with the fresh capture. No devices were operated and no schedules were activated.

## A26 · Selected room details and visual output

- The [visual tests](../../tests/visual-review.test.mjs) compare the visible device ranges with the hint and canvas labels in both languages, including direction, explicit target units, repeated shared units, display zone, closure, hidden climate and missing historical readings. A dense multi-page fixture checks that each dual-direction unit, both targets and the minimum timing rules appear in one column on one page.
- Selected an eligible room from the isolated floorplan, checked its arrow and operating rules, inspected the Hebrew cooling panel in a 360-pixel frame and opened the visual PDF dialog. An isolated DOM comparison matched the clicked details and hover card to every scheduled conditional chart unit and checked removal and reappearance at the close boundary in both languages.
- Rendered local A4 PDFs from the packaged scripts for Rooms, Floorplan, saved sources, mixed heating and cooling, and hidden Climate. Verified every browser-print page image against its corresponding PDF, the print cleanup and the local PDF links. Inspected rasterized pages, including automatic direction, scheduled power, relative offsets and Hebrew numeric ordering. Physical printing and device-specific download completion were not tested. No change to the separate full-plan PDF.
- 149 core, 156 web and 432 staged Home Assistant tests passed, with five dependency warnings. Generated asset consistency, repository hygiene and whitespace checks passed.
- Private rollout verified after a backup and one restart. The installed component and every served asset matched the staged version. Home Assistant reported running. The layout, stores, settings, scheduled plans and rehearsal exports matched the pre-install data. A read-only preview returned unchanged commands and matching thermostat targets. Repeated the bilingual selected-room comparison with the refreshed readings. No device commands or schedule changes.
