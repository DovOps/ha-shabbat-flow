# Checkpoint 038 — common areas stay visible in weekly planning

Version 0.30.0 adds lighting inclusion choices beside house use, explicit missing-time guidance and a room-setup link that preserves the draft. Applying one room's saved lighting updates its rules without recreating weekly meals, bedroom times or A/C choices. Leave unchanged suppresses that physical lighting load across normal rules, activity windows and final shutdown. Preview restores direct Save, PDF/Print, browser Print and export controls.

Initial checkpoint: implemented, tested and packaged; installation was pending. The subsequent authorized deployment is recorded below. No household settings, saved draft, active tab, arming state or device was modified. See Feature 028 verification for requirement-level evidence and limitations.

Verification: 110 core tests and 93 web tests passed; fictional English/Hebrew browser flow and RTL passed. 287 HA integration tests passed on each of HA 2026.8.2 and 2026.11.2. Bilingual documentation build/check passed: 278 pages and 16,674 project-relative links/assets. Generated-asset parity, archive construction and repository hygiene passed.

Release archive: `shabbat-flow-0.30.0.zip`, SHA-256 `7b2a8c314f2b864509834ae3c648f8a88763e453afa085962bb0190ae793f2f2`.


## Authorized deployment — 2026-12-08

The owner requested deployment after reviewing the implemented checkpoint. Application commit `204e2024c94d09381bc2f36458f11f8f997780aa` passed [application CI](https://github.com/DovOps/ha-shabbat-flow/actions/runs/48072840535) and [bilingual website publication](https://github.com/DovOps/ha-shabbat-flow/actions/runs/48072840539). The downloaded CI archive matches the SHA-256 above.

All 90 installed files match the archive. A component and saved-store rollback backup was created on the host, and all four saved stores remained byte-identical through installation. Preflight found no control run and all rehearsals completed. One authorized Home Assistant restart loaded the new API and frontend. HA reported RUNNING; household, execution and rehearsal records match the preflight and no control run exists. The served common-area module matches the release bytes. No household settings or devices were changed.

Live browser acceptance: the versioned 0.30.0 panel reopened the existing saved plan. Common-area controls include untimed mapped areas and distinguish main/night timing; Preview displays Save draft, Export PDF / Print, Browser print and Export plan & preview above the graphical schedule. Verification used a separate tab without saving or applying settings. No device or arming action was performed.
