# Feature 033 implementation verification — 2026-12-09

Status: **0.35.0 deployed and verified under subsequent owner authorization.**

The implementation-only evidence below is retained as historical context. Deployment evidence is in the following section.

## Authorized deployment and preservation — 2026-12-09
The exact reviewed archive was installed after a verified on-host backup of the previous component and five saved stores. All 111 installed files match the package; all five stores were byte-identical across installation. One restart was requested. HA 2026.8.2 reached RUNNING after its startup delay; ShabbatFlow is loaded with no execution storage error.

The complete live execution listing and every exported execution run match their pre-upgrade baseline exactly. The existing armed plan retains all 88 scheduled actions, original inclusions/exclusions, device mappings, event IDs, times, actions, status and approval identity. Frozen visual content and the read-only replacement source also match. Raw execution data, frozen bundle and sealed fields match the backup. Household settings, rehearsal state and notification settings/history remain unchanged. Thirteen versioned frontend assets were compared byte-for-byte over HTTP, and all 111 files were checked again on disk. No new replacement receipt was created.

No arm/disarm, replacement, device test or notification was requested. Private captures and rollback details remain outside the repository. This verifies upgrade and schedule preservation; it does not claim live replacement execution or phone UX acceptance. See checkpoint 047.

## Historical local implementation evidence

## Armed-schedule preservation
No production connection, installed-file change, restart, household-store access, live arm/disarm/replacement, device command or notification was performed. The deployed Phase 2 armed schedule was left untouched. This is an explicit no-access boundary, not a newly measured live pre/post comparison. Existing Phase 1/2 working-tree changes were retained; no commit or push was made.

A synthetic upgrade test loads pre-replacement execution and observer stores and asserts byte-for-byte preservation, identical in-memory authority and zero device calls. Replacement tests compare the original sealed fields, bundle, event list and inclusion choices before/after; only lifecycle/provenance metadata changes after explicit replacement.

## Automated verification
| Check | Result |
| --- | --- |
| `PYTHONPATH=src python3 -m unittest discover -s tests -v` | 110 passed |
| `node --test tests/web.test.mjs` | 115 passed |
| HA suite on 2026.8.2 | 347 passed |
| HA suite on 2026.11.2 | 347 passed |
| Dedicated replacement cases in each HA suite | 41 passed |
| `python3 scripts/check_repository.py` and `git diff --check` | Passed |
| Generated asset parity and deterministic ZIP build | Passed; 0.35.0 |

The HA environments report existing third-party deprecation warnings (HTTP application subclassing/backoff coroutine checks and pytest asyncio loop-scope configuration); no test failures.

The new HA cases exercise atomic one-successor publication, exact original preservation, deterministic/no-op review, administrator authorization, duplicate and competing operations, changed payload identity, stale source/review, deadlines after slow reads and immediately before file replacement, started ledger/thermal/inflight state, disarm, shutdown, changed mapping, explicit device removal/addition, another run/shared outdoor-unit overlap, rehearsal overlap, material climate mode/thermal policy changes, observer staging/effect failures before and after file writes, execution-store failure before/after publication, persistent unreadable storage, request cancellation during the worker write, restart-equivalent recovery, stable legacy reminder claims, pending reminder retargeting and EN/HE historical PDFs.

Web cases cover bilingual keys, preserved inclusion choices, material edits invalidating confirmation, local-storage failure before POST, lost response/reload with read-only outcome checks, stale-source blocking, retained receipts and safe navigation/discard guards. Existing regression suites continue to exercise compiler timing, climate interlocks, execution recovery, notifications and all earlier UI journeys.

