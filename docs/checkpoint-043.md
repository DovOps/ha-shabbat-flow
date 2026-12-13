# Checkpoint 043 — Phase 1 UX clarity and preserved armed schedule

Version 0.33.0 implements the approved first UX phase: persistent draft versus saved control status, configured-room coverage, exact-run management independent of browser drafts, local save feedback, bilingual context preservation, accurate rehearsal help, clearer exports and recoverable readiness errors. Scheduling, eligibility, command dispatch and frozen execution semantics are unchanged.

Local verification: 110 core tests, 106 web tests, and 306 integration tests on each supported HA version pass. Generated-asset parity, package construction, repository hygiene and diff checks pass. English/Hebrew fictional browser checks cover narrow layouts, keyboard access, preserved scope and filters.

The owner subsequently authorized installation and the required restart, explicitly preserving the existing armed plan. The locally built tested package has SHA-256 `ff70cefece1786e798b278bd477df2293547792a0cfc801ff942122dd9812ca9`. The previous component and all five integration stores have an on-host rollback backup. All 100 installed files match, and the five stores remained byte-identical during installation.

After one restart, Home Assistant reached RUNNING with the Shabbat Flow config entry loaded. The served 0.33.0 assets match the package. All saved execution exports match their preflight captures exactly. A separate on-host comparison confirms the frozen bundle, sealed fields, schedule, mapping, status, revision and ledger match the backup. Household settings, rehearsal data and notification settings/history are unchanged.

Live read-only browser verification confirms paired saved-draft/armed status, frozen room coverage, friendly device labels and exact-run management/return links inside the authenticated HA panel. No draft was saved, schedule armed/disarmed/replaced, device setting changed, or notification test sent. Physical timing acceptance and mobile-specific warning/file-delivery checks remain owner-run. Phase 2/3 are deferred. No commit or push was performed in this rollout.
