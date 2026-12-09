# Verification — 0.32.0

## Automated evidence
- 110 core tests and 99 browser-module tests pass.
- 302 HA integration tests pass on each supported version: 2026.8.2 and 2026.11.2.
- AP-FR-001 / AP-NFR-001: `test_armed_plan.py` compares exact frozen event identity despite changed drafts, rejects unauthorized and missing/invalid IDs, and asserts unchanged executor storage and zero device calls during projection/PDF generation.
- AP-FR-002: projection and web tests cover conditional windows, explicit Off, suppressed starts, frozen targets, ledger outcomes, unknown initial state, no invented final Off, filtering and identical EN/HE semantics.
- AP-FR-003: private Hebrew PDF generation, successful download and stale rejection after disarm/deletion; actual exported PDFs rendered to PNG and every page inspected in both languages. Saved copies identify their snapshot/status; future state changes cannot update an already downloaded file.
- AP-FR-004 / AR-FR-006: reminder payload tests assert exact-run app/SMS links; HA panel tests validate IDs and route changes. Page refresh test verifies disarm display and clears old content/disables export after a failed status read.
- AP-FR-005: deferred policy recorded in roadmap; Friday scheduling semantics unchanged.

## Visual/manual evidence
The actual web page was exercised through a loopback fictional API with no actuator routes. English/Hebrew desktop layouts, 390px phone width, room and category filtering, language changes and keyboard focus between export/print controls passed. No horizontal overflow at desktop or phone widths; Hebrew labels remain RTL with LTR time axes. Full mobile page inspected. This is not a Companion App or live integration check.

A separately authorized read-only household export produced private self-contained HTML and ten-page PDFs in each language outside the repository. All pages were inspected for clipping, row/heading breaks, glyphs, chronology, time axes and footers. Before/after execution exports matched exactly: no armed-state, event, revision or ledger changes. Browser automation could not open the private local HTML file because file URLs are prohibited; it is delivered as a local file, not hosted publicly. Fictional HTTP app checks above are separate from that private artifact.

Repository hygiene, generated asset/package checks and whitespace checks pass. Both documentation locales build and their links/assets pass checking. No new dependency, restart, production installation, recipient change, notification submission or device command was performed. Live app access, reminder delivery and deployment remain pending.

## Authorized production rollout
The owner authorized 0.32.0 installation/restart while preserving the existing armed schedule. Application and website CI passed for commit `0731ff9`. The downloaded archive matched the recorded SHA-256; all 97 installed files matched. A rollback component and all five saved stores were backed up; saved-store bytes were unchanged during installation.

After one restart, HA reported RUNNING. Execution listing and every full execution export matched the before-update captures exactly, including armed status, revision, frozen events and ledger. Household settings, rehearsal data, notification settings and notification history were unchanged. The live visual API returned the same event identities and status; the served page module matched the release.

An authenticated browser opened the exact-run panel link, displayed the full timeline, filtered the entry area and returned to all rooms. Live PDF generation completed, offered Download/Open, and the downloaded response was verified as PDF. The full view was left open for the owner. No activation, disarm, actuator command, recipient save or test notification was performed. Real phone delivery of the configured Friday links remains a due-time validation item.
