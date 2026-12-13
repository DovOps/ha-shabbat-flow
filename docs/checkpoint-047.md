# Checkpoint 047 — Phase 3 deployment and armed-plan preservation

2026-12-09. Owner explicitly authorized deployment of Phase 3 and verification that the existing armed schedule remains unchanged.

## Upgrade verification
Installed the exact tested 0.35.0 archive, SHA-256 `22687f624ae8b2fdf4a4b6c39dfeaf5e98693a31018d5c0b198b7e57f4188eff`. Verified an on-host rollback backup of the previous 0.34.0 component and five saved stores before installation. All 111 package files match after installation; store bytes were unchanged. One restart was requested. Its HTTP response was interrupted during shutdown, so no duplicate restart was sent. HA subsequently progressed through startup to RUNNING on 2026.8.2.

ShabbatFlow is loaded with no execution storage error. Thirteen served versioned frontend assets match the tested package, including replacement UI, planner, frozen view, transport and panel. The read-only replacement-source API returns the exact existing armed source. All 111 installed files are verified after startup. Local core/web suites were rerun: 110 and 115 passed. The archive is identical to the build tested with 347 HA tests on each supported version. Repository hygiene, generated parity and diff checks pass.

## Armed-schedule verification
The complete execution listing and full exported runs match the private pre-upgrade baseline exactly. The existing armed plan retains all 88 actions: dates/times, event IDs, actions, mappings, selected/excluded devices, status and approval identity are unchanged. Raw execution authority, frozen bundle and sealed fields also match. Frozen visual coverage remains unchanged. No replacement operation or new receipt was created.

Household configuration, rehearsal data, notification settings and notification history remain preserved. Five saved stores are byte-identical to the verified backup after startup. No arm/disarm, replacement, device test, notification, commit or push was requested. Private baseline and rollback locations remain outside this reusable repository.

## Remaining acceptance
Upgrade and armed-plan preservation are verified. Browser/real-phone UX acceptance remains with the owner; reload the HA page to obtain the versioned frontend. The new Make changes journey is available from the exact armed schedule, but deployment did not invoke it or replace the existing plan.
