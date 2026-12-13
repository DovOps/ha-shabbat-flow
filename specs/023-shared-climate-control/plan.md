# Implementation plan
1. Adopt the documented conservative defaults with explicit optional auto direction/frozen target; preserve current scheduling defaults.
2. Extend saved room configuration with explicit climate-zone membership and single-owner mapping; maintain old drafts and frozen runs.
3. Compile merged climate demand windows independently of lighting.
4. Add a pure threshold/hysteresis state machine, then a persisted bounded native-climate executor with restart/disarm guards.
5. Render conditional preview and decision history in EN/HE; test both HA versions with service spies.
6. Publish and deploy without enabling thermal control or arming household devices; owner acceptance remains separate.

Delivery checkpoint: steps 1–6 completed in 0.25.0, including both HA matrices, bilingual browser checks, signed publication, backed-up installation and read-only live validation. Hardware acceptance remains separate.

Weekly override increment: extend the existing frozen load configuration with an optional disabled climate flag and room labels; retain dormant mapped units in new workspaces. Add a dedicated Plan section that edits that local snapshot, reusing the thermal policy and existing preview invalidation. Validate suppression in the compiler, immutable execution contracts and draft round trips before bilingual browser checks and non-actuating deployment. No new dependency or service adapter.


## 0.36.5 correction plan
1. Isolate trustworthy mode-age calculation from attribute/report freshness.
2. Credit mode age at entry and recovery; preserve later persisted/reported transitions.
3. Exercise preconditioning, remaining dwell, missing evidence, restart and closing boundaries with fictional service spies.
4. Run core/web/HA matrices and package checks; deploy with code/store backup and exact armed-schedule preservation verification.
