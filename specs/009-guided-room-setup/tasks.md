# Tasks

- [x] W001 Specify wizard and bathroom behavior, FRs/NFRs, acceptance criteria and verification matrix.
- [x] W002 Implement settings schema, migration, draft/ready validation and resume state.
- [x] W003 Add sanitized current HVAC snapshot and capability-driven choices.
- [x] W004 Implement bathroom policies and demand union through dated compilation.
- [x] W005 Implement room selection, guided steps, reusable bathroom setup and summary.
- [x] W006 Translate all new UI, verify keyboard/RTL/mobile behavior.
- [x] W007 Add and run regression/compatibility tests and package checks.
- [x] W008 Back up, refresh installed preview and verify actual behavior.
- [x] W009 Commit/push/merge the implementation checkpoint and record evidence.

## Follow-up from preview feedback
- [x] W010 Implement WIZ-FR-014: distinct planned On/Off badges, explicit HVAC mode labels, EN/HE and contrast checks; verify mixed events without changing compilation output.
- [x] W011 Implement WIZ-FR-015–016 and WIZ-NFR-011: typed power-only HVAC, distinct setup intent, diagnostics and tests.
- [x] W012 Package, verify installed badge/power controls, record evidence and merge checkpoint.

## Label-guided setup
- [x] W013 Specify label mappings, matching rules, fallbacks and FR/NFR acceptance.
- [x] W014 Implement registry reads, bounded settings persistence and compatibility.
- [x] W015 Implement optional label setup, room-purpose suggestions and lighting/bathroom filters in EN/HE.
- [x] W016 Add setup Tips, regression tests, browser verification and package checkpoint.

## Bathroom daylight and night lighting
- [x] W017 Specify independent demand, daylight-break and night-light policies.
- [x] W018 Implement optional sunset input, validated policies and demand-window intersection.
- [x] W019 Implement EN/HE controls and preview fallback notices.
- [x] W020 Verify regression/compatibility and package the checkpoint.
- [x] W021 Implement night/morning presets, explicit meal-room groups and default no post-observance shutoff.
- [x] W022 Verify complete phase transitions and meal behavior with fictional fixtures; document export findings generically.

- [x] W023 Explicit localized room/save blockers, accessible warning styling and persistent recovery guidance (WIZ-FR-030–031, WIZ-NFR-016).
- [x] W024 Verify validation, refresh/conflict and failed-save paths; package checkpoint without production deployment.

- [x] W025 Common/bathroom classification, safe explicit conversion and label scope (WIZ-FR-032,034).
- [x] W026 Composable daylight mask, independent meals/HVAC and regression coverage (WIZ-FR-033, WIZ-NFR-017).
- [x] W027 Verify EN/HE, package, install with backup and verify saved setup without changing device selections.

## Bedroom naps and late wake-up (US12)
- [x] W028 Specify independent nap/wake behavior, FRs/NFRs and fictional acceptance cases.
- [x] W029 Define additive setup/workspace schema and migrations; update compiler contract.
- [x] W030 Implement HVAC-only nap demand and independent overnight wake-up overrides, including union/conflict and optional bathroom demand.
- [x] W031 Implement multilingual day controls, reusable defaults and dated copy review.
- [x] W032 Add nap/wake reasons to summaries, event lists, HVAC chart and PDF; verify regression and compatibility cases.
- [x] W033 Package and verify an authorized deployment; do not describe the spec-only checkpoint as installed functionality.

## US13 circulation and independent meal HVAC
- [x] W034 Specify independent bindings, always-on access circuits, derived entertaining end and release ownership.
- [x] W035 Implement additive validation, generation, compiler anchors and home clipping.
- [x] W036 Add multilingual setup controls and explanations; document category selection.
- [x] W037 Verify migration, schedule semantics, ownership and package a reviewable update.

## Presentation follow-up
- [x] W038 Specify and implement Shabbat Flow display naming, active-page navigation and dependency status tiles.
- [x] W039 Verify exact-default title migration, language catalogs, build and local desktop presentation.
- [ ] W040 Install 0.15.1 and verify presentation in production HA when separately authorized.

## Explainable room choices and rest timing
- [x] W041 Add inline EN/HE option descriptions and offline/website user guides.
- [x] W042 Read HA icon metadata and render setup/planning/study presentation with nonblocking fallbacks.
- [x] W043 Add local-clock/sunrise rest defaults, end-of-day naps and HH:MM offset controls.
- [x] W044 Verify locale UI, legacy compatibility, DST, invalid input and package (checkpoint 018); production HA deployment is separate.
- [ ] W045 Verify native HA icons and new controls in an authorized production installation.

- [x] Correct label alignment and iframe icon rendering; add timeline icons and owner-document/cache regression.
- [x] Verify copied native icon graphics in installed HA — 0.16.3, checkpoint 021.

- [x] Apply adjacent logical-start checkbox/icon/name layout in EN/HE.

## 0.16.4 setup usability
- [x] Specify shared planner shortcuts, room-status overview and main-page activity states.
- [x] Implement localized UI and pure status model with read-only discovery.
- [x] Verify models, UI behavior, packaging and compatibility; evidence in docs/checkpoint-022.md.
- [x] Separately authorized HA installation and live validation; see checkpoint 022.

- [ ] UI-FR-011–012/UI-NFR-005: prominent planner-blocker callouts, issue-to-room context, EN/HE, validation and deployment evidence.

- [x] Verify read-only preview target capture, compact bilingual thresholds, detail access and print layout (WIZ-FR-048–049).
