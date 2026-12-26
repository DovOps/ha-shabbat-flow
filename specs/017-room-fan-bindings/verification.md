# Verification
FAN-FR-001–005 and FAN-NFR-001–003: see checkpoint 026. Backend integration tests exercise persistent reload, legacy schema compatibility, explicit role validation, new-plan snapshot propagation and track-only fan events. JS model tests cover optional entity/device labels, area scoping, show-all, and selected-device visibility. EN/HE fictional wizard views inspected. No production room assignments are made by this release.

0.19.2 installed and live-read verified after one restart. Existing saved setups preserved; Fans selector available with no automatic assignments. See checkpoint 026.

## Dated sleep fans

F6–F7 and FAN-NFR-004. Tested the dated opt-in, disabled and absent A/C, separate HVAC cutoff, unselected loads, restored prior digest, invalid mappings and conflicts with tracking and overrides. Mock Home Assistant reviews accepted the exact On/Off sequence on a mapped native fan and a mapped switch with no service call or activation. A packaged-control DOM check toggled and cleared the checkbox in English and Hebrew. A private copied plan produced the two expected changes with its climate zone disabled and all unrelated commands unchanged. No personal fixtures were added to the repository. Physical operation and live approval were deliberately outside this check.

The private development installation passed post-restart asset, projection, settings and stored-data checks. No fan was selected on a real draft, scheduled or actuated during the rollout.

## Sleep defaults and per-night overrides

F8–F9 and FAN-NFR-005 passed. Verified native fan and switch setup persistence across reload, no implicit room use, immutability of earlier snapshots, legacy checked-list compatibility, independent bindings, invalid choices, tracking conflicts and exact On/Off/unchanged event sequences. Three-night tests confirmed a one-night exception leaves subsequent nights untouched. Simulated HA command review retained its normal approval boundary.

The development build passed 149 core tests, 149 web tests and 431 Home Assistant tests. Generated files, repository hygiene and whitespace checks passed. Exercised both localized setup and dated controls in an isolated DOM, including clearing a default and resetting an override. Verified the private install against all 131 files and 81 served assets after restart, with stored data unchanged during installation.

Separately verified an authorized room preference through the settings API. The saved change was limited to one default and the shared household revision. Fresh plan generation and all four live preview choices matched the local compiler. Other rooms, assignments, climate settings, scheduled events and rehearsal exports were unchanged. No physical test or activation.

## Bedroom nap fan commands

F10–F11 and FAN-NFR-006 passed local checks.

- Four [compiler tests](../../tests/test_nap_fans.py) cover nap-only use, restart after morning Off, earlier snapshots, HVAC independence, adjacent and overlapping naps, dated choices, rehearsal hints, validation and conflicts.
- Two [web tests](../../tests/nap-fans.test.mjs) cover independent overrides, room filtering, copying, reset and legacy behavior in English and Hebrew. An isolated browser at 360 CSS pixels checked keyboard focus, choice changes, rerender focus retention, preview and the print view in both directions using a fictional plan. English type-ahead worked. The Hebrew choice was changed with the native select through the test harness.
- Five focused HA tests passed in a staged 2026.12.2 build with five dependency warnings. The [dispatch tests](../../tests/ha/test_nap_fan_dispatch.py) exercised review and simulated activation with native fan and switch spies. Both recorded the complete overnight and nap On/Off sequence. No services were called during review.

No household changes, physical tests or rollout.

### Subsequent private development rollout

FAN-FR-010–011 and FAN-NFR-006 were included in the [combined development deployment](../045-daytime-and-lighting/verification.md). A separately authorized defaults save passed a readback check. The installed preview and readiness APIs showed a fresh On at nap start after an overnight Off, with no early fan start during A/C preconditioning. The nap-only case also passed. Physical operation remains untested.

The [scoped verification](../045-daytime-and-lighting/verification.md#scoped-source-checks) also covers the fan controls and command sequences in the public source changes.
