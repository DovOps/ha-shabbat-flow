# Plan — approved journey, implementation and verified rollout

## Completed design deliverable
1. Inspect existing execution, persistence and reminder boundaries without live access.
2. Record proposed rules, states and acceptance cases; distinguish design from shipped capability.
3. Produce a disconnected, fictional EN/HE journey with normal, cancel, validation/storage failure, timeout/offline, stale-source, deadline-expired and execution-started branches. Do not modify deployed UI or APIs.
4. Validate prototype interactions and documentation; submit for owner review.

## Source-grounded analysis
CodeGenome returned no matching nodes for this repository query; targeted source inspection was used.
- `execution.py`: `activate` delegates to `approve` then `arm`; `arm` rejects active overlap and starts an observer in another store before committing armed status. Calling disarm then activate is not atomic replacement.
- `Executor.commit` persists then swaps memory; a save exception marks executor storage unhealthy. `observe.atomic_save` fsyncs a temporary file, replaces the destination and fsyncs its directory. A late error may occur after the file swap: do not equate every exception with no commit.
- `Executor.lock`, `tick_lock` and `inflight` exist, but dispatch continues outside parts of the tick lock. Establish/document one lock ordering and commit gate across all lifecycle/dispatch paths. A stale `now` captured before an awaited readiness check is inadequate for the replacement deadline.
- `load_store` enumerates run statuses and validates frozen digests. A Replaced state and operation receipts need explicit compatibility validation; changing original frozen fields is prohibited.
- Current arming deadline is five minutes before preparation. Retain it; gate on both time and actual execution state.
- Observer and notification persistence are separate. Reminders currently key claims by run ID. A naive new run ID can duplicate a recently sent Friday reminder. This is a release-blocking integration concern, not cosmetic UI work.

## Authorized local implementation slices (deployment excluded)
A. Pure identity/diff/eligibility model, finalized schema, storage/observer/reminder fault-injection spike; prove one authoritative run after every recoverable crash point. Define receipt retention and migration/rollback compatibility.
B. Authenticated prepare/review/result APIs. Bind source and candidate identities; protect inclusion choices, mapping and material contracts. Persist operation receipts/tombstones independently of disposable local draft content. Serialize received requests and persist terminal rejection receipts; an absent request remains unknown without an automatic cancellation fence.
C. Atomic replacement coordinator and read-only outcome recovery. Stage an inert observer, commit authority once, then reconcile idempotent ancillary effects. Integrate tick/dispatch/activation locks and lineage-aware reminders without new sends or preference changes. No actuator calls from the replacement transaction.
D. Wire exact-run Make changes, isolated draft recovery, deterministic differences, final confirmation, unknown/stale/error states and receipts in EN/HE. Retain unrelated drafts and current schedule access.
E. Regression/fault-injection matrix on both supported HA versions, keyboard/mobile walkthroughs, package compatibility verification, then separate owner-authorized rollout. Upgrade itself must preserve every existing armed plan; future real replacement requires its own explicit UI confirmation.

## Review focus
- Earlier cutoff remains visible even if the first actual command is later.
- “Current armed” is fresh state or visibly last-known; unknown is never green reassurance.
- Full scope, dropped devices and conditional A/C behavior are reviewable before one explicit replacement action.
- Before-submit cancellation differs from after-submit unknown outcome. The latter offers status recovery, not cancellation or another arm action.
- Proposed observer/reminder continuity needs proof before implementation can be called ready.

## Design verification
The disconnected interactive journey and specification checks are recorded in [verification.md](verification.md). Local implementation and fault-injection evidence are now recorded alongside the original prototype evidence. The separately authorized rollout is now verified; see verification.md.

Owner approved local implementation and testing; see analysis.md for concrete persistence, locking and compatibility decisions.

