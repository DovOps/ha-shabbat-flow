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
In 0.26.1, use **Plan → Preview → Arm**. Preview starts with room/time graphics and lists the exact supported On/Off actions. **Arm this schedule** is the single confirmation. Automation conflicts and missing test records are informational, in collapsed details; no ownership questionnaire or mandatory rehearsal is needed. Optional tests still help check devices. Devices with no commands appear separately under **Not scheduled in this plan**, with guidance for adding fan windows or room/lighting use; they are not reported as unsupported simply because they have no schedule.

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
