# Verification — 2026-12-08

Implemented without changing production settings or controlling devices. 102 core tests, 88 web tests and 272 integration tests on each supported Home Assistant version passed before packaging. Final release checks and live acceptance remain pending.

- IC-FR-001/003: `tests/ha/test_climate_settings.py` checks admin access, exact payload validation, rejection of shared Dynamic, optimistic revisions, saved defaults, preserving defaults during ordinary room saves and save-failure preservation.
- IC-FR-002: Pure tests preserve source config/timing/lighting, include unchanged members and keep manual groups in per-plan mode. Integration tests check new-workspace inheritance and explicit application without storing a draft or creating a run. Web tests protect newer edits from late apply responses.
- IC-FR-004: Core heating-only threshold boundaries, hysteresis, Fahrenheit conversion and no opposite starts; HA tests cover actual mocked heating/Off dispatch, minimum dwell, restart retention and native Heat/Off-only capability. Existing Dynamic, shared-system guard, manual override, disarm and immutable-run regression remains applicable.
- IC-FR-005: Web tests check newly temperature-controlled rooms inherit the saved/group direction, shared alignment displays its effective direction and bilingual keys match. Local Chrome verified Settings save, only Heat/Cool offered for one system, existing-draft Apply, preserved draft workflow, heating summary with negative temperature deltas, English/Hebrew RTL presentation and keyboard activation. The loopback fixture contains fictional rooms and no HA connection.

No automatic shared-system direction reversal, live Settings mutation of armed runs, new dependency, household policy choice, arming or physical trial is part of this release. Physical acceptance remains owner-run.