## Actual local browser walkthrough
Used the real local UI and administrator API backed only by temporary fictional HA stores and device-service spies.
- English: exact saved plan → independent draft → explicit bedtime 21:40 to 22:10 → inclusion review → before/after comparison → confirmation → saved replacement. Historical source retained 21:40; successor showed 22:10.
- Hebrew: exact-source link preserved Hebrew, edited the fictional bedtime, reviewed and confirmed via native keyboard Enter, and verified the committed receipt. Reload recovered the same operation and showed dates, reviewed timing difference, current status and next action.
- Checked 390px Hebrew selection and 320px Hebrew comparison/receipt. Root width matched viewport width with no horizontal overflow. Inspected the narrow comparison screenshot and heading focus. Native screen-reader testing and a real phone were not used.
- Discarding a second replacement draft returned to the same armed successor with its 22:10 action intact. Corrected duplicate unload warnings on discard and on leaving a persisted receipt; verified navigation in a fresh page after the fix.
- Corrected history headings and removed the duplicate old preview above the replacement comparison. No browser console errors were observed in the final discard journey. Test server and temporary browser tabs were closed.

## Review artifact and limitations
Package: `dist/shabbat-flow-0.35.0.zip`.
SHA-256: `22687f624ae8b2fdf4a4b6c39dfeaf5e98693a31018d5c0b198b7e57f4188eff`.

The feature applies only to eligible future command-sequence runs in the identical frozen period and before the existing five-minute-before-preparation cutoff. It does not replace running plans, reuse other dates, change device semantics or send an immediate alert. A request absent from the server remains unconfirmed; there is no blind retry or client-invented rejection. Receipts cap at 200; normal run capacity remains 20. Activity logging is best-effort; operation receipts are authoritative.

Fault injection covers the documented controlled write/cancellation boundaries, not every filesystem/hardware failure. Rollback must be reviewed with data compatibility and current authority: older packages cannot read replacement lifecycle states. Real-phone resume testing and owner-authorized production upgrade/preservation verification remain pending. No real armed schedule has been exercised for this feature.

---

# Earlier design-only verification — 2026-12-09

Status: specification and interactive prototype ready for owner review. No replacement implementation or deployment.

## Scope and armed-plan preservation
This task edited feature metadata, roadmap/status documentation and feature 033 specifications, plus a disconnected conversation mockup. It did not connect to Home Assistant, change installed code, access household stores, arm/disarm a plan, send commands or notifications, restart HA, commit or push. Existing Phase 1/2 working-tree changes were retained. Preservation here means no live operations were performed; it is not a newly measured production-state comparison.

## Prototype checks performed
- JavaScript parsed successfully; fragment structure and absence of fetch/XHR/WebSocket calls checked. No package dependency added.
- English/Hebrew translation keys match and literal translation lookups resolve.
- Local browser walkthrough: original schedule → independent draft → bedtime change, explicit guest-lamp removal and fan addition → comparison → confirmation → simulated success receipt. Counts showed two retimed, two removed and two added actions, with four included devices and six scheduled actions.
- No-op review disabled. Cancellation discarded only the fictional draft and returned to unchanged plan A.
- Exercised all eight selectable scenarios: success, mapping validation failure, known precommit storage failure, response loss after simulated save, continued offline state, another session replacing the source, deadline expiry and execution starting. Verified each heading and authority/status message. Unknown status offered read-only result recovery; successful recovery showed B, continued offline stayed unconfirmed.
- Reload preserved the Hebrew review state and candidate. Hebrew receipt named B as armed; historical A retained original times and displayed Replaced.
- Visually inspected desktop and 390px/320px Hebrew layouts. Fixed wrapped clock values; narrow review and receipt had no root/app horizontal overflow in measured DOM dimensions. Native Enter progressed from review to confirmation after focusing the control. No browser console errors observed.
- Repository hygiene and `git diff --check` passed.

## Limitations and pending proof
The mockup uses fictional fixed dates/devices and simulated outcomes, with no persistence or scheduling service behind it. It illustrates a fixed On/Off A/C example, not all thermal-control modes, shared-device contracts or calendar combinations. The competing-session branch illustrates the conflict notice, not a second complete editable schedule. Static contextual navigation is intentionally nonfunctional.

