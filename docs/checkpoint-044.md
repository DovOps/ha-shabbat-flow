# Checkpoint 044 — Responsive loading and Phase 2 UX

Local candidate 0.34.0, 2026-12-09. No production installation or live armed-state change.

House setup previously left translated labels blank until sequential household/calendar requests finished. It now supplies static first-paint labels, accessible loading/retry feedback, concurrent independent reads, and a usable room editor before calendar completion. Foreground/poll requests coalesce and leave dirty edits intact. The authenticated bridge retries connection establishment without replaying API writes. Planner icons reuse one inventory read and no longer block initial rendering on serial hashes.

The default panel now opens a period-first landing page with upcoming dates, preparation, the browser draft, independently loaded saved control and room readiness. House setup is a distinct searchable room overview with direct editing and grouped controls. Stable navigation retains room/run/report deep links. Daily planning precedes explicitly whole-period common lighting and climate. Settings separates defaults, armed reminders, observation alerts and connection health; reports foreground differences and unknown evidence before optional classifications.

Specs, plan, tasks, requirements status and roadmap are updated in Feature 032. Scheduling algorithms, frozen-run schemas, activation and reminder semantics are unchanged. The working tree's existing Phase 1 implementation was preserved.

Validation: 110 core tests, 111 web tests, 306 HA tests on each of HA 2026.8.2 and 2026.11.2; hygiene, whitespace and generated-package checks pass. Fictional desktop/EN/HE/mobile walkthroughs and controlled loading checks are detailed in [Feature 032 verification](../specs/032-phase-two-ux/verification.md). The final narrow landing-page recheck was interrupted by browser tooling, and real phone resume timing remains pending.

Artifact: `dist/shabbat-flow-0.34.0.zip` (108 files), SHA-256 `0faaf9f6b21fcee5917a88cf767083e1250796327d14ebb913ae9214fd8c8305`.

Production remains on the deployed and previously verified Phase 1 package. No live access, install, restart, notification, device action, commit or push occurred in this checkpoint. Future rollout must compare the existing armed schedule and saved stores before and after installation.