## Completed implementation
- Added isolated replacement source/review/commit/outcome operations to the existing administrator API.
- Added a deterministic diff and exact-source coordinator, atomic execution authority, inert observer staging, durable effect recovery and lineage reminder keys. Reused compiler, device dispatch and rehearsal policies.
- Added bilingual draft, inclusion review, comparison/full preview, confirmation, pending recovery and receipt/history UI. Existing source dates and calendar anchors remain fixed.
- Verified core/web suites, both supported HA suites, injected storage/clock/concurrency failures and fictional browser journeys. Rebuilt versioned 0.35.0 assets and ZIP.
- Local review gate completed; the owner subsequently authorized rollout. The existing armed schedule is never used to test replacement.

## Authorized rollout — 2026-12-09
1. Verify the exact reviewed 0.35.0 archive and healthy future armed status. Capture full execution exports and read-only settings/notification baselines privately.
2. Create and verify an on-host backup of installed code and retained stores. Install only package files; compare store bytes across installation.
3. Restart HA once, wait for RUNNING, verify runtime/API/static assets and all installed file hashes.
4. Compare complete armed exports and raw frozen/sealed schedule fields, inclusion/exclusion, mapping, actions and timestamps; verify other saved settings. Record sanitized evidence.
5. Do not exercise replacement on the existing armed plan. Report any discrepancy before further writes; no automatic restoration of old schedule data.

Rollout result: the exact reviewed archive was backed up/installed and HA restarted once. Home Assistant reached RUNNING; API, static assets, installed files and before/after schedule/store comparisons passed. No live replacement or device test was performed. See checkpoint 047.

## Incremental 0.35.1 plan
1. Reorganize existing execution-status rendering into summary, device disclosure, primary navigation and secondary evidence controls. Scope CSS to execution summaries.
2. Retain existing API calls and status/conditional-action copy; shorten only navigational labels and translate both languages.
3. Run required regression checks and actual fictional desktop/mobile EN/HE keyboard walkthroughs, using a 38-device fixture.
4. Bump patch version, generate assets and verify package parity; record local versus deployed state explicitly.

0.35.1 local result: rendering and scoped CSS are complete and verified. Native disclosures preserve their expanded state during status refresh. Reports, execution evidence and ledger download remain accessible; the destructive control remains outside disclosures. Package comparison proves all runtime/scheduling/storage modules are byte-identical to 0.35.0, apart from version constants. This incremental patch has not been deployed.

## Draft editing and review follow-up
Preserve the native A/C disclosure and the position of the specific edited control while rebuilding the form for a new bundle. Derive review blockers from readiness and the exact selection, including recovered IDs. Present eligible additions and blocked selections separately. Recheck on a server-side readiness race. Verify with fictional fixtures, browser keyboard/RTL checks, core and web regressions and generated asset parity.
Group blocked rows first with an explicit bulk uncheck and reversible checkboxes. Exercise both individual and bulk edits against mixed selections. Load climate test imports before their first tests to avoid early execution failures with newer Node test runners.

Deployment follow-up. Stamp a private build outside the stable checkout. Compare its contents with installed code, verify the same saved draft before proceeding, and check restart timing against armed and rehearsal runs. Keep a verified copy of the component and stores before the swap. Restart once, verify loaded assets, unchanged armed exports and stored data, then reopen the editable preview on the new version in a separate tab. Use the saved component for a code-only rollback if needed.

## RP-FR-017
Derive an effective selection from the server's per-device event bounds and reasons for each Preview. Retain browser preferences. Display automatic omissions separately from errors and render removals from the server comparison. Bind submission to the reviewed set. Verify compiler, UI and isolated HA behavior, then stamp and deploy a new development build with a verified backup and before/after comparison. Verify review without committing the replacement.

For RP-FR-018/019, attach structured context at the schedule validation site, carry it through preview and replacement review, and format dates in the draft's timezone in the editor. Keep the local draft save and download independent of Preview. Verify with fictional failures, including derived offsets, and retain the armed plan and source-keyed storage throughout.

Exercise the panel's authenticated client bridge when verifying timing diagnostics. Preserve the structured fields for the relevant validation responses and retain existing filtering for unrelated errors.

RP-FR-020 maps compiler detail to the affected planner row and control. Use the current draft and the reported times to offer a one-field boundary adjustment only when its start/end order remains valid. Keep explicit local save, undo and Preview separate from review and confirmation.
