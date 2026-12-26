# Feature 017 — permanent room fan assignments

The original mapping and overnight controls have prior deployment evidence. The bedroom nap extension passed local tests and separate private development checks. Physical verification remains open. Owner fan selections remain explicit.

## Functional requirements
- **FAN-FR-001**: Room setup provides an optional Fans role separate from lights and HVAC. Accept native fan entities and switch-controlled fans; no automatic selection or inferred ownership. Rooms without fans require no configuration.
- **FAN-FR-002**: Offer an optional configurable HA Fans label binding, matching entity or device labels within the selected room. Existing selections remain visible even after label/area changes. Show-all-room and all-areas overrides remain available. No special label is mandatory.
- **FAN-FR-003**: Persist fan assignments with household settings and copy them to new dated planner snapshots with semantic fan metadata. Existing saved plans do not change silently. Assignment alone creates no operating window; users can select dated sleep commands or observation windows in Activities, fans and comfort.
- **FAN-FR-004**: Show fan names and HA icons in room summaries. Support rooms with only fan assignments. Retain duplicate-role/room, missing/disabled entity and changed-binding checks. Fans cannot stand in for required bathroom lights.
- **FAN-FR-005**: Optional activity fan windows remain preview/observation-only, independent of HVAC mode, speed and temperature; do not modify speed, oscillation or devices. Existing runtime/resume qualification requirements still apply.

## Nonfunctional requirements
- **FAN-NFR-001**: Migrate old saved rooms to empty fan arrays without selecting devices or mutating old drafts. Accept legacy payloads and label bindings; reject unknown roles and invalid domains.
- **FAN-NFR-002**: English/Hebrew labels, guidance, icons and directional layout match the existing wizard. No household names or exceptions in reusable source.
- **FAN-NFR-003**: Regression-test migration, filtering, exclusive ownership and snapshot propagation; retain deterministic planning and no-device-control behavior. No new dependencies.

## Acceptance
Save an explicitly selected native fan or fan switch in a bedroom, reload setup, create a new plan and select that fan in an independent activity window. A room with no fan stays unchanged. A label filter may narrow candidates but never changes stored assignments.

## Dated overnight fan selection

- **FAN-FR-006** — For a planner-managed sleeping interval offer each assigned binary room fan independently. Without a saved default, start at unchanged. An On choice requests On at the room start and Off at the room end, using the usual shared-demand and period-end rules. Changing A/C, its lead or its overnight cutoff has no effect. An overnight choice applies only to that night. Keep activity, speed and climate commands separate.
- **FAN-FR-007** — Validate the dated selection against planner-owned, uniquely mapped fans of the same room, home availability and conflicting explicit overrides. Preserve draft selections on profile changes within the room and explicit day copies. Clear on removal or transfer to existing control. Show the fan and times before approval and on visual review. Keep FAN-FR-005 for optional activity windows. New sleep commands require the ordinary device review and explicit approval.
- **FAN-NFR-004** — No implicit changes to prior plans, settings, schedules or device state. Provide English and Hebrew controls.
- Acceptance F6 — With A/C absent or disabled, enable one of two fans and verify the exact On/Off events, matching display and unchanged other commands. Reset to the unchanged room default to recover the original plan.
- Acceptance F7 — Reject a light, another room, duplicate mappings, invalid types, conflicting overrides and non-sleep uses. Check day copy, profile edits, review eligibility and no automatic activation.

## Room sleep defaults and exceptions

- **FAN-FR-008** — Give each assigned fan in a sleeping room a saved choice of On during sleep, Off at bedtime, or Leave unchanged. The last choice is the initial value. On requests power for the existing sleeping interval. Off requests a single Off at its start, with no change at wake-up. Leave unchanged emits no request. Remove preferences when the binding or sleeping purpose is removed.
- **FAN-FR-009** — Freeze room choices into new dated planning snapshots. For each assigned fan in a planner-managed sleep use show the inherited choice and offer an explicit override of On, Off or Leave unchanged, plus reset to the captured room default. Retain explicit choices on profile changes and explicit day copies. Do not apply to existing control, unselected rooms, temporary uses or optional tracking windows. See FAN-FR-010 for naps. Preserve prior checked fan selections, unchanged legacy digests and existing activation requirements.
- **FAN-NFR-005** — Validate references in both settings and frozen plans. Show effective actions in English and Hebrew, with no live settings lookup during compilation and no power calls from setup, preview or review.
- Acceptance F8 — Save defaults for two fans, reload and generate a fresh workspace. Check inherited On, Off and no command, explicit suppression and reversal, removal, inactive rooms, mapping validation, and no changes to earlier snapshots.
- Acceptance F9 — Check a previously opted-in fan plan, date-specific changes and resetting to inherited behavior, conflicting activity overrides and exact command review. Confirm a bedtime Off never requests an On at wake-up.

## Bedroom nap fan commands

- **FAN-FR-010** — In new planning workspaces, inherit the captured sleep setting of each assigned room fan for every explicitly scheduled bedroom nap, even with no overnight use or A/C. An On request spans nap start to nap end, independent of preconditioning. Off sends only an initial Off. Leave unchanged sends no requests. Keep the ordinary overlap and final release rules. A dated exception affects only that sleep or nap.
- **FAN-FR-011** — Offer the effective room choice and overrides on each nap in English and Hebrew. Show the choice beside the dated window in the summary and printed review. Explain how to schedule a fan in device review. Only reviewed and approved commands may run. Never infer a sleeping window, select an unconfigured fan, or use an observation window as a command.
- **FAN-NFR-006** — Preserve legacy compilation, frozen events and digests. Validate nap overrides with the same per-room mapping, ownership, home availability, conflict and approval checks as overnight sleep. No new service or speed controls.
- Acceptance F10 — A fan configured On and scheduled for a night and a 14:00–16:00 nap has two On and two Off commands. A 13:45 A/C start adds no early fan command. Test adjacent and overlapping requests, nap-only use, a second room, Off and unchanged.
- Acceptance F11 — Exercise a dated exception, reset, day copy, no default, invalid choices, tracking conflicts and an earlier snapshot. Compare review and simulated command delivery for native fans and fan switches. Check both languages.
