# Plan and analysis

0.36.4 clarification and implementation plan: repair the compact rehearsal listing; narrowly qualify On-only external-release nightlights; add a saved-only scheduled-mode selector bound to frozen contracts, settings-preserving native mode commands, mode-aware no-op checks and shared-system preview/dispatch guards. Restore uses the actual pre-test mode, not the current post-test mode. Add API persistence/restart, nightlight negative cases, mode mismatch, restore and interlock tests; verify EN/HE UI and both supported HA runtimes. Deploy under the owner's explicit request after a fresh private baseline and verified code/store backup. Upgrade must preserve saved schedules and household configuration; chandelier timing is a separate configuration proposal, not part of this bug-fix rollout.
1. Extend only pure rehearsal projection to permit bounded local wall times in moment mode. Resolve via the plan's IANA timezone; require an unambiguous round trip. Keep changeover membership validation.
2. Add a dated target input alongside scheduled-moment shortcuts, mode-specific guidance, room grouping and explicit empty-transition recovery. Reuse existing Apply/restore coordinator and evidence rendering.
3. Add projection and UI workflow tests, run core/web/repository and HA rehearsal regression checks, regenerate assets. Document actual evidence and review limitations.

Clarification: owner requests both arbitrary as-of times and actual changeovers. A target time represents a projected plan state, not a replacement HA clock. No playback or implicit actuation. Moving backward uses last known planned states, not an invented pre-plan baseline.

Implementation complete: both modes use the same compiler output and existing coordinator; user-selected device IDs remain preferences across targets, with fresh eligibility and consent. Local verification is recorded in verification.md. Deployment remains held.

## Separately authorized rollout — 2026-12-09
Owner approved deploying the exact reviewed 0.36.0 archive. Capture private execution exports/settings, check restart clearance, verify an on-host code/store backup, install package files only, restart once, then verify runtime assets and exact saved-run/store equality. Do not apply a rehearsal or replace the armed plan. Owner will test rehearsal on the phone.

## Authorized 0.36.0 rollout — verified
Owner authorized deployment on 2026-12-09. The exact reviewed ZIP was installed after verifying an on-host code/store backup. All 111 files match the archive; all five saved stores remain byte-identical after restart. Home Assistant 2026.8.2 reached RUNNING; ShabbatFlow is loaded and eight served frontend assets match 0.36.0. Both complete saved-run exports match the private baseline, including the current armed schedule, frozen bundle, sealed fields, dates, actions, mappings, inclusion/exclusion and status. Household/rehearsal data and notification settings/history are unchanged. No rehearsal, arm/disarm, replacement or notification was invoked. Physical-phone rehearsal acceptance remains with the owner. See checkpoint 049.

## 0.36.1 incremental plan
Add an isolated saved-source page and links in both saved-plan surfaces. Extend the rehearsal selection with an optional source run ID; resolve it on the server and project frozen events rather than recompiling the source as a draft. Bind reviewed source lifecycle/mapping, retain ordinary draft behavior and existing Apply/restore semantics. Add fictional projection/API/UI regressions, build/test, then deploy under current explicit authorization with a fresh private baseline and backup.

Live endpoint correction: use a dedicated authenticated rehearsal source read, because the existing execution export deliberately omits the frozen bundle. Add real-API shape regression, correct the gallery, package 0.36.2, and repeat the authorized deployment verification. Retain the initial pre-0.36.1 baseline to prove preservation across both installations.

## Saved-schedule rehearsal — 0.36.2 deployed and verified
Owner authorized implementation and deployment. Armed status and the saved visual plan now link directly to “Rehearse this saved schedule,” using an authenticated frozen-source read and saved events/inclusions. Drafts remain untouched. 112 core, 119 web and 353 full HA tests on each supported version pass; EN/HE mobile navigation is verified. The initial 0.36.1 source-loading mismatch was caught in live verification and corrected in 0.36.2, with an API regression added.

Home Assistant 2026.8.2 reached RUNNING after the final installation. Live source/catalog/review verification passes without Apply. Complete saved-run exports match the initial pre-upgrade baseline; the existing plan remains armed with unchanged schedule contents. All 113 installed files match the exact package and five saved stores remain byte-identical across the corrective installation. Household/rehearsal data and notification settings/history are preserved. Phone acceptance remains with the owner. See checkpoint 050.

Navigation follow-up: restore the shared navigation module on saved rehearsal; use source-specific return wording and direct draft navigation. Add a read-only active-count badge with visibility-aware, coalesced refresh and failure handling. Test count transitions, unknown state, source return paths and bilingual layout. This follow-up is local until rollout is requested.

0.36.3 rollout authorized: capture fresh private exports and restart clearance; verify code/store backup and exact archive; install frontend-only update plus version, restart once, verify running version, served navigation and exact saved-schedule/store preservation. No rehearsal Apply or schedule mutation.

## 0.36.4 — authorized deployment verified

The owner-authorized package was installed with an on-host code and data-store backup and one Home Assistant restart. Home Assistant 2026.8.2 reached RUNNING with ShabbatFlow 0.36.4 loaded. All 113 installed files match the package; served frontend modules match local sources. Existing saved-run exports, frozen schedule content, inclusion/exclusion, mappings and status remain unchanged. All rehearsal exports and saved feedback match the private baseline; history now returns the previously omitted fields. Household settings and notification settings/history are unchanged. Five saved stores remain byte-identical to the backup.

Live read-only saved-source, catalog and preview checks confirm frozen HVAC direction/settings and On-only nightlight eligibility without applying a test. No rehearsal Apply, device command, arming, replacement or notification was invoked by this rollout. Actual supervised physical-device acceptance remains with the owner. Household lighting configuration was not changed.
