# Requirements and rollout status

Updated 2026-11-20. This index maps current product scope to its authoritative specifications and checkpoint evidence. It is a feature-level consistency review, not a claim that every acceptance criterion has been independently re-tested. Historical checkpoint documents retain their original verification results.

| Scope | Specification | Current status / evidence |
|---|---|---|
| Candle-lighting offsets, independent lighting/HVAC, multilingual EN/HE/RTL | [001](../specs/001-preview-planner/spec.md), [002](../specs/002-extensible-schedule-groups/spec.md) | Core implemented and tested; some full browser/accessibility checks remain open in tasks. |
| Generic groups, sleeping vs recreation, track-only intent | [002](../specs/002-extensible-schedule-groups/spec.md) | Preview implemented; arbitrary scene/script/cycle execution and v1 migration pending. |
| 1–3-day Shabbat/Yom Tov, Israel/diaspora, per-day meals and copy-day | [003](../specs/003-multiday-observance/spec.md), [008](../specs/008-automatic-zmanim/spec.md) | Compilation/provider preview implemented; no automatic live activation. |
| Family feedback, ratings, historical analysis and recommendations | [004](../specs/004-feedback-loop/spec.md) | Broader workflow specified, not implemented. Feature 010 provides sampled observation evidence, not the complete feedback/history-analysis feature. |
| MCP/chat | [005](../specs/005-chat-interface/spec.md) | Future specification; no MCP server or chat activation adapter. |
| HA integration, registry synchronization, automatic Jewish Calendar/manual override | [006](../specs/006-installable-preview/spec.md), [007](../specs/007-ha-household-sync/spec.md), [008](../specs/008-automatic-zmanim/spec.md) | Implemented/tested/deployed; see respective task/verification records. |
| Wizard, labels, bedrooms/common areas/bathrooms/hallways, shared bathrooms | [009](../specs/009-guided-room-setup/spec.md) | Implemented/tested/deployed; installer chooses labels and actual entities. |
| Night/morning/daylight policies, meal HVAC, naps/late wake, afternoon hosting, access lights, opt-in final shutoff | [009](../specs/009-guided-room-setup/spec.md) | Implemented/tested/deployed through 0.11.0. Exported PDF pagination QA is not complete for every combination. |
| Persistent observe runs, exports, report-only recovery | [010 EX-FR-030–033](../specs/010-controlled-execution/spec.md) | Implemented/tested/deployed in 0.12.1; real weekend observation validation pending. No run started by deployment. |
| Existing automation forecast | [003 MD-FR-020–022](../specs/003-multiday-observance/spec.md), [010 EX-FR-032/034](../specs/010-controlled-execution/spec.md) | Bounded time/sun/weekday and direct or literal registry targets deployed. Issur conditions/triggers, scripts and complete ownership/handoffs pending. |
| Hourly temperatures, mode/action, outdoor source, gaps/provenance | [010 EX-FR-035–037 / EX-NFR-016](../specs/010-controlled-execution/spec.md) | Implemented/tested/deployed in 0.13.0; live observation validation pending. 94 HA tests on each supported version in checkpoint-013. |
| Thermal charts, active-zone ranking, combined hourly table, use/light bands and printable summary | [010 EX-FR-038–041 / EX-NFR-017–019](../specs/010-controlled-execution/spec.md) | Implemented; fictional EN/HE visual review. Installed HA is 0.14.0; live weather selector and observe controls verified. Native print/PDF pagination and real-data review remain pending. |
| Standalone 1–48-hour climate studies, optional reference sensors and room light/switch activity signals | [011 CS-FR-001–010 / CS-NFR-001–006](../specs/011-climate-studies/spec.md) | Implemented/tested/deployed in 0.14.0; live study setup and light/switch source discovery verified. Room-scoped bulk selection implemented/tested in 0.14.1, not yet deployed. Real study and PDF pagination pending. |
| Approval/arming/disarm, device adapters, corrective restart recovery | [010 EX-FR-001–029](../specs/010-controlled-execution/spec.md) | Specified and defaults accepted; live execution unimplemented. HVAC resume qualification and authorized weekday tests required. |
| Boiler suspension/restoration and outdoor extensions | [002](../specs/002-extensible-schedule-groups/spec.md), [010](../specs/010-controlled-execution/spec.md), roadmap | Future controlled execution scope; existing automations remain independently active. |

## Checkpoint rule
Update FR/NFR, plan, tasks and evidence in the same change. Update this table and roadmap when status changes. Record packaged vs installed versions separately. Do not promote simulated or fictional evidence to household validation. Preserve pending tasks rather than checking them off to match a release headline.

## Latest review corrections
- Corrected stale roadmap statements about deployed bedroom rests and the partial automation overlay.
- Corrected Feature 003's stale provider/copy-day status and Feature 002's provider-spike task reference.
- Removed an unadopted third-party compatibility promise from the roadmap; dependencies still require owner review.
- Kept feedback/MCP/live execution, full condition forecasting and remaining manual QA explicitly pending.

## Feature 012 — Settings, notifications and reminders (0.15.0)
SN-FR-001–010 / SN-NFR-001–006 implemented and tested: discovery-based optional SMS/app channels; private lifecycle settings; secure retained-report links; durable per-channel attempts; dedicated dependency Settings; multiple same-local-day pre-candle push reminders guarded by explicit issur Off and provider calendar coverage. Tests in `tests/ha/test_notifications.py` plus existing observer, renderer/catalog and auth suites. Both channels and reminders default off. Deployed 0.15.0 with live capability/default-off UI verified; real delivery, enabled reminder behavior and mobile report/PDF validation remain pending. No device control enabled.

## Feature 013 — Public documentation website
WEB-FR-001–006 / WEB-NFR-001–004: Docusaurus brochure, EN/HE guides and RTL, generated canonical technical reference, manifest-driven version, local preview and gated GitHub Pages workflow implemented. Public publication remains pending owner visibility/Pages enablement. The site describes the actual custom-integration preview and separates planned execution from current capabilities; no official HA verification claim.

Website follow-up: WEB-FR-007–009 / WEB-NFR-005 add agent-assisted developer onboarding, root AGENTS.md guidance, a fictional-data actual-interface gallery, EN/HE captions and active navigation. UI-FR-001–003 / UI-NFR-001 specify Shabbat Flow naming, app navigation and lime/amber/neutral dependency tiles. HA 0.15.1 presentation changes are packaged for a future install; installed HA remains 0.15.0 until explicitly upgraded.

