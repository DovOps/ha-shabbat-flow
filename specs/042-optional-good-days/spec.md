# Feature 042 — Optional Good Days integration

**Status: future consideration only.** Owner requested a roadmap entry and architecture exploration on 2026-12-23. Implementation, provider adoption and deployment remain deferred. There is no scheduled release for this proposal.

## Purpose

Help planners see family occasions relevant to a dated Shabbat or Yom Tov plan and recognize possible conflicts with independently managed Good Days timers. Preserve the existing Jewish Calendar source for zmanim and the Shabbat Flow compiler and execution model. Homes can choose either or both optional capabilities.

## Proposed architecture

```mermaid
flowchart TD
    JC[HA Jewish Calendar] --> S[Shabbat Flow dated calendar snapshot]
    S --> P[Shabbat Flow compiler]
    GC[Good Days family calendar] --> F[Optional family occasion read adapter]
    GR[Good Days timer rules and active profile] --> GT[Good Days timer forecast]
    GT --> T[Optional external timer read adapter]
    F --> R[Plan and household review]
    T --> O[External automation overlay and conflict analysis]
    P --> O
    P --> R
    O --> R
    P --> E[Existing explicit approval and execution]
    GR --> G[Independent Good Days timer execution]
```

### Phase A — family occasions

- Discover an explicitly selected Good Days family calendar through the HA entity registry. Read its events through `calendar.get_events` for the dated plan, including overlapping evening events; optionally show a short upcoming list on the household overview.
- Use Good Days' Hebrew recurrence and reminder functionality for birthdays, anniversaries, yahrzeits and custom occasions. Preserve the difference between all-day occasions and sunset-to-sunset yahrzeits. Good Days remains responsible for names, dates, recurrence rules and reminders.
- Show occasions as optional planning context. For example, a fictional birthday on Shabbat may prompt a celebration meal, and a fictional yahrzeit may prompt candle preparation. Any change to meals, guests, rooms or schedules occurs through the existing explicit planning choices.
- Minimize the family data requested and retained. Avoid importing personal notes, original birth/death dates or reminder recipients. Review the visibility of family names on shared dashboards and exported reports. Family information stays within the private installation and outside reusable fixtures, logs and public examples.

### Phase B — timer conflict awareness

Use a separate read adapter to obtain Good Days' projected actions and normalize them into the existing external-automation overlay and physical-load ownership review. The current Good Days v0.11.2 panel command `good_days/timers/get` provides a conditional candidate data source with active profile, enabled/skip state and dated preview actions (timestamp, action, targets, rule identity and completion state). Its preview covers a limited upcoming horizon and may include already completed actions. It is an internal panel interface whose compatibility and suitability for a supported Shabbat Flow adapter must be evaluated with the maintainer.

The proposed adapter should:

- Let the planner opt in and select a specific Good Days instance. Expose the actual active profile, timer enabled/skip state, source version, forecast coverage, retrieval time and unresolved conditions. A preview of an inactive profile is hypothetical and must be identified as such.
- Prefer a documented, read-only range-based forecast contract upstream if the panel interface cannot reliably cover the selected plan. The next timer-action sensor alone supplies insufficient coverage. Avoid importing Good Days Python modules, reading its private `.storage` files or duplicating its timer expansion logic.
- Read enough of the forecast to cover the entire plan, including preparation and post-Havdalah commands. Compare absolute instants and verify provider time zone and observance settings without deriving Good Days timings from the Shabbat Flow snapshot. Surface partial, missing, stale or incompatible coverage as unknown.
- Normalize scheduled On/Off intent, stable source identity and targets to the existing overlay. Resolve only explicit entity mappings and confirmed physical aliases. Avoid guessing members or effects of opaque targets such as scenes. Treat runtime-evaluated conditions and uncertain device/mode effects as possible conflicts.
- Compare external actions with the intended state or demand window throughout the Shabbat Flow plan. Highlight both opposing commands near the same instant and later external commands that could interrupt or restart a planned interval. Distinguish compatible same-state duplication, contradictory state, potential conditional conflicts and unresolved effect/target. Independent targets need no conflict warning.
- Display the Good Days rule, profile, target, time, affected room or resource and relevant planned event or interval. Reuse the existing read-only, informational conflict presentation and review workflow. Record disabled, skipped and unavailable forecast states explicitly. Classify completed commands as historical evidence.
- Account for changes to active profiles, enabled/skip settings, rule conditions or forecasted times. Refresh during a later explicit review and report changes separately from frozen Shabbat Flow events. A provider refresh must never alter an armed plan or imply that external timer behavior is frozen.

