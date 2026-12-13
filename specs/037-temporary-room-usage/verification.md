# Verification — 2026-12-13

Local implementation only. No commit, push, production HA access, deployment, notification, real plan arming, automation modification or device actuation. The existing dirty working tree was preserved. All fixtures and screenshots are fictional.

## Automated checks

- `PYTHONPATH=src python3 -m unittest discover -s tests -v`: 137 passed.
- `node --test tests/web.test.mjs`: 130 passed.
- Home Assistant 2026.11.2 and 2026.8.2: 422 passed on each runtime (5 existing dependency deprecation warnings each). Uses the existing isolated Python 3.14 environments and accepted test dependencies.
- `python3 scripts/check_repository.py`, `python3 scripts/build_ha.py --check`, `git diff --check`: passed. Generated HA engine/frontend assets match their sources. No release version or production package was promoted.

The original no-assignment baseline passed 113 core tests. Existing flexible scheduling, common-area participation, thermal/shared-outdoor governance, immutable execution reload and replacement tests remain in the full suites. Tests with HA service registries use synthetic in-process devices only.

## Requirement-to-evidence trace

| Requirement / acceptance | Evidence |
| --- | --- |
| TU-FR-001, criteria 2/11/12/14 | `tests/test_temporary_usage.py`: overnight, multiple rooms, adjacency, overlap rejection/order, multiday, repeated DST hour with distinct offsets, invalid offsets and malformed input. |
| TU-NFR-001, criterion 1 | Absent and empty extension compare the full previous result/digest; removal restores it. Label-independent old compiler path preserved. Functional room/device mappings participate in new assignment digests. |
| TU-FR-002, criteria 3–6/9/13/15 | Off at entry, deferred 08:00 On at 09:00, known-Off and unknown restoration, ordinary point commands, preserved night lighting, category independence, shared aliases/dependencies, external handoffs and exclusions including flex overrides. |
| TU-FR-003, criteria 7/8/10 | Configured sleep lead; destination heat/thermal bands/dwell unchanged; sleeping source validation; ordinary/unchanged/none independently selected; shared demand retained; final thermal boundary; incompatible controller changes rejected. Existing climate/HA governance suites remain green. |
| TU-FR-004, criteria 10/19 | Flexible activity crossing the sleep interval; physical demand merging; stable assignment/restore reasons; reconciliation metadata; same effective events used by preview and approval. |
| TU-FR-005, criterion 20 | `tests/web.test.mjs`: language parity, defaults, immutable edits, stale asynchronous save guard. Actual Chrome contextual entry, Customize via Enter, tab from Edit to Remove, EN/HE phone width 390px, RTL and no horizontal overflow. |
| TU-FR-006, criteria 16/17 | JSON/saved-draft round trips, discard exported preview, edit/remove, no copy-day propagation, actual browser Save draft and Load saved draft. New household workspace omits assignments. |
| TU-FR-006, criteria 18/19 | `tests/ha/test_temporary_usage.py`: exact preview/approval event identity, frozen source unaffected by draft edits, sealed metadata/store reload, frozen projection nonmutation, same-period replacement preserving old sealed content, EN/HE preview/frozen PDF generation. |
| TU-NFR-002 | Required core/web/hygiene/generated checks, both HA runtimes, rendered screenshot and PDF review. Deployment and physical acceptance remain separate. |

## Rendered review

Used `PYTHONPATH=src python3 scripts/temporary_usage_gallery.py` on loopback only. No actuator adapter is exposed. The dated sample covers a fictional three-day observance; its overnight example is Thu 22:30–Fri 09:00. The same compiler supports Friday–Saturday and cross-segment windows.

Verified ordinary-plan compact entry, contextual Family room action, inherited editable times, saved summary, edit/cancel/remove, save/load, independent Customize controls, preview reconciliation and frozen read-only summary. English/Hebrew phone editors measured `scrollWidth == innerWidth == 390`. Native date fields retain explicit LTR rendering in Hebrew. Keyboard Enter opens the editor/disclosure and Tab advances from Edit to Remove. Browser viewport overrides were reset.

Screenshots are in [the fictional evidence directory](../../docs/temporary-usage-screenshots/): before/after English desktop, Hebrew desktop, English/Hebrew mobile editor, Hebrew removal, preview and frozen view. These show the existing gallery's fallback common-area catalog notice; it is not a live-house error. Browser Save persists data; ordinary page reload retains the pre-existing product behavior of loading the session workspace until Load saved draft or the saved-draft route is used.

Generated and rendered every page of four local sample PDFs: English/Hebrew preview and frozen-plan projection. Verified room/interval/policy text, source timing, reconciled actions, RTL, readable repeated table headers and pagination. Removed an unnecessary forced break for the added frozen summary. Reproducible outputs are local ignored artifacts under `dist/temporary-usage-pdf/`, not household reports or deployed artifacts.

## Limits and remaining acceptance

- Only the sleeping profile is shipped. Independent fans retain their existing activity editor; there is no new fan profile or preset-management workflow.
- Sleeping comfort inherits enabled configured sleeping timing and the destination physical zone's dated control policy. It does not copy another room's temperatures or introduce a per-window mode/controller switch. Unsupported fixed-temperature legacy profiles, thermal relinquishment and incompatible policy transitions report a localized validation error.
- Shared/protected/external-release lighting requires reviewed ownership or an ordinary/preserved-light choice. The feature cannot guarantee darkness against external automation or manual operation.
- Missing/ambiguous sleeping configuration needs an explicit source/behavior choice. No invented policy or automatic enrollment.
- Browser-local drafts remain browser-local; this does not add cross-device storage or a new file-import screen. The existing draft parser accepts exported plan envelopes, discards their cached preview and revalidates the dated source.
- Native phone/WebView and physical HVAC/light acceptance, deployment and live validation remain pending and require separate authorization.

## Subsequent authorized rollout
Feature 037 shipped in the verified 0.39.0 package alongside Feature 038. See ../038-lighting-review/verification.md for backup, runtime and exact saved-plan preservation evidence. Phone/device acceptance remains pending.
