# Room options explained

A preset fills several lighting settings at once as soon as you select it. It replaces the related phase settings below, not your device selections or HVAC settings. The selector returns to Current / custom settings so you can fine-tune them. Save & next commits the room; no device is controlled.

## Area type

### Bedroom

Bedroom: sleeping profiles control bedtimes and HVAC; extra night/morning phases are optional. Select actual overnight use in the dated plan.

### Common Area

Common area: combine meal lighting/HVAC, night changeover and an optional daylight break. No sleeping purpose or bathroom link is required.

### Bathroom

Bathroom: demand comes from linked rooms or anyone-home use. Its own daylight and optional night-light policy controls changeovers.

### Hallway

Hallway: configure circulation lighting with a night changeover, optional morning window or always-on access light. Review the preset before saving.

### Legacy shared/service area — choose its type

An older shared/service area needs an explicit type. Choose Bathroom, Common Area or Hallway after reviewing its existing settings.


## Apply a starting preset

### Current / custom settings

Keep the current settings. Choose another preset only to replace the phase defaults.

### No night or morning phase

Disables the added night and morning phases and evening main-light phase. Existing room-use and meal bindings remain.

### Evening → background lighting

Starts background lights after recreation or the evening meal ends; ends one hour before sunrise. Requires recreation use or an evening meal binding.

### Kitchen: main → night → morning main

While home: main lights before the changeover, night lights from candles +6 hours until sunrise +2 hours, then morning main lights. Review the main-off option and overlaps.

### Hallway night lighting

Night lights from candle lighting until one hour before sunrise; main lights off at the night transition. Does not enable meals or HVAC.

### Always-on access lights

Keeps main lights on whenever the plan says someone is home. No night/morning swap—useful for an entrance or an always-needed light.

### Hallway Day / Night / Off

Main lights before entertaining ends, then night lights until sunrise −1 hour. Morning main lights run from sunrise +2 to +4 hours.

## When should night lights run?

These phases are available for bedrooms too. Sleeping profiles also schedule bedroom lights: review overlapping demands in Preview. For an ordinary bedroom, keep these extra phases off unless you intentionally want night/background or morning lighting.

### Follow existing room-use lighting

Adds no separate night-light window. The room-use profile and other enabled phases still apply. This does not mean turn every light off.

### After recreation use ends, until morning

Starts after this room’s recreation window or evening meal finishes. Set the end relative to the next sunrise. Use this when background lighting should follow activity in this room.

### Evening-to-morning while home

Starts at your offset after candle lighting, regardless of meal end, only during planned home availability. Ends at the sunrise offset unless an existing automation owns the shutoff.

### At end of entertaining, while home

Uses the plan’s derived end of entertaining rather than a fixed candle offset. Night lights run only while home; main lights switch off at that transition.

## Who turns night lights off in the morning?

### Planner — use sunrise offset

The plan includes a night-light off event at the configured sunrise offset.

### Existing HA automation — schedule On only

The plan turns night lights on but leaves their morning shutoff to your existing automation. Check that automation separately; this does not create or enable it.

## Daytime lighting

### Always on while needed

Keep the light needed throughout its demand window. This is not necessarily the entire observance: room links and home availability determine demand.

### Daylight break

Add a daylight break: off after sunrise and back on before sunset, only within the existing demand window. Review the two offsets.

## How should this HVAC be scheduled?

### Do not schedule this HVAC

No HVAC events are generated for this room, even when a unit is selected.

### Schedule On/Off only — preserve settings

Schedule on/off only. Keep the unit’s heat/cool mode and target temperature. Future execution requires a verified resume-capable adapter.

### Use a specific heating/cooling profile

Choose the heat/cool mode, target temperature and fan settings explicitly, or copy usable current settings.

## When are its lights needed?

### During this room’s use window

This bathroom is needed only while this linked room is in use; other linked rooms can extend the combined window.

### Throughout Shabbat / the continuous holiday when this room is used

If this linked room is used, request bathroom lighting for the whole observance, subject to its daylight/night policy.

