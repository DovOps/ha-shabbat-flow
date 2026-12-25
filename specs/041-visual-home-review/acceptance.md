# Feature 041 — Phase 1 acceptance scenarios

These are checks for [the specification](spec.md). All examples are fictional. Use the same logical inputs with no layout, a partial sketch and a complete drawing. Compare against the source schedule independently of any visual summary.

## Walkthrough fixture

A fictional plan starts Friday at 16:00 and ends Saturday at 20:00 in a fixed-offset test period. Use a separate time-zone fixture for clock changes. All times below are local.

| Space | Planned evidence |
| --- | --- |
| Study | Main light On 17:00. Temporary sleeping begins 22:00 with lights Off. An ordinary 07:00 On is suppressed. Compiled restoration On at 08:00. Preserved night light On 21:00, Off 08:30. |
| Hall | Main light Off 22:00. Night light On 21:30, release handled externally. |
| Workshop | Two fan assignments, a switch-backed fan On 18:00 and Off 23:00, and a native fan with no schedule. No light. |
| Study and dining space | One indoor unit with merged heating demand from 20:00 to 23:00. Study demand ends at 22:00. A separate indoor unit on the same outdoor system has a suppressed incompatible start and a retained Off. |
| Annex | First main-light command Off 23:30. Another light is explicitly excluded. No placement on the sketch. |

In the replacement variant the scheduled workshop fan turns off at 23:30. The annex loses its only scheduled command. In the no-restore variant the study has no underlying command to resume and no compiled restoration. Fixtures must retain authentic compiler and replacement semantics. Use separate compatible fixtures where a policy prevents combining examples.

## Checks and traceability

Each case must pass in English and Hebrew. Exercise the user journeys with keyboard and touch. A passing model test alone cannot establish accessibility or map usability.

| Case | Given and when | Expected observation | Requirements |
| --- | --- | --- | --- |
| A01 | Open the compiled draft without a plugin, layout or floor metadata. Select 22:15 and inspect the hall. | Rooms opens immediately. The hall shows the main Off and night On with an external-release caveat. The workshop, annex and any unclassified loads remain reachable. No setup prompt blocks review. | VHR-FR-001, VHR-FR-004, VHR-FR-005, VHR-FR-010 |
| A02 | Save the run, rename a room, change a role in House setup, edit the draft and open the original run by ID. | Frozen room labels, roles, dates, revision, status and events survive. A newer run cannot silently replace this one. Missing legacy details are explicit. | VHR-FR-001, VHR-FR-002, VHR-NFR-001 |
| A03 | Invalidate a preview or remove access to the selected saved source during refresh. | Stale information loses current status. No fabricated armed state, private layout disclosure or previous response overwriting a newer selection. A valid retry recovers the intended source. | VHR-FR-001, VHR-FR-002, VHR-NFR-002 |
| A04 | Move before, onto and after each command. Cross midnight and a second observance day. Visit preparation and the end, including an event exactly at the end. | Absolute ordering matches the plan. Exact boundary commands count once. Missing anchors are unavailable. No synthetic midnight reset or final Off. Previous and next stop at the bounds. | VHR-FR-003, VHR-FR-005, VHR-NFR-004 |
| A05 | Enter a skipped wall time, each occurrence of a repeated time and an out-of-period date. | Reject invalid choices without moving the cursor. Offer distinct offset-labelled choices for a repeated time. Switching language preserves the selected instant. | VHR-FR-003, VHR-NFR-003, VHR-NFR-004 |
| A06 | Inspect the study at 07:00 and 08:00, then use the no-restore variant. | Explain suppression at 07:00, the preserved night light and the actual 08:00 restoration. With no restore command the last planned state persists, with no invented On. Study stays in its original category. | VHR-FR-005, VHR-FR-006 |
| A07 | Inspect the annex at 22:15 and 23:30. Include an observation-only event and a room with mixed On, Off and unknown circuits. | Distinguish no command yet, explicit Off, exclusion and observation. Preserve individual exceptions in the room summary. Compare every minute of both fictional lighting sources to Feature 038. Require zero discrepancies. | VHR-FR-005, VHR-FR-006, VHR-NFR-004 |
| A08 | Inspect the workshop at 22:15 and 23:00. Try a fan-free source, an entirely unscheduled layer and a fan/light assigned only to lighting. | The switch-backed fan changes from planned On to Off. The native fan remains unscheduled. Switching to Lighting keeps the workshop and time with an explicit empty state. Empty and unscheduled layers differ. No extra fan or speed appears. | VHR-FR-004, VHR-FR-007, VHR-FR-009 |
| A09 | Select either linked room at 22:15 and 23:00. Inspect the other indoor unit. Repeat with direct power, leave unchanged and aligned mode policies. | One shared unit remains eligible until 23:00. Both rooms show the same window, direction and available timing rules. Count the other indoor unit separately. Show suppression and retained Off. Distinguish power commands, changed direction, unchanged policy and conditional eligibility. | VHR-FR-008, VHR-FR-009 |
| A10 | Open a full multi-floor layout with the dashboard card present, then absent. Select a room via outline, repeated marker and keyboard list. | Same details, source and totals in every case. No action attached to the dashboard can run. A single circuit with several markers contributes once. A room-only match never claims a precise fixture position. | VHR-FR-005, VHR-FR-009, VHR-FR-010, VHR-FR-011, VHR-NFR-001 |
| A11 | Try a point-only sketch missing the annex, a duplicated room name, a deleted key and a circuit mapped to an unrelated room. | Valid rooms remain selectable. Ambiguous and stale links lose their highlights. Unplaced rooms and loads have a direct text path. Coverage reports the gap. No name-based correction or change to the schedule. | VHR-FR-004, VHR-FR-011, VHR-FR-012 |
| A12 | While inspecting a mapped room, remove the layout or supply a wrong version, wrong home, corrupt asset, active markup, remote reference, oversized input or zero valid rooms. | Fall back to Rooms with source, instant, layer, room and compatible filters intact. Explain the failure locally. No script, outgoing request, confidential error detail or write. Loading a valid layout again is optional. | VHR-FR-010, VHR-FR-011, VHR-FR-012, VHR-NFR-002, VHR-NFR-004 |
| A13 | At 22:15 compare the workshop against the candidate. Inspect the annex removal plus an added device and a changed HVAC threshold in separate variants. | Compare by physical identity. The unscheduled fan stays unscheduled. The saved schedule and candidate agree on the scheduled fan's On command now but differ at 23:00. Expose the later change, no-action removal, addition and policy difference even without markers. Preserve the full authoritative diff. | VHR-FR-013, VHR-FR-014 |
| A14 | Invalidate the candidate, change eligibility or compare incompatible periods. Leave and return to replacement review. | No stale “unchanged” result or implied confirmation. The existing workflow owns recalculation, removals, selections, blockers and cutoff. A removal generates no Off. | VHR-FR-002, VHR-FR-013, VHR-FR-014, VHR-NFR-001 |
| A15 | Traverse all layers at a phone width of 360 CSS pixels and on desktop. Reverse language midway, zoom the drawing and complete the same journey using text controls alone. | Reach every room and command without page-wide horizontal scrolling, clipping, hover, color or pointer precision. Retain logical focus and readable times. Hebrew reverses reading direction while room locations and the chronological axis stay fixed. No missing translation keys. | VHR-FR-003, VHR-FR-004, VHR-FR-005, VHR-NFR-003, VHR-NFR-004 |
| A16 | Observe all review interactions, errors and returns with test doubles for compilation, mutation, dispatch and networking. Compare source snapshots, hashes, export contents and existing review flows before and after. | Zero mutations, control calls, notifications, new rehearsal selections, external requests or review-triggered compilations. Only authorized source/layout reads. Existing print, PDF and detailed review scope survives filters. All rooms and changes reachable and identical across layouts. | VHR-FR-001, VHR-FR-012, VHR-FR-014, VHR-NFR-001, VHR-NFR-002, VHR-NFR-004 |

