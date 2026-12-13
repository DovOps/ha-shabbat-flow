# Shared climate zones and temperature-dependent operation

Status: 0.25.0 implemented, tested, published, deployed and read-only live-validated. No household run was armed or hardware actuated during this work. Cool fallback for unknown modes is delivered separately in 0.24.1. No household entity identifiers belong in this specification.

## User model
A physical climate zone may cover several separately planned lighting areas. Each zone has one physical A/C, one temperature source and one control policy. Lighting areas retain independent switches and timings. Do not duplicate the A/C or model a nonexistent thermostat in a linked area.

SC-FR-001: Offer three explicit per-zone policies: scheduled power (current behavior), leave unchanged (no planner commands, including no end-of-window Off), and temperature-dependent power within scheduled demand windows. Default existing plans to their existing behavior; never migrate them silently into temperature control.
SC-FR-002: Link areas to a climate zone independently of lighting/bathroom links. Merge overlapping/adjacent demand windows across linked areas. An area ending its demand cannot switch off a unit still needed by another linked area. Retain one stable physical identity and one execution owner.
SC-FR-003: In temperature mode compare the zone's measured temperature against the unit thermostat target; explicitly choose live thermostat target versus frozen target before arming. Defaults: cooling only, start above target + 2°C, stop at target + 0.5°C, adjustable start/stop thresholds with stop < start. Display Fahrenheit equivalents where applicable. Settings must not imply thermostat precision beyond the sensor resolution.
SC-FR-004: Optional automatic heat/cool must be explicit, never inferred from the Cool fallback. Heating starts below target minus threshold; cooling above target plus threshold. Stop inside the smaller band. Never reverse directly from heat to cool: apply Off and minimum off duration before an opposite-mode start. Fan-only has no assumed heating/cooling effect and needs an explicit policy.
SC-FR-005: Use a bounded evaluation interval (one minute) and configurable minimum On/Off durations (five minutes by default, adjustable to device requirements). Validate finite values, units, source identity, freshness and target bounds. Invalid/unavailable readings suppress new starts and surface a clear status. An already-running compatible unit is managed within its window. Missing readings stop a managed unit after minimum On time; missing device state sends no command. Entity last-reported age is limited to one hour; it is not an independent sensor measurement timestamp.
SC-FR-006: Preview must label conditional allowed windows, thresholds, target source, sensor, selected direction and end policy; do not promise exact temperature-triggered On timestamps. Arming freezes these rules and demand windows. Show decisions (waiting/in band/cooling/heating/sensor unavailable) and their inputs in the ledger. Disarm cancels future decisions without toggling devices.
SC-FR-007: Scheduled commands and temperature loops must not fight each other on one physical unit. Pause automatic thermal changes for that unit's current window after a detected external power/mode override, including its ending Off, with a visible explanation. A live thermostat target change is an input update, not an override. Do not edit outside automations.
SC-NFR-001: EN/HE, RTL, accessible controls; fictional fixtures; legacy frozen-run compatibility; both supported HA versions; no new dependency without exact review.
SC-NFR-002: Acceptance tests cover room overlap, independent light timings, threshold boundaries/hysteresis, °C/°F, stale/unavailable sensor, target/mode changes, short-cycle protection, reversal cooldown, restart, immutable rules, already-running units, disarm and external intervention. No production pilot or arming implied.

## Implementation decisions
Live thermostat target is the default; frozen target is an explicit optional setting. Cooling only is the default, automatic heat/cool is opt-in. Use the native climate entity's current_temperature and temperature attributes; no new sensor/provider or temperature-setting command. Fan-only on entry pauses the window. Window-entry dwell now follows SC-FR-014 below; the window end overrides minimum On time but respects a manual pause. Missed window-end Off is not replayed beyond 120 seconds. Restart respects the existing five-minute boot guard, retained transition timers and pending intent; uncertain commands pause rather than retry. Disarm cancels future decisions without changing hardware.

Conditional windows remain compiled On/Off boundaries with a sealed thermal policy; runtime interprets those boundaries as permission windows, never as unconditional On. Visual, chronological and PDF previews must label them as conditional. Observation power agreement is unplanned for conditional windows; use the temperature decision log for control evidence. Decisions retain the latest 200 entries per physical unit, plus a durable total dispatch count.

Climate-source links point directly to one enabled owner area, never to another link. The A/C stays assigned once; lighting stays assigned to each area. Existing drafts and frozen runs remain unchanged. Household setup changes require a new planner snapshot to take effect.

