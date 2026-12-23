# What you can use today

| Journey | Current scope |
| --- | --- |
| This period | Prepare upcoming dates, continue a browser-local draft and see saved control status |
| House setup | Permanent room types, explicit device mappings, reusable lighting and comfort policies |
| Dated plan | Rooms, meals, naps, activities, common-area participation and temporary sleeping assignments |
| Review lighting | Shared draft/saved room timelines; group, room and time-window filters; exact intervals and read-only state-at-time inspection |
| Rehearsal | Carry rooms/time into a fresh review; explicitly select and confirm real device changes; restoration is separate |
| Armed plans | Exact frozen schedule, active count badge, full PDF and safe replacement before execution starts |
| Reports | Retained observations, climate summary, replacement history and review notes |
| Notifications | Optional discovered app/SMS channels and guarded armed reminders; delivery must be tested separately |

## Temporary usage has a focused scope

The initial usage is **sleeping**. It applies only to explicit dates and a room. Lights-off, ordinary lighting and no planner commands are different choices. Selected night lights can retain ordinary policy. Sleeping comfort borrows timing from a configured sleeping profile and keeps the destination zone's climate policy. Fans remain separately configured. No weekly recurrence or profile-library editor is implied.

## Execution and evidence

Arm freezes the reviewed supported schedule. Power commands, configured temperature-triggered windows and shared-system policies follow the selected plan's existing rules. Rehearsal tests power states; it does not fast-forward the actual clock or simulate a temperature controller. Preview, viewing, filtering and upgrading do not arm or change a saved schedule. Existing external automations remain active; unknown states and excluded devices are explicit.

Safe replacement is available only before execution begins and only while its checks pass. Draft sharing between phones remains deferred. Reports show observed evidence and gaps, not proof of occupancy or command ownership.

## Dependencies and installation

Uses Home Assistant frontend, HTTP, custom panels and explicitly mapped entities. Jewish Calendar supplies preferred dates with manual fallback. Weather, independent reference temperatures and notification channels are optional. Settings shows detected capability and setup needs. No official Home Assistant endorsement or certification is claimed.

See the [start guide](start.md), [adoption guide](adoption.md), [roadmap](reference/docs/roadmap.md) and [verification status](reference/docs/requirements-status.md). Documentation describes the matching release; publishing the website does not upgrade an installed integration.

## Future ideas — not implemented

Our [functional parking lot](https://github.com/DovOps/ha-shabbat-flow/blob/main/docs/functional-parking-lot.md) tracks optional boiler On/Off windows for hot-water preparation on Yom Tov and shutter/trisim behavior linked to planned sleeping, room use or sunrise/sundown. Boilers are not configured and automatic shutter control is not available. These require separate specifications and explicit device review before implementation.

## Visual home review — 0.41.0 milestone

Available in the 0.41.0 development renderer. Check the homepage's published release link for package availability.

- Review a completed draft, the exact saved schedule, archived plan report, or a replacement comparison by room and moment.
- Move through the schedule with previous/next change buttons, a time slider or playback. Select main lights, night lights, fans, climate and other devices independently.
- See Rooms in every home, or use an optional private layout for a Floorplan view. Open a room for planned device states, preceding and following commands, and a timeline.
- Eligible climate windows can show heating/cooling start and stop thresholds and the captured thermostat target when available. Actual temperatures and operation depend on live conditions.
- Print the selected moment or download a separate visual PDF. Including floorplan artwork in an exported visual requires selecting the Floorplan view.

See the [screen gallery](pathname:///gallery) and [visual review and layout guide](https://github.com/DovOps/ha-shabbat-flow/blob/main/docs/visual-home-review.md).
