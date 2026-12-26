# 045 · Daytime bedroom comfort and lighting changeovers

## What changes

- **DL-FR-001** — A sleeping room can opt into all-day A/C, all-day assigned fans, or both in House setup. A dated day in the planner can independently inherit, add or remove each extra window, even without any overnight or nap selection. The ordinary schedule still applies. Copying the previous day copies its choices. Show what applies in the room and plan review, including the difference between permission and actual cooling or heating.
- **DL-FR-002** — All day means the local sunrise of the selected segment through its end while explicitly home. Do not add preparation, lights, bathroom demand, or another sleeping use. Respect existing ownership, exclusion, temporary overrides, climate mode, shared-system and final-release rules. Merge overlapping demand without an extra power cycle. Explicit fan Off for a sleep or nap takes precedence over added daytime demand during that rest. Do not turn a fan back on solely because an Off choice ended.
- **DL-FR-003** — During an approved lighting changeover, start night lights before turning main lights off. At a reciprocal morning changeover, start main lights before releasing night lights. Within a room verify at least one selected incoming light reports On before releasing the outgoing lights. If all incoming lights remain unavailable or off, retain the outgoing light and record the skipped action. Unrelated rooms, other loads, stand-alone Off commands and deliberately excluded controls do not create dependencies. Apply to supervised rehearsal as well as newly generated scheduled runs.
- **DL-FR-004** — Use the existing bathroom home-lighting setting and continuous daytime policy independently of the overnight changeover. A continuous bathroom has no daytime interruption while home even with no selected bedroom use. Other bathrooms can retain daylight breaks.
- **DL-NFR-001** — Use the frozen workspace and existing service boundaries. Keep archived and already approved event sequences and seals readable. No implicit arming, device discovery by name, new dependency or added device authority. Provide English and Hebrew controls with keyboard access and readable RTL.

## Clarifications and acceptance

1. A fictional sleeping room with both defaults enabled gets daytime service with no sleep selection. Verify one disabled option on day two, a partial away interval, copy and reset, unassigned roles and retained older plans.
2. Overnight wake after sunrise and a nested nap create one continuous request. A disabled or explicitly replaced unit gets no added command. Shared indoor-unit requests merge. Fan Off during a nap interrupts only that fan.
3. With reversed physical ID order, slow responses, missing confirmation, restart or partial inclusion, verify actual service ordering and retained lighting. Archived event lists must still validate. Also test the reverse handoff, an independent Off and ordinary daylight interruptions.
4. A fictional bathroom with continuous home lighting switches between night and day roles without a midday Off. Another room still follows its daylight schedule.

## Scheduled A/C power

- **DL-FR-005** — Offer a clear per-unit choice between temperature control, scheduled On without temperature checks, and leaving the unit alone. Make the choice available in House setup and the whole-plan editor for every mapped A/C and directly beside bedroom daytime options. Identify the full-plan scope and linked rooms. One shared physical unit has one policy. Switching to scheduled power uses the existing power contract and keeps all timings, manual review, shared-system constraints, end policy and thermostat settings. Keep the previous threshold settings inactive and available when returning to temperature control. No immediate device calls or new scheduled times from changing behavior alone.

Check a fictional bedroom with daytime comfort, no selected rest, measured temperature at target and scheduled power. Expect an unconditional power request at sunrise with no thermostat setting command. With temperature control, expect a conditional window instead. Switching back restores the previous custom band. Verify the shared room case, label parity, keyboard focus, and saved draft.
