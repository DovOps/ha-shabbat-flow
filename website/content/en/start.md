# Plan, review, rehearse and arm

Start in **This period**. The app separates your editable browser draft from every saved armed schedule. Saving a draft, previewing it or upgrading the app never changes an armed plan.

## Install and check available integrations

New here? Follow [Install and update](install.md) first. Then open **Shabbat Flow → Settings → Connection health**. It shows what is detected, ready or needs setup. Detection does not install integrations, enable notifications or prove that a real message/device action will succeed. Refresh after changing HA configuration.

| Capability | Recommended starting point | Needed? |
| --- | --- | --- |
| Shabbat/Yom Tov dates and zmanim | Built-in [Jewish Calendar](https://www.home-assistant.io/integrations/jewish_calendar/) | Preferred; manual dates remain available |
| Outdoor weather and hourly forecast | Built-in [Meteorologisk institutt (Met.no)](https://www.home-assistant.io/integrations/met/), often present after HA onboarding | Optional; other compatible HA weather entities can work |
| Phone notifications | Official [HA Companion App](https://www.home-assistant.io/integrations/mobile_app/) | Optional |
| SMS | Built-in [Twilio](https://www.home-assistant.io/integrations/twilio/) plus [Twilio SMS](https://www.home-assistant.io/integrations/twilio_sms/), or [Twilio SMS UI](https://github.com/manjotsc/ha-twilio_sms_ui) | Optional; choose one delivery route explicitly |

For **Jewish Calendar**, use HA Settings → Devices & services → Add integration. Verify location/timezone, Israel/diaspora and your candle-lighting/Havdalah options. Enable daily/yearly calendar entities and include sunrise, candle lighting and Havdalah events. Review the resulting dates in Shabbat Flow; a provider being detected is not a review of your chosen calendar settings.

For **Met.no**, reuse the existing weather entity if available. Otherwise add Meteorologisk institutt through HA's integration screen; it needs no API key. Check its location. Shabbat Flow can show outdoor readings and request hourly forecasts when supported; “weather ready” does not guarantee forecast coverage for the whole plan. A forecast is not a room-temperature sensor. Suggestions require explicit adoption.

For **SMS**, version 0.40.0 adds the native Twilio route alongside the existing UI extension. Follow HA's native Twilio and Twilio SMS configuration instructions; setting up the base Twilio integration alone is not enough. Give the SMS notifier a distinct name, then select its `notify.<name>` action in Shabbat Flow Settings → Notifications. Its sender stays configured in HA. With Twilio SMS UI, select a configured sender number instead. The extension's setup is separate from HA's built-in integration; use its linked installation instructions and check Settings detection. Shabbat Flow does not collect Twilio credentials or automatically switch providers. Select recipients and enable only the notification types you want. SMS uses your Twilio account and its billing; successful submission does not prove delivery.

You can start with lights and manual dates and add optional weather, climate or notifications later. No weather or SMS subscription is required by Shabbat Flow itself.

## Before you start: organize Home Assistant

A little organization in HA makes room setup, device selection and schedule review much easier. Start with one room; you do not need to reorganize the whole house first. The examples below are fictional and use generic room names.

### Rooms tell you where; labels tell you what

In **Home Assistant → Settings → Areas, labels & zones**, create areas such as Guest bedroom, Living room and Upstairs hallway. Group areas into floors if useful. Under **Settings → Devices & services**, check the device/entity area and give controls recognizable display names. If a device exposes controls for different rooms, check the individual entity's area too. You do not need to rename entity IDs just to make the names clearer.

Create optional labels in **Areas, labels & zones → Labels**, then apply them to the relevant entities or devices. Prefer entity labels when different controls on one device have different jobs. Label areas separately if you want room-type suggestions.

| Fictional example | HA area | Suggested label | Shabbat Flow selection |
| --- | --- | --- | --- |
| Guest bedroom ceiling light | Guest bedroom | Main lights | Main lights |
| Guest bedroom low lamp | Guest bedroom | Night lights | Night lights |
| Living room wall lights | Living room | Main lights | Main lights |
| Upstairs hallway low light | Upstairs hallway | Night lights | Night lights |
| Guest bedroom independent fan | Guest bedroom | Fans | Fans |

A label describes the intended role, not the current brightness or a guaranteed capability. Only call something a separate night light if it has an independently controllable entity. A relay powering both a light and fan still operates both; labels cannot separate them.

Back in **Shabbat Flow → House setup → Use HA labels to simplify setup**, map your chosen labels to the matching filters. Names are up to you; no exact label spelling is required. Optional area labels such as Bedroom, Common area, Bathroom and Hallway help narrow room choices. Review the suggested room type and explicitly select the devices, then save. Use **Show all** if a filter hides a control. Labels do not automatically enroll or arm devices. These controls are in House setup; HA's own Settings is where you organize the registry.

See HA's [area organization](https://www.home-assistant.io/docs/organizing/areas/) and [label instructions](https://www.home-assistant.io/docs/organizing/labels/) for the current editing steps.

Labels are additive: keep labels you already use and add another only when useful, or select an existing label in Shabbat Flow. Saved device mappings use HA registry identities rather than label/display-name text. Renaming or relabeling does not discard those selections. Deleting and recreating a label may require selecting the replacement filter; replacing a physical device or moving it needs review. New matching entities remain candidates, not automatic selections. Refresh House setup after HA changes; existing drafts and armed schedules keep their snapshots.

### Match climate setup to the real equipment

**One independently controlled unit per room:** map its climate entity to that room once. Check its reported temperature, target and supported modes. A temperature sensor is a reading, not a thermostat or an independently controllable zone.

**One thermostat for a whole floor:** keep that physical climate entity assigned once in its owner area. In other served rooms, choose that area's shared climate source in House setup instead of assigning the same thermostat again. Their lighting remains independent; linked room demand windows combine for the one climate zone. One room finishing its window does not end demand from another linked room. The thermostat's HA location alone does not establish which rooms it serves, and floor grouping does not create these links automatically. Room-use choices are planned demand, not detected occupancy; the app cannot provide different temperatures to rooms without independently controlled equipment.

Choose the zone's policy deliberately: **scheduled power**, **temperature-dependent power within allowed time windows**, or **leave unchanged**. Temperature-dependent operation uses the climate entity's reported temperature and the reviewed live or frozen comparison target; it does not send new thermostat setpoints. It is not a schedule of “set the floor to 21° at bedtime.” If your central thermostat should keep its own program, leave it outside Shabbat Flow control and start with lighting. Review shared-system conflict-clearance settings too: an explicitly enabled clearance option can authorize Off for mapped units otherwise left unchanged.

**Several room units sharing one outdoor system** is a different arrangement: keep each room unit's identity and configure the shared outdoor-system direction under **Shabbat Flow → Settings → A/C system settings**. Do not use that option as a substitute for linking rooms served by one thermostat.

Before arming, review the combined climate windows, exclusions and lighting for one small scope. Preview and changing setup do not update an existing armed schedule. Keep existing thermostat/HA automations in mind; they continue to operate.

## 1. Set up the house once

Open **House setup**. Map each room's main lights, night lights, HVAC and independent fans. Choose Bedrooms, Common areas, Bathrooms or Hallways; link shared bathrooms explicitly. Review permanent timing and device choices. Use **Settings** for climate policy, dependencies and optional notifications.

## 2. Prepare this dated period

In **This period**, check the dates, time zone, candle lighting and end time. If a schedule is already armed, open **View armed schedule** first.

- **Prepare this period** starts fresh from House setup. Use this for a first plan, a holiday or several consecutive days.
- **Use my usual Shabbat** starts a new draft for a single upcoming Shabbat using your [saved choices](room-options.md) and this week’s times. Choose it only if someone will be home throughout, including preparation.
- **Resume saved draft** continues the draft for these dates in this browser. **Open earlier draft** keeps its original dates.

For a single Shabbat, choose **Home for both family meals** or set dinner and lunch separately. To add a nap, open a bedroom, choose **+ Nap**, then **Apply to draft**. **Full planner** edits the same draft and lets you set partial days at home, exact times, guest arrangements and activities.

Weekly edits stay with this draft. Use **Save draft** to keep it in this browser. There is no automatic save or arming. Choose **Review plan** to check what will run before you arm it.

For guests sleeping in a common room, choose **Use as sleeping area** or **Add temporary room usage**. Set the exact From/Until dates; the observance day may begin the previous evening. Defaults are lights off and sleeping comfort. Keep selected night lights on their ordinary policy if needed. This assignment changes only the dated plan, not House setup. Copy day does not copy temporary assignments.

## 3. Review lighting room by room

Choose **Review lighting**. Filter Bedrooms, Common areas, Bathrooms or Hallways, then a room and dated evening/overnight or daytime window. Use Previous/Next room to walk through the house. Main and night lights have separate rows; open **Exact intervals and reasons** by tap or keyboard.

Temporary sleeping intervals stay under the room's permanent category. Their end summary shows actual compiled lighting commands, or explains when no command is planned. Excluded/unscheduled lights are not shown as Off. A hatched interval means no planned state has been established.

Use **Show planned state at → Inspect time** to check a particular moment without touching devices. Times use the plan timezone. Ambiguous clock-change times require another unambiguous time. Full-plan PDFs include all rooms regardless of the interactive filters.

**Visual home review (0.41.0 milestone).** In a build that includes this feature, open the completed preview and select Visual home review. Scrub to a moment, play the scheduled changes, choose layers and open a room. Optional Floorplan uses a private layout; Rooms requires no drawing. See [capabilities](capabilities.md).

## 4. Optionally rehearse

**Rehearse these rooms at this time** carries room selection and time into rehearsal. Opening it does nothing to devices. Preview the test, choose eligible devices, review current conditions and confirm before applying real changes while present. You can move the target time and review again. Restoration is a separate reviewed action, never automatic. A/C power tests do not simulate temperature-triggered control. **Return to draft** or **Return to armed plan** takes you back to the source.

## 5. Review and arm

Review the complete schedule, devices and exclusions, then explicitly arm. The saved plan freezes the exact reviewed schedule. The **Armed plans** navigation badge counts armed/running schedules. Open **Review lighting** or **View schedule / PDF** to inspect that saved version, rather than a newer draft.

Before execution starts, **Make changes** prepares a replacement draft. Review and confirm the replacement; the current armed plan remains in place until the guarded replacement succeeds. If eligibility has changed or execution has started, replacement is blocked. Do not disarm first as a routine editing step.

## 6. Review what happened

Use **Reports** for retained observations and climate summaries. Replaced reports link to their successor; history is optional. Compare recorded evidence and collection gaps, record what worked and a change for next time. Observed state is not proof of occupancy or the source of a device change.

Other controllers remain active. Scheduled control and rehearsal follow their own safeguards. Installing an update does not certify physical-device or Companion App behavior; validate your installation gradually using the [adoption guide](adoption.md).
