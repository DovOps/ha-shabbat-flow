# Verification — 2026-12-08

Implemented, packaged and subsequently deployed as 0.30.0 after the owner explicitly requested installation. No settings, saved draft, armed run or physical device was changed by this checkpoint.

- CA-FR-001: native tests prove mapped untimed lights remain in a new workspace and disabled/incomplete common areas remain in the read-only catalog. Web tests cover old drafts, missing timing and main/night role display.
- CA-FR-002: compiler tests cover reversible exclusion, physical aliases, activity windows and final shutdown. Unrelated events remain unchanged. Exclusion changes only future draft compilation; it sends no immediate command. Existing preview/frozen execution tests remain applicable.
- CA-FR-003: native tests cover admin-only access, idempotent targeted refresh, unchanged source bundle/settings, retained weekly HVAC overrides, room/meal times and inclusion choices, invalid mappings and orphaned activity targets. Web tests reject stale async replies. The panel test verifies authenticated room links without resetting ordinary iframe navigation.
- CA-FR-004: local Chrome with fictional data verified all four Preview actions and successful browser-draft saving. Print/PDF/export reuse their existing handlers. No native print dialog, physical printer or new PDF rendering acceptance was exercised.
- CA-NFR-001: local English/Hebrew checks verified the weekly section, Include/Leave unchanged, applying saved room lighting, refreshed preview events, toolbar translations and Hebrew RTL without horizontal overflow. Live UI acceptance is recorded below; physical device acceptance and Companion-specific testing remain pending.

Automated checks: 110 core tests and 93 web tests passed. 287 HA integration tests passed on each of HA 2026.8.2 and 2026.11.2. Generated package parity and repository hygiene passed. Bilingual documentation checks passed for 278 pages and 16,674 project-relative links/assets. Archive details are recorded in checkpoint 038.

The fictional browser fixture demonstrated an untimed entry/shelf light acquiring a schedule after explicit room refresh while an excluded hallway remained absent from Preview. No production tab was refreshed or edited. This release introduces no dependencies, automatic schedule times or implicit activation.


## Deployed release verification

Implementation commit `204e2024c94d09381bc2f36458f11f8f997780aa` passed application CI and bilingual website publication. The downloaded CI archive matches the recorded release checksum. All 90 installed files matched the archive; rollback copies of the previous component and four saved stores were created. Saved stores were byte-identical through installation.

One authorized restart loaded the new API and exact versioned frontend module. Home Assistant reported RUNNING. Read-only API comparisons confirmed unchanged household, execution and rehearsal records with no control runs. In a separate authenticated browser tab, the existing saved draft opened with common-area inclusion controls, separate main/night timing status and visible missing-time guidance. Preview displayed Save, PDF/Print, Browser print and export above the graphical schedule. No settings refresh, draft save, rehearsal application or arming was performed during live verification. The original working tab remained untouched.

The live installation supersedes the earlier packaged-only state. Physical timing acceptance remains owner-run. See checkpoint 038 for CI links and archive checksum.


## Grouped review enhancement — 0.30.1, not deployed

CA-FR-005: 110 core tests, 94 web tests and 288 HA tests on each supported version pass. Native regression covers configured bathroom/hallway/common categories and legacy service bathroom semantics, including disabled rooms. Web regression covers partial lighting timing, attention-first ordering/filtering, category counts, default disclosure state, retained view choices, deliberate exclusion and no schedule mutation. Existing apply/stale-response tests still pass in both languages.

Local Chrome with fictional data verified default attention-only display, configured rooms revealed but collapsed after clearing the filter with the keyboard, and Hebrew translation/RTL without horizontal overflow. House settings and live schedules were untouched. Package and docs verification are recorded in checkpoint 039; 0.30.0 remains installed.


## Hallway defaults — combined 0.30.2 release

CA-FR-006 regression verifies matching frontend/backend defaults, explicit policy precedence, selected nightlights only, candle-lighting/sunrise boundaries and exclusion while away. Refreshing a fictional existing draft uses the new default without mutating its source or saved household settings. No main-light events are added. All 110 core tests, 95 web tests and 289 native tests on each supported HA version pass. Bilingual documentation checks pass (278 pages / 16,674 links/assets), along with generated parity and repository hygiene. Deployment was explicitly authorized; installation verification follows in checkpoint 039.


0.30.2 deployment completed after the owner's request. CI artifact checksum and all 90 installed files match; four saved stores were unchanged through installation and a rollback backup was retained. One restart reached RUNNING. The native category catalog and matching versioned module loaded; a separate authenticated tab opened the saved draft, showed grouped counts and attention filtering, and revealed collapsed configured rooms when the filter was cleared. No settings or draft were saved by verification. Subsequent household saves during acceptance were retained; execution and rehearsal records match preflight with no control run. See checkpoint 039 for CI links and the distinction between installation preservation and subsequent edits.