SC-FR-008: Optional named planning-only areas split an HA area into independent lighting plans without changing HA entity/area registry assignments. Names and links are saved in household intent; each actuator remains assigned once.

Temperature windows always carry an explicit closing boundary, including period end, independently of the ordinary final-shutoff preference. Unbounded thermal On rules are rejected. Final Off respects manual pause and the 120-second dispatch grace.

Household setup accepts up to 40 enabled real/planning areas while retaining the 100-actuator bound and compiler catalog limits.

## Weekly overrides — 0.26.0 (authorized, implementation pending)
SC-FR-009: The weekly Plan screen offers Scheduled On/Off, Leave unchanged and Temperature-triggered for each mapped physical A/C, for the entire dated plan. Edits change only the draft's configuration snapshot, not household defaults, another browser draft or a frozen run. No new plan or setup round trip is required for A/Cs already mapped in the draft.
SC-FR-010: Temperature overrides expose direction, live/frozen target source, start/stop bands, units and minimum On/Off times. Changing behavior preserves room-use/meal/lighting timings, invalidates preview and requires a fresh exact executable preview before Arm. Draft save/load and exports retain the choice.
SC-FR-011: Shared climate areas use one physical choice, clearly labeled with linked room names. All aliases change together. Leave unchanged suppresses every command for that A/C, including activity and final Off, without removing its timing rules, so re-enabling is reversible. Other loads are unaffected. Existing advanced activity-only timing choices remain in effect.
SC-FR-012: New workspaces retain mapped but unscheduled A/Cs as disabled candidates with ordinary potential demand windows. Old drafts remain usable without implicit migration; an absent mapping cannot be invented. A room with no demand still produces no commands merely because behavior is selected. Legacy fixed HVAC profiles may be explicitly converted to power-only rules; rendering alone never converts them.
SC-NFR-003: Tests cover shared aliases, unchanged/no-final-Off, independent lights, behavior round trips, draft persistence, invalid policy, stale preview rejection and immutable runs. EN/HE desktop/mobile browser verification and both HA versions are required. Publish/deploy without arming or household-default edits.


SC-FR-013: Heating only is available alongside Cooling only and Dynamic. It uses below-target hysteresis and requires Heat/Off support without requiring Cool. Instance defaults and explicit existing-draft application are specified in Feature 026; shared-system direction remains fixed for each armed period.


## 0.36.5 — credit established mode time at window entry

Owner requested correction of the window-opening timer and authorized deployment while preserving the armed schedule.

- SC-FR-014: Opening a conditional window must credit the current native mode’s established duration from HA `last_changed`, not reset minimum Off/On time to window entry. A unit already Off for the minimum rest may start on the first evaluation inside its allowed preconditioning window when demand and all existing guards permit. Attribute-only temperature/fan updates must not reset this duration.
- SC-FR-015: A recent Off transition waits only its remaining minimum rest. Across windows, use the later of the reported transition and a matching persisted transition; do not credit a different mode or backdate a newer saved command. During a window, newer reported mode timing must not inherit an older timer.
- SC-FR-016: Unknown/unavailable/restored state or missing, naive, invalid or future timing provides no prior dwell credit. Sensor freshness, target validity, fixed shared-system direction, manual-override pause, uncertain-command handling and restart boot delay remain in force. Persistence retains existing runtime timers; a fresh post-restart mode transition limits credit conservatively. No recorder dependency or reconstruction across an unobserved outage.
- SC-FR-017: Minimum On remains a minimum enabled-mode duration, not a maximum session or continuous compressor demand. Continue below target after that minimum; end-of-window Off still takes precedence unless manually paused. Never start before an allowed window.
- SC-NFR-004: No frozen bundle, inclusion, events, target, fan setting, mapping or plan status migration. No new services or dependencies; no controller-generated target/fan commands. Verify fictional mode/service-spy cases on both supported HA versions and preserve the exact production armed schedule through rollout.

Acceptance: a two-hour Off unit with a one-hour rest can start at window entry; a 40-minute Off unit waits 20 minutes; attribute updates do not erase rest; no start at the threshold or outside the window; stale/restored/invalid evidence grants no premature start; newer transitions and restart boot guards are respected; minimum On can extend past an hour while below target; window end still closes control.

Feature 035 amendment: SC-FR-011 still excludes ordinary scheduled, thermal and final-Off control. An explicitly enabled frozen shared-system `stop_conflicts` option adds only the narrow Off authority in RU-FR-003–006; it does not enroll that room in normal control.
