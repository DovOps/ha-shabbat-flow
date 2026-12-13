# Implementation acceptance and traceability

Local acceptance is verified with fictional fixtures. The subsequent owner-authorized rollout passed exact armed-export, raw frozen data, installed-file and saved-store comparisons. Real-phone acceptance remains pending.

| Requirements | Evidence | Result |
| --- | --- | --- |
| RP-FR-001/003: exact-source independent draft and non-actuating navigation | `test_noop_and_exact_source_read_do_not_write`; web inclusion/navigation/storage tests; English/Hebrew edit/discard walkthrough | Verified locally |
| RP-FR-002/005: eligibility, freshness, exact calendar and no-op | `test_replacement_blocks_changed_or_started_source`; `test_fresh_clock_after_each_await_and_before_file_swap`; `test_rechecks_scope_mapping_observer_and_shutdown`; climate mode regression | Verified locally |
| RP-FR-004/006: explicit scope, event/material-policy comparison and confirmation | `test_excluded_device_is_never_automatically_added_and_removal_is_reviewed`; thermal-contract review; web stale-edit prevention; real before/after review and explicit confirmation | Verified locally |
| RP-FR-007/008: atomic authority, overlap and races | Atomic history/idempotency case; competing and duplicate queue cases; shared outdoor scope; authority-write faults; cancelled-write case; no device calls during replacement | Verified locally |
| RP-FR-009: durable outcomes and uncertainty | Unknown-result API test; before/after-file-swap/permanent-failure cases; same-ID replay; lost-response/reload web tests; receipts preserved | Verified locally; absent-request cancellation intentionally deferred |
| RP-FR-010: observer staging and recovery | Observer fault matrix at prepare/effect boundaries before and after persistence; restart-equivalent reload; pending successor cannot dispatch until effect recovery | Verified locally |
| RP-FR-011: reminder continuity | Legacy claimed-slot deduplication; pending delivery retargets the copy without rewriting claim/key; no immediate alert; existing recipient/settings regression suite | Verified locally; Activity is best-effort |
| RP-FR-012: receipt and history | Frozen original comparison; EN/HE PDF text/content test; actual receipt/reload and current/history links | Verified locally |
| RP-NFR-001/004: preserved scheduling and upgrade data | 110 core and both complete HA suites; byte-preserving legacy store load; generated source parity | Verified locally and by authorized live upgrade comparison |
| RP-NFR-002: bilingual/mobile/keyboard | Translation parity, actual EN/HE journeys, 320px comparison/receipt, 390px selection, native Enter and heading focus | Verified locally; native screen reader/real phone pending |
| RP-NFR-003: authentication and bounds | Administrator API test, source schemas, 100-character operation ID test, bounded 20-run/200-receipt storage, repository hygiene | Implemented and locally verified; exhaustive hostile-payload testing not claimed |

The complete commands, counts, package checksum, browser observations and practical limits are in [verification.md](verification.md). Deployment was subsequently authorized and completed with the exact before/after comparison; the owner’s current plan was not replaced.

Incremental 0.35.1: RP-FR-013/014 and RP-NFR-005 pass local 38-device EN/HE responsive/keyboard checks and existing exact-run/Disarm regressions. All backend code is byte-identical to deployed 0.35.0 except version constants. Patch deployment and a new live comparison have not been performed.