This is not evidence of atomic replacement, crash recovery, production schedule preservation after upgrade, reminder deduplication or observer continuity. Those acceptance cases remain pending implementation and dedicated tests. Full keyboard/focus and screen-reader coverage, light-theme/mobile-device validation and real phone resume testing remain future checks. Core/HA scheduling suites were not rerun for this documentation/prototype-only task; no scheduling behavior was changed.

## Incremental 0.35.1 summary presentation — 2026-12-09
Status: implemented, locally verified and packaged; **not deployed**.

RP-FR-013/014 and RP-NFR-005: the execution card presents status, exact local dates/timezone, next action, visible inclusion/exclusion counts, one primary schedule/PDF link and Make changes. Included device names are an alphabetized native disclosure. Reports, inline saved actions and ledger download share a second disclosure. Disarm remains outside both disclosures with unchanged exact-run/revision behavior, failure feedback and explanatory copy. Integrated screens display the saved-draft notice once.

Verification: 110 core tests and 115 web tests pass, including the bilingual Disarm/status-refresh-failure and exact-run management regressions. The layout assertion now checks that Disarm is outside disclosures rather than requiring its former position before the inline schedule button. No new package dependency or execution test harness was added.

Actual browser: read-only local fixture with 38 fictional included devices and 15 excluded. Checked desktop (1024px), English (390px) and Hebrew (320px), including native Enter to expand/collapse, all 38 names, retained expansion after Refresh, supporting tools, and no root horizontal overflow. The collapsed desktop card measured 477px high. Temperature-control wording remains conditional. The final accessible name includes separation between the count and Included devices. No browser console errors observed. Fixture server and temporary tab were stopped. No production access, deployment, restart or live schedule operation occurred in this patch task.

`dist/shabbat-flow-0.35.1.zip` SHA-256: `256b01fa215151c7f3dd1852e17faf259fdeac32e7dd266820a7bac4a731b5cf`. The 111-file archive differs from deployed 0.35.0 in exactly four files: version constants, manifest, `www/execution.mjs` and `www/style.css`. All scheduling, storage, replacement coordinator and device adapters are byte-identical. Generated parity, repository hygiene and diff checks passed. The backend HA suites were not rerun for this presentation-only patch; the unchanged backend retains the 0.35.0 verification evidence.

## Draft editing and review follow-up, 2026-12-18

RP-FR-015/016 and RP-NFR-006 pass local checks. The weekly A/C controller now restores the disclosure, focus and viewport offset. Selection checks retain missing IDs, show actionable reasons and prevent invalid review. Individual and bulk changes persist only in the replacement draft. The server remains authoritative.

- 145 Python unit tests and 134 web tests passed. The web suite covers mode and unit redraws, localized guidance, recovered missing selections, reversible bulk exclusion, opt-in additions, empty selection and a server-side readiness change. Two climate test imports now load before dependent tests on Node 24.
- Local Chrome with a fictional schedule and simulated execution responses kept the lower A/C control focused and within one pixel across four behavior changes. The threshold selector retained its position switching to Fahrenheit. Hebrew at 320px preserved the open editor and selector position. In Preview three checked blockers received focus as a group. Space removed one and Enter cleared the rest, retaining the 38 eligible selections and leaving an optional device unchecked. The exact set reached review. The RTL layout had no horizontal page overflow.
- Generated HA asset parity, repository hygiene and whitespace checks passed. No HA backend changes, compatibility-suite rerun, release, installation, restart, live replacement, device command or physical-phone acceptance.

## Authorized private deployment, 2026-12-18

The owner subsequently authorized deployment while preserving the edited preview. Private build `0.40.1.dev20261218080146+ga0540b6.dirty` has SHA-256 `3aeca34e24423be50e858d3eae0f48b66a7e45a75e58337f81b78eda71c29083`. Manifest, runtime and static path agree. Generated assets passed parity. The isolated HA 2026.12.2 suite passed 427 tests with five dependency warnings. Compared with installed 0.40.0, only five UI files and two version-bearing files changed.

