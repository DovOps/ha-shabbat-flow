# Verification — stage 1

Stage 1 deployed as 0.22.3 after separate owner authorization; locally tested and installed UI verified. Scheduled control remains lighting-only. No household plan or observation was modified, no device calls were made, and no run was armed.

- AW-FR-001–004: native collapsible command drawer, grouped secondary commands and read-only status cards separate draft, control, plan observation and climate study. Approved status remains explicitly not armed. Compact control listings include the next pending event without full history.
- AW-NFR-001: fictional browser fixture checked in English and Hebrew, including RTL, keyboard drawer activation, grouped menu and collapse after mobile navigation. At 360 CSS pixels the collapsed sticky bar measured approximately 61 pixels high. Initial mobile collapse does not overwrite a deliberate per-tab preference. Physical phone acceptance remains pending.
- AW-NFR-002: dedicated admin-only status operation skips inventory discovery; frontend has one in-flight request, visible-page 30-second polling and five-second focus throttle. Refresh failure retains prior data with a stale notice. Backend regression verifies discovery is not called and status performs no device service calls.
- AW-NFR-004: fictional fixtures only; no new dependencies or production operations.

Checks: 94 core unittest tests; 72 Node web tests; 19 execution tests on each of HA 2026.8.2 and 2026.11.2. All passed. Repository hygiene, generated bundle consistency and whitespace checks passed. HA test environments emit five existing deprecation warnings each.

Stages 2–4 remain pending: evidence reuse/invalidation, unattended ownership review, authoritative draft-versus-frozen comparison, qualified scheduled HVAC/fan adapters and recovery coverage, unified outcomes/adoption guidance, coordinated deployment and owner-supervised timed pilot. Existing rehearsal success is not scheduled-control qualification.

## 0.22.3 deployment

Package checksum and all 77 installed files verified. Four Shabbat Flow storage files were byte-identical immediately after installation; prior integration and stores backed up on-host. Preflight found no armed/control or active rehearsal, and observation was scheduled rather than running. One HA restart loaded the versioned panel. The planner overview then showed the same scheduled observation and no active/pending control; the new grouped action drawer rendered. No draft was saved, observation modified or control armed. Physical phone acceptance and stages 2–4 remain pending.

## Stage 2 preview-first review

AW-FR-011 regression coverage verifies that only eligible devices with scheduled events are bulk-selected, idle devices are shown separately, and questions appear once per source with fields for selected devices. The fictional approval request retains its exact device IDs, verification notes, source/device answers, and exclusion acknowledgment. Approval and arming remain separate.

Verified 94 core tests and 73 web tests. Repository hygiene, generated HA asset consistency and whitespace checks passed. A Chromium fixture at 360 CSS pixels verified keyboard selection and opening an automation disclosure in English and Hebrew RTL. Live Home Assistant and the HA compatibility matrix were outside this frontend checkpoint. Backend conflict analysis, reusable qualification evidence, and deployment remain pending.

## 0.22.5 clear arming — local verification

AW-FR-012–014 / AW-NFR-005: authenticated readiness reuses completed, context-confirmed binary-lighting On and Off tests within 90 days for the identical mapping/provider. It excludes missing/expired/future/uncertain/interrupted/settings-changing evidence and unresolved ownership. Approval and arming remain separate guarded backend operations composed by one explicit UI confirmation. Stable request identity prevents duplicate runs after response loss; approval-only partial failures remain visibly not armed. Selection changes reset confirmation. Persisted ARMED status includes counts, next action and disarm; the plan overview refreshes after activation.

94 core and 73 frontend tests passed. 190 HA tests passed on each of 2026.8.2 and 2026.11.2 (five dependency deprecation warnings each). Fictional browser fixture verified English selection/confirmation/armed status and Hebrew RTL layout; keyboard Space activates the confirmation checkbox. Production styling/mobile acceptance is pending. No actual devices or production storage were used for these tests.

Target-aware resolution of arbitrary templates/scripts remains pending: unresolved source reach excludes devices conservatively rather than accepting speculative prose. Existing manual approval API remains for compatibility. HVAC/fan scheduled qualification remains pending. This checkpoint is packaged locally, not deployed or armed.