0.16.0 local checkpoint: EN/HE workflow gallery and room-option guide; selected-option inline explanations; HA icon metadata/fallback presentation; additive clock/sunrise nap and wake defaults, day-end naps and HH:MM lighting/rest offsets. Implemented and packaged locally; HA remains on 0.15.0. Native HA icon rendering and production UI installation are not yet live-validated. No execution or device-control changes.

0.16.1: existing-automation forecast scope, grouped friendly-name/device-icon presentation and collapsed print-excluded diagnostics implemented/tested. Reactive sources remain in ownership audit; no execution clearance. Public Pages publication at https://dovops.io/ha-shabbat-flow/ authorized after repository visibility changed; deployment verification recorded in checkpoint 019. HA package remains a separate, not-yet-installed update.

## Current HA deployment — 0.16.1
The owner-authorized upgrade is installed and the live panel verified after one restart (checkpoint 019). This supersedes earlier packaged/not-installed notes for 0.14.1–0.16.1. Saved household setup and notification choices were retained. Native HA icon elements, new navigation and dependency status presentation were verified live. Real-plan forecast accuracy, real-study reports and future device execution remain separate validation/implementation work. Public EN/HE documentation is live at https://dovops.io/ha-shabbat-flow/.

## 0.16.2 — study responsiveness and presentation
CS-FR-011/CS-NFR-007: targeted zone updates, preserved selections and lazy 50-item other-area batches implemented and locally tested with 100 zones/2,000 signals. UI-FR-006/UI-NFR-003: start-aligned icon/name groups, cached HA-owned SVG graphics and timeline labels. WEB-FR-012: fictional EN/HE Settings gallery and prominent current observe/future control scope. See checkpoint 020. Packaged; HA remains 0.16.1 pending installation and live freeze/icon validation.

## 0.16.3 — climate setup clarification
CS-FR-012/CS-NFR-008 and UI-FR-007 implemented: built-in A/C room-temperature default, optional additional comparison sensor, adjacent logical-start checkbox/icon/name layout, and retained locale selections. Verified with fictional large inventory and native sampling test. See checkpoint 021. Packaged, not installed; HA remains 0.16.1.

0.16.3 deployment completed: corrected versioned frontend URL, native SVG graphics, responsive tested zone/language interaction and EN/HE alignment verified live. Supersedes packaged-only notes above. Release marker consistency is now enforced during packaging and HA lifecycle tests. See checkpoint 021; real study/report validation and future device execution remain separate.

## 0.16.4 — presence defaults, setup shortcuts and activity overview
Implemented and tested: MD-FR-023–024/MD-NFR-010 (explicit room/nap/home-meal choices set simple day Home; preserve custom windows), UI-FR-008–010/UI-NFR-004 (shared green planner actions, room-status links, browser-draft versus persisted plan/climate-run status). English/Hebrew, no device commands or implicit activation. Verification: 77 core, 58 JS and 112 HA tests on each supported version; local EN/HE visual and shortcut checks. Package 0.16.4; HA remains 0.16.3 pending separately authorized installation. See checkpoint 022.

0.16.4 deployment verified: backed-up replacement, 52-file parity, three retained stores, one HA restart, live saved-plan reopening and concurrent plan/climate status display with 20 native room icons. Supersedes the packaged-only state above. No device controls enabled; see checkpoint 022.

Brochure gallery follow-up: WEB-FR-013/WEB-NFR-005 adds four 0.16.4 screenshots (home activity overview and room readiness, EN/HE) from an opt-in fictional loopback fixture. Actual UI captures, descriptive captions/alt text and documented provenance; no household data or HA runtime changes.

PDF font follow-up: MD-FR-025/MD-NFR-011 implemented locally. Fictional bilingual Chrome comparison confirms Arial embedded TrueType subsets versus system-font Type 3 glyphs. Screen fonts and charts unchanged. Not installed in HA; full-report phone performance remains unverified. See pdf-font-verification.md.

PDF font deployment: authorized static-only patch installed on 0.16.4 with seven-file checksum parity and backups; no HA restart or observation interruption. Supersedes the not-installed font note above. Browser cache marker added; phone performance comparison remains pending.

Feature 014 (AC-FR-001–014 / AC-NFR-001–006): specified/planned only. Adds meal-duration presets, recreation/playtime windows, subgroup and service schedules, explicit bathroom daylight suitability, per-activity HVAC/fan policies, temperature-gated shadow evaluation and outlet appliance semantics. Extends existing generic schedule/feedback contracts; no new runtime behavior or deployment. Household observation and feedback remain private. Conditional HVAC/fan/appliance execution must not be treated as supported by the current observe-only implementation.


## 0.17.0 — flexible activities and comfort shadow policies
Feature 014 planning/observation stages implemented: explicit meal durations and cleanup, independent room playtime/recreation, per-load exclusions/replacement, service-light presets and calendar offsets, bathroom daylight suitability, fan/outlet track-only mappings, temperature-policy shadow sampling, and classified feedback in EN/HE HTML/PDF summaries. Existing saved plans retain their original schedules until edited. No live adapters or device calls added. Feature 010 qualification, provider freshness/manual holds, hardware resume tests and full mobile/PDF acceptance remain pending. Supersedes feature 014's specified-only status above. See `specs/014-flexible-activity-comfort/verification.md` and checkpoint 023 for actual test/deployment evidence.

0.17.0 deployment verified: 55 packaged files, three retained stores, one backend restart, saved-plan reopening and meal-preset preview. Device control remains unarmed; household acceptance and execution qualification are pending. See checkpoint 023.

## 0.18.0 — Reports and guided planning
Feature 015 implements top planner commands, collapsed optional controls, Reports archive, deterministic sampled agreement summaries and persisted owner reviews in EN/HE. Reports are available for every recorded period; no automatic observation or device control is started. Review text/ratings inherit 20-run/90-day retention; writes use atomic persistence and revision checks. HTML/PDF/JSON include reviews. Feature 004 remains partial: multi-person feedback, comparable trends and automatic proposal application are future work. Deployment and validation evidence: checkpoint 024.

0.18.0 deployed and live-read validated: retained archive, completed report and saved setup available after one restart; device control remains off. See checkpoint 024.

Feature 016 stored PDF downloads: implemented and deployed after owner approval of the renderer dependencies; see specs/016-stored-pdf-downloads.

## 0.19.0 — lazy stored PDFs
Feature 016 implemented and locally tested. PDFs are generated on demand from JSON, stored privately and reused while unchanged. Admin-authenticated download/open/share flow replaces reliance on mobile print; original browser print remains available. Rendering runs separately from observation; no device control. Supersedes the dependency-pending status above. See checkpoint 025; deployment/phone acceptance are recorded separately.

