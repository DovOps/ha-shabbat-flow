# Checkpoint 055 — whole-house climate reporting

Feature 036 / 0.38.0 brings recorded room and outside temperature statistics to the top of report views, native print and saved PDF. The canonical projection includes all recorded A/C zones, frozen managed/excluded status, source provenance, sample coverage and missing-source rooms. It shows the frozen temperature policy with strict start thresholds, target-source and minimum times. Detailed charts, hourly tables and execution evidence remain available; PDF execution detail follows climate evidence.

New observation snapshots add enabled area temperature sensors and area names, bounded to 200 sensors. Existing observations are not backfilled or rewritten. No device commands, arming, automatic calibration or thermostat adjustment accompany the report change. The optional owner-specific tolerance decision remains separate.

Verification: 113 core, 123 browser, 416 integration tests on each supported HA version, hygiene/package checks and 12 focused tests after the final heading-pagination correction. English/Hebrew mobile, RTL, native keyboard focus and PDF output inspected with fictional fixtures. The generated owner report was rendered and inspected privately.

Deployment: Home Assistant 2026.12.2 reached RUNNING after the single restart. private component/store backup, 115 exact installed files, 70 exact served assets and all five saved stores byte-identical after restart and PDF generation. Retained runs/settings/rehearsals and notifications remain unchanged. Live report listing and export projections match; saved PDF generation succeeds. Final package SHA-256 `8dbfae7dba804cf2afdc5d3fe92fe90144577f9c82ccff5a93d4cbc7df92ec1d`.

Limitations: hourly samples can miss brief extremes; a tolerance recommendation based on finer recorder evidence is distinct from hourly report minima. A/C/weather readings are not independent room/outdoor measurements. New sensor collection starts only with new observation snapshots. Physical comfort/calibration is not asserted. No commit or push performed.
