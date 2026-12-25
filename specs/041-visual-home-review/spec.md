# Feature 041 — Visual Home Review and Planning

**Phase 1 · Implementation and private deployment authorized · 21 December 2026**

Read-only review includes archived plan reports and explicit output of a selected moment. Later phases remain proposals.

[Acceptance scenarios](acceptance.md) · [Proposed plan](plan.md) · [Tasks](tasks.md) · [Verification record](verification.md)

## Purpose

Before arming a schedule, a planner should be able to answer “What will the house be like at this point in the plan?” For example, will a hallway night light have an On command when guests go to bed? Does the shared A/C still have permission to run when the study closes? What will change if a draft replaces the saved schedule?

**Rooms is the complete experience for every home.** A private floorplan is an optional way to select the same rooms and inspect the same schedule. Neither the drawing nor an installed Home Assistant (HA) Floorplan card establishes a device assignment.

## Four phases

| Phase | What the planner can do | Boundary |
| --- | --- | --- |
| **1 · Visual schedule review** | Inspect a compiled draft, an exact saved schedule or a proposed replacement by room, layer and moment. Optionally use a partial or complete floorplan. | Read-only. Detailed requirements below. |
| **2 · Visual schedule management** | Start from a room, change dated intent and preview its consequences. | Future draft editing through existing planning workflows. |
| **3 · Readiness and conflicts** | Find possible gaps and conflicts before arming and understand what to review. | Future evidence-based guidance alongside existing validation. |
| **4 · Live monitoring** | Compare the intended sequence with delivery evidence and observed device states. | Future, separately authorized observation. |

## Phase 1 user journeys

1. **Check the night without a drawing.** From a completed draft preview, choose the overnight segment. Find rooms with night lighting, select a hallway and inspect the prior and next commands. Keep the moment while checking fans and shared climate demand. This journey must work with no drawing, plugin or floor metadata.
2. **Verify an exact saved schedule.** Open a retained run after room settings have changed. Check the recorded source, dates and status. Inspect the end of a temporary sleeping assignment in a common room. Determine what the schedule actually commands at that boundary.
3. **Understand a proposed replacement.** Compare the candidate against the exact original. Find a room whose current lighting agrees but whose next change differs. Inspect both timelines and return to the existing full comparison with the candidate selection untouched.
4. **Navigate spatially.** With an optional layout, choose a floor, inspect a mapped space, then reach an unmapped room. Continue at the same moment if the layout disappears. Homes without drawings never have to complete a mapping step.

## Review at a glance

Keep the source and selected local date and time visible while inspecting a room. The timeline and layer selector govern the whole view. The planner can scan room tiles or a drawing with a shared legend, then open a room for device details. A text label distinguishes the selected moment from wall-clock time. A change badge remains separate from the status at the cursor.

For example, in a fictional study at 07:00, the summary can read **Night only · 1 of 2 planned On**. Details show the main light's last Off at 22:00, the suppressed morning action and the next On at 08:00. Switching to Climate keeps the study and 07:00 selected. The planner can see whether the heating window is open without treating it as a report of the current room temperature.

## Phase 1 functional requirements

### Source, time and inspection

- **VHR-FR-001** — Offer visual review from the compiled draft preview and the exact saved schedule, retaining existing lighting review, full chronology, print/PDF, rehearsal and return paths. Display source, period, time zone and available identity, revision and lifecycle. A draft must be identifiable as a preview. A saved view uses that run's frozen labels, assignments, inclusion, contracts and events. Never rebuild it from current House setup or silently open a successor.
- **VHR-FR-002** — Bind review to the selected source version. Indicate an incomplete or invalidated draft and require a valid preview before treating it as current. A missing, unauthorized or stale source must not appear current or armed. Surface missing historical detail explicitly. A layout failure alone must never block schedule inspection.
- **VHR-FR-003** — Provide a timeline covering preparation through the final boundary, dated segment and anchor jumps where supplied, exact date/time entry and previous/next changes. Include cross-midnight and multi-day periods. Order by absolute instant, label in the source time zone, disambiguate repeated wall times and reject nonexistent or out-of-range times. A command at the cursor counts. Keep the chosen local date and time visible and identify it as planned time. Do not fabricate a final Off.
- **VHR-FR-004** — Rooms lists every planning room supplied by the source, including planning-only rooms, rooms without commands and unclassified loads in a visible fallback group. Group or filter by room category, layer and schedule coverage. Offer floors only from explicit associations. Keep source, moment, room, layer and compatible filters across view and language changes. Changing layers retains the instant and room, with an explicit empty state when that room has no matching controls. If a selection becomes unavailable, explain it and offer a reachable alternative.
- **VHR-FR-005** — Selecting a room or marker opens the same details. Show role, device label, inclusion, planned state or window, last relevant command with reason, next change and exact times, including absence of a command or reason. Offer the room timeline and a return to the prior selection. Use the same status legend on room tiles and the drawing. Room summaries must identify mixed results and expose counts or individual exceptions. Apply filters to presentation only.

### What each layer means