0.19.0 deployed: retained observation PDFs generated and downloaded in both languages through authenticated HA. Source stores preserved, no controls activated. Desktop download passed; mobile Open/Share awaits user acceptance.

0.19.1 deployment verified: the final 66-file patch preserved all three saved stores, then a second backend restart loaded the versioned 0.19.1 UI. A retained completed report generated successfully and exposed Download, Open and Share commands. No observation or device control was activated. Both supported-version test suites and branch CI passed. Real phone acceptance remains pending.

## 0.19.2 — permanent room fan assignments
Feature 017 adds optional room Fans mappings and configurable entity/device label filtering. New dated plans inherit fan loads; explicit activity windows define their timing, separately from HVAC. Migration leaves old setups unselected and old plans untouched. Native fan and switch domains supported; preview/observation only. See checkpoint 026 for verification and deployment status.

0.19.2 installed and live-read verified after one restart. Existing saved setups preserved; Fans selector available with no automatic assignments. See checkpoint 026.

## Feature 018 — away defaults and lighting execution pilot (0.20.0)
GO-FR-001–009 and GO-NFR-001–004 are implemented for a deliberately limited lighting pilot. Away day choices clear irrelevant meals; complete previews have a separate device review, approval and Schedule and observe step. Saved drafts cannot activate themselves. Live dispatch is limited to explicitly reviewed light/switch lighting roles with weekday verification notes, conservative writer checks, state-aware On/Off, durable intent and bounded optional correction. HVAC, fans/appliances, external handoffs and automatic retries remain excluded. Broader Feature 010 acceptance is not marked complete. Verification/deployment evidence: checkpoint-027 and Feature 018 verification. No production plan is armed by deployment.

## Feature 019 — exact-plan rehearsal (0.21.0)
RH-FR-001–008 and RH-NFR-001–003 implemented with deterministic compiled moments, explicit area/device scope, simulation, separately confirmed binary-lighting tests, independent persisted evidence, reviewed context-aware restore, and feedback/export. HVAC/fans/appliances remain simulation-only. No automatic replay, restoration or weekend activation. Automated verification is complete; UI visual acceptance, installation and owner-supervised hardware tests remain pending. See Feature 019 verification and checkpoint 028.


Deployment verified after access was restored: 71 packaged files byte-verified, three existing saved-data files preserved unchanged, on-host integration/storage backup, and one HA restart. The versioned 0.21.0 UI loaded with all 20 saved rooms ready. Exact-plan scenario discovery and read-only simulation succeeded against an existing saved plan; no rehearsal was applied and no control run was scheduled. Fictional EN/HE layout, area selection, simulation and keyboard activation were checked. Owner-supervised physical tests and mobile acceptance remain pending. Both GitHub checks and website publication passed for the implementation commit.


## Feature 020 — nap feedback and HVAC/fan rehearsal (0.22.0)
CF-FR-001–007 / CF-NFR-001–003 implement visible short-day nap clipping, adjacent timing errors, explicit private mode/speed capture and rehearsal-only HVAC/fan power with settings verification and reviewed restore. Scheduled eligibility stays lighting-only. Fan assignments require explicit activity events. No automatic hardware qualification, thermostat calibration or appliance actuation. Deployment and acceptance evidence: checkpoint 029.

0.22.0 installed and read-only verified: nap creation with boundary feedback, HVAC planned-state review and missing-baseline safeguard. Saved data preserved; no devices actuated or schedules armed. Owner-supervised HVAC/fan preservation and restore acceptance remain pending.

## Feature 021 — adoption playbook
AP-FR-001–005 / AP-NFR-001–003: shared EN/HE public and bundled guide, app navigation/contextual rehearsal help, gradual adoption gates, explicit capture/restore semantics and current eligibility limits implemented. Installed as a 0.22.0 static documentation patch without restart, saved-data changes or device control. Cached entry pages may need refresh; direct guide verified. Phone/print acceptance remains pending. See checkpoint 030.

Planner-blocker callouts (UI-FR-011–012/UI-NFR-005): implemented locally with top/bottom alert panels, room/device context and repair/refresh guidance. Core/JS checks pass; visual acceptance pending. Installed in owner-authorized 0.22.1 update; missing-device visual/focus acceptance remains pending.

Rehearsal selection follow-up (RH-FR-009–011, RH-NFR-004): local implementation adds explicit eligible-device selection, collapsed exclusions and actionable Apply prerequisites. Included in 0.22.1; hardware acceptance remains owner-supervised.

CF-FR-008–009 / CF-NFR-004: remembered-power policy implemented in 0.22.1 alongside existing captured/current preservation. Explicit mode/temperature editing remains specified for a later implementation.

0.22.1 deployed and read-only verified after one restart: remembered-settings selection works for an Off HVAC target, eligible-device bulk controls and exclusions behave as specified. No test/control run activated; hardware acceptance remains owner-supervised.

0.22.2 / RH-FR-012 and RH-NFR-005: supervised rehearsal removes explanation forms and treats resolved same-device writers as warnings. Scheduled activation safeguards unchanged. Implemented and deployed in 0.22.2; 94 core/70 web and 50 HA rehearsal/execution tests on each supported version pass. Installed read-only powder-room review verified without forms or unrelated automation entries.


## Feature 022 — armable workflow, stage 1
AW-FR-001–004 and applicable AW-NFR-001/002/004 are implemented and locally verified: grouped planner commands, a mobile drawer collapsed by default with per-tab preference, and separate read-only draft/control/observation/climate status. Compact status avoids inventory discovery and reports the next pending control event. This checkpoint is not deployed and changes no saved household observations or activation state. Scheduled control remains lighting-only. Evidence reuse, target-aware unattended conflict review, frozen-draft comparison, qualified scheduled HVAC/fans and unified outcomes remain staged work. See Feature 022 verification and checkpoint 033.


Stage 1 deployed as 0.22.3 after owner authorization: 77 installed files verified, four stores unchanged during installation, on-host backup and one HA restart. Installed planner shows the same scheduled observation and no active/pending control. No household settings, observation or activation changed. Later stages remain pending.

## Feature 022 — preview-first scheduled review

AW-FR-011 groups the lighting pilot review around devices with preview events. Eligible devices support bulk selection, devices without events appear in a collapsed list, and automation questions are grouped by source. The current approval payload and server validation still require answers for each selected device. Target-aware conflict review and rehearsal evidence reuse are pending. This change is tested locally and awaits deployment.

