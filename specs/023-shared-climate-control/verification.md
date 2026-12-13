# Verification status — 0.25.0

Implemented, locally and CI verified, deployed and read-only live-validated. No household activation or hardware pilot was performed.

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

## Publication and deployment
Signed implementation `682ac76` and guidance correction `eab3fdd` are pushed to main. GitHub application checks passed on both supported HA versions. The bilingual website audit/build/Pages publication passed; the local site check covered 234 pages and 12,886 project-relative links/assets, with zero audit vulnerabilities.

Final archive SHA-256: `094375e528e2c41437fe1e6f30115ad146a05eb31f83f0fdf6af7f990f94e0ea`. All 81 installed files match. Prior component and stores were backed up on-host, and all four saved-data files were byte-identical across each installation. One HA restart loaded version 0.25.0; the subsequent text-only correction changed only the no-cache localized setup catalog, without a second restart.

The separately authorized household zone configuration was saved after an independent private backup. It preserves registry bindings and existing A/C policies, assigns lighting independently and links demand to one physical A/C. Household data is not committed. New-workspace preview and executable event objects match exactly. A separate read-only conditional bundle returned a supported temperature contract without changing saved settings. Live UI verified the shared-zone summary, temperature-mode choice and editable defaults; temporary unsaved inspection was discarded. The original draft tabs remain unchanged. Execution listing is empty; no Arm, supervised test, device command or existing-automation modification was performed.


# Weekly overrides verification — 0.26.0

Implemented, published, deployed and read-only live-validated. No household commands or activation performed.

- Core: 97 tests; web: 78 tests; HA 2026.8.2 and 2026.11.2: 236 tests each. Repository hygiene and generated assets pass.
- Tests cover reversible command suppression including activity/final Off, shared physical aliases, targeted legacy conversion, unchanged lighting, saved draft policies, current draft edits retained across field changes, unit conversion, readiness invalidation and immutable frozen runs. Dormant mapped units preserve household defaults and become schedulable through a weekly override.
- Fictional browser walkthrough: Plan exposes one control per shared unit; Leave unchanged removes all six A/C events while retaining 19 lighting events; Scheduled On/Off restores all 25 events. Temperature-triggered thresholds edit in place, Save draft and reopen retain the change. Preview displays the chosen behavior; editing invalidates the earlier preview. English and Hebrew controls verified, including Hebrew RTL layout. No Arm or device test clicked.
- Bilingual documentation build/check: 234 pages and 12,886 project-relative links/assets.

Limits: controls apply across all days of this draft, using its existing room-use/meal/activity timing. They cannot add an unmapped unit to an old draft. Existing drafts without shared-zone metadata can only show room associations already present in that snapshot. Real hardware acceptance remains pending owner testing.


## 0.26.0 publication and live validation
Signed implementation `b2b3a18` is pushed to main. GitHub application checks and bilingual website publication passed; the dependency audit reports zero vulnerabilities. Archive SHA-256: `48a2db2c54786b98d3b47b8961e731fbf7c7eb1ca1c863c2e58d9675caeac5b1`. All 82 installed files match. The previous component and four saved-data files were backed up on-host; all saved-data files remained byte-identical during installation. A preliminary installer guard encountered a PDF directory before any writes; restricting saved-data enumeration to files resolved it.

After restart, the live panel loads 0.26.0. Open saved plan exposes the weekly behavior controls and one shared climate-zone choice without regenerating the draft. Existing saved choices were inspected without editing or saving the user's draft. A separate read-only API copy proves explicit unchanged removes A/C events while preserving every non-climate event and changes the approval digest. Household settings remain unchanged, and the execution listing is empty. No Arm, supervised device test or device command was performed.


## 0.36.5 dwell correction
112 core and 121 web tests pass. All 388 HA tests pass on each supported runtime (2026.8.2 and 2026.11.2), including established/recent Off timing, threshold boundaries, invalid/restored timing, restart dwell, window-end behavior and shared-system suppression. Repository checks and package build pass.

The authorized package was installed after an on-host component and five-store backup. All 113 installed files match the archive; all five stores remain byte-identical during installation. After one restart, the live panel serves version 0.36.5. All 113 files still match and all five saved stores remain byte-identical to the pre-installation backup, including the complete execution store. The single active plan remains armed with an empty execution ledger and unchanged revision, digest, devices and actions. No arm/disarm, replacement, rehearsal Apply or device command was issued. Package SHA-256: `ee37ed5cdb3696fcbfe5c81b2a639a6cba2744c60bdffc26015e9dac3328c257`. No physical heating trial has been performed.
