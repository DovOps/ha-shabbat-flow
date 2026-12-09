# Make the house part of the plan

Shabbat Flow is an **independent Home Assistant custom integration** for preparing Shabbat and Yom Tov schedules, observing real household device activity, and refining future plans. The release provides planning, observation and explicitly armed On/Off schedules for mapped lights, switches, fans and A/C power. Official HA verification and HACS inclusion have not been established.

## Install the preview

1. Back up your Home Assistant configuration and any previous Shabbat Flow integration/storage.
2. Download the `shabbat-flow-preview` artifact from a successful [checks workflow](https://github.com/DovOps/ha-shabbat-flow/actions/workflows/checks.yml), or build the package from the repository with `python3 scripts/build_ha.py --check --zip`.
3. Extract the versioned ZIP into your HA configuration directory, creating `custom_components/shabbat_flow/manifest.json` without an extra nested folder.
4. Restart Home Assistant, then add **Shabbat Flow** through Settings → Devices & services → Add integration.
5. Open the Shabbat Flow sidebar as an HA administrator. Review **Settings** for detected capabilities. Updates currently require a restart when the integration's Python code changes.

Compatibility is tested against HA 2026.8.2 and 2026.11.2. This is a custom preview, not a production scheduling release. It does not modify existing automations.

## Connect the house you already have

Choose HA areas, then work through the room wizard. Identify bedrooms, bathrooms, common areas and hallways; bind main lights, background lights and HVAC. Link shared bathrooms explicitly. HA labels can narrow device choices. Assigning an area or label in HA makes configuration easier, but never silently authorizes a device action.

Configure the built-in **Jewish Calendar** integration for your location, timezone, Israel/diaspora observance and candle/Havdalah settings. Enable its daily and yearly event calendars. Shabbat Flow reads future candles, sunrise and observance-end data; incomplete calendar data requires correction or deliberate manual entry.

## Prepare a particular weekend or holiday

Choose which rooms will be used, sleeping patterns, meals at home and afternoon hosting. Review the full one-, two- or three-day period. Adjust candle-relative lighting and separate HVAC timings, night/background changeovers, daylight breaks and morning use. Inspect existing automation forecasts as **unmanaged**, not as guaranteed or controlled events.

Export the plan as JSON or use PDF / Print. Review each schedule before relying on it; a preview does not activate any devices.

## Observe and learn

Start a plan observation to compare expected and observed activity, or a separate 1–48-hour climate study. Select HVAC zones, optional reference/weather sources, and associated lights or switches. Devices already On are captured at the start; no toggle is required. State sampling is approximately once per minute, with hourly thermal samples. Unknown intervals remain unknown, and device activity is evidence—not proof of occupancy.

Reports rank zones by sampled active minutes and combine thermostat readings, setpoints, modes, outdoor/reference temperature and activity bands. Download JSON or print the report to PDF. No automatic thermostat calibration is applied.

## Optional reminders and notifications

Settings detects available Twilio SMS UI and Companion App push actions. Both channels are off by default. Select a sender/recipient or app device, enable the desired channel and save. Lifecycle notifications can announce study start, early stop and completion. Report links require an HA administrator login; no public report file is created.

Pre-candle plan reminders are separately enabled app pushes. Configure multiple offsets before candles (defaults: 180, 60, 30 minutes). They send only on the local candle-lighting date while the same-provider issur melacha signal is explicitly Off. Missing data, active issur and excessively late reminders suppress sending. Reminders prompt review; they never activate a plan.

[Room options explained](./room-options.md)

### Home-page overview
Use the green **Open planner with my rooms** button at the top or bottom of house setup. **Rooms at a glance** links to room editors and shows Ready, Draft or Needs attention.

**Plans and studies** shows the saved plan in this browser separately from scheduled/active plan observations and climate studies in HA. A saved draft is not activated device control. Report links open the corresponding run; empty states and unavailable status are distinct.

Selecting rooms in use, naps or meals at home sets the simple day-level **Someone home** choice automatically. Custom partial-day availability is preserved for review. Removing a selection does not automatically mark everyone away.

## Preview and arm the schedule
In 0.27.0, use **Plan → Preview → Arm**. Preview starts with room/time graphics and lists the exact supported On/Off actions. **Arm this schedule** is the single confirmation. Automation conflicts and missing test records are informational, in collapsed details; no ownership questionnaire or mandatory rehearsal is needed. Optional tests still help check devices. Devices with no commands appear separately under **Not scheduled in this plan**, with guidance for adding fan windows or room/lighting use; they are not reported as unsupported simply because they have no schedule.

A/C **On** uses the active mode shown in Preview: the current mode, or the last active mode in retained history (up to 90 days, within the current registered entity lifetime), with a matching captured setting as fallback. **Off** sends an explicit Off command. The mode is frozen with the schedule; no temperature, preset or fan-setting commands are sent. If no previous mode is known and the unit supports Cool, Preview explicitly shows a Cool default. Later observed Heat/Fan modes take precedence in a new preview; an armed schedule stays frozen. A known mode that is no longer supported is still an exclusion. Temperature-setting profiles, external handoffs and unsupported targets remain outside the executable sequence.

Check **ARMED**, the next action and **View armed schedule**. Draft edits do not change it. Other automations remain active and may change a device between events; the scheduler monitors those differences without repeated correction. A failed/unavailable/missed event is recorded and later actions remain scheduled. Identity changes and damaged storage still stop affected control. After restart, the five-minute wait and 120-second event grace remain; obsolete events are not replayed. **Disarm** cancels future actions without changing current states. Deployment never arms a plan.

## Test the actual plan on a weekday

In 0.21.0, preview your saved weekend plan and choose **Rehearse this exact plan**. Select an actual scenario/time and areas. **Run this transition only** uses actions at that moment; **Set up this moment** uses the latest known planned state. Simulate first, inspect the targets and exclusions, then explicitly apply eligible lighting changes while present to supervise. Shared bathrooms need separate selection. Tests never arm the weekend schedule.

Refresh results, record feedback and export the plan plus rehearsal JSON. **Review restore** offers only confirmed changes that have not been changed externally afterward. No automatic restore or restart replay. Real tests require an inactive Jewish Calendar observance signal; unsupported appliances remain simulation-only. Installation and owner hardware acceptance are separate rollout steps.

## HVAC/fan rehearsal and short-day naps (0.22.0)
Immediate rehearsals include HVAC power and mapped room fans. If a unit is Off with no known mode/speed, turn it on in HA with your preferred settings and use **Capture current settings (no device changes)**. Review again before applying. No climate temperature or fan-mode commands are sent; device-side setting resets are reported as failures. Fans need explicit activity windows. Scheduled power control is now available as described above.

New duration-based naps are shortened visibly at the day's end when needed. Invalid clock choices show feedback next to Add nap. Room defaults and existing naps are preserved.

## Practice before your first rollout

Follow the [adoption playbook](adoption.md): map the house, preview, observe, rehearse on a weekday, restore if you test, and arm the supported schedule. Rehearsal is optional for arming. It explains what each action changes and what still needs qualification. In HA, open **Guide** in the top navigation or the rehearsal help link; help opens separately so your draft remains open.

## Temperature-triggered A/C and shared climate zones
In House setup, choose **Temperature-triggered** for an A/C. Cooling only is the default: start above the live thermostat target by 2°C, stop within 0.5°C, with five-minute minimum On/Off times. Thresholds, units and minimum times are configurable. Automatic heat/cool and a target frozen at arming are optional. No thermostat-target or fan-setting commands are sent.

Preview shows **conditional allowed windows**, not guaranteed On timestamps. Readings are checked once per minute; unavailable or hour-old entity reports prevent starts. A managed unit stops on sensor loss after its minimum On time. A detected external power/mode change pauses that window, including its ending Off. Disarm leaves devices as they are. The execution report records temperature decisions and command outcomes.

For an open-plan living/dining space, keep the physical A/C assigned once. Link the other lighting area through **Shared climate zone**; overlapping demand is merged so one room cannot end another room's A/C window. Lighting keeps each area's own assignments and times. If HA has only one area, **Add separate planning area** creates a Shabbat Flow lighting area without changing HA's area registry or existing automations. Assign its switches explicitly, and link its climate source to the original area.

Changes apply to new planner snapshots. Existing drafts and armed schedules remain unchanged. Saving setup, previewing and installing this release never arms anything.


### Change A/C behavior in the weekly plan
In **Plan → A/C behavior for this plan**, choose **Scheduled On/Off**, **Leave unchanged**, or **Temperature-triggered** for a room's A/C. The choice applies across the whole dated plan, while room-use and meal times still determine its windows. Temperature mode exposes direction, target source, thresholds, units and minimum On/Off times. Shared rooms display one choice for their physical A/C; lighting stays independent.

Changes affect this draft only. They invalidate Preview, so preview again before Arm. Use **Save draft in this browser** to keep them; reload/export preserves them. No return to House setup or new plan is needed for an A/C already mapped in this draft. House defaults and already-armed runs stay unchanged. Selecting a behavior alone adds no timing windows. New workspaces retain mapped, unscheduled A/Cs as **Leave unchanged** candidates; older drafts cannot invent missing device mappings.


### Try it before arming
In Preview, **Try it in a room first?** appears immediately above Arm. **Try this schedule now** opens rehearsal and loads this preview’s actual moments without changing devices. Choose rooms and a moment, simulate, select devices and explicitly confirm Apply only when present. **Set up this moment** includes the last planned state; **Run this transition only** includes only changes at that instant.

**Back to preview and arm** refreshes the visual schedule and readiness without changing your draft or arming anything. Your room/moment choices remain when you reopen the same rehearsal. Testing is optional; restore is separately reviewed, never automatic. Existing automations remain active. A/C power rehearsals do not exercise temperature-triggered control. Review now also handles an already-Off A/C or fan without captured settings; failed simulations bring their explanation into view.

## Shared outdoor A/C systems (0.27.0)
Version 0.27.0 adds **Shared outdoor A/C systems** under the weekly plan's A/C behavior section. Group indoor units by their actual outdoor connection, including units you leave unchanged. This is different from sharing one indoor A/C between two rooms; lighting remains separate. Existing plans are not grouped automatically.

Choose **Cool**, **Heat**, or **Choose from forecast reference** for the entire period. The forecast option uses a temperature you enter for those dates and an adjustable threshold; it does not fetch weather. Missing or different-date input uses the displayed fallback. The decision is frozen when armed.

**Skip conflicting requests** is the default. **Use the selected system mode** changes scheduled On commands to that direction. Temperature-triggered units still require temperature demand in the selected direction; a cold room will not start cooling merely because it requested heating. Off commands remain scheduled.

Before a start, the executor checks all configured members. An opposite or uncertain mode, unavailable/stale state or changed mapping skips that start without changing another unit. Scheduled skips wait for the next event; temperature control can retry in its window. Preview explains the policy and skipped starts. These rules govern scheduled execution; immediate supervised rehearsals and outside automations remain separate. Membership must be complete for this protection to cover the physical system.

Before creating groups, answer **Do all your A/C units share one outdoor system?** Choose **Yes — all on one outdoor system** to fill one group with every A/C mapped in this plan, including those left unchanged. Then choose the system policy. **No — choose groups** opens manual grouping. Shared-room aliases are counted once; lighting and timing stay unchanged.


### Activity history and stopping a schedule
Open **3 · Armed status**, find the saved schedule, and select **Disarm future actions (leave devices as they are)**. From Plan, **Review control and disarm** also opens this screen. Disarm cancels future commands without turning devices off or restoring earlier states. A command already sent may finish; the confirmation shows how many commands are still in flight when applicable. The linked observation continues independently. Open its report to stop observation separately; stopping observation does not disarm scheduled control.

Version 0.27.0 places Disarm above the schedule diagnostics and records confirmed workflow outcomes in Home Assistant **Activity**, under **Shabbat Flow**: generated previews, armed/disarmed schedules, observation and climate-study starts/stops, and supervised rehearsal/restore starts/stops. A rehearsal start means accepted for execution, not that a device has already changed. Preview remains non-actuating. Validation during saving, navigation and status refresh does not add entries.

Entries carry the authenticated user context and concise run/plan identifiers, without room lists, temperatures or free-form notes. Activity follows Home Assistant Recorder retention and filters. If Activity is unavailable, the workflow can still proceed; the saved run status and execution ledger remain the source of truth.


### Before your first armed weekend
1. Check the upcoming dates, timezone, room use and each important transition in Preview: preparation/candle lighting, meal, night handoff, morning and final Off. Check actual eligible actions and suppressed starts, not just the graphical intentions.
2. Confirm physical outdoor-system membership. Use the single-system shortcut only when all mapped units really share it, and include units left unchanged. For an initial trial, select an explicit Heat or Cool policy and inspect the suppression/alignment result; forecast reference is manual. Existing external controllers can still change modes.
3. Reuse successful rehearsals; repeat changed rooms or moments, especially night handoff and required Off commands. Immediate A/C rehearsals do not enforce shared-outdoor policy or exercise temperature-triggered scheduling; avoid requesting opposite modes on a shared system.
4. Before relying on scheduled control, run a short supervised weekday plan on a noncritical light, then compatible A/Cs if needed. Verify real On/Off times, device state and execution ledger. A thermal trial should demonstrate demand above the configured band, stopping at target, and minimum dwell; leave that mode out of this weekend if not yet proven on the unit.
5. During that trial, use Armed status to disarm before a later event. Confirm the event never runs, current device states remain unchanged, and observation can be stopped separately. Check Activity for preview/arm/disarm entries. A start entry alone is not command confirmation.
6. Return to the actual weekend draft, regenerate Preview after the final changes, and arm only that dated plan when satisfied. Confirm ARMED, included devices and next action. Editing the draft afterward does not change the armed snapshot.

Tests are recommended acceptance checks, not new eligibility gates. No deployment automatically runs a trial or arms the weekend plan.

### One direction for your A/C system

In **Settings → A/C system settings**, enable instance defaults. If every mapped A/C shares one outdoor system, select **All mapped A/Cs share one outdoor system**, then **Cooling only** or **Heating only**. Choose whether opposite scheduled requests use that direction or are skipped. Dynamic is offered when groups are configured per plan; it never overrides a shared group's fixed direction. No device changes when Settings is saved.

New plans inherit these settings. For an existing weekly draft, use **A/C behavior for this plan → Apply A/C settings to this plan**, then generate Preview again. The one-system option replaces the draft's outdoor grouping with all mapped A/Cs, including units left unchanged. Room behavior, lighting, timings, thermostat targets and thresholds are preserved. Saved and armed plans are not changed by saving Settings; armed rules remain frozen.

Heating only starts below target minus the start deviation and stops when temperature returns inside the smaller stop band. It never requests cooling. Dynamic allows either direction only within the plan's outdoor-system restrictions. With alignment enabled, each room shows its governing system direction and retains its own temperature settings. Turning off instance defaults affects future inheritance; it does not strip protection from an existing draft.

### Find an area that is not included yet

**Rooms at a glance** lists included areas. On **Review house setup**, scroll past the room summaries and choose **Choose rooms**. Set **Rooms to show → All rooms**, select the existing area, then choose **Save selection & continue**. Choose Hallway as its type, assign main and night/background lights, and open **Night, morning and meal lighting**. Labels help find devices but do not add them to a schedule by themselves. House setup changes do not automatically refresh an existing weekly draft.

### Physical systems in Settings; direction for this Shabbat (0.29.0)

Configure outdoor-system membership once in **Settings → A/C system settings**. Enable **Use saved A/C system setup**, then choose **All mapped A/Cs share one outdoor system**, or **Separate outdoor systems / independent units** and name each system with its indoor units. Include units that may be left unchanged during a plan. Units outside named groups remain independent. Save the setup. Weekly plans show membership without editing it; they still let you choose which units participate and the system’s fixed direction.

On **House setup**, **Cooling or heating for this Shabbat?** shows the upcoming dates and your saved choice or default. Choose Cooling or Heating and **Save direction for this Shabbat**. This saves a choice for exactly those dates, independently of the permanent house default. New plans inherit it. Existing drafts require **Apply A/C settings to this plan**, then a new Preview. Armed schedules keep their frozen rules.

For guidance, expand **Optional weather guidance**, select an existing HA weather source for your home area, and click **Check forecast and suggest**. The source must support hourly forecasts for the whole period. The screen shows daytime (07:00–19:00) and nighttime ranges, coverage, retrieval time and the configured/current thermostat targets. Missing targets use an explicit 21.5–22°C comfort band. Heating is suggested only when both periods are fully covered and even the warmest forecast is at least the heating margin below the lowest target (3°C by default). Above-target or mild/mixed forecasts favor cooling. Gaps or a forecast that does not yet reach the weekend produce no recommendation; you can still choose manually.

**Use this suggestion** only changes the selection. Saving remains explicit. Forecast refresh never changes the saved direction; no weather checks or mode reversals run during Shabbat. Outdoor temperature is guidance, not a prediction of room temperature. Existing automation ownership and shared-system interlocks remain unchanged. Settings and forecast checks never arm or switch devices.


## Common areas in the weekly plan (0.30.0)

Below **Will someone be home?**, use **Common-area lighting for this plan** to review hallways, bathrooms and shared rooms. Main lights and night/bookshelf lights are listed separately. **Include scheduled lighting** uses the room's configured rules; **Leave lighting unchanged** removes that area's lighting commands for the entire weekly plan, including activity windows and final Off. A/C and fans keep their separate choices. Inclusion does not turn anything on now or invent lighting times.

**Needs lighting times** means the draft has mapped lights but no lighting rules. **Finish room setup** identifies disabled or incomplete areas. Use **Open room setup (new tab)**, enable the area if needed, map its lights and configure **Night, morning and meal lighting**, then save. Return to the existing draft and choose **Apply this room’s saved lighting**. This refreshes that area's lighting while preserving meal/bedroom times, A/C choices and other rooms. Generate Preview again to see actual actions; home and meal choices still determine which rules run.

On Preview, **Save draft**, **Export PDF / Print**, **Browser Print** and **Export plan** are available above the schedule. Save draft stores it only in this browser. None of these actions arms anything. Available in version 0.30.0.


### Find areas needing attention (0.30.2)
Lighting areas are grouped into **Bathrooms**, **Hallways** and **Common areas**, with total and attention counts. **Show only areas needing attention** starts selected when any area needs setup or lacks timing for included lights. A room with nightlight timing but no main-light timing is included in that review. Lighting deliberately left unchanged is not flagged for missing timing. Clear the filter to see every area; configured room details start collapsed. Filtering and expanding groups only change the view, never the schedule. Available in version 0.30.2.


**Hallway nightlight default:** when a hallway has selected night/background lights and no existing lighting policy, they default to **Evening-to-morning while home**, from candle lighting to sunrise. Main lights remain separate. Explicit phase choices, including None, and existing whole-home or bathroom-night policies are preserved. Review the offsets in room setup. In an existing weekly draft, use **Apply this room’s saved lighting**, then generate Preview; installation alone does not change that draft or arm it.

## Armed schedule reminders (0.31.0)

In **Settings → Armed schedule reminders**, enable reminders and select the Companion App devices that should receive them. You can also enter SMS recipients, one international number per line (for example, `+12025550101`), and choose an existing SMS sender below. App push, SMS, or both are supported. Choose the message language and **Save**. Saving sends no test and does not change the armed schedule. These recipients are separate from observation/study alert recipients; the sender and language are shared.

Reminders run on Friday at **09:00** and **two hours before candle lighting**, using the frozen armed plan's timezone and candle times. Each recipient gets an independent attempt. Only armed/running schedules qualify; approved drafts and rehearsals do not. **Disarm** in Preview stops future schedule actions and cancels future reminders. A message already submitted cannot be recalled.

Notifications default off until you select recipients and enable them. HA must be running and the chosen notification provider available near the due time. The two-minute grace period avoids late catch-up messages; a schedule armed later does not produce an old morning reminder. Recent notification history shows recipient-specific outcomes. “Submitted/unconfirmed” means the provider accepted the service request, not proof that a phone received it. Version 0.31.0 must be installed for these controls; publication of these docs alone does not upgrade an installation.

## Read the armed plan (0.32.0)
Choose **View armed plan / PDF** beside the execution status in House setup or on an execution card. This opens the exact frozen schedule, even if the weekly draft has changed. It shows the current armed/disarmed status, period, candle and sunrise times, room timelines and a chronological list. Filter by room or lights/A/C/fans.

Teal means scheduled On; grey means Off or a closed temperature window; purple means temperature control is allowed. Hatched time means no command has occurred yet, not that the device is off. A/C windows show the frozen direction, thresholds and minimum run/rest times; they do not promise continuous operation. Device availability, other controllers and execution safeguards can affect outcomes. A device with no later Off is explicitly identified.

**Download full plan PDF** saves every room, regardless of the filter. **Print this view** prints the filtered screen. Saved copies record their export time and status; reopen the app to check current status. Viewing, filtering and exporting do not change or re-arm the schedule. **Manage / disarm schedule** returns to the existing execution controls.

Friday armed reminders open this exact view: tap the app notification, or the SMS link when a secure external Home Assistant URL is configured. Normal Home Assistant authentication still applies. If that run was disarmed, the view says so. Version 0.32.0 must be installed for the new view and links; publishing these docs alone does not upgrade the integration.

## Nightlights with an existing morning shutoff (0.32.1)
**Existing HA automation — schedule On only** now permits the nightlight On commands in command-sequence execution. The planner does not create an Off command or correct the device after another controller switches it off. Preview and the armed view/PDF explain the external morning shutoff; its operation and cutoff time are not verified by this setting.

An already armed schedule remains frozen through this upgrade. To replace it, open the same dated saved weekly draft, generate Preview, and check both the nightlight On times and the rest of the executable list. Keep **Who turns night lights off in the morning? → Existing HA automation — schedule On only**. Once satisfied with the replacement preview, use **Disarm** on the current run, then **Arm this schedule** on the reviewed replacement. Confirm the new run is ARMED and its visual timeline includes the nightlights. Disarm stops future commands without switching current devices. Do not leave two overlapping runs armed.