## 0.22.5 — clear arming (local)
AW-FR-012–014 / AW-NFR-005 implemented: selected/excluded summary, matching confirmed On/Off test reuse, one explicit activation confirmation and prominent persisted ARMED state. 94 core/73 web tests and 190 HA tests per supported version pass. Unresolved automation reach remains an exclusion; scheduled HVAC/fans and general target-aware script/template analysis remain pending. Not deployed; no household plan activated.


0.22.5 deployment verified after explicit owner authorization: archive checksum and all 77 installed files matched; four saved-data files were unchanged during installation and backed up on-host. One HA restart loaded the versioned 0.22.5 panel and the new Review what will run control. No control run was scheduled, no draft saved or modified, and no device command or arming action was issued. Full live readiness/activation acceptance remains pending; fictional activation tests do not constitute a household pilot.

## Sequential activation 0.23.0
AW-FR-015–018 / AW-NFR-006 implement Plan → executable Preview → Arm with one confirmation, persisted frozen-event viewing, reused lighting test evidence, scheduled-transition drift monitoring and bounded target-aware script analysis. Scheduled HVAC/fans, arbitrary dynamic targets, periodic corrections, full draft difference comparison and live timed pilot remain pending. Local regression and deployment evidence are recorded in feature 022 verification; deployment does not arm control.

0.23.0 is deployed and pushed to main; application CI and read-only live UI checks passed. Live timed acceptance and device eligibility remain pending. Public documentation changes are in GitHub and build locally, but Pages publication remains blocked by the existing website dependency audit.

Documentation audit repair: WEB-NFR-007 is implemented and locally verified with pinned transitive fixes, zero known audit findings, both locale builds and transport smoke verification. The existing publication audit gate remains enforced. Public deployment verification is tracked in feature 013.

Documentation audit repair is published: zero known vulnerabilities, successful GitHub application and Pages checks, and live EN/HE 0.23.0 guides verified. This resolves the earlier public-site publication blocker. Household eligibility and live timed acceptance remain separate pending work.

Visual preview correction 0.23.1 (AW-FR-019): restore the original graphical planning view before the arming section, including when readiness has no eligible actions. Separate planned timings from executable scope and collapse diagnostics. Backend ownership/evidence requirements remain unchanged.

0.23.1 is deployed with the original graphical preview restored and diagnostics collapsed. Live read-only verification and GitHub application/website checks passed. Household eligibility and live timed acceptance remain pending; no schedule was armed.


## Command sequence 0.24.0
AW-FR-020–022 / AW-NFR-008 supersede mandatory ownership and rehearsal eligibility for new activations. Conflicts and test records are informational; preview binds the exact supported commands. Native climate power freezes the displayed last active mode, native fan power is supported, and individual missed/unavailable/unconfirmed events do not cancel later events. Legacy policies remain sealed and compatible. Local verification and deployment evidence are tracked in feature 022; no household activation is authorized. Temperature-setting profiles, periodic correction, full draft comparison and a live timed acceptance trial remain separate work.

0.24.0 is deployed and read-only live-validated. GitHub passed 94 core/74 web and 214 HA tests per supported version, plus bilingual site publication. Installed files match the release, saved stores were preserved and no household control was armed. Known missing climate modes remain device-specific exclusions; real timed hardware acceptance is pending.


## 0.24.1 Cool fallback and unscheduled-device guidance
AW-FR-023/024 and AW-NFR-009: default unknown native A/C modes to supported Cool, with observed current/history/captured mode taking precedence. Re-preview reflects later observed modes; existing armed contracts remain frozen. Separate devices without events from blocked scheduled actions, with EN/HE role-specific guidance. Implementation and verification tracked in feature 022. Temperature-dependent execution/shared climate zones are a new proposed feature, not activated by this fallback.


0.24.1 is deployed and read-only live-validated. GitHub checks and bilingual Pages publication passed. Installed files match the release and saved stores were preserved. A future plan's executable events match its full compiled preview exactly, including supported Cool fallbacks; unscheduled devices remain unchanged. No household run is armed. Shared climate zones and temperature-dependent control remain proposed in feature 023.


## 0.25.0 temperature windows and shared climate zones
Feature 023 adds configurable cooling/automatic-direction hysteresis, live/frozen thermostat targets, durable guarded decisions and conditional preview. Direct climate-source links merge demand across independent lighting areas; optional planning-only areas leave HA registries untouched. Existing drafts and legacy runs retain their behavior. Implemented and locally verified: 94 core, 75 web and 235 integration tests per supported HA version. Bilingual conditional previews and shared-zone setup pass browser checks. Published to main, deployed as 0.25.0 and read-only live-validated; all 81 files match the final archive and saved stores were preserved. Shared-zone configuration keeps lighting independent and existing A/C policies unchanged. No household activation or device command was performed; real hardware acceptance remains pending.


## 0.26.0 weekly A/C behavior overrides
SC-FR-009–012 / SC-NFR-003: edit mapped A/C behavior and thermal settings directly in the weekly draft. One shared choice per physical climate zone; household defaults and frozen runs stay unchanged. Explicit unchanged suppresses all commands while preserving timing rules. Implemented and locally verified: 97 core, 78 web and 236 integration tests on each supported HA version. English/Hebrew browser checks cover shared controls, switching, preview and draft persistence. Published, deployed and read-only live-validated as 0.26.0. All 82 files match; saved settings remain unchanged. Existing saved plans expose the controls without recreation. Nothing was armed and no device command was issued.


## Optional rehearsal beside Arm — deployment held
RH-FR-013–016 / RH-NFR-006: an optional Preview entry beside Arm, automatic current-preview scenario loading, concise room walkthrough and a return to refreshed Preview. Implemented and locally verified with 97 core and 79 web tests plus English/Hebrew browser checks. Published to a feature branch; deployment is held. RH-FR-017/018 also correct already-Off/no-baseline rehearsal review and make failed simulations visible. Full compatibility suites pass 238 tests on each supported HA version. No production deployment/restart or modification of the owner's live draft/test is authorized during this hold.


### Release 0.26.1 authorized
The owner lifted the hold and authorized installation/restart of the optional pre-arm rehearsal flow and already-Off review fix. Local tests: 97 core, 79 web, 238 HA per supported version. Production installation/read-only validation pending. Existing draft and rehearsal history must be preserved; no activation or device call accompanies deployment.

