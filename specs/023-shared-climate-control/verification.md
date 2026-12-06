# Verification status — 0.25.0

Implemented and locally verified; production deployment and live read-only verification pending this checkpoint. No household activation or hardware pilot was performed.

## Automated evidence
- Core: 94 tests passed; web: 75 tests passed; repository hygiene and generated-asset consistency passed.
- Home Assistant 2026.8.2 and 2026.11.2: 235 tests passed on each (existing dependency deprecation warnings only).
- `tests/ha/test_temperature_control.py` covers threshold boundaries, hysteresis, live/frozen targets, C/F conversion, minimum On/Off dwell, reversal through Off, missing/stale/nonfinite sensors, manual overrides including final Off, restart and disarm, mapping/storage guards, uncertain dispatch, and input changes during write-ahead persistence. All physical calls use fictional service spies.
- Shared-zone tests prove overlapping demands merge onto one physical unit while lighting remains separately scheduled; invalid links/chains are rejected. Planning-only areas preserve HA registry bindings and the 100-actuator limit; 21-area setup succeeds and the 40-area bound is enforced.
- Conditional windows close at period end even when ordinary final shutoff is disabled. Frozen run restoration preserves policy and timers. Both native PDF locales render conditional rules and decision history.
- Existing compiler, execution, rehearsal, observation and migration suites pass unchanged.

## Browser evidence
Fictional local fixture: configure temperature mode, edit thresholds, convert units, link a named planning-only area, and open graphical Preview followed by Arm review. Conditional windows show direction, target source, thresholds and dwell; ordinary lighting retains exact On/Off labels. No Arm or service test was clicked. English and Hebrew checked; Hebrew at 390×844 has no horizontal overflow. A stale-threshold unit-conversion bug found during walkthrough was fixed and covered by regression.

## Limits
Real device acceptance remains pending owner testing. Entity last-reported freshness is not an independent sensor timestamp. The controller keeps the latest 200 decisions per unit and a durable dispatch-intent count. Manual power/mode changes pause the current window, including its ending Off; disarming itself never changes hardware. Existing drafts/frozen runs are unchanged; updated household configuration applies to new planner snapshots.

The setup limit hint and installation guide now match the validated 40-area limit in both locales. Static assets use HA no-cache registration; the final archive includes this copy correction.
