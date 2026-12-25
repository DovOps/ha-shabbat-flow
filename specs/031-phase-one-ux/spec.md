# Feature 031 — Phase 1 UX clarity

## Intent and authorization
The owner approved Phase 1 of the December UX assessment: clarify existing journeys while preserving scheduling behavior and every armed snapshot. Implementation and local tests were initially authorized. The owner subsequently authorized deployment, the required HA restart and read-only before/after verification, explicitly preserving the existing armed plan. Arming/disarming, device-setting changes and notification tests are not authorized. This feature adds no dependency.

## Clarifications
- Preserve the current planner, room choices, timing defaults, command-sequence eligibility, explicit activation and rehearsal defaults.
- An editable browser draft and an HA saved run are separate objects. Never imply that editing/saving replaces an armed run.
- Coverage describes the bundle being reviewed, not every device in the current HA inventory. Frozen coverage uses only the saved bundle. Historical omission reasons not stored are explicitly unknown.
- Browser drafts remain local; no shared draft store, migration of execution records or replacement transaction.

## Requirements
- **UX-FR-001**: Show current saved control status alongside persistent draft saved/unsaved status in every household workflow step, including Preview. Unavailable status must not imply no armed run. Provide refresh and exact-run links.
- **UX-FR-002**: Show included and omitted devices grouped by frozen/configured room, separately from executable events. Preview uses readiness reasons; saved views never recompile or infer historical reasons. Preserve existing filters and event counts.
- **UX-FR-003**: Manage one selected saved run by ID without requiring a browser draft. Retain the existing revision-checked Disarm action and explanation. Missing IDs never fall back to another run.
- **UX-FR-004**: Persist browser-local save status and last saved time separately from the bundle; old drafts without metadata remain readable. Failed storage never reports success. Warn before leaving/replacing unsaved changes.
- **UX-FR-005**: Language switching preserves current workflow, active day, room filters and rehearsal scope. Readiness must be reviewed again if the serialized bundle changes; never silently arm from an obsolete review.
- **UX-FR-006**: Rehearsal help describes the selected preservation policy, without changing transition/preserve defaults or confirmation rules.
- **UX-FR-007**: Reduce repeated guidance; make PDF the primary preview export, with explicitly scoped print and JSON secondary.
- **UX-FR-008**: Readiness/status failures resolve locally into a localized explanation and retry path. Unknown machine errors never appear as primary user copy; stale async responses never replace a newer view.
- **UX-FR-009**: Use friendly frozen device names where available, with machine identifiers retained only as fallback/diagnostics.
- **UX-NFR-001**: Do not change compiler, executor, activation payload, event ordering, final Off, common-area inclusion, thermal/shared-system rules, stored execution schema or armed data.
- **UX-NFR-002**: English/Hebrew, RTL, native keyboard controls and narrow layouts remain supported. No added third-party dependency.

## Acceptance
1. Armed A remains visible while editing/previewing B; saved B is never labeled armed.
2. Exact-run management loads with empty local/session storage and shows only the requested ID. Disarm sends that ID and revision only on explicit click.
3. Frozen coverage remains identical after caller draft/inventory changes; serialized run and executable events remain unchanged.
4. Save, edit, reload, storage failure and navigation distinguish unsaved, saved and unknown timestamp states.
5. Switching language in Preview/tests preserves context and rejects stale reviews; policy help follows the actual selection.
6. Failed readiness terminates the busy message with retry; no activate request occurs. All existing regression suites pass.

## Deferred
Phase 2 navigation/room-form redesign and rehearsal default changes; Phase 3 replacement, shared drafts and new reminder policies. Owner-authorized rollout is now verified; owner-run physical acceptance remains pending.