0.22.5 deployment verified after explicit owner authorization: archive checksum and all 77 installed files matched; four saved-data files were unchanged during installation and backed up on-host. One HA restart loaded the versioned 0.22.5 panel and the new Review what will run control. No control run was scheduled, no draft saved or modified, and no device command or arming action was issued. Full live readiness/activation acceptance remains pending; fictional activation tests do not constitute a household pilot.

## 0.23.0 sequential activation — local verification

AW-FR-015–018 / AW-NFR-006: the main Preview button enters server-owned executable readiness directly. Only eligible events appear in the chronological timeline; exclusions remain explicit. Arm is the sole confirmation; no checkbox, test prose or second review step. Browser walkthrough verified Plan → Preview → Armed, keyboard Enter activation with fictional devices, frozen event viewing and disarm, plus Hebrew RTL at 360 CSS pixels with no horizontal overflow. An outdated preview-ready status on stage changes was identified and cleared.

94 core tests, 73 frontend tests and 198 HA tests on each of 2026.8.2 and 2026.11.2 passed (five pre-existing dependency warnings each). New HA tests cover exact displayed/frozen event equality, between-event drift followed by a scheduled command, unrelated versus relevant ownership changes, recursive literal scripts, missing scripts, dynamic targets and cycles. Existing tests cover legacy recovery, restart/missed grace, unavailable state, evidence invalidation, storage failure and idempotent/partial activation. New run policy and target fingerprints are sealed; legacy runs retain their existing semantics. Script traversal is bounded by depth and a node budget.

No live timed pilot or household activation occurred. Scheduled HVAC/fans, general templates, full draft-versus-frozen differences and periodic correction remain deferred. Deployment evidence follows separately.

## 0.23.0 authorized deployment and GitHub publication

Release committed with DCO sign-off and pushed to main. GitHub application checks passed, including both HA compatibility jobs. The English/Hebrew documentation site also built locally; its checker verified 226 pages and 12,230 relative links/assets. Public Pages publication remains blocked by the existing npm security audit (20 findings: one moderate, 17 high, two critical); the audit was not bypassed and no dependency upgrade was adopted in this release.

Installed archive SHA-256: `349a60677016d97fa091ee27dd5b27e9e7a7c1f70a42709704e9e1bd9e81a3ea`. All 77 installed files matched, the prior integration and stores were backed up on-host, and all four saved-data files remained byte-identical during installation. One HA restart loaded the versioned 0.23.0 panel. Live read-only checks verified the sequential planner and executable Preview, retained completed records and no scheduled control. The opened past draft had no eligible actions; missing matching evidence, unresolved ownership and unsupported domains were displayed as exclusions. No draft was saved, no control or rehearsal was armed, no automation was edited, and no device command was issued by this work. A usable future dated plan and owner-supervised timed pilot remain acceptance work; installing the flow does not qualify currently excluded devices.

## 0.23.1 visual preview regression correction
The 0.23.0 stage controller hid the existing schedule-preview element and focused the readiness panel. This removed the graphical planning view even though its data remained rendered. Restored Preview visibility/focus on the original graphics and event list; arming readiness follows separately. Planned timings are explicitly distinguished from ready executable actions. Exclusions and evidence details start collapsed, while ready executable events remain inspectable before the single Arm action. No backend eligibility guard was changed.

Regression checks: 94 core tests and 74 frontend tests pass, including a stage-controller test preserving and focusing the graphical preview and an exclusion-disclosure assertion. Browser fixtures verified visible lighting/HVAC graphics, event list, focus and closed diagnostics in English and Hebrew RTL. Repository hygiene, generated asset consistency and whitespace checks pass. Both documentation locales build and link checks pass. Live deployment verification remains separate.

0.23.1 deployment verified: archive SHA-256 `24c1e512f7fc22cfbfec010a1101c5fc6237f211976a84381f2525c45b0fc634`; 77 installed files matched, four saved-data files unchanged during installation, prior integration/stores backed up. One restart loaded the versioned 0.23.1 panel. A separate live read-only preview displayed the original lighting/HVAC graphics and planned events with diagnostics closed, even though no actions qualified for arming. No control was scheduled and the owner's current draft tab was left untouched. GitHub application and website build/deployment checks passed for the correction.