0.26.1 is deployed and read-only live-validated. All 82 files match the release; saved-data stores and rehearsal history were preserved. The original night-review failure is resolved in both test modes without a workaround. The optional rehearsal shortcut loads scenarios from Preview and returns to refreshed Preview. GitHub checks and bilingual site publication passed. No schedule was armed or hardware test applied by deployment.

## Shared outdoor-system governance (Feature 024)
OP-FR-001–007 / OP-NFR-001 add explicit weekly outdoor-system membership, a frozen Heat/Cool/weather-reference priority, suppression or alignment, and runtime interlocks across all mapped members. Separate indoor climate zones and lighting remain independent. Implemented and locally verified: 100 core, 81 web and 257 integration tests per supported HA version pass; bilingual desktop/mobile checks and documentation builds pass. See Feature 024 verification. Not published or deployed; no household grouping, activation or device command performed. Forecast input is manual and dated; automatic forecast retrieval, House setup defaults and owner hardware acceptance remain pending.

OP-FR-008 adds a first-step Yes/No question: all mapped A/Cs on one outdoor system, or manual grouping. The shortcut includes unchanged units, deduplicates shared indoor units and preserves schedules; no live configuration or deployment is performed.


## Workflow Activity and discoverable Disarm (Feature 025)
UA-FR-001–006 / UA-NFR-001–002: native HA Activity entries for explicit previews and persisted arm/disarm, observation/study and rehearsal/restore transitions, with authenticated attribution and bounded duplicate suppression. Background checks remain silent; logging failure cannot block control cancellation. Disarm is promoted above diagnostics and the Plan status link opens the Armed status panel. English/Hebrew implementation is locally verified: 100 core, 85 web and 267 integration tests per supported HA version; keyboard/navigation and EN/HE browser checks pass. Evidence is in `specs/025-ui-activity/verification.md`. Not published or deployed. Deployment is explicitly held; no production events or device commands are part of this work.


## Release 0.27.0 authorized
The owner authorized commit, push, installation and restart of Features 024 and 025. Prior deployment holds are superseded. Local verification passed; final release checks, backup, installation and live read-only acceptance are in progress. No household grouping, arming or physical rehearsal is authorized by deployment.


0.27.0 is published to main and installed with a rollback backup. All 85 files match the CI artifact and four saved stores were unchanged by installation. GitHub application and bilingual documentation checks passed; the live graphical/executable preview loads. HA is RUNNING and the real preview entry is verified in both the native Activity API and screen with authenticated attribution. Outdoor membership/policy configuration and physical timed acceptance remain owner-run; no schedule was armed or device command sent. See checkpoint-035 and Features 024/025 verification.


## Instance A/C direction defaults — 0.28.0
Feature 026 / IC-FR-001–005 and IC-NFR-001 add persistent Settings defaults, fixed Cooling/Heating for a shared outdoor system, optional Dynamic for independent thermal policies, explicit application to existing weekly drafts and heating-only native contracts. Existing armed plans and physical devices remain unchanged. Implemented, tested, published and installed; live Settings and excluded-room navigation verified read-only. Both GitHub checks passed, all 86 files matched the CI artifact and saved data was preserved. Instance policy remains unset; physical acceptance remains owner-run. See specs/026-instance-climate-direction/verification.md.


## Dated HVAC direction and permanent outdoor systems — 0.29.0
Feature 027 / PC-FR-001–006 and PC-NFR-001: physical outdoor membership is persisted in Settings; weekly plans inherit it and retain direction/participation controls. House setup offers a date-specific fixed Heat/Cool choice and optional read-only hourly forecast advice with explicit coverage, target basis and cool bias. No automatic choice or runtime reversal. Implemented, tested and deployed as 0.29.0 on 2026-12-08. Read-only live checks confirmed Settings topology and the dated direction card; existing saved records were preserved and no device commands were issued. The initial missing-hourly warning is corrected in 0.29.1 below; physical acceptance remains owner-run. See Feature 027 verification and checkpoint 037.

### 0.29.1 weather capability correction
PC-FR-007 corrects native HA integer-flag discovery. The prior missing-hourly warning could be an application error rather than a provider limitation. Existing hourly feeds need no replacement; recommendations still require the full requested period to be covered. Regression reproduced; 108 core, 90 web and 283 HA tests per supported version pass. Deployed and live-verified: the existing source is detected and native forecast retrieval works. Dates beyond its hourly horizon correctly receive no recommendation. No direction was saved or device command issued.


## Common-area weekly lighting — 0.30.0 (deployed)

Feature 028 / CA-FR-001–004 and CA-NFR-001 are implemented and locally tested. Common areas, hallways and bathrooms appear beside house-use choices even when disabled or without timing. Whole-plan Include / Leave unchanged affects lighting only, including explicit activities and final Off. Room setup opens separately; explicit targeted refresh preserves the weekly draft's other choices. Preview exposes Save draft, PDF/Print, browser Print and plan export. No automatic timing, settings mutation or activation was added. The owner subsequently authorized deployment and restart. All 90 files match the verified CI package, saved data was preserved, and the new controls and Preview toolbar were verified live after restart. No arming or device commands were issued. Physical timing acceptance remains owner-run. See Feature 028 verification and checkpoint 038.


### Grouped common-area review — 0.30.1 (not deployed)
CA-FR-005 adds Bathrooms, Hallways and Common areas groups, counts and an attention-only filter. Incomplete setup and partially untimed included lighting appear first; intentionally unchanged areas are not flagged for missing timing. Configured room details collapse, and view choices survive draft rerenders without changing schedules. English/Hebrew native controls and legacy bathroom classification are tested. HA remains on 0.30.0; grouping is packaged, not installed.


### Hallway night defaults and grouped review — 0.30.2
CA-FR-005/006 combined release authorized. Selected hallway nightlights default to candle lighting through sunrise while home only when no explicit existing lighting policy exists. Main-light commands are not introduced. Setup UI and backend compilation agree; existing drafts update only through an explicit room-lighting refresh or new-plan creation. Deployment never arms. Final verification is recorded in checkpoint 039.

0.30.2 is now deployed and live-validated after one authorized restart. All 90 installed files match the CI package; backup and saved-data preservation were verified at installation. Grouped category counts/filtering are visible in the saved-plan flow, and no control run was armed. The previously uninstalled 0.30.1 grouping is included in this release. Subsequent household edits were retained. See checkpoint 039.