### Example conflict (fictional)

| Time | Source | Action | Review result |
| --- | --- | --- | --- |
| 21:30 | Shabbat Flow | Guest-room A/C scheduled On through 07:00 | Intended interval |
| 23:00 | Good Days, Regular profile | Same A/C Off | Potential interruption of overnight comfort |
| 23:30 | Good Days, Regular profile | Hot plate Off | Independent load with no mapped overlap |

The planner can review the overlapping timer in Good Days or revise their Shabbat Flow draft deliberately. Shabbat Flow continues to use its existing approval flow and conflict policy.

## Boundaries and open decisions

- Jewish Calendar remains the preferred provider for detailed daily zmanim, continuous Shabbat/Yom Tov bounds and issur-melacha status. Good Days uses separate settings and sea-level sunset calculations. Any difference in timing is information for review, and the family's own configured dates and timer forecasts retain their original provenance.
- Both adapters are optional read-only enhancements. Absence of Good Days, unsupported versions or declined access must leave ordinary Shabbat Flow planning functional. Provider failures must never be presented as a conflict-free result.
- Good Days retains ownership of its timer rules, profile, conditions, execution history and family reminders. Existing HA automations and Shabbat Flow's explicit execution rules retain their independent ownership. This proposal authorizes no service calls that mutate provider settings, start timers, send reminders or control devices.
- Open decisions for a future feature review include the supported version matrix and forecast API contract, administrator selection of instances and data visibility, overlap lookahead, staleness/review policy, supported target types and how to show conflicting conditional demands in English and Hebrew.

## Proposed validation and work sequence

1. Confirm upstream interest and a supported read-only data contract. Review license and compatibility with existing HA versions and dependencies.
2. Specify and test family calendar discovery, all-day and sunset-to-sunset overlap, recurring Hebrew dates as furnished by Good Days, unavailable/ambiguous calendars, privacy and EN/HE/RTL presentation using fictional events.
3. Specify and test timer forecast normalization and shared-load conflict handling. Cover active/inactive profiles, disabled and skipped periods, completed actions, conditions, unknown targets, same/opposing commands, interval interruption, adjacent Yom Tov/Shabbat, DST, incomplete horizons, provider timing differences and changed rules after review.
4. Verify optional installation and removal, bounded read-only access, preserved frozen schedules and zero actuator/provider mutation. Any live validation requires a separately reviewed scope.

## Research evidence

The prior [reuse assessment](../001-preview-planner/research.md) considered the Good Days timer engine. The 2026-12-23 review inspected [Good Days v0.11.2](https://github.com/bareli/good_days/tree/d7fc35cc968dbdaee411080be20223efbecc722d), its [family calendar](https://github.com/bareli/good_days/blob/d7fc35cc968dbdaee411080be20223efbecc722d/custom_components/good_days/calendar.py), [timer read command](https://github.com/bareli/good_days/blob/d7fc35cc968dbdaee411080be20223efbecc722d/custom_components/good_days/websocket_timers.py) and [timer preview implementation](https://github.com/bareli/good_days/blob/d7fc35cc968dbdaee411080be20223efbecc722d/custom_components/good_days/timer_manager.py). Shabbat Flow's current automation overlay and ownership report provide the candidate reuse boundary in `custom_components/shabbat_flow/ownership.py`.

## Documentation checkpoint

- [x] Record optional integration on the product roadmap and requirements status, including candidate architecture, ownership and limitations.
- [ ] Future owner review of refined requirements, acceptance criteria, implementation plan and exact provider contract.
- [ ] Future compatibility spike, implementation and verification, if approved.

Verification for this checkpoint is documentation review only. No compatibility tests, provider installation, runtime changes, or live validation are claimed.