## 0.24.0 command sequence — local verification
Owner authorized implementation, publication and deployment, explicitly without arming. New regressions cover optional proof/conflicts, exact event identity, current/history/captured climate modes, unsupported/missing mode, frozen-mode dispatch, mode-change stale preview, per-event failure continuation, mapping protection, native fan power and recorder lifetime/most-recent selection. Legacy approval tests remain. No real device calls are part of verification.

Local results: 94 core and 74 web tests pass. Both supported HA versions pass the 213-test compatibility suite (including legacy execution/rehearsal), plus the added temperature-profile exclusion regression; all 16 new device tests pass on each version. English preview and Hebrew RTL at 390px show exact commands, remembered A/C mode and collapsed informational diagnostics; no page overflow. The browser fixture has no household connection. Production deployment remains pending; no claim of real hardware execution acceptance.


### 0.24.0 publication and deployment
Signed implementation commit `24dfbe8` is on main. GitHub checks passed: 94 core tests, 74 web tests and 214 HA tests on each supported version. Website audit/build/Pages deployment passed for both locales; live EN/HE start pages show the new command-sequence instructions.

Installed archive SHA-256 `740e352f3107c6e10e2200d6fb6d62d33da47477d68bca816c22223b9ef774bb`: all 78 files matched; four saved-data files remained byte-identical during installation; prior component and stores backed up on-host. One restart loaded the versioned 0.24.0 panel. A separate read-only saved-plan preview lists runnable commands, including climate modes from current state and retained history, with informational checks collapsed. Unknown last mode remains a device-specific technical exclusion. Past-date arming remains disabled. No control was armed, no real device test or automation edit was performed, and original draft tabs were untouched. Real timed hardware acceptance remains unperformed.

Public capability/home-page copy also updated in both languages to remove obsolete lighting-only restrictions; this is documentation-only and does not alter the installed archive.


## 0.24.1 Cool fallback and no-event diagnostics
Local results: 94 core, 74 frontend and 218 HA tests on each supported version pass. Added default-Cool capability validation, later Heat/Fan current/history precedence without actuation, immutable existing-run behavior, no-event native fan classification, and distinct collapsed unscheduled/excluded UI assertions. No household control was armed or device tested. Release deployment verification follows separately.


### 0.24.1 publication and deployment
Signed implementation commit `fc10c94` is on main. GitHub application checks and bilingual website audit/build/Pages publication passed. Installed archive SHA-256 `5b0e68a8b0033a544a090362f6fc2ef57a1ffc4d302af024b0499222dbcba741`: all 78 files matched; all four saved-data files remained byte-identical during installation; the previous component and stores were backed up on-host. One restart loaded the versioned 0.24.1 interface.

Read-only readiness for the owner's exported future draft returned exactly the same complete event objects as the graphical plan, including the three supported climate devices using default Cool. Remaining no-event devices had only the no-events reason. A separate live browser preview verified displayed Cool provenance, collapsed informational checks, neutral unscheduled guidance, and disabled arming for a past plan. Execution listing contained no runs. No device command, household test, automation change, draft save or arming action was performed; the existing draft was preserved. Real timed hardware acceptance remains unperformed. Feature 023 remains a proposed design, not deployed functionality.

## 0.32.1 On-only nightlights
110 core, 99 web and 304 HA integration tests pass on each supported version (2026.8.2 and 2026.11.2). Fictional tests verify legacy handoff rejection, command-sequence inclusion at candles +6h, exact On-only events, one native On dispatch, no correction after external Off, restart storage/event preservation and no invented end-period Off. Non-nightlight handoffs remain blocked. Bilingual renderer assertions and all pages of two-page EN/HE PDF fixtures were inspected. Both documentation locales and package/repository checks pass. Production rollout is verified: all 97 files match, five stores preserved at installation, one restart, exact armed-export equality and unchanged rehearsal/alert state. Live read-only readiness adds only the intended two On events to the same frozen source; no Off is added. Existing armed events remain unchanged. See checkpoint 042.
