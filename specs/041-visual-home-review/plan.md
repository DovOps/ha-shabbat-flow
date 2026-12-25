# Feature 041 — Phase 1 implementation plan

**Read-only visual review.** Private development rollout is authorized. Public release and the later phases remain separate decisions.

## Decisions

| Topic | Phase 1 decision | Why |
| --- | --- | --- |
| Entry | Keep existing review and detail routes. Add visual review in the same draft and saved contexts. | Users retain the exact source and can return to full details. |
| Default | Offer Rooms immediately. Expose Floorplan only with usable geometry. | Every house can inspect the entire schedule. |
| Integration | Accept a private, inert display description. A household may export one from its own drawing separately. | An installed card neither guarantees mappings nor grants permission to execute its rules. |
| Comparison | Use the baseline and candidate already identified by safe replacement. | Ad hoc comparisons between unrelated periods cannot establish replacement safety. |
| Session | Keep selection and layout outside plan data. Read optional admin-supplied geometry or select a file for this page only. | Review needs no saved-plan migration or new device privileges. |

The [layout and output guide](../../docs/visual-home-review.md) specifies the supported format and limits. Read-only report snapshots reuse the archived preview or matching execution. The browser constructs landscape A4 pages for the exact selection. The visual PDF contains raster pages and is separate from the existing saved report service.

## Reuse and gaps

| Existing boundary | Work to specify or verify during implementation |
| --- | --- |
| [Lighting reader](../../src/shabbat_flow/web/lighting-review.mjs) and [Feature 038](../038-lighting-review/spec.md) | Keep a single interpretation of draft and saved lighting. Preserve filters, interval details and the explicit rehearsal handoff. Check excluded and unknown states against the existing reader. |
| [Frozen projection](../../custom_components/shabbat_flow/armed_plan.py) and [Feature 030](../030-armed-plan-view/spec.md) | Keep execution devices distinct from display coverage. Audit availability of excluded fan roles, linked-room membership, thermal contracts, reasons and temporary effects. Supply missing display metadata only from that run's frozen inputs where available. |
| [Fans](../017-room-fan-bindings/spec.md), [climate zones](../023-shared-climate-control/spec.md) and [outdoor systems](../024-shared-outdoor-hvac/spec.md) | Identify switch-backed fans by assigned role. Project one physical indoor unit into all explicitly linked rooms. Explain platform policy separately. Preserve the planner's suppression and power semantics. |
| [Temporary usage](../037-temporary-room-usage/spec.md) | Use effective events and reconciliation details for boundaries. Never simulate restoration from room intent. |
| [Safe replacement](../033-safe-plan-replacement/spec.md) | Consume an existing complete comparison. Inspect changes without mutating selections or treating a colored map as replacement approval. Preserve automatic removal under RP-FR-017. |

## Optional layout contract for review

Version 1 uses local JSON, optional inline PNG artwork and bounded point or outline geometry. The HA configuration file is read over the existing admin bridge. No third-party runtime or public endpoint is required.

| Information | Rules |
| --- | --- |
| Layout identity | Version and required source keys. Check compatibility separately from the schedule digest. A matching drawing label proves nothing about device identity. |
| Floors and regions | Stable local keys, accessible names, bounded coordinates and optional local background. Validate unique keys, finite values, geometry and resource limits before display. |
| Placements | A room reference with an outline or point, optionally a circuit reference and anchor. Allow several shapes for a room and several markers for the same confirmed control. Never duplicate the load. |
| Display mappings | Explicit correspondence between layout keys and the selected source's planning rooms and physical controls. Validate room membership, including shared zones. No entity names, controller actions or inferred ownership are needed in the artwork. |
| Coverage | Distinguish confirmed, approximate, room-only, ambiguous, stale and unplaced. Preserve unmapped data in Rooms. Keep partial coverage usable. Reject unsafe content or an incompatible layout as a whole. |

For example, in a **fictional** two-floor sketch the study has an outline, the hall has a point and the annex has neither. The study and dining space share a climate unit. Selecting either room shows one identical zone timeline. Selecting the annex in the unplaced list exposes its full schedule. Removing the sketch preserves the annex selection and the cursor.

A private drawing may be used by both a live dashboard and this review through separate outputs. Only the inert output belongs in this view. Do not embed the live dashboard, interpret its event rules, import arbitrary markup, fetch remote artwork or assume any plugin API. An optional mapping assistant or dashboard shortcut would need its own proposal under [dependency policy](../../docs/dependencies.md).

## Delivery and validation

1. Establish fictional source parity and the Rooms journey from preview and exact saved run. Audit older runs and missing data first.
2. Extend the same moment and detail model to independent fans, climate zones, temporary outcomes and change inspection. Verify the no-layout experience in both languages.
3. Add validated point and outline placements, partial coverage and fallback. Re-run the same scenarios without a plugin and with an unrelated dashboard present.
4. Review keyboard, phone-width and RTL behavior, authorization, privacy and existing workflows. Capture evidence against [A01–A19](acceptance.md). Public release is a separate decision.

Phases 2–4 remain in the [product direction](spec.md). They add no implementation tasks, permissions or dependencies to this plan.

## Compact review revision

Use a shared layer selection for all presentations. A grouped button toggles its entire subset. Keep the existing single-layer input readable for compatibility. A short toolbar and time strip sit together at the top of the view. The floor label and zoom controls belong to the drawing. Place counts and legend below it and expose detailed options on request. Check English and Hebrew in both modes.

## Playback and hints

Build a sorted set from effective commands for the selected review side. Include boundary instants for replay and finish. Keep dynamic room visibility independent of the timeline so that an inactive room can become active. Advance the existing slider refresh path with one cancelable timeout. Reuse localized tool labels, anchored within the viewport.

Reuse canvas hit testing and the same room projection as the drawing. Present room status in a floating card, refreshing content on playback.

## HVAC ranges in room cards

Share Feature 009’s threshold calculation, drawing, accessible labels and outdoor-system direction with the timeline. Pass the optional dated capture directly to the hint renderer for the active draft. Resolve by physical unit, never by room label. Preserve the thermostat unit separately from the policy difference unit when projecting a saved fixed target. Keep layout files, playback data and exports independent of the draft capture.

## HVAC ranges in details and visual output

Project the selected unit’s display data once in the in-memory snapshot. Share it across room hints, the selected room and the existing local landscape pages. Use the same formatting for the DOM and canvas. Keep numeric bands in ascending order independent of reading direction. Paginate the room key by device with exact heights for single and dual ranges. Keep the drawing unobstructed. Verify rasterized output, filters, source isolation and cleanup of browser print output.