## Evidence required before marking Phase 1 complete

Record a result and evidence reference for each case. Check every minute of the fixed fixture and the instants immediately before, at and after every transition, including sub-minute events where supported. Compare identities, reasons, status and counts across sources and views. Record automated, rendered, physical-device and deployment checks separately. Unrun cases stay pending.

## Report checks

- A17 (015) Open a plan report with and without linked execution. Check the source and focused view. Preserve the existing observation and study reports.
- A18 (016) Change display zone across midnight and a repeated hour. Verify identical command selection and dated offsets, including on output.
- A19 (017) Print Rooms and download a multi-page Floorplan PDF in both languages. Verify filtered coverage, readable page breaks, mapping key and private artwork only in explicit floorplan output.

## Compact workspace checks

- A20 (018) At a 725-pixel drawing width, check the as-of time, slider and first floor together. The gap from slider edge to drawing must be at most 12 CSS pixels with options closed. Confirm both 360-pixel RTL controls and larger focused views avoid horizontal page overflow. The drawing itself can pan. Check access to date entry, anchors, display zone, filters, legend, private artwork notice and output.
- A21 (019) Start with all layers on. Toggle one light role and one climate layer independently, restore both lights via Lighting, clear all, then enable only night lights and fans. Check keyboard names and states, shared counts, scope in PDF, fallback without a drawing and language retention.

- A22 (020) Play from between changes. Check simultaneous commands, filtered and empty schedules, dwell duration, pause, resume, scrubbing, end, replay and cleanup on leaving. Check both views, including an archived source, with no device or schedule writes.
- A23 (021) Inspect layer, filter, output and playback icons by hover, keyboard and touch hold. Check Hebrew and English, clipping at narrow widths, Escape and no action on long press.
- A24 (022) Compare hover on a room path and marker with the room tile at a night-only moment. Check active, mixed and unknown states, a conditional window, scope, clock changes, pan, touch and dismissal.
- A25 (023, 008, 009, NFR-001, NFR-003) Hover or focus the study during the open window with a 23 °C preview target and 2 / 0.5 °C differences. Compare 21 → 22.5 and target 23 against the timeline. Switch to cooling, automatic direction, shared constraints and direct power. Check the closing boundary during playback, hidden Climate layer, missing capture, saved fixed target in a different unit and archived live policy without a capture. Verify the capture time stays distinct from the planned time in both languages, with no additional reads, persistence or schedule changes.
- A26 (024, 008, 017, NFR-001, NFR-003) Compare the hover card, clicked room, print and downloaded visual output at the same eligible instant. Test Heat and Cool, both directions on Auto, missing and saved targets with different temperature units, hidden Climate, blocked and closed windows, scheduled power, linked rooms, time-zone changes and a dense multi-page report. Verify the mode, arrow, values, capture label, matching source and retained minimums. Keep the unit name and ranges together and leave floorplan-only artwork off Rooms output. Switching time or language must not trigger any new device read.
