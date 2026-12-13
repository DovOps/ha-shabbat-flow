# Checkpoint 052 — rehearsal correctness

## 0.36.4 — local correctness verification

Implemented and tested: compact history returns saved feedback, kind, target selection and restore relationship; saved notes survive API refresh and restart. History distinguishes target time from actual test time and confirms feedback saves inline. Narrow On-only nightlight rules with external morning Off are eligible for rehearsal, while ordinary handoffs and saved exclusions remain blocked.

Saved rehearsal offers explicit “Use saved schedule’s A/C mode” alongside unchanged preservation/remembered defaults. The frozen fixed mode drives a settings-preserving native mode command; automatic thermal direction without a fixed shared policy is excluded. Opposite active shared units, suppressed/unsupported modes and stale mappings remain blocked. Mode-aware no-op checks prevent Cool from satisfying a Heat request. Restoration restores the known original mode only under unchanged ownership/settings and applicable shared-system checks. No target-temperature commands or thermal cycling are introduced.

Validation: 112 core tests, 121 web tests and 372 HA tests on each supported runtime (2026.8.2 and 2026.11.2) pass. Regressions cover API save/list/restart, defensive copies, nightlight eligibility/negative cases, frozen mode versus current mode, no baseline, no-op, original-mode restore, source requirement, unsupported/unknown direction, policy invalidation and conflicting unselected peer at preview/dispatch. EN/HE browser checks retain the selected policy across language change, confirm RTL, native keyboard traversal to the dated input and no horizontal overflow at a 375px content width. Repository hygiene and generated-asset parity pass.

The package changes exactly five files from deployed 0.36.3: const.py, manifest.json, rehearsal.py, rehearsal_devices.py and www/rehearsal.mjs. Scheduled execution, compiler, household settings and dependencies are unchanged. SHA-256: `00e13f3b3e7609f2ae241498ca2142c6adb38951b956a4a0ab5435ba133658a0`. Owner authorized deployment; rollout verification and physical-device acceptance are pending. Chandelier timing remains a separate configuration proposal.

## 0.36.4 — authorized deployment verified

The owner-authorized package was installed with an on-host code and data-store backup and one Home Assistant restart. Home Assistant 2026.8.2 reached RUNNING with ShabbatFlow 0.36.4 loaded. All 113 installed files match the package; served frontend modules match local sources. Existing saved-run exports, frozen schedule content, inclusion/exclusion, mappings and status remain unchanged. All rehearsal exports and saved feedback match the private baseline; history now returns the previously omitted fields. Household settings and notification settings/history are unchanged. Five saved stores remain byte-identical to the backup.

Live read-only saved-source, catalog and preview checks confirm frozen HVAC direction/settings and On-only nightlight eligibility without applying a test. No rehearsal Apply, device command, arming, replacement or notification was invoked by this rollout. Actual supervised physical-device acceptance remains with the owner. Household lighting configuration was not changed.