## Armed schedule reminder recipients — 0.31.0 (deployed; recipient setup pending)
Feature 029 / AR-FR-001–005 and AR-NFR-001 add Friday 09:00 and candle-minus-two-hour reminders for armed/running schedules. Settings separately selects multiple Companion App devices and international SMS numbers, using the existing SMS sender. Frozen candle anchors, per-recipient durable claims, disarm checks, private legacy-store migration and bilingual configuration are tested. Existing lifecycle alerts remain separate. All channels for this feature default off pending recipient selection. The owner subsequently authorized deployment and restart. All package files and saved-data preservation were verified; HA reached RUNNING with the exact same armed schedule. Live Settings displays the recipient controls. No test notification, arming/disarming or execution-state change was performed. Recipient configuration and real delivery acceptance remain pending. See Feature 029 verification and checkpoint 040.

## Feature 030 — Frozen armed-plan view (0.32.0)
AP-FR-001–005 / AP-NFR-001 implemented with read-only exact-run projection, room/category filters, visual bands plus exact actions, authenticated bilingual PDF, house/execution entry points and exact-run push/SMS links. Tests cover frozen-source independence, authorization, non-actuation, disarm/read-failure display and stale PDF rejection. English/Hebrew PDFs rendered and inspected; fictional desktop/mobile browser layout and filtering checks passed. Live rollout and real notification delivery remain pending. Private real-plan artifacts are outside the repository. Existing deployment remains 0.31.0. Weekday/multi-day reminder policy is explicitly deferred.

0.32.0 rollout is now deployed and live-validated under owner authorization (checkpoint 041). All 97 installed files match; five saved stores were unchanged during installation. After restart HA is RUNNING and the existing armed schedule's full export is identical. The authenticated exact-run view, room filtering and PDF generation/download work live. Alert recipient settings/history are unchanged; actual Friday phone delivery remains pending.

## On-only nightlights — 0.32.1
AW-FR-025–026 / AW-NFR-010 implement explicit nightlight On-only commands with external morning Off informational in command-sequence policy. Legacy restrictions and other eligibility checks remain. Frozen view/PDF explains external Off. Regression and deployment verification are in checkpoint 042; the existing armed schedule must remain unchanged until owner replacement.

0.32.1 is deployed and live-validated (checkpoint 042). Package, restart, saved-state preservation and read-only readiness checks pass. The existing armed run remains unchanged; the owner must review and explicitly replace it to include the corrected nightlights. The [independent UX review](ux-audits/ux-review-2026-12.md) records recommendations from this checkpoint.

## Feature 031 — Phase 1 UX clarity (0.33.0 deployed and verified)
UX-FR-001–009 / UX-NFR-001–002 implement the approved assessment's clarity improvements: persistent saved-run/draft distinction, configured-room coverage, direct exact-run management, browser save feedback, language continuity, accurate rehearsal help, export hierarchy and recoverable errors. Compiler/executor behavior and frozen armed plans are unchanged. See `specs/031-phase-one-ux/` for scope, tasks and verification. Phase 2/3 changes and deployment remain separate.

Feature 031 local verification: 110 core tests, 106 web tests and 306 HA tests on each supported HA version (2026.8.2 and 2026.11.2) pass. English/Hebrew browser checks confirm paired status in Preview, preserved rehearsal scope and room filters, narrow layouts and direct run management. Native unload protection is behavior-tested; its browser confirmation dialog was not captured by automation. See Feature 031 verification. No live installation or saved-plan mutation was performed.

The owner subsequently authorized 0.33.0 deployment. All 100 files match the tested package; five saved stores were unchanged during installation and a rollback backup exists. After one restart HA reached RUNNING, the full armed execution export and frozen bundle remain identical, and household/rehearsal/notification data are preserved. Live authenticated paired status, coverage and exact-run management navigation pass read-only checks. No run or device was changed. Owner-run physical acceptance remains pending. See checkpoint 043.

## Feature 032 — Loading and Phase 2 UX (0.34.0 implemented and locally tested)
P2-FR-001–009 / P2-NFR-001–002 cover readable/parallel loading, foreground refresh coalescing, safe bridge recovery, period-first landing, stable navigation, room-focused setup, weekly scopes, reports and Settings grouping. Rehearsal defaults and all scheduling/armed-state semantics remain unchanged. Production remains on Phase 1 (0.33.0). See Feature 032 specifications and plan.

Feature 032 verification: 110 core tests, 111 web tests, 306 HA tests on each of 2026.8.2 and 2026.11.2, repository hygiene and reproducible package checks pass. Controlled slow-calendar testing shows House setup usable before calendar completion; bridge/refresh regressions cover missed handshakes, duplicate requests and no write replay. Desktop and 390px EN/HE journeys were checked with fictional data; a final mobile landing recheck was interrupted by browser tooling. No production connection, install, store write or device operation occurred. Live mobile resume timing and rollout acceptance remain pending. See `specs/032-phase-two-ux/verification.md`.

Feature 032 rollout is now deployed and verified under the owner's explicit authorization (checkpoint 045). HA is RUNNING with versioned 0.34.0 assets matching the tested package. All 108 installed files match; five stores were unchanged during installation. The existing armed export and frozen/sealed fields are identical after restart, and household/rehearsal/notification data are preserved. Live browser access was unavailable; the owner will test phone loading/resume behavior. No plan or device was changed.

## Feature 033 — Safe pre-execution replacement (implemented; deployment held)
RP-FR-001–012 / RP-NFR-001–004 are implemented and locally verified in review candidate 0.35.0: exact-source drafts and inclusions, frozen calendar, deterministic review, one durable authority switch, persistent outcome recovery, observer coordination, stable reminder lineage and retained history. Validation uses fictional fixtures, injected failures and both supported HA versions. No production access or change occurred; the deployed 0.34.0 armed plan was not touched. Activity emission is best-effort; durable receipts are authoritative. Absent requests remain unknown rather than being automatically retried. See feature 033 verification, acceptance traceability and checkpoint 046. Deployment and real-phone acceptance remain separate.

Feature 033 rollout is now deployed and verified under explicit owner authorization (checkpoint 047). HA 2026.8.2 reached RUNNING with 0.35.0; all 111 installed files and 13 served versioned assets match the tested package. The full existing armed export, 88 actions, raw execution/frozen/sealed data and saved settings are unchanged. No real replacement, arm/disarm, device test or notification was requested. Phone UX acceptance and future owner-confirmed replacement remain separate.

