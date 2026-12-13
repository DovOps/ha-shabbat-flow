# Implementation plan

1. Reuse generic physical demands and calendar validation; additive assignment validation and bounded sweep helper in `temporary_usage.py`.
2. Reuse sleeping profile timing and destination physical climate policy. Reject unsupported ownership/controller transitions; preserve shared demand and frozen execution.
3. Add a reusable bilingual editor/summary module; contextual common-area entry and compact consolidated entry in Planner; shared preview/print/frozen projections.
4. Add fictional compiler/model/HA acceptance tests, run existing regressions, inspect desktop/mobile EN/HE with screenshots, document traceability.

UX alternatives: A alone hides saved exceptions across collapsed/filtered groups. B alone loses room context. C reuses one editor and a single summary without adding a permanent planning section. The compact entry remains visible outside attention filtering.

Data contracts: optional `plan.temporary_usage` list, no schema migration. IDs and room/source references are validated. Explicit ISO timestamps use the existing calendar zone round-trip check. Sleeping source points to the frozen draft configuration, not mutable house settings. Lighting choices: off/unchanged/ordinary. HVAC: sleeping/scheduled/temperature/none/unchanged/ordinary. `preserve_night` references mapped destination night lights. `sleep_profile` is required for sleeping comfort. Optional note is bounded to 500 characters. Fans are intentionally left to existing independent activity windows.

Precedence: whole-period exclusions and ownership guards; bounded assignment category intent; compatible shared physical demand union; existing execution governance. No assignment means no alternate compilation path. Empty lists normalize to absent for legacy digest parity.
