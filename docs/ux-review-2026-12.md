# UX review — December 2026

Read-only independent agent review of source, documentation and reported experience across setup, weekly planning, climate, preview, rehearsal, execution, armed view/PDF, settings and reports. This is not a fresh browser usability study. These are recommendations, not implemented changes or authorization to alter an armed plan.

## Highest priority
| Finding | Proposed improvement | Acceptance |
| --- | --- | --- |
| Candidate Preview says NOT ARMED while a different run can remain armed; current run cards disappear during review. | Persistent paired status: Current armed plan versus This draft — not armed. | Previewing/editing B always identifies A as the active run. |
| A room-filtered armed view hides expected but omitted devices; only a global exclusion count remains. | Per-room coverage: scheduled, intentionally unchanged, needs attention; each omitted device gets a plain-language reason and direct setting link. | A hallway shows scheduled lamps and missing nightlights with reasons. |
| Manage/disarm leads back to a browser draft that may differ from the frozen plan. | Prepare changes to this armed plan: copy frozen source, show added/removed/retimed actions, explicitly replace after review. Backend replacement must preserve the old run until successful replacement. | Abandoning or failing an update leaves the old run unchanged. |
| Transition-first rehearsal default does not match a walk-through of what the house should look like. | Default that journey to Set rooms as they should be at this time; transition-only under advanced options. Keep explicit Apply test now. | Empty transitions suggest full-moment setup; no device action before Apply. |

Relevant source: `period.mjs`, `execution.mjs`, `armed-plan.mjs`, `armed-plan.html`, `rehearsal.mjs` under `src/shabbat_flow/web`.

## Next priorities
1. Make the landing screen about this period: current dates, armed status, next action and Continue draft / View armed plan. Put persistent house configuration second.
2. Use stable navigation: This Shabbat, Armed plan, House setup, Settings, Reports. Consolidate the old frozen-schedule expansion with the visual armed-plan page.
3. Show climate inheritance on each room: shared outdoor direction for this period, room behavior and source of override. Offer Use house default with a clear diff before applying it.
4. Show unsaved/saved draft status and explicitly say saved in this browser; cross-device drafts require a separate feature. Always state that draft edits leave the armed run unchanged.
5. Retain common-area grouping and attention filtering, but display totals and Show all. No attention needed does not mean every device is scheduled.
6. Prefer friendly room/device names and explicit times. Put hashes, entity IDs and machine codes in Details; retire stale lighting-pilot wording from active paths.
7. Distinguish intended use from device capabilities. A shared power relay for a ceiling light/fan can be assigned to main lighting, while its preview explains that On restores the remote-selected state and may also start the fan. Do not imply the app independently controls those functions. This follow-up reflects owner feedback after the independent review.

Relevant source: `household.html`, `navigation.mjs`, `climate-settings.mjs`, `weekly-climate.mjs`, `period-climate.mjs`, `period.mjs`, `common-areas.mjs`, `plan-status.mjs`, `execution.mjs`.

## Preserve
Keep graphical Preview before Arm, optional rehearsal near Arm with a return path, explicit Apply for real tests, frozen-plan/PDF views, precise Disarm wording (stop future commands; leave devices as they are), shared climate with separate lighting zones, bilingual/RTL support and common-area categories.

## Cross-cutting validation
Run the core tasks in English/Hebrew, mobile width and keyboard navigation. Exports must identify dates, revision and filter scope. Test draft B while A is armed, omitted-room devices, rehearsal no-control boundary, abandoned updates and failed replacements. Address the four highest-priority flow issues before a broad visual redesign.
