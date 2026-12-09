# Checkpoint 041 — Readable armed plan

## Scope
Version 0.32.0 adds an authenticated view of the exact frozen execution run: room timelines, chronological actions, room/category filters, current execution status, browser print and a full-plan PDF. Temperature-triggered A/C is shown as an allowed control window with its saved direction and thresholds. Initial state is not invented; missing final Off commands are identified. House execution status and run cards link directly to the view.

Friday armed reminders now include exact-run links through the existing authenticated HA panel, with a configured secure external URL for SMS. Reminder scheduling, opt-in recipients and executor behavior are unchanged. Weekday and multi-day holiday reminder policy is recorded as deferred roadmap work.

## Verification
110 core, 99 web and 302 integration tests per supported HA version pass. Tests verify frozen-source parity, authentication, no actuation/storage mutation, stale PDF rejection, disarm/read-failure display, bilingual rendering and deep links. English/Hebrew PDFs were rendered and every page inspected. Fictional browser checks pass at desktop and 390px widths with filtering, RTL and keyboard navigation. Both documentation locales and package/repository checks pass.

Package SHA-256: `3e60879f6b40a195008e5b043c9f68347416cdc1b2d6931be278fd85a6935f0e`.

## Rollout boundary
Private real-plan HTML/PDF exports remain outside the reusable repository. A read-only before/after comparison verified the current armed execution export is unchanged. This checkpoint does not install or restart HA; 0.31.0 remains the deployed version. Live authenticated view/Companion App access and real configured reminder delivery await separately authorized rollout and due-time validation. No device command, schedule activation/cancellation or notification was sent.

## Completed owner-authorized rollout
The owner subsequently authorized deployment and restart with the armed schedule preserved. Both workflows passed for `0731ff9`; all 97 installed files match the verified archive. The previous component and all five saved stores have a rollback backup, with saved-store bytes unchanged through installation. HA reached RUNNING after one restart.

The execution listing and full exports match their pre-update captures exactly, including armed status, revision, event list and ledger. Household settings, rehearsal data, notification settings and notification history were retained. The live exact-run link, timeline, room filtering, server PDF generation and PDF download passed verification. The full view was left open for the owner. No schedule was armed, disarmed or modified; no device command or notification was sent. Real Companion App/SMS delivery remains pending its configured due time.