## Nap and late wake-up defaults

Clock times use the local date of that day’s sunrise. A nap must end after it starts and within that day. End of day means that selected segment, not the end of a multi-day holiday. Review the resolved dated times in the plan. Existing defaults remain unchanged until saved.

Choose **After sunrise** or **Local time of day** for nap start and late wake-up. For example, 14:00 is a fixed afternoon nap; 07:00 after sunrise moves with the seasons. Nap end can use a duration, a clock time, or the selected observance-day boundary. Defaults are applied when adding a new nap; existing dated naps do not change. The dated plan also offers an explicit end-of-day button and editable start/end times.

Offsets use **HH:MM**: `06:00` after candles is six hours later; `-01:00` relative to sunrise is one hour earlier. `00:30` is thirty minutes. Clock-time fields use the local time zone. Review the full schedule for overlaps; independent meal or room demands can keep a light on.

Icons use HA area/entity assignments when available. Standalone examples use decorative fallback symbols; labels are never replaced by icons.

## Flexible activities and comfort (0.17)
In the dated planner, open **Activities, fans and comfort**. Existing saved choices are unchanged until you edit and save the plan.

- **Meal duration preset:** choose Very early/short, Family or Entertaining/guests, then edit duration and cleanup. The meal start stays as configured; Custom restores the original meal times.
- **Activity window:** choose a room, lights and optional HVAC for recreation or bedroom playtime. Multiple windows are allowed. Use local times or candle-lighting/sunrise/sunset offsets; alternatively follow a meal including cleanup. Playtime overlapping sleep requires explicit review.
- **Hallway/service lighting:** start with night-only, daytime or whole-period timings. Release may request Off or defer to an existing automation. Excluding a device does not turn it off.
- **Load replacement:** removes all other plan demands for that device across the period. Add every desired replacement window, including sleep, before saving. Use this for a secondary circuit that should follow only selected meals or activities.
- **Bathroom daylight:** mark suitability in room setup, then explicitly choose a daylight break. The app does not infer windows or change an existing policy automatically.
- **Independent fan or outlet:** import a device from HA into this plan, choose its room and semantic type, and add a window. Fans and appliances are preview/track-only; declaring resume behavior does not qualify hardware for control.
- **Temperature-gated HVAC:** select a comparison target, cooling/heating interpretation and sensor. The default candidate is the A/C room reading. The target is only a comparison, never a thermostat command. Explicitly replace other demands first. Missing evidence is Unknown; conditional windows are not guaranteed On bars. Observation records shadow decisions without actuating devices, and measurement freshness remains unverified.
- **Feedback:** classify exceptional periods, intended new behavior, configuration differences, comfort issues or missing evidence. Notes travel with the saved/exported plan; they do not automatically alter future plans.

Save a new dated plan and inspect the full preview before starting observation or explicitly approving its supported actions for scheduled execution.


## Reports and the review loop

The planner keeps Preview, Save draft, Observe setup and Export in its top command bar. Extra activities and advanced settings are collapsed. **Save draft** saves in this browser; it does not start observation. **Observe** freezes a separate copy in HA and records the chosen period without controlling devices.

Open **Reports**, next to Settings, for all retained plan observations and climate studies. Filter by study type, status or missing reviews; open a report or export PDF/JSON directly. A performance summary is available for every recorded period, automatically when it completes. A stopped/running study is partial. A period without observation has no invented report.

State agreement compares assessed device-minutes, not automation execution success or occupancy. Unknown and unplanned minutes remain separate. Room breakdowns help identify which area deserves review; thermal evidence and existing-automation context remain in the report. Climate-only studies have no plan-agreement score.

After the period, rate overall fit, lighting and HVAC comfort, then record what worked, what differed and one next adjustment. Mark the period ordinary, exceptional or uncertain. Route the improvement to **My settings / future plan** or **Application / requirements**, and track it as proposed, applied to future settings, deferred or dismissed. Marking it applied is your report; it does not change settings in HA.