## 0.35.1 — compact armed summary (packaged, not deployed)
The owner-requested incremental presentation patch puts dates and next action first, collapses long included-device lists and groups secondary evidence tools. Counts and Disarm stay visible; all exact-run operations retain their behavior. RP-FR-013/014 and RP-NFR-005 pass local EN/HE mobile/keyboard verification, 110 core and 115 web tests. Package comparison proves scheduling/storage/device code unchanged from 0.35.0. See checkpoint 048. Production remains on 0.35.0 with its existing armed schedule untouched.

## Feature 034 — focused rehearsal (0.36.0 candidate, not deployed)
Implemented/tested: arbitrary dated as-of time in the plan timezone plus exact changeover mode; selected rooms and explicitly selected devices persist across target changes, with fresh eligibility/review/confirmation. Room-grouped previews retain visible exclusions; results summarize confirmed, already correct, skipped and unconfirmed outcomes. A/C preservation and separate restore safeguards remain unchanged. 112 core, 117 web and 36 rehearsal/HVAC tests on each supported HA version pass; EN/HE 320px browser checks pass. See `specs/034-rehearsal-ux/verification.md`. Package includes the pending 0.35.1 compact summary. Production remains 0.35.0; no live access or deployment. Owner review precedes rollout. Shared drafts remain next/deferred.

## Authorized 0.36.0 rollout — verified
Owner authorized deployment on 2026-12-09. The exact reviewed ZIP was installed after verifying an on-host code/store backup. All 111 files match the archive; all five saved stores remain byte-identical after restart. Home Assistant 2026.8.2 reached RUNNING; ShabbatFlow is loaded and eight served frontend assets match 0.36.0. Both complete saved-run exports match the private baseline, including the current armed schedule, frozen bundle, sealed fields, dates, actions, mappings, inclusion/exclusion and status. Household/rehearsal data and notification settings/history are unchanged. No rehearsal, arm/disarm, replacement or notification was invoked. Physical-phone rehearsal acceptance remains with the owner. See checkpoint 049.

## Saved-schedule rehearsal — 0.36.2 deployed and verified
Owner authorized implementation and deployment. Armed status and the saved visual plan now link directly to “Rehearse this saved schedule,” using an authenticated frozen-source read and saved events/inclusions. Drafts remain untouched. 112 core, 119 web and 353 full HA tests on each supported version pass; EN/HE mobile navigation is verified. The initial 0.36.1 source-loading mismatch was caught in live verification and corrected in 0.36.2, with an API regression added.

Home Assistant 2026.8.2 reached RUNNING after the final installation. Live source/catalog/review verification passes without Apply. Complete saved-run exports match the initial pre-upgrade baseline; the existing plan remains armed with unchanged schedule contents. All 113 installed files match the exact package and five saved stores remain byte-identical across the corrective installation. Household/rehearsal data and notification settings/history are preserved. Phone acceptance remains with the owner. See checkpoint 050.

## Navigation follow-up — 0.36.3 local candidate
Added a bilingual active-count badge to shared Armed plans navigation, counting only armed/running schedules. It refreshes on visible polling and resume, coalesces requests, and removes stale counts on read failure. Saved rehearsal retains shared navigation and exact-source Return to armed plan links. Draft rehearsal returns directly to the existing draft without recompiling.

112 core and 120 web tests pass; repository hygiene and generated package checks pass. A fictional browser walkthrough verified English navigation, Hebrew 390px layout without horizontal overflow, and return to the exact saved plan with language preserved. Backend scheduling and saved stores are unchanged. No live HA access or device operations; production remains 0.36.2. Deployment is pending.

## 0.36.3 authorized rollout — 2026-12-10
Owner authorized deployment of the reviewed navigation update. Verified the on-host code/store backup and installed all 113 package files; backend Python matches 0.36.2 except the version constant. One restart was requested. Home Assistant 2026.8.2 reached RUNNING; 13 served frontend assets match 0.36.3, including navigation and saved rehearsal. Both complete saved-run exports exactly match the fresh pre-upgrade baseline; the active schedule remains armed. Frozen source, events, inclusion/exclusion, mapping and sealed fields are preserved. Five saved stores match the backup byte for byte. Household settings, rehearsal history and notification settings/history are unchanged. Read-only saved-source/catalog/review checks pass; no Apply, device command, arm/disarm or replacement occurred. Phone acceptance remains with the owner. Package SHA-256: `d53d18fd6686c0b436113706e098d1e809c0307824de1cb5575884cd3b4d6495`.

## 0.36.4 rehearsal correctness — tested; authorized rollout pending

RH-FR-009–012 / RH-NFR-004 implemented and tested: persisted feedback history, On-only external-Off nightlights, explicit frozen HVAC mode, shared-system interlocks and correct mode restoration/no-op checks. 112 core, 121 web and 372 HA tests on each supported runtime pass; bilingual mobile/keyboard review passes. No scheduler/configuration changes. See `specs/034-rehearsal-ux/verification.md` and checkpoint 052. Live rollout and owner physical acceptance remain pending.

## 0.36.4 — authorized deployment verified

The owner-authorized package was installed with an on-host code and data-store backup and one Home Assistant restart. Home Assistant 2026.8.2 reached RUNNING with ShabbatFlow 0.36.4 loaded. All 113 installed files match the package; served frontend modules match local sources. Existing saved-run exports, frozen schedule content, inclusion/exclusion, mappings and status remain unchanged. All rehearsal exports and saved feedback match the private baseline; history now returns the previously omitted fields. Household settings and notification settings/history are unchanged. Five saved stores remain byte-identical to the backup.

Live read-only saved-source, catalog and preview checks confirm frozen HVAC direction/settings and On-only nightlight eligibility without applying a test. No rehearsal Apply, device command, arming, replacement or notification was invoked by this rollout. Actual supervised physical-device acceptance remains with the owner. Household lighting configuration was not changed.


### Temperature-window dwell correction — 0.36.5
Feature 023 SC-FR-014–017 credits established native mode duration when a control window opens. Minimum On/Off and restart/manual-override boundaries remain; no armed-plan migration. 112 core, 121 web and 388 HA tests on each supported runtime pass. Authorized deployment and read-only live verification completed: version 0.36.5 is loaded, all 113 installed files match, and all five saved stores remain byte-identical after restart. The existing plan remains armed without changing its frozen schedule or settings. Physical heating acceptance remains with the owner. See `specs/023-shared-climate-control/verification.md` and checkpoint 053.

## Feature 035 — room use and conflict clearance (0.37.0)
RU-FR-001–006 / RU-NFR-001–002: independent common-area daytime/Late evening presets, opt-in new-bundle nap nightlights, explicit saved/frozen Off-only shared-system clearance implemented. Legacy plans retain their compilation and contracts. Automated and bilingual mobile verification complete; deployed 0.37.0 with exact saved-data preservation verified before the separately authorized default change. Physical acceptance remains pending and is tracked separately in [verification](../specs/035-room-use-and-conflicts/verification.md).