Verified a separate browser recovery before installation. Verified the on-host component and store backup and installed package outside the execution window. After one restart HA reached RUNNING, all 123 installed files and 73 served assets matched, all five store files were byte-identical and all execution and rehearsal exports and settings matched. The recovered editor's full rendered snapshot and selected device names matched the pre-install checks. Left the upgraded preview open with actionable blockers, without changing selections or submitting review or replacement. This development deployment did not publish a release. Physical phone and live replacement acceptance remain separate.

## RP-FR-017 automatic removals, 2026-12-18

146 core tests passed, including shared bathroom demand from a second room and across days. 136 web tests passed on both Node 22 and 24. The replacement cases verify absence of commands, Leave unchanged, recovered selections, opt-in additions, a surviving shared demand, restored demand, mixed failures, track-only events, empty selection, and the exact reviewed set through submission. The isolated HA 2026.12.2 suite passed 427 tests with five dependency warnings. The server comparison test also asserts removed device identity and included/excluded sets.

Chrome with a synthetic fixture showed named removals in English and Hebrew. Keyboard review advanced without clearing checkboxes. Hebrew at 320px retained the removal list on review and confirmation without page overflow. No new dependencies or backend changes.

Development package `0.40.1.dev20261218090522+ga0540b6.dirty`, SHA-256 `44757a621f63901a54c086fb5b76af1a505d2664969c0124fe28e1c26aac23cf`, differs from the preceding private build only in the replacement UI module and stylesheet plus version metadata. Verified source recovery, on-host backup, all installed files and unchanged store bytes before restart.

The owner-authorized private deployment reached RUNNING after one restart. All 123 installed files and 73 served assets matched. All five store files were byte-identical and complete execution and rehearsal exports and settings matched their pre-install values. The saved replacement reopened in another tab with matching editor choices. The live read-only comparison succeeded with every former no-action blocker listed by name as a removal. No confirmation or replacement was submitted. Public release and physical-phone verification remain separate.

### Replacement timing diagnostics

RP-FR-018/019 passed local checks. The compiler test verifies an invalid meal window and a derived rule outside the supported period. HA Preview returns the diagnostic and a correlation reference, and the log omits the editable item identifier and times. The tablet-sized Chromium walkthrough in both languages recovered the same invalid draft after reload, saved and downloaded it before making a preview request, and displayed the rejected item and timing limits on failure. Verification used fictional drafts and an intercepted replacement-source endpoint.

The 150 planner unit tests, 157 web tests, 433 Home Assistant 2026.12.3 tests, generated asset parity, and repository checks passed. Physical iPad and live upgrade verification are pending.

An authorized private development deployment of RP-FR-018/019 verified all 131 installed files and 81 served assets after one Home Assistant 2026.12.3 restart. All five store files matched the on-host backup byte for byte. Exact replacement sources, execution and rehearsal exports, observation identities, settings, and layout matched across the restart. A fictional live Preview failed with the expected item, actual times and bounds, and its reference appeared in the Core log. A valid fictional Preview still compiled. The physical iPad recovery and its draft-specific diagnosis require confirmation from the originating browser.

The follow-up panel test reproduces a Home Assistant API error through the panel bridge and verifies structured diagnostics for Preview and execution review, with code-only errors on unrelated routes. A tablet-sized Chromium walkthrough uses the actual generated panel and iframe assets with a fictional API rejection and displays the timing bounds and log reference. All 158 web tests, 150 planner unit tests, generated asset parity, and repository checks passed locally. The panel update is staged separately from the prior deployment and awaits authorization.

RP-FR-020 was verified locally with a fictional multi-day draft and the actual panel, iframe and compiler. In tablet Chromium, English and Hebrew both opened the affected day and focused the exact nap start, proposed sunrise with the current time and offset visible, preserved other fields when applying, restored the original start on Undo, and allowed a successful new Preview after reapplying. Unit coverage suppresses stale and ambiguous suggestions and checks the actual nap bounds, even when the start precedes preparation. The 159 web tests, 150 planner tests, 53 focused Home Assistant tests, generated asset parity, and repository checks passed. Live deployment remains pending.