Save the review explicitly. Updates use revision checks so another tab cannot silently overwrite a newer review. Up to ten previous versions remain visible; Clear review removes its ratings, notes and history without deleting the observation. Reviews inherit the study’s retention: up to 20 runs and 90 days after completion. Export important records before they expire.

Full JSON, PDF and review-bundle exports include saved feedback. Use a review bundle with your chosen analysis tool or coding agent to discuss improvements. It contains private household details: remove or generalize these before copying into a public issue or requirement. Nothing is submitted to GitHub or applied automatically. Multi-person feedback, comparable-period trends and automatic proposals remain future work.

## Saved PDF downloads
In Home Assistant, **Generate saved PDF** creates a real file on the HA host. Wait for the ready message, then choose **Download PDF**, **Open PDF**, or **Share / Save to Files** if supported by your phone. It does not require the Companion App to open a print dialog. Browser Print remains available on the report.

Files stay private behind administrator authentication. Reports include the saved feedback, not unsaved form edits. Generate again after evidence or feedback changes. Retained report files follow report expiry; preview files expire after 24 hours. The cache is capped at 40 files / 64 MiB, so older files may need regeneration. Nothing changes your devices. Phone opening/sharing behavior still depends on the Companion App and operating system.

## Permanent room fans
In **House setup → Edit room → Fans**, select the native fan entities or switches powering fans. Leave the list empty in rooms without fans. Assign the controls to the correct HA area; optionally label those entities or devices **Fans** and select that label under **Use HA labels to simplify setup**. Labels only filter candidates and never select devices. Show all devices for the room when needed.

Save the house setup. New dated plans carry these fan assignments into **Activities, fans and comfort**: add an independent fan activity window, select the room and fan, and choose start/end and release behavior. Fan assignments alone do not create a schedule. Existing dated plans remain unchanged; use their device import or create a new plan. Fan timing is independent of A/C and does not change speed or oscillation. Independent activity windows remain preview/observation-only.

## Temporary sleeping without changing the room type

A common room can be used for sleeping for one dated interval. Add it in the period plan, not House setup. Its permanent category and mappings stay intact. Review the exact From/Until dates, inherited sleeping timing and night-light exceptions. “Send no planner commands” leaves the interval without planner commands; “Follow ordinary room policy” retains the ordinary schedule. Neither option guarantees what external automations do. End-of-interval lighting is shown in Review lighting using the actual compiled commands.

## Check the result before arming

Use Review lighting for Bedrooms, Common areas, Bathrooms or Hallways; select a room and time window. Main lights and night lights stay separate. Inspect a time without changing devices, or carry the rooms and time into an explicitly confirmed rehearsal. Saved-plan review uses frozen events and never recompiles from new house defaults. For edits before execution, use Make changes and the guarded replacement flow; changing a draft alone never updates an armed plan.

## Sleep fan defaults and overrides — 0.41.0 milestone

In a build with dated sleep fan controls, open **House setup → Fans** for a sleeping room. Choose On during sleep, Off at bedtime or Leave unchanged for each mapped fan. New dated plans inherit that choice; existing drafts and saved schedules retain their settings.

For a particular night, choose the room's sleep profile and its **Fan during sleep** option, or reset to the room default. On during sleep requests On and Off at the boundaries; Off at bedtime requests only Off. Leave unchanged requests no sleep commands. These controls are independent of A/C and require the usual device review and approval.

## Visual home review and HVAC ranges — 0.41.0 milestone

The complete preview includes a whole-period HVAC chart with allowed temperature-control windows, direction, start and stop thresholds, and the time thermostat targets were read. Select an HVAC unit for minimum On/Off timing and policy details. Open the visual home review and select a room to inspect the same eligible ranges alongside the device commands. The timeline follows the planned instant while target readings retain their own timestamp.

The [visual review guide](https://github.com/DovOps/ha-shabbat-flow/blob/main/docs/visual-home-review.md) covers playback, private layout format, filters and visual PDF output.