## Feature 036 — whole-house climate summary (0.38.0)
CR-FR-001–004 / CR-NFR-001–002 implemented and verified: compact hourly indoor/outdoor statistics, frozen managed status/policies, explicit missing rooms and future independent-sensor coverage. Browser/native print/PDF share the canonical projection. Deployed with retained-store preservation and live report/PDF generation verified; physical temperature/comfort calibration is not inferred. See [verification](../specs/036-climate-summary/verification.md).

Report navigation patch 0.38.1 (CR-FR-005): implemented current-first same-period sorting, opt-in replaced history and explicit retained-successor links. Synthetic lineage and EN/HE keyboard/mobile RTL navigation verified; deployed and live-validated on HA 2026.12.2, with startup RUNNING and saved-data preservation checks. Historical records and control settings are unchanged.

## Feature 037 — temporary room usage (local implementation)
TU-FR-001–006 / TU-NFR-001–002: bounded dated sleeping assignments reuse the generic demand compiler, existing sleeping timing and destination climate policies. Contextual room action and a compact consolidated editor support independent lighting/HVAC exceptions without altering ordinary weekly planning. Draft/export, preview/print/PDF and sealed frozen-run metadata are integrated. No-assignment behavior and digests remain unchanged. See [specification](../specs/037-temporary-room-usage/spec.md), [verification and acceptance trace](../specs/037-temporary-room-usage/verification.md) and [user guide](temporary-room-usage.md). Implemented/tested locally; not deployed or physically accepted. Per-window controller switching, protected/shared-light takeover and a new file-import UI are outside this increment.

## Feature 038 — lighting review
Specified and authorized: shared draft/frozen lighting review, temporary-use outcomes, read-only moment inspection and rehearsal handoff, bilingual brochure refresh, full regression checks and subsequent preservation-verified deployment. Implementation/verification pending.

Feature 038 / 0.39.0 implementation verified: 137 core, 131 web and 422 HA tests per supported runtime; bilingual website build/link checks and fictional mobile journeys pass. Owner authorized whole-package HA deployment and commit/push for GitHub Pages publication. Rollout evidence pending. See specs/038-lighting-review/verification.md.

## Authorized rollout and publication — 2026-12-13
Owner approved the complete package, then explicitly authorized commit/push and website publication. Installed 0.39.0 after a verified on-host component/store backup. All 119 files match the archive; all five saved stores are byte-identical. Home Assistant 2026.12.2 reached RUNNING after one restart. The 73 versioned served assets match the package. Six saved execution exports and 20 rehearsal exports match the fresh baseline; frozen events, mapping, inclusion/exclusion, sealed fields and lifecycle remain intact. There was no armed or running plan at preflight. Household/climate/notification settings are unchanged. No rehearsal Apply, arm/disarm, replacement, device command or notification was invoked.

Release commit `9578cd2` is signed off with the configured noreply contributor identity. GitHub checks and both HA matrix jobs passed. The CI package is byte-identical to the installed archive. Website workflow 49084265979 published the refreshed English/Hebrew site; live browser checks confirmed version 0.39.0 and both current start guides. Website audit passed the configured high-severity threshold; the existing build dependency tree reports moderate advisories, with no dependency change in this release. Phone/WebView and physical-device acceptance remain owner follow-up.

Feature 039 / candidate 0.40.0: ON-FR-001–005 and ON-NFR-001 cover newcomer installation, provider guidance, additive labels, release publication, truthful website metadata and native Twilio compatibility. Implemented locally; verification and publication states are recorded in specs/039-onboarding-releases/verification.md. Marketplace/HACS qualification, public catalog inclusion and HA rollout are not complete.

Feature 039 extension ON-FR-006–009 / ON-NFR-002: Apache-2.0 distribution notices, spec maintenance gate, Marketplace metadata/brand assets, actual-installer fixture tests and intent-based EN/HE positioning are implemented locally. Hosted qualification and published-download acceptance remain pending. Feature 040 is a documentation-only functional parking lot for boilers and shutters; no actuator implementation or deployment is included.

## Published 0.40.0 and installation qualification — 2026-12-13
Feature 039 is published at v0.40.0. Core/web, all three HA compatibility jobs, hassfest and HACS pass. Fresh installation of the public release passes on isolated Linux HA 2026.12.2: 123 files match the public checksum/package, config flow loads, authenticated APIs/static assets work, and duplicate setup is rejected. README release links are evergreen and the EN/HE brochure reflects published metadata. See [verification](../specs/039-onboarding-releases/verification.md). Live HA deployment remains explicitly held; no existing household setup or saved schedule was changed. Catalog listing and physical delivery/phone acceptance remain separate.

## Bedroom comfort and lighting transitions · 2026-12-26

[Sleep and nap fans](../specs/017-room-fan-bindings/verification.md), [climate defaults](../specs/043-climate-defaults/verification.md) and [daytime choices, scheduled power and confirmed lighting transitions](../specs/045-daytime-and-lighting/verification.md) are implemented, tested and deployed in a private development build. Stored settings, fresh previews and readiness checks passed after restart. Physical acceptance and public release remain open.

## Shabbat overnight room defaults · 2026-12-26

[OD-FR-001–003 and OD-NFR-001](../specs/046-shabbat-overnight-default/spec.md) are implemented, tested and deployed privately. A setting save, fresh dated selection and lighting preview passed [verification](../specs/046-shabbat-overnight-default/verification.md). Physical acceptance remains open.

The [source checks](../specs/045-daytime-and-lighting/verification.md#scoped-source-checks) cover these four changes separately. A later fix for saving consecutive room edits in the same form passed local regression checks.

## My usual Shabbat · 2026-12-28

[US-FR-001–006 and US-NFR-001](../specs/047-usual-shabbat/spec.md) are implemented, tested and privately installed. The [verification record](../specs/047-usual-shabbat/verification.md) covers the dated entry, household preference, editable weekly summary, full planner, review and deployment checks. Live acceptance of a preference save and an armed weekend remains open.

## Flexible finishes

[FT-01–04](../specs/048-finish-times/spec.md) add optional fixed, duration and capped finishes to meal and activity planning. My usual Shabbat accepts separate undated family and hosting dinner rules. Weekly changes stay with the draft. Private development installation and read-back passed. Live event validation remains pending.
