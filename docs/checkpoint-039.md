# Checkpoint 039 — grouped common-area review

Version 0.30.1 groups weekly lighting into Bathrooms, Hallways and Common areas. Each group shows its total and attention count. The initial attention filter shows incomplete setup and missing timing, including partially configured main/night lights; intentionally unchanged lighting is not flagged. Other groups and configured room details collapse. Clearing the filter reveals every area, and presentation choices persist through draft edits without changing schedule inclusion.

CA-FR-005 is implemented and locally tested: 110 core, 94 web and 288 native HA cases on each supported version. Fictional English/Hebrew browser checks passed for keyboard filtering, disclosure state and RTL. No new dependencies or compiler behavior. This checkpoint is packaged and not installed; HA remains on 0.30.0. Nothing was armed, restarted or actuated.

Generated-asset parity, repository hygiene and bilingual documentation passed (278 pages / 16,674 relative links and assets). Package `shabbat-flow-0.30.1.zip` SHA-256: `68079687a6f4c106300432919a4bb072ce65b6e0509d667f84922524f2a1e1a0`.


## Combined 0.30.2 release — authorized

The owner requested hallway nightlight defaults and deployment with the grouped review. CA-FR-006 defaults a hallway with selected nightlights and no explicit lighting policy to candle lighting through sunrise while home. It neither assigns lights nor adds main-light commands. Explicit phase choices (including None), whole-home lighting and bathroom-night policies retain precedence. Existing saved drafts and armed schedules remain frozen; a new plan or explicit per-room lighting refresh acquires the default. No household migration or device command is performed by installation.

Local verification and final rollout evidence follow. 0.30.1 was packaged but never installed; this combined update supersedes it.

Verification for 0.30.2: 110 core, 95 web and 289 HA tests on each supported version pass. Both documentation locales build and pass 278-page / 16,674-link checks; generated assets and hygiene pass. Archive SHA-256: `7a7029a86845f561536972720d6cd1b223eb8e2493a27151e13b0be90e90a547`.


## Installation — 2026-12-08

Implementation commit `3dbfe0a13408033130bad777400caddb2aa0878a` passed [application CI](https://github.com/DovOps/ha-shabbat-flow/actions/runs/48088628430) and [bilingual website publication](https://github.com/DovOps/ha-shabbat-flow/actions/runs/48088628344). The downloaded CI archive matches the recorded SHA-256. All 90 installed files match the package. A previous-component and four-store rollback backup was created; all four stores were byte-identical through installation. Preflight found no control runs and only completed rehearsals. One authorized restart completed; Home Assistant reported RUNNING. The served versioned module matches the release bytes and no control run exists.

Live browser acceptance: the existing saved plan opens with Bathrooms, Hallways and Common areas counts; the attention filter hides configured room details and clearing it restores compact rows. Partial main/night timing is identified without altering inclusion. Verification used a separate tab and only presentation controls; no draft save, settings application, rehearsal or arming occurred.

Saved-data verification is scoped to the installation window: all four files were unchanged when replacement finished. During live acceptance, subsequent household saves advanced its revision and changed room-lighting choices; the deployment did not write or restore those settings. Execution and rehearsal records remain equal to the preflight, with no armed run.
