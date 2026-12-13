# Feature 032 — Responsive loading and Phase 2 weekly preparation

## Intent and scope
The owner reports blank labels during initial load and after returning to the app, and requests Phase 2 so the landing page and House setup follow the approved journey mockups. Implement and test locally. The previous deployment authorization covered Phase 1 only; no production install, household write, device action, arming/disarming or notification is part of this implementation.

## Clarification decisions
- Keep the recognizable visual identity and use native HTML/CSS/JavaScript; no dependency or copied third-party design.
- “This Shabbat” is a new period-first landing page. House setup becomes a distinct configuration destination. Holiday/multi-day dates use the supplied calendar, without assuming every period is Shabbat.
- Implement the presentation parts of UX-04/06/07/08/14/15/16/18: stable navigation, weekly task order/scope, type-specific room grouping, climate context, exception-first reports and grouped Settings/notifications.
- The prototype's changed rehearsal default requires separate review; preserve transition/preserve defaults, all confirmation rules and every scheduling rule.
- Never automatically copy, replace or re-arm an existing schedule. Show exact-run links independently from the browser draft.

## Requirements
- P2-FR-001: On first paint, navigation and visible controls have meaningful labels. Display localized loading state with accessible busy status; controls that need data are unavailable until ready. Failures expose Retry and retain any loaded content. No fake percentage/progress claims.
- P2-FR-002: Fetch independent initialization data concurrently; render house setup when inventory/catalog are ready without waiting for calendar/advice/observation. Coalesce in-flight focus/poll refreshes; skip hidden tabs and throttle foreground refresh. Keep dirty edits, room, filters and focus. Optional icons cannot block a usable planner.
- P2-FR-003: The authenticated bridge retries a missed initial handshake. Reconnection never replays mutations or exposes tokens; stale replies cannot complete unrelated requests. Ordinary HA state updates never recreate the iframe.
- P2-FR-004: Landing shows upcoming dates/anchors, a clear Prepare/Continue action, separate saved-draft and armed status, next action, configured-room readiness and contextual House setup/climate links. Missing calendar/status is unknown/unavailable, never falsely “no armed plan.” Preserve old deep links.
- P2-FR-005: Stable navigation exposes This period, Armed plans, House setup, Reports and Settings; studies/help remain reachable. Active destinations are clear in both languages.
- P2-FR-006: House setup foregrounds a searchable/filterable room overview. Choose rooms, edit an individual room and review setup remain directly accessible; no mandatory wizard. Show room-specific Lighting, A/C, Fans and shared-room settings; advanced labels/global options are disclosed separately. Never clear hidden field values or change existing presets/defaults when reorganizing controls.
- P2-FR-007: Weekly planning begins with daily home/meals/room choices; common lighting and climate controls are explicitly labeled as whole-period scope. Provide section navigation, a compact climate summary and retained advanced access. No event/inclusion/default changes.
- P2-FR-008: Reports lead with observed differences and unknown data, with detailed metrics/evidence still accessible. Feedback emphasizes worked/differed/next change; classifications remain optional disclosures without changing the stored schema or defaults. State agreement is not proof of command delivery or comfort.
- P2-FR-009: Settings groups planning, climate, notifications and connection health. Distinguish armed Friday reminders from observation/lifecycle alerts; show current eligibility/timing accurately, without inventing a next-due time or adding reminders.
- P2-NFR-001: Compiler, execution engine, activation request contracts, frozen run data and household settings schema remain unchanged. Rendering/reopening/refreshing never saves setup or alters armed state.
- P2-NFR-002: EN/HE parity, RTL, keyboard access, mobile layouts and reduced-motion support. No new runtime dependency.

## Acceptance and measurement
1. Delayed catalog/API and failed handshake: first paint has labels/loading; inventory-ready house renders while calendar remains pending; failed reads offer recovery.
2. Burst of focus/visibility/poll events: at most one in-flight refresh per source; no mutation, duplicate save or loss of dirty edits. A timed-out write is never automatically retried.
3. Ordinary week and multi-day holiday: landing offers the correct dated period and retains active A while draft B is edited. Empty/no-draft and missing-calendar cases have clear next actions.
4. Bedroom, hallway, bathroom and common room: controls remain reachable, irrelevant explanatory text is reduced, configured policy and emitted actions stay identical without edits.
5. Hosting, meal away, nap, intentional hallway omission and shared climate cases retain existing semantic regression results after the new layout.
6. Exception-first report and grouped notification forms use existing data/payloads; read-only navigation sends no writes.

Measure request count/order in controlled delayed fixtures and visible initial/foreground states. Report synthetic test evidence separately from live performance; do not claim a measured household speedup without measuring it.

## Acceptance status
Requirements are implemented and locally verified in the candidate; see `verification.md` for traceability. Readiness and state calculations use supplied data only. Report totals are labeled device-minutes, because time is summed across devices. Static text is readable before initialization; language-dependent editing is enabled once its handlers/catalog are ready. Live performance claims and production preservation verification require a separately authorized rollout.

## Subsequent rollout authorization — 2026-12-09
The owner explicitly authorized deployment of Phase 2 to Home Assistant with preservation of the existing armed schedule and before/after verification. Capture private baselines and rollback backup, install the tested package, restart once, verify installed/served version and exact armed export/frozen fields, and retain household/rehearsal/notification settings. This does not authorize arming, replacing, disarming, device tests or changing notification preferences. The owner will test loading/resume on their phone.
