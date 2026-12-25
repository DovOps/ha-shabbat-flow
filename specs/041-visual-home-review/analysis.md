# Feature 041 — Phase 1 design decisions

A schedule and a report answer two separate questions. This review presents the commands and conditional windows that the source scheduled. The existing report remains the place to read observations and command outcomes. A linked execution is used only when its snapshot matches the retained report. Otherwise the review labels the archived preview. Independent climate studies lack a planning timeline and keep their current report.

## Ownership of data

| Concern | Decision |
| --- | --- |
| Device identity | Build indexes from the supplied snapshot. Keep one record per physical control. Resolve climate room memberships before counting. Never query current device state to fill gaps. |
| Planned state | Use Feature 038 for lighting and exclude suppressed and observation-only events from the effective command list. Preserve their explanations. Keep room-specific sleeping evidence separate from ordinary category. |
| Replacement | Return the projected original alongside the existing candidate after comparison. Compute no additional approval digest. Compare only compatible dated periods, retaining the complete comparison and approval workflow. |
| Drawing | Keep geometry separate from the schedule. The owner supplies explicit room identifiers. Support a private admin file and a page-local file. Do not inspect dashboard cards or infer a circuit from an icon. |
| Print and PDF | Render landscape pages in the client with browser fonts. This adds no production dependency, public artwork or HA file retention. The trade-off is image-only text and memory proportional to page count. |
| Time | Store the selected instant as an absolute timestamp. Resolve manually entered wall times with existing time-zone helpers. Use an elapsed-time range on mobile to avoid precision loss in large epoch values. |

The ordinary schedule remains available without geometry, the existing lighting reader keeps its rehearsal link and all state-changing calls stay with existing workflows. See [verification](verification.md) for the scope of checks.

## Workspace height

The original arrangement placed several rows between time selection and the drawing. Primary actions are scrub, change layers and change view. Time editing, additional filters and export can open on demand. A single normalized set of leaf roles prevents overlapping Lighting and All selections from double-counting a circuit.

## Playback scope

Manual stepping includes evidence such as suppressed actions. A demonstration should instead spend its time on planned commands. Index absolute instants once per toolbar render, deduplicate shared loads, and keep the chosen display zone for formatting only. Cancel pending advances before a view redraw or source replacement. A tooltip must not displace the drawing or depend on the browser title delay.

The eligibility window and the real HVAC runtime are distinct. Show the configured condition on the card, including the source of its target where available.

## Target evidence

A room can contain several indoor units, each with its own policy. Give each unit a separate status and range and share a single capture stamp. An approved setpoint may use a different scale from the start and stop differences. Preserve its recorded scale and fall back to offsets if unavailable. An open window still describes permission only. Keep the measured temperature out of the review.

## Selected rooms and printed ranges

The original print model flattened device names and policies into unrelated lines. A column break could separate a unit from its thresholds. Group each device with its policy and ranges and reserve the whole block before drawing it. Keep numbers and arrows in the room key so that no diagram labels cover the drawing. Use only visible preview targets, dated in the display zone. A render never requests thermostat readings.
