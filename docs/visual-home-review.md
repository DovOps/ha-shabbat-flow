# Visual home review

This guide describes the 0.41.0 development milestone. Check the [published releases](https://github.com/DovOps/ha-shabbat-flow/releases) for installation availability.

Open a completed preview, a saved schedule, or **Reports → Visual home review** for a plan. Choose **Focus view** for a larger workspace. The time strip sits directly above the drawing. Drag the slider, move it with the arrow keys or use the previous and next change buttons. Select the clock or the displayed time to open the date, anchor and time-zone controls. Enter a time and choose **Go**. The initial time is candle lighting when available. Switching the display zone leaves the selected instant unchanged.

- **Rooms** includes every planning room, even without a drawing or dashboard plugin. Open **Filters** for area, coverage, floor and local layout controls. The room details list and numbered map buttons open the same device commands and room timeline.
- **All layers** combines day/main lights, night lights, fans and climate. Toggle the sun, moon, fan, thermometer and plug independently. The light bulb switches the two lighting roles together. The stacked layers button **All** turns everything on from a partial selection. When everything is already selected it clears the layers, so you can select just the ones you need. A short underline marks a partial group. Hover over an icon or focus it with the keyboard for its label. Day and night refer to assigned circuits. A night light can have a daytime command.
- **Window open** means temperature-dependent operation is permitted. The schedule cannot show whether equipment actually ran. Shared climate units count once across rooms. An excluded or unscheduled fan has no planned state. Use the existing observation report for measured evidence.
- In a replacement review, switch between **Original** and **Proposed replacement**. Use **Changes** to isolate affected rooms and follow the dated changes. The full comparison and confirmation remain separate.

## Play through the plan

Press **Play** beside the slider to start from the displayed moment. The review waits three seconds between scheduled changes. Simultaneous commands appear together. Playback follows the chosen layers and area, so selecting only fans skips unrelated changes. Observation-only events and suppressed starts are still available in the room timeline. Use **Pause** to hold a frame. Dragging the slider, changing the view or opening a menu pauses playback. At the plan end, **Replay** returns to preparation.

Hover over an icon or focus it with Tab to see its name. Hover a room outline, numbered marker or tile to see the room name, planned local date and time, selected device states and next room change. The card follows playback. Touch and hold to inspect without selecting. Escape dismisses a hint. **Eligible to run** means the climate control window is open. Actual operation depends on the temperature and control rules.

With **Climate / A/C** selected, an eligible room shows the same range as the [whole-period chart](#read-the-whole-period-hvac-chart). Follow the orange arrow to the right for heating or the blue arrow to the left for cooling. Each runs from the start threshold to the stop threshold. The bullseye marks the target. Automatic mode can show both directions.

Click a room or select it from **Room details** to keep the range visible alongside the A/C rules and the preceding and following commands. It follows the slider and playback.

**Target read** gives the thermostat capture time in your display zone. **Planned as of** follows the slider. To refresh targets, run Preview again. A saved fixed target uses its recorded value and unit. If the review has no usable target, the card shows offsets. A closed window or a scheduled ⏻ command has no temperature range.

## Run a room fan during sleep

In **House setup**, open a sleeping room and expand **Fans**. Assign the fan or fan switch, choose its **Sleep default**, then use **Save & next** to leave the room ready. Each fan starts at **Leave unchanged**. The preference is copied into new plans. Existing drafts and saved schedules retain their original settings.

| Sleep default | Planned commands |
| --- | --- |
| On during sleep | On at sleep start, Off at sleep end, subject to the usual period-end policy. |
| Off at bedtime | One Off at sleep start. No wake-up command. |
| Leave unchanged | No sleep commands for this fan. |

In **Rooms used for sleeping**, choose a room’s sleep profile. **Fan during sleep** shows the room default. Choose another option to override just that night. Select **Room default** again to clear the override. **Adjust usage times** changes the sleep window. A/C can stay off and its overnight cutoff is separate. Copying a day explicitly copies its overrides. If an older draft has just a checked fan, it keeps its On choice.

The preference applies only during scheduled overnight sleep. Naps, temporary room use and rooms under existing control are unaffected. Separate fan activities are for observation. Resolve conflicting activities or overrides before scheduling that fan for sleep. Preview the fan layer, review device eligibility and inclusion, then use the usual schedule approval. Setup, preview and playback never operate a device.

## Read the whole-period HVAC chart

Open **Preview** and find **HVAC — the whole observance**. A dated note gives the time Home Assistant’s thermostat targets were read, in the plan time zone. These are target settings. The chart cannot tell you what the room temperature will be. To see an updated target, adjust it on the thermostat and run Preview again. A live target can change during the schedule. A fixed target is captured at approval.

The solid arrow runs from start toward stop. The bullseye marks the target. For example, with a 23°C target and offsets of 2°C and 0.5°C, the rows mean the following.

| Mode | Start condition | Stop condition |
| --- | --- | --- |
| Orange Heat → | Below 21°C | At or above 22.5°C |
| Blue Cool ← | Above 25°C | At or below 23.5°C |

Select a unit to read the full policy, including the minimum On and Off times. The purple cells indicate when temperature control is allowed. Shared systems may constrain the direction. A missing target leaves just the relative offsets. The power symbol marks units that follow a schedule directly.

The browser print view includes the compact chart and its capture time. The separate full-plan PDF and exported schedule keep their existing contents.

## Paper and PDF

Open **Print / PDF** using the printer icon. **Print view** opens browser printing. **Visual PDF** previews the first page and offers links to open or download the complete document. Both use A4 landscape pages with the selected moment, zone, filters, device counts and a room key. These pages are images. Use the on-screen room details for accessible text.

Leave **Climate / A/C** enabled to include heating and cooling arrows in the numbered room pages. Each eligible unit stays with its target and operating rules. The target reading time is independent of the selected schedule time. A missing target gives relative offsets. Switch off the climate layer before printing or exporting to exclude these details.

**Floorplan output includes private artwork.** Switch to Rooms before exporting to omit the drawing. The result still includes room and device names. The visual output is generated in this browser. It is separate from the full-plan PDF, saved report, review bundle and JSON downloads.

## Optional private layout

Use **Filters → Open local layout** to select JSON for the current page. An administrator can also place `shabbat_flow_layout.json` in the Home Assistant configuration directory, alongside `configuration.yaml`. Reload the review to re-read it. Keep the file outside public web directories and source control. The panel reads a fixed path through the existing admin-only API. The integration never edits the file. No plugin discovery or dashboard imports occur.

A fictional point and outline example follows. Replace the example keys with stable room keys from the plan configuration and optional physical IDs from its loads. Use scope keys specific to the intended home, including a stable device where possible. Every scope key must exist in the source. A scope check guards against mismatches and does not establish a device assignment.

```json
{
  "version": 1,
  "scope": ["study", "hall_light"],
  "floors": [{
    "id": "ground",
    "name": "Ground floor",
    "width": 800,
    "height": 500,
    "rooms": [
      {"id": "study", "x": 220, "y": 230, "path": "M50 50H380V430H50Z"},
      {"id": "hall", "x": 550, "y": 220,
       "markers": [{"device": "hall_light", "kind": "exact", "x": 620, "y": 330}]}
    ]
  }]
}
```

Coordinates start at the upper left. A floor may carry a matching-size PNG in `background` as a base64 PNG data URL. Outlines use absolute M, L, H, V and Z commands. Device markers require membership in the mapped room. Supported kinds include `exact`, `channel`, `paired`, `shared`, `linked`, `approximate` and `ambiguous`. The last two never highlight a circuit. Unplaced rooms remain in the list. Removing a file or losing coverage has no effect on scheduling.

Limits are 4 MiB per file, 1–32 scope keys, 12 floors, 32–4096 pixels on each axis, 16 million total pixels, 256 rooms per floor, 1,000 total room and marker placements and 4,096 characters per outline. External references, executable markup and action rules are unsupported. The file contains display data only.
