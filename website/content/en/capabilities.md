# What you can use today

| Capability | Current scope |
| --- | --- |
| Room wizard | HA area/device/entity discovery, label filters, room roles and shared bathrooms |
| Calendar | Jewish Calendar future event data; manual fallback; continuous multi-day periods |
| Plan previews | Lighting and separate HVAC profiles, meals, sleep, naps, night/morning phases |
| Visual reports | Event lists, lighting timelines, HVAC grids, JSON and native PDF / Print |
| Observation | Durable plan comparison and standalone 1–48-hour climate studies; collection gaps disclosed |
| Notifications | Optional discovered SMS/app channels and guarded pre-candle app reminders; explicit opt-in |
| Device execution | **Preview → Arm once: mapped lights/switches, fan power and A/C power using the displayed last active mode. Conflicts/tests are informational.** |
| Official HA verification | **Not confirmed. Independent custom integration.** |

## Dependencies, without surprises

The HA frontend, HTTP and custom-panel components host the integration. HA areas are needed for room setup; available climate entities are needed for climate studies. Jewish Calendar is preferred for automatic dates, with manual fallback. Weather, reference thermometers, labels, automation introspection, Twilio and Companion App push are optional. Settings shows detected/missing/needs-setup status and guidance.

Detection is not proof of phone delivery, complete holiday coverage or perfect automation prediction. Actual handset delivery and mobile PDF workflows require installation-specific validation.

## Scheduled power control
The supported command sequence is frozen by one explicit Arm confirmation. Other automations stay active; their conflicts and test history are informational. A/C uses its displayed last known active mode without sending temperature or fan-setting changes. Between events the scheduler monitors deviations without repeated correction; failed individual events do not cancel later commands. Mapping and storage guards, restart delay and missed-event grace remain. Unsupported temperature profiles/handoffs, periodic corrections and live timed acceptance are separate work. Saving or deploying never arms a plan.

See the [maintained roadmap](reference/docs/roadmap.md) and [requirements status](reference/docs/requirements-status.md) for current implementation and validation boundaries.
