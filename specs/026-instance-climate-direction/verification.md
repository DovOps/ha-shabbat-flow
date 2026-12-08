# Verification — 2026-12-08

Implemented without changing production settings or controlling devices. 102 core tests, 88 web tests and 272 integration tests on each supported Home Assistant version passed before packaging. Application CI and bilingual documentation publication passed for the implementation commit. Read-only live verification confirmed the deployed Settings page and API; owner physical acceptance remains pending.

- IC-FR-001/003: `tests/ha/test_climate_settings.py` checks admin access, exact payload validation, rejection of shared Dynamic, optimistic revisions, saved defaults, preserving defaults during ordinary room saves and save-failure preservation.
- IC-FR-002: Pure tests preserve source config/timing/lighting, include unchanged members and keep manual groups in per-plan mode. Integration tests check new-workspace inheritance and explicit application without storing a draft or creating a run. Web tests protect newer edits from late apply responses.
- IC-FR-004: Core heating-only threshold boundaries, hysteresis, Fahrenheit conversion and no opposite starts; HA tests cover actual mocked heating/Off dispatch, minimum dwell, restart retention and native Heat/Off-only capability. Existing Dynamic, shared-system guard, manual override, disarm and immutable-run regression remains applicable.
- IC-FR-005: Web tests check newly temperature-controlled rooms inherit the saved/group direction, shared alignment displays its effective direction and bilingual keys match. Local Chrome verified Settings save, only Heat/Cool offered for one system, existing-draft Apply, preserved draft workflow, heating summary with negative temperature deltas, English/Hebrew RTL presentation and keyboard activation. The loopback fixture contains fictional rooms and no HA connection.

No automatic shared-system direction reversal, live Settings mutation of armed runs, new dependency, household policy choice, arming or physical trial is part of this release. Physical acceptance remains owner-run.

## Release 0.28.0 deployment

- Implementation commit: `2496839a1b02a1981629748280279dc22d34516e` on main.
- [Application CI](https://github.com/DovOps/ha-shabbat-flow/actions/runs/48056366548) and [bilingual website publication](https://github.com/DovOps/ha-shabbat-flow/actions/runs/48056366485) passed.
- The installed 86 files match the release archive and downloaded CI artifact. Archive SHA-256: `36fe45feed4e3dac135b6eedb2c0fd44d0e3ac762004b841aa1c96573df3d370`.
- On-host integration and four-store rollback backup created. All four saved stores remained byte-identical across installation. One authorized restart loaded the versioned 0.28.0 frontend and new API.
- Read-only live browser verification confirmed A/C system settings, unset instance defaults and the Choose rooms selector with excluded areas available. No household selection, direction, group, draft, activation or device state was changed.
- Post-restart saved household, execution and rehearsal records match their pre-restart hashes. HA reported RUNNING at 12:15 UTC after the single restart. Both published language guides contain the new settings workflow.
