# Functional parking lot

Ideas for future specification and review, not implemented capabilities or a commitment to ship. Existing scheduling and armed plans are unchanged. Promote an item to an implementation feature only after its scope, device mappings, timing semantics, risks and acceptance tests have been agreed. Track UX/distribution work separately in the roadmap.

| ID | Idea | Possible intent-based journey | Status |
| --- | --- | --- | --- |
| FUT-001 | Hot water / boiler On–Off for Yom Tov | Choose dated hot-water preparation windows for planned showering; review exactly which boiler receives commands and when | Parking lot; boilers are not configured or controlled |
| FUT-002 | Optional shutters / trisim | Choose rooms in use and desired shutter behavior around overnight sleeping, wake-up, sunrise or sundown | Parking lot; automatic shutter control is not implemented |

## FUT-001 — hot-water preparation

Potential inputs: explicit Yom Tov segments, requested availability windows, preparation lead time, one physical boiler shared by relevant rooms, and independently reviewed On/Off actions. Sharing a bathroom or selecting a meal must not implicitly enroll a boiler.

Questions before implementation: supported relay/water-heater interfaces; power versus heating permission and temperature controls; existing timers/manual overrides; installation-specific operating limits and maximum enabled duration; known/unknown state and restart behavior; whether desired water availability can be represented honestly without measured water temperature. Agree the owner's intended observance policy; do not infer whether use is permitted from calendar category or promise hot water from a power command alone.

Acceptance to design: explicit inclusion, exact dated preview, shared-demand overlap, stale/unavailable readings, missed start/stop, bounded runtime, manual override and rehearsal without surprise activation. No live boiler mapping, service call, new automation or current UI control is authorized by this entry.

## FUT-002 — shutters / trisim

Potential inputs: optional per-room shutter mapping; target open/closed/position where supported; planned overnight occupancy; bedtime/wake-up or dated sunrise/sundown anchors and offsets. Keep independent lighting/climate choices and per-day exceptions. A room being used must not implicitly authorize movement.

Questions before implementation: cover capabilities and position feedback; shared shutters; physical obstructions and interlocks; existing sun/wind/security controls; manual changes; travel time; partial failure; which target should apply when sleeping windows overlap solar rules. Sunrise/sundown references must be explicit, not substituted for candle-lighting/Havdalah anchors.

Acceptance to design: visual dated position timeline with unknown states, explicit scope and movement confirmation, prevention of duplicate/conflicting commands, safe handling of unavailable/obstructed devices, restart/missed-event policy and separate reviewed restoration. Neither inferred occupancy nor automatic enrollment; existing automation ownership must be reviewed.
