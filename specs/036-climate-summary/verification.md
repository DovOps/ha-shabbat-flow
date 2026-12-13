# Verification

2026-12-12: implementation, automated and bilingual visual checks complete; deployment verified. Household findings and report artifacts remain outside the repository.

- CR-FR-001/002/004: `tests/ha/test_climate_summary.py` verifies valid/expected coverage, excluded units, shared-room aliases, zero versus missing/non-finite readings, Celsius/Fahrenheit conversion, frozen policy target, independent area sensors, no-data rooms, immutable old evidence and no device calls.
- CR-FR-003: frozen policy projection retains target-source and dwell settings, never writes configuration. Recorder-based household review is separate from hourly sample summaries; no tolerance is inferred or automatically saved.
- PDF regression checks verify whole-house overview precedes execution details, source coverage and threshold values in English and Hebrew. All three fictional pages inspected in each language. Corrected RTL numeric-range ordering and made start/stop/minimum-time labels explicit.
- Browser: English/Hebrew 390×844, RTL, constrained table scrolling without viewport overflow, actual source/coverage/threshold text and native keyboard focus verified.
- 113 core tests, 123 browser tests, 416 HA tests on each of HA 2026.8.2 and 2026.11.2 passed; repository hygiene passed. Existing library/pytest deprecation warnings remain. No new dependency.

Deployment: Home Assistant 2026.12.2 reached RUNNING after the single restart. 115 installed files and 70 served assets verified; all five private stores remained byte-identical after restart and PDF generation. Retained execution/rehearsal exports, household settings and notification history remain exact. The live report list and export contain the same climate projection; retained observation and execution records are unchanged. Home Assistant generated the owner PDF successfully; all rendered pages inspected, with the climate overview first and policy table next. A heading-pagination follow-up passed 12 focused PDF/report tests and was verified in the live generated artifact. Final archive SHA-256: `8dbfae7dba804cf2afdc5d3fe92fe90144577f9c82ccff5a93d4cbc7df92ec1d`.

The optional owner tolerance selection is pending; no household thermostat setting was changed. Independent sensor collection begins with newly started observations; retained reports cannot include sensor history that was not captured. Hourly minima can miss brief changes. Physical calibration and comfort acceptance remain owner observations, not software verification.

## Report history amendment

CR-FR-005: synthetic retained chains, absent successors, cycles and projection nonmutation covered by test_report_history.py; list filtering, stable ordering and bilingual safe links covered by web tests. Browser checked default completed report, keyboard history checkbox, earlier report notice, Hebrew RTL and keyboard successor navigation. Patch 0.38.1 installed on HA 2026.12.2 with a component/store backup. All 115 installed files matched the package and all five saved store files remained byte-identical after restart. Live listing/export resolve the retained chain to the completed successor; historical samples preserved. Home Assistant completed startup and reported RUNNING after the single restart.
