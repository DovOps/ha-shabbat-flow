# Local verification — 0.33.0 candidate, 2026-12-09

## Scope and preservation
No production connection, install, restart, device call, notification, arming/disarming, commit or push was performed. The local gallery uses fictional fixtures and rejects control operations. Compiler, schedule, executor, generated engine and activation payload semantics are unchanged. Additive API presentation fields derive only from frozen saved bundles; tests verify that caller mutations, rendering and name enrichment cannot mutate the stored run or its events.

## Automated checks
- `PYTHONPATH=src python3 -m unittest discover -s tests -v`: 110 passed.
- `node --test tests/web.test.mjs`: 106 passed.
- HA 2026.11.2 / hdate 1.2.2: 306 passed.
- HA 2026.8.2 / hdate 1.2.1: 306 passed.
- Each HA run reports five upstream asyncio/backoff deprecation warnings, no failures.
- `python3 scripts/build_ha.py --check --zip`: source/generated parity and package construction pass.
- `python3 scripts/check_repository.py` and `git diff --check`: pass.

## Requirement evidence
| Requirement | Evidence |
|---|---|
| UX-FR-001 | All household steps keep saved status present; browser Preview check caught and removed a legacy hiding rule. Status polls execution independently of observation; stale errors retain an explicit warning. |
| UX-FR-002 | Preview coverage deduplicates physical controls, uses readiness reasons, and leaves events unchanged. HA tests verify frozen coverage, excluded controls, defensive copies and zero device calls. |
| UX-FR-003 | Web test loads only the requested run with a getBundle function that throws if accessed; explicit Disarm sends the selected ID/revision. Missing run never falls back. Direct page inspected in EN/HE. |
| UX-FR-004 | Tests cover legacy saves, stale/corrupt metadata, edits, failed writes and dirty-only native unload protection. Save timestamp is separate from the bundle. Storage events and bfcache return refresh indicators. |
| UX-FR-005 | Browser language switch stays in Preview; rehearsal Room B, transition mode and remembered policy survive HE→EN. Frozen-view room filter survives EN→HE. Tests cover scope retention and rejection of late catalogs/readiness. Day/filter state stays in its existing persistent UI variables. |
| UX-FR-006 | Browser/tests verify helper follows preserve vs remembered, while transition and preserve remain initial defaults. No supervised apply performed. |
| UX-FR-007 | Duplicate workflow guidance reduced; preview PDF prominent, print/JSON secondary with explicit draft scope. Existing print/PDF mechanics unchanged. |
| UX-FR-008 | Failed readiness ends Working, displays localized error/retry, never sends activate, and obsolete failures cannot repaint a newer view. |
| UX-FR-009 | Frozen friendly-name listing tested for defensive copies; preview and management display names with ID fallback. |
| UX-NFR-001–002 | Core/HA regressions, unchanged compiler/executor diff, bilingual key parity, native keyboard controls and 390px RTL checks. |

## Browser verification
Fictional local gallery: saved draft timestamp; draft B beside armed A in Plan/Preview/tests; coverage independent from executable timeline; direct management and frozen-view links carry exact ID and language. English and Hebrew inspected, including 390×844 mobile viewport with document width equal to viewport (no horizontal page overflow). Hebrew run controls are keyboard reachable. Frozen room selection survives localization. Viewport override was reset afterward.

## Limits and rollout
- Implementation is local and uncommitted. 0.32.1 remains the previously documented live installation; it was not queried in this task.
- Browser-native unload warnings are regression-tested at the event handler. The automation did not expose a confirmation dialog; actual browser/mobile warning presentation needs manual acceptance. Draft replacement/reset also uses an explicit confirmation when dirty.
- Exact-run operation with no browser draft is covered by an isolated test. The browser inspection used a fictional local draft on the same origin.
- Live HA iframe navigation, actual mobile saved-file delivery and physical household timing acceptance remain pending. Existing PDF tests pass; the PDF layout was not redesigned.
- Historical omission reasons were never stored; frozen coverage says so rather than inventing reasons. It covers the saved configuration, not later HA inventory.
- Phase 2/3 redesign, replacement transactions, shared drafts and new reminders remain deferred.

## Completed owner-authorized deployment
The owner subsequently authorized deployment while preserving the existing armed plan. Version 0.33.0 was installed from the locally tested archive (not a new CI release); no additional code changes or dependencies were introduced for rollout.

- Archive SHA-256: `ff70cefece1786e798b278bd477df2293547792a0cfc801ff942122dd9812ca9`.
- Previous component and all five integration stores backed up privately on the HA host. All five store files remained byte-identical through installation.
- All 100 package files verified byte-for-byte on the host. Python parsed successfully; unchanged runtime/engine modules and unchanged dependency requirements checked before replacement.
- One restart requested. The websocket closed during restart; the restart was not sent again. HA progressed through startup to RUNNING on 2026.8.2.
- Versioned 0.33.0 frontend assets match the package. Shabbat Flow's config entry is loaded.
- Every full execution API export exactly matches the pre-upgrade capture, including armed status, revision, schedule, mapping, contracts and ledger. A separate on-host comparison verifies the frozen bundle and sealed fields against the rollback backup.
- Household settings, rehearsal data and notification settings/history match the preflight capture.
- Live authenticated iframe checks: frozen room coverage, exact-run Manage and return links, friendly labels, and paired saved-draft/armed status all work. No draft edits/saves or control buttons were used.

Private preflight and verification captures remain outside the reusable repository. No run was armed, disarmed, replaced or edited; no device-setting change or notification test was performed. No commit/push. The earlier local-only/live-navigation limitations above are superseded by this rollout; physical timing acceptance and mobile/native warning/file-delivery checks remain pending.
