# Verification

- RH-FR-001–003: `tests/test_rehearsal.py` covers exact compiled instants, last-known state projection, untouched unknown states, scope validation and candle anchors without rewritten dates.
- RH-FR-004–007 / RH-NFR-001,003: `tests/ha/test_rehearsal.py` uses real HA types with service spies: review makes no calls; explicit apply and reviewed restore; idempotency; unchanged source plan and execution/observation ledgers; manual intervention; matching-state no-op; active observance; unavailable target/stale review; persistence failure; expiry; confirmation; restart invalidation/interruption; stop; overlapping control; mapping/source/context drift; admin enforcement and exclusions. Existing executor tests cover binary qualification and dispatch boundaries.
- RH-FR-008: persisted reload, JSON export and feedback assertions. Retention bounded to 20 records/90 days and active batches never pruned.
- RH-NFR-002: English/Hebrew key parity automated; browser visual/keyboard acceptance remains pending because local browser access is unavailable in this session. The fictional loopback gallery serves simulation only and rejects physical application.

Automated checkpoint: 94 core, 67 JavaScript, 154 HA tests on HA 2026.11.2 and 2026.8.2. Generated package, hygiene and website checks recorded in checkpoint 028. No real device tests or weekend arming were performed. Deployment remains pending access to the installed HA host.


Deployment verified after access was restored: 71 packaged files byte-verified, three existing saved-data files preserved unchanged, on-host integration/storage backup, and one HA restart. The versioned 0.21.0 UI loaded with all 20 saved rooms ready. Exact-plan scenario discovery and read-only simulation succeeded against an existing saved plan; no rehearsal was applied and no control run was scheduled. Fictional EN/HE layout, area selection, simulation and keyboard activation were checked. Owner-supervised physical tests and mobile acceptance remain pending. Both GitHub checks and website publication passed for the implementation commit.

0.22.2 supervised-state-test simplification: 94 core and 70 web tests pass; 50 rehearsal/execution tests pass on each supported HA version. Tests verify empty qualification/attestation dictionaries, same-target warnings allowing supervised apply, unrelated unknown sources not attached to rows, audit preservation, registry-ID device actions, and unchanged scheduled writer/attestation blocking. No physical device calls were used in tests. Installed read-only review verified.


## Optional rehearsal beside Arm — not deployed
- RH-FR-013–016: 97 core and 79 web tests pass. The executable-preview test verifies the optional callback makes no activation request and leaves direct Arm available. A new rehearsal test verifies read-only catalog loading, no default room selection, unchanged-draft scope reuse, return navigation and rejection of late catalogs after edits. Existing service-spy tests remain the hardware boundary; this change adds no backend dispatch code.
- RH-NFR-006: local fictional browser walkthrough verifies direct Preview entry, automatic scenario loading, selected room/test-type retention on return and re-entry, and refreshed graphical Preview. English and Hebrew tested; Hebrew Preview and rehearsal at 390px remain 390px wide with RTL layout. Keyboard navigation and screenshots checked. Screenshots contain fictional local data.
- Generated assets and repository hygiene pass. Production remains on the prior release; no installation, restart, live browser-draft edit, device command or arming was performed. Push is to a feature branch so the production documentation publication workflow is not triggered. The initial feature-branch GitHub compatibility checks passed; no publication/deployment workflow was triggered.

Night-review regression: fictional already-Off climate and fan tests both failed before the fix because null active/baseline values were compared as the same object and then dereferenced. Both now pass; full HA suites pass 238 tests on each supported version. On/capture requirements remain unchanged, and applying the already-correct Off records a no-op with zero service calls. Web suite remains 79 passing tests and covers failed simulation focus/scroll and the no-device-change message. The core suite remains 97 passing tests. Bilingual documentation build/check covers 234 pages and 12,886 project-relative links/assets. The fix is held with the UI branch, not installed on production.


## Release 0.26.1
Owner lifted the deployment hold after completing the active rehearsals. Read-only preflight confirms no applying rehearsal or armed execution. Release packaging, installation and post-restart verification pending; no automatic hardware test is authorized.


### Installed and read-only validated
Release commit `efaed38` is on main with successful GitHub application checks and bilingual Pages publication. Archive SHA-256: `8eb726a56f2edb0f5aba6fe33afe22c17c3852e3ee824a12f8d2f45f6f2dc75a`. All 82 installed files match. The prior component and four saved-data stores were backed up on-host; the stores remained byte-identical across installation. Restart was explicitly authorized.

The live panel loads 0.26.1. A separate tab opens the existing saved draft, displays the optional card directly above Arm, and loads scenarios through the shortcut without any test application. The previously rejected night-review requests now succeed in both transition and whole-moment modes under the original preserve-settings policy, including the already-Off native climate contract with no captured baseline. Household settings and rehearsal history are unchanged by verification; no schedule is armed. Original draft/test tabs were not reloaded or edited, and no device commands, rehearsal Apply or automatic restore were issued.