- **VHR-FR-006** — Reuse [Feature 038](../038-lighting-review/spec.md) lighting interpretation. Separate main and night roles. Show night-only when only night circuits have a planned On, retaining any unknowns. Explain external shutoff and [temporary usage](../037-temporary-room-usage/spec.md), including suppressed commands, preserved night lights and actual end-boundary outcomes. Keep the ordinary room category. No assumption of darkness, occupancy or restoration.
- **VHR-FR-007** — Show configured fan assignments, including switch-backed fans, fan-only rooms and fans without commands. Use the independent fan schedule. A shared fan/light remains in its assigned role. Neither an icon nor an HVAC fan setting creates another planned fan. Do not infer speed or physical operation.
- **VHR-FR-008** — Distinguish scheduled HVAC power, leave unchanged and temperature-dependent demand. For conditional operation show window boundaries, direction, target source, available thresholds and minimum run/rest times with units. An open window means eligibility. Preserve suppressed starts, retained Off commands, alignment and shared-system constraints where supplied. Do not predict sensor readings, compressor operation or runtime decisions.
- **VHR-FR-009** — Use stable source identities. A single indoor unit serving several rooms is inspectable from each and contributes once to totals. Use the compiled merged demand. Separate indoor units sharing an outdoor system remain distinct. Preserve independent lighting and fan schedules. A repeated marker or alternate switch must never create, merge or reassign scheduled loads.

| Source evidence at the selected instant | Required interpretation |
| --- | --- |
| Included binary control with a prior command | Last effective planned On or Off at or before the instant, using source ordering |
| Included control with its first command still ahead | No command yet, physical state unknown |
| No scheduled commands, explicit leave unchanged, or excluded by selection | Show the applicable reason separately. None implies Off. |
| Observation-only event or suppressed start | Explain it separately. Do not count it as an effective power command. |
| Thermal interval | Open at the start and closed at the end. A closing boundary does not prove the unit stopped. |
| Historical information unavailable | Detail unavailable. Never fill gaps with current settings or a guessed state. |

### Optional floorplan

- **VHR-FR-010** — Rooms is always available. With a valid layout offer Floorplan alongside it, with whole-layout and floor/region navigation as applicable. Support point placements on a sketch and room outlines with optional circuit markers. Only an explicit drawing association gives a space a position. No auto-generated adjacency or mandatory drawing editor.
- **VHR-FR-011** — An owner may supply a private, versioned, display-only layout independent of HA Floorplan. Relate geometry to stable planning room IDs and optional device IDs within their scope. Indicate room-only, approximate, shared, ambiguous and unmatched associations. A name, location hint, switch history or similar icon alone never confirms a mapping. Unconfirmed matches cannot drive device highlighting. Unplaced rooms and controls remain directly accessible beside a partial drawing.
- **VHR-FR-012** — Ignore an invalid or stale individual association and explain the loss of coverage. Reject unsafe, unreadable, incompatible or wholly unusable layouts and fall back to Rooms with review context intact. A missing plugin is ordinary operation. Support the same private layout with or without a dashboard card. Parsing dashboard rules, invoking card actions and automatic plugin discovery are outside Phase 1.

### Reviewing changes

- **VHR-FR-013** — For a valid [Feature 033](../033-safe-plan-replacement/spec.md) comparison, identify the exact baseline and candidate. Highlight affected rooms and layers across the entire dated period. Explain additions, removals, inclusion changes, retimed commands and changed windows or policies when supported by the authoritative comparison. Distinguish a difference at the cursor from a later difference. Show both sides and allow a jump to the changed moment. Keep unmapped changes visible.
- **VHR-FR-014** — Preserve the complete replacement review and all existing eligibility, selection, removal, confirmation and cutoff rules. A proposed removal does not turn equipment off. If the comparison is stale, unavailable or for incompatible periods, withhold the change summary and explain why. Never label an incomplete comparison unchanged. Allow independent review of each available source.

### Reports and presentation

- **VHR-FR-015** — Offer the same planned review in a retained plan report, distinguishing a stored preview from an exact linked execution. Preserve ordinary reports. Provide a focused view, all layers together and independent main/day lighting, night lighting, fan and climate filters.
- **VHR-FR-016** — Allow an alternate display time zone without shifting the instant or changing the source. Identify the original zone and show dated offsets for ambiguous times.
- **VHR-FR-017** — Print or download the selected visual snapshot as a PDF. Include source, instant, zones, filters, planned-state disclaimer, room/device key, unplaced rooms and additional pages as needed. Include private artwork only by explicitly exporting a floorplan view. Never attach it to existing exports.

### Compact visual workspace

- **VHR-FR-018** — Keep the selected date, clock time, offset and display zone at the drawing edge, together with the previous/next controls and slider. No status block, filter, legend, action row or zoom bar should separate the slider from the canvas. Keep the timeline reachable while inspecting a tall drawing. Use a compact icon-and-text Rooms/Floorplan switch when a layout is usable. Move infrequent options into labeled disclosures, retain the planned-state distinction and disclose private artwork before output.
- **VHR-FR-019** — Support independent main, night, fan, climate and other layers. All enables every layer from a partial or empty selection, and clears a full selection. Lighting controls both lighting roles. Show mixed group states, visible selection cues, keyboard focus and localized tooltips. Changing selections retains time, zone, room and drawing position. Use the selected union for markers, summaries, comparisons, timelines, print and PDF. Empty selections have an explicit recovery action.

