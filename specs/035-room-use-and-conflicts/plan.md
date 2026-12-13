# Implementation plan and analysis

1. Extend new-workspace profile catalog with independent daytime `other` profiles and Late evening. Add segment-end anchor support, bilingual planner section and preserve custom times.
2. Version nap behavior with an optional configuration capability so legacy frozen compilation remains byte-equivalent. Select only own-room nightlight rules plus existing bathroom/HVAC rules.
3. Extend explicit shared-system defaults/contracts with optional `stop_conflicts`. Keep absent policy byte-compatible. Add a serialized durable Off-only clearance coordinator ahead of scheduled and thermal dispatch, with verified Off/settling and final demand checks.
4. Add fictional compiler, frontend and HA service-spy/race/reload tests. Regenerate assets; run core/web/repository checks and both complete HA suites. Inspect EN/HE mobile layouts.
5. Build 0.37.0, capture private baseline/backup, install and restart under the owner's authorization, verify package and saved data, then enable the requested saved conflict policy without arming a plan or operating devices.

Analysis: frozen execution reload recompiles bundles, so changing nap selection unconditionally would invalidate retained runs. New semantics therefore require an explicit config flag. Conflict clearance is distinct from suppress/align: those resolve requested direction, whereas the new option grants narrowly scoped Off authority. Clearance is evaluated only after demand/dwell guards; no thermostat tuning is inferred from subjective comfort. Existing external automation ownership and supervised rehearsal remain unchanged.