- **VHR-FR-020** — Offer Play and Pause beside the as-of slider in both views. Starting at the selected instant, hold each frame for three seconds and advance through distinct scheduled command times in the selected layer and area scope. Combine simultaneous changes. Skip inactive commands and finish at the plan boundary with optional replay from preparation. Manual navigation, review replacement and leaving the preview stop playback. Use only the in-memory projection.
- **VHR-FR-021** — Identify the layer and adjacent tool icons with immediate localized hover and keyboard hints. Support touch inspection without activating the control. Keep all names accessible and within the viewport without increasing toolbar height.

- **VHR-FR-022** — Hover a room outline, marker or room tile, focus its button or touch and hold to see a formatted room card. Include room name, planned date/time in the display zone, selected layer states and conditional climate eligibility. Update on playback, keep the underlying view interactive and preserve room selection on a normal click. No inference of actual temperature, occupancy or equipment operation.

- **VHR-FR-023** — With Climate selected, show the whole-period chart’s compact start, stop, direction and target on each eligible indoor unit in the room card. Use the same ranges on outlines, markers and room tiles. Distinguish the planned instant from the dated draft target reading in the display zone. Use only the review’s own target evidence. A saved fixed target requires a recorded unit. Otherwise show offsets or the available policy. Respect shared direction and blocked starts. Closed windows and direct power states must remain distinct, with no active range. No reads on hover or during playback.

- **VHR-FR-024** — Selecting a room by any route shows the A25 climate ranges alongside the appropriate indoor unit and its operating rules. Include the same indicators in the room key of Print view and Visual PDF for both layout modes. Use the selected instant, display zone and visible layers, label target capture independently and preserve unavailable, saved, blocked, direct-power and closed-window distinctions. Keep an indoor unit with its range and timing rules across column and page breaks, with legible arrows, target marks and mode labels in English and Hebrew. Keep preview captures outside ordinary schedule exports, stored plans and the separate full-plan PDF.

### Nonfunctional requirements

- **VHR-NFR-001** — Review produces zero actuator calls, arming or replacement requests, rehearsal actions, notifications, schedule writes or mapping changes. No change to compiler outputs, digests, frozen data, lifecycle, execution behavior or export scope. No live-state or recorder access is required by this view.
- **VHR-NFR-002** — Respect existing access boundaries. Allow only inert local artwork, geometry and text. Reject active content, external references and resource abuse before rendering. No external fetches, plugin runtime, new package, telemetry or public layout URL. Do not add layout data or household identifiers to default exports or logs. Use only fictional data in shared examples, screenshots and release assets.
- **VHR-NFR-003** — English and Hebrew must cover every control, status, reason, error and fallback. Support RTL, readable mixed-direction labels and chronological time. Keep the building orientation fixed. Provide text equivalents, visible focus, keyboard and touch paths, and non-color status cues. No task may require dragging, hovering or selecting a precise map point.
- **VHR-NFR-004** — On the fictional acceptance set, both views must agree for every device and tested instant. All source rooms, controls and changes remain reachable even with zero mapped rooms. Switching language, layout or layer must cause zero recompilations and no loss of the selected instant.

## Phases 2–4 for later specification

**Phase 2 · Visual schedule management.** Start in Rooms or Floorplan, open a dated room edit, designate temporary sleeping, adjust sleep and wake times, lighting exceptions, fan windows, climate intent or device inclusion. Show the resulting changes across linked rooms before the planner accepts the draft. Cancel must leave the original intact. Reuse the existing compiler, validation, explicit arming and safe replacement flows. Decide how to handle shared ownership, concurrent edits, undo and the boundary between one-period changes and permanent House setup.

**Phase 3 · Readiness and conflicts.** Before arming, surface missing overnight coverage, guest-room gaps, HVAC conflicts, unmapped or unavailable devices and unexpected schedule changes. Explain the evidence, affected interval and next review action. Distinguish an advisory from an existing blocking validation rule. Missing artwork alone cannot block arming. Define evidence freshness, false-positive handling and authority for any new blocker before design approval.

**Phase 4 · Live monitoring.** For an explicitly selected run, align plan intent, dispatch outcomes and independently observed device states with timestamps and freshness. Examples include a missed command, stale sensor, manual override supported by evidence and a conditional unit with no heat demand. Treat an unknown cause as unknown. Define permissions, retention, outage behavior and monitoring consent separately. No automatic remediation, occupancy inference or new authority to operate devices.

## Success criteria and decision boundary

Phase 1 succeeds when every [acceptance case](acceptance.md) passes, including an installation with no layout or plugin, and the original review and execution safeguards remain intact. The three later phases require their own detailed acceptance criteria and authorization. No implementation or release decision follows from this document alone.
