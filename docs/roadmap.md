# Product requirements and roadmap

All stages inherit English/Hebrew and RTL parity, offline planning, contributor household-data separation and explicit activation requirements. This is a general product, not a copy of one household's records.

## R1: local preview (current feature 001)
Fictional configurable rooms/resources, meal choices, independent climate/lighting offsets and homeowner-selected bedroom sleep-light cutoff, shared dependencies, explicit dated candle-lighting/sunrise/end inputs, multilingual timeline, validation, browser-local drafts and JSON export. No HA access or execution.

## R2: Home Assistant discovery and preview integration
Before hardening the integration, implement continuous multi-day planning from `specs/003-multiday-observance/spec.md`, alongside homeowner-defined schedule groups as specified in `specs/002-extensible-schedule-groups/spec.md`. Lighting and HVAC become presets over a generic schedule model. Include track-only groups and references to existing scenes/scripts; specialized appliance/cycle/elevator capabilities must be explicitly supported and approved, never inferred from on/off availability.
Read areas/entities and automation definitions using supported APIs; owner-confirm physical load/alias mappings. Guided setup in both languages; reference existing scenes/scripts and flag conflicting ownership. Build a native dashboard card and authenticated backend, with revision-aware household plans and administrator activation permissions. Calendar adapter snapshots verified local zmanim. Maintain a tested HA compatibility matrix. No Good Days dependency or compatibility commitment has been adopted; third-party proposals require review.

## R3: controlled execution
Detailed draft: [Feature 010 specification](../specs/010-controlled-execution/spec.md) and [implementation plan](../specs/010-controlled-execution/plan.md). Observe-only persistence, sampled comparison and a bounded unmanaged-automation overlay are implemented and deployed in 0.12.1; a separately armed binary-lighting pilot is implemented in Feature 018 / 0.20.0. Full HVAC and fan execution, handoffs and production qualification remain open.
Approve/freeze before earliest preparation event; policies for late edits and missing plans. Persist event outcomes, deduplicate actions, use absolute instants, bound retries, reconcile permitted current states after restart without replaying stale events. Separate per-bedroom temperatures, fan modes, pre-conditioning and wake/off rules from shared-space HVAC and lighting. Test recovery, rollback and offline operation before a weekday pilot and shadow Shabbat.

Existing boiler automations stay available. Owner-approved keep/suspend/activate windows snapshot prior enabled states and restore only what the planner changed, with intervening owner changes respected. Suspension is not a boiler-off command and may not stop an already running automation. Existing outdoor nightly 23:00 catch-all has one owner; one-night extension delays off, expires after the night and must not race the original rule.

## R4: profiles and observance expansion
Model sleeping and recreation as separate time-bounded room uses; allow both for the same room. Early/Standard/Late sleeping profiles adjust HVAC preparation, sleep lighting and wake/off independently without storing age or identity. HVAC includes heating and cooling with explicit supported mode/temperature selections. See feature 002 for the model; feature 001's room selector means sleeping only.
Morning/lunch/nap profiles; seasonal and late-friends fixed-time overrides; entry night scene; selective night-scene suppression; per-room sleep/wake controls. Handle consecutive Shabbat/Yom Tov days without intermediate false shutdowns. Local observance settings and end-boundary conventions are explicit. Special high-attendance prayer-service profiles are separate from residential defaults. No religious-policy inference.

## R5: feedback and historical analysis (phase-two capability)

Detailed requirements: `specs/004-feedback-loop/spec.md`. Start with optional 1–5 ratings and manual planned-versus-reported review tied to immutable plan revisions; add observed-history comparisons and trends when coverage is available. Proposals modify future drafts only after owner acceptance.
Post-observance multilingual feedback: actual rooms/meals, comfort by room/time, pre-conditioning, HVAC-off/wake, lighting changes, bathrooms/access, mornings, outdoor extension, interventions, what worked and one-time versus recurring requests. Compare versioned planned actions, actual observations and feedback. Codex proposes evidence-backed changes; owners approve new versions.

Read-only history import reports retention and coverage first. Deterministic snapshot-based metrics: transitions, duration, first/last use, censored intervals, sustained versus brief task lighting, co-activation, overlap and lead/lag. Deduplicate synchronized entities before correlation. Preserve missing/unavailable periods and context-attribution uncertainty; missing user ID never proves physical switching. Assisted-operation context is optional and not a religious-identity field. Correlation proposes groups/windows, never infers household identity or occupancy. Show sample size, evidence and uncertainty; identical inputs/settings produce identical results. Annual events are not ordinary-weekend training data.

## R6: reusable onboarding
Validated configuration import/export, synthetic example homes, optional sanitized inventory export and AI configuration-assistance prompt. Generated proposals use the same schema/compiler and remain drafts. Automatic conversion of arbitrary existing automations and optional messaging channels are deferred.

## R7: optional MCP/chat interface
See `specs/005-chat-interface/spec.md`. Offer plan inspection, future-draft editing, feedback and proposal review through the same application services as the dashboard. Evaluate HA-native MCP exposure first; no dependency is selected. Initial scope excludes activation and direct device control.

## Decisions still open
License choice before public release; provider-specific HVAC qualification; temperature limits; remaining household defaults and override lifecycle. Feature 010 records accepted native execution direction, admin activation, preparation deadline, retry/grace and retention defaults; implementation and qualification remain separate gates. No unknown value is silently promoted to an approved default.

### Approved next iteration: bedroom rest schedules
Feature 009 US12 adds optional daytime naps and independent late wake-up/HVAC-off choices per bedroom and dated day. Nap HVAC is separate from overnight lighting, supports preconditioning and preserves settings when requested; overlapping compatible demands keep units running continuously. Implemented, tested and deployed in 0.10.0; see checkpoint-010. Subsequent circulation and independent meal-HVAC settings were deployed in 0.11.0.

### Existing automation schedule overlay (approved specification)
Read-only forecasts for time/sun-based HA automations and conditions/triggers on the known mapped issur-melacha state. Show source badges and possible planner conflicts without changing automation ownership. Unsupported or unresolved schedules stay explicit. See MD-FR-020–022 and MD-NFR-009; literal time/sun triggers, weekday conditions and supported On/Off actions are implemented and deployed in 0.12.1. Issur-melacha conditions/triggers, arbitrary scripts and full ownership handoffs remain pending.

## Immediate validation path
See [prediction-only weekend and go-live gates](dry-run-to-live.md). This is a staged review plan: freeze exports, compare normal observed behavior and feedback, complete the specified executor, run authorized weekday/recovery tests, then explicitly arm a limited validated scope. The current preview remains non-executing.

## Current requirement and release coverage
See [requirements status](requirements-status.md) for the maintained feature map. Hourly thermal evidence and EN/HE visual observation reports are implemented/tested and deployed in 0.13.0. Live observation collection and real-data report review remain pending.

Observe 0.13.0 report additions: zones ranked by minute sampled On duration, combined all-zone hourly table, and aligned planned room-use/planned-light/observed-light bands. Missing time remains unknown. Implemented/tested/deployed in 0.13.0; real observation review remains pending.

## Standalone climate studies (0.14.0, deployed)
Feature 011 adds manual 1–48-hour studies without a Shabbat plan, selected zones/lighting, optional room reference sensors, read-only persistence and dedicated reports. Automated tests and fictional EN/HE review complete; real collection and PDF pagination pending. Scheduled starts and automatic summary delivery are future scope. Installed HA is 0.14.0; live setup/source discovery verified. No study started.

The same 0.14.0 package includes explicit room light/switch activity signals and distinct observed switch timelines. Both On and Off changes are evidence, never confirmed occupancy or manual operation.

0.14.1 adds room-scoped Select all / Clear all for climate-study activity signals. Implemented/tested, not yet deployed; HA remains 0.14.0.

## Settings and optional notifications (0.15.0)
Feature 012 implements dependency discovery, explicit SMS/Companion App lifecycle notifications and configurable pre-candle push reminders. Tests pass; deployed 0.15.0 with capability detection and disabled defaults verified. User-configured delivery and mobile report export are next validation steps. This does not implement scheduled climate studies, public report hosting, message replies or device execution. Existing execution qualification/activation/recovery roadmap remains unchanged.

## Documentation and brochure website
Feature 013 adds a local Docusaurus preview and GitHub Actions publication at the repository's Pages path. English/Hebrew visitor content and generated English specs share canonical repository sources. Public launch follows owner-controlled repository visibility and Pages setup; official HA verification and HACS inclusion are not claimed.

Documentation follow-up adds a prominent coding-agent/spec-driven developer guide and reviewed actual-interface gallery. Display name becomes Shabbat Flow with release limits shown separately. App navigation/status tile updates are included in packaged 0.15.1; production upgrade remains separate.

0.16.0 local checkpoint: EN/HE workflow gallery and room-option guide; selected-option inline explanations; HA icon metadata/fallback presentation; additive clock/sunrise nap and wake defaults, day-end naps and HH:MM lighting/rest offsets. Implemented and packaged locally; HA remains on 0.15.0. Native HA icon rendering and production UI installation are not yet live-validated. No execution or device-control changes.

0.16.1: clean existing-automation schedule and friendly grouped events delivered locally. Scheduled clock/sun and bounded registry-identified issur transitions supported; arbitrary calendar events/templates remain collapsed diagnostics, not guessed events. Device execution and production HA installation remain separate. Public documentation publication at dovops.io/ha-shabbat-flow authorized.

## Current HA deployment — 0.16.1
The owner-authorized upgrade is installed and the live panel verified after one restart (checkpoint 019). This supersedes earlier packaged/not-installed notes for 0.14.1–0.16.1. Saved household setup and notification choices were retained. Native HA icon elements, new navigation and dependency status presentation were verified live. Real-plan forecast accuracy, real-study reports and future device execution remain separate validation/implementation work. Public EN/HE documentation is live at https://dovops.io/ha-shabbat-flow/.

## 0.16.2 — study responsiveness and presentation
CS-FR-011/CS-NFR-007: targeted zone updates, preserved selections and lazy 50-item other-area batches implemented and locally tested with 100 zones/2,000 signals. UI-FR-006/UI-NFR-003: start-aligned icon/name groups, cached HA-owned SVG graphics and timeline labels. WEB-FR-012: fictional EN/HE Settings gallery and prominent current observe/future control scope. See checkpoint 020. Packaged; HA remains 0.16.1 pending installation and live freeze/icon validation.

## 0.16.3 — climate setup clarification
CS-FR-012/CS-NFR-008 and UI-FR-007 implemented: built-in A/C room-temperature default, optional additional comparison sensor, adjacent logical-start checkbox/icon/name layout, and retained locale selections. Verified with fictional large inventory and native sampling test. See checkpoint 021. Packaged, not installed; HA remains 0.16.1.

0.16.3 deployment completed: corrected versioned frontend URL, native SVG graphics, responsive tested zone/language interaction and EN/HE alignment verified live. Supersedes packaged-only notes above. Release marker consistency is now enforced during packaging and HA lifecycle tests. See checkpoint 021; real study/report validation and future device execution remain separate.

## 0.16.4 — easier setup and visible study status
Implemented/tested: automatic simple-day Home from explicit room/nap/home-meal choices, top/bottom green planner actions, compact room-status links and main-page plan/observation/climate-study overview. Custom partial-day availability remains deliberate review; saved drafts are identified as browser-local and are not activation. Package ready; no HA upgrade performed. HA remains 0.16.3. Next: authorized installation and validation against real saved plans/concurrent observation runs; execution roadmap remains separate.

0.16.4 deployment verified: backed-up replacement, 52-file parity, three retained stores, one HA restart, live saved-plan reopening and concurrent plan/climate status display with 20 native room icons. Supersedes the packaged-only state above. No device controls enabled; see checkpoint 022.

Brochure gallery now includes 0.16.4 home activity and room-readiness examples in English/Hebrew, using fictional data. Website-only publication; no HA installation needed.

PDF performance first step: print-only Arial/Tahoma preference implemented and bilingual embedding inspected. Next: install in a separately authorized upgrade, export a full report and compare phone rendering. Gradient/chart optimization remains a separate potential follow-up, not part of this change.

PDF font deployment: authorized static-only patch installed on 0.16.4 with seven-file checksum parity and backups; no HA restart or observation interruption. Supersedes the not-installed font note above. Browser cache marker added; phone performance comparison remains pending.

Next planning extension: feature 014. Deliver fixed meal/activity/service lighting controls first, independent fan/outlet previews next, then temperature-policy shadow replay and feedback classification. Keep first-live fixed-device qualification under feature 010 separate from conditional comfort and appliance execution. Do not turn an exceptional early meal into a global timing change. All new feature-014 requirements are specified, not implemented/deployed.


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

## Exact-plan weekday rehearsal — 0.21.0
Feature 019 implements supervised immediate tests of actual compiled plan moments, area/device selection, read-only simulation, context-aware restore and private feedback/export. Current live adapter remains qualified binary lighting only. Pending: browser acceptance, deployment, owner-supervised hardware rehearsal, then a separately approved limited weekend pilot. Room-level weekend control/observe allocation and qualified HVAC/fan/appliance actuation remain future work.


Deployment verified after access was restored: 71 packaged files byte-verified, three existing saved-data files preserved unchanged, on-host integration/storage backup, and one HA restart. The versioned 0.21.0 UI loaded with all 20 saved rooms ready. Exact-plan scenario discovery and read-only simulation succeeded against an existing saved plan; no rehearsal was applied and no control run was scheduled. Fictional EN/HE layout, area selection, simulation and keyboard activation were checked. Owner-supervised physical tests and mobile acceptance remain pending. Both GitHub checks and website publication passed for the implementation commit.


## Feature 020 — nap feedback and HVAC/fan rehearsal (0.22.0)
CF-FR-001–007 / CF-NFR-001–003 implement visible short-day nap clipping, adjacent timing errors, explicit private mode/speed capture and rehearsal-only HVAC/fan power with settings verification and reviewed restore. Scheduled eligibility stays lighting-only. Fan assignments require explicit activity events. No automatic hardware qualification, thermostat calibration or appliance actuation. Deployment and acceptance evidence: checkpoint 029.

0.22.0 installed and read-only verified: nap creation with boundary feedback, HVAC planned-state review and missing-baseline safeguard. Saved data preserved; no devices actuated or schedules armed. Owner-supervised HVAC/fan preservation and restore acceptance remain pending.

## Feature 021 — adoption playbook
AP-FR-001–005 / AP-NFR-001–003: shared EN/HE public and bundled guide, app navigation/contextual rehearsal help, gradual adoption gates, explicit capture/restore semantics and current eligibility limits implemented. Installed as a 0.22.0 static documentation patch without restart, saved-data changes or device control. Cached entry pages may need refresh; direct guide verified. Phone/print acceptance remains pending. See checkpoint 030.

Next UI checkpoint: prominent planner blockers at both Open planner buttons. Local implementation and automated checks completed; visual acceptance and installation remain pending. Do not deploy during the owner's active rehearsal.

Rehearsal selection follow-up (RH-FR-009–011, RH-NFR-004): local implementation adds explicit eligible-device selection, collapsed exclusions and actionable Apply prerequisites. Included in 0.22.1; hardware acceptance remains owner-supervised.

CF-FR-008–009 / CF-NFR-004: remembered-power policy implemented in 0.22.1 alongside existing captured/current preservation. Explicit mode/temperature editing remains specified for a later implementation.

0.22.1 deployed and read-only verified after one restart: remembered-settings selection works for an Off HVAC target, eligible-device bulk controls and exclusions behave as specified. No test/control run activated; hardware acceptance remains owner-supervised.

0.22.2 / RH-FR-012 and RH-NFR-005: supervised rehearsal removes explanation forms and treats resolved same-device writers as warnings. Scheduled activation safeguards unchanged. Implemented and deployed in 0.22.2; 94 core/70 web and 50 HA rehearsal/execution tests on each supported version pass. Installed read-only powder-room review verified without forms or unrelated automation entries.


## Feature 022 — armable workflow, stage 1
AW-FR-001–004 and applicable AW-NFR-001/002/004 are implemented and locally verified: grouped planner commands, a mobile drawer collapsed by default with per-tab preference, and separate read-only draft/control/observation/climate status. Compact status avoids inventory discovery and reports the next pending control event. This checkpoint is not deployed and changes no saved household observations or activation state. Scheduled control remains lighting-only. Evidence reuse, target-aware unattended conflict review, frozen-draft comparison, qualified scheduled HVAC/fans and unified outcomes remain staged work. See Feature 022 verification and checkpoint 033.


Stage 1 deployed as 0.22.3 after owner authorization: 77 installed files verified, four stores unchanged during installation, on-host backup and one HA restart. Installed planner shows the same scheduled observation and no active/pending control. No household settings, observation or activation changed. Later stages remain pending.

## Feature 022 — preview-first scheduled review

AW-FR-011 groups the lighting pilot review around devices with preview events. Eligible devices support bulk selection, devices without events appear in a collapsed list, and automation questions are grouped by source. The current approval payload and server validation still require answers for each selected device. Target-aware conflict review and rehearsal evidence reuse are pending. This change is tested locally and awaits deployment.

0.22.5 implements the clear arming UI and matching confirmed binary-lighting rehearsal reuse, with retry/partial-failure verification. One user confirmation composes existing approval and arming guards. Unresolved source reach is excluded instead of requesting prose. General target-aware analysis, scheduled HVAC/fans and owner acceptance remain pending. Locally verified, not deployed.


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


## Feature 025 — workflow Activity and disarm access
Local implementation adds native Activity outcomes for preview, arm/disarm, observation, climate study and supervised rehearsal/restore. A direct Plan status route exposes Disarm with explicit future-command, unchanged-device and continuing-observation semantics. Verification is recorded in the feature folder. Publication and deployment remain held by the owner; HA remains on 0.26.1. Automatic lifecycle/device-event reporting and cross-crash guaranteed delivery are outside this increment.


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

## Armed-plan readability and reminder follow-up
- Feature 030 / 0.32.0: frozen-run visual timelines, chronological actions, private PDF and exact-run Friday reminder links implemented and regression-tested; production rollout and authenticated browser/PDF verification completed; actual Companion App/SMS delivery remains pending.
- TODO (deferred): define reminders for midweek Yom Tov and continuous/back-to-back observance days. Resolve first and subsequent candle anchors, owner delivery preferences during observance, rollover, deduplication across adjacent periods, timezone/DST, and whether reminders can occur between days. Do not extend the Friday scheduler until this policy is agreed and tested.

0.32.1 corrects the On-only nightlight eligibility mismatch. Existing armed plans remain immutable; an owner-reviewed replacement is required to add formerly excluded lights. Other unscheduled devices are not automatically enrolled. Whole-app UX review requested separately; recommendations do not authorize live setup changes.

0.32.1 is deployed and live-validated (checkpoint 042). Package, restart, saved-state preservation and read-only readiness checks pass. The existing armed run remains unchanged; the owner must review and explicitly replace it to include the corrected nightlights. The [independent UX review](ux-audits/ux-review-2026-12.md) records recommendations from this checkpoint.

## Phase 1 UX clarity — Feature 031
Approved for local implementation: existing-journey clarity, coverage, draft/save status, exact-run management, EN/HE continuity and recoverable errors. Preserve scheduling and armed plans. Larger navigation/forms, shared drafts and safe replacement remain deferred. No production rollout is implied by local completion.

Feature 031 is now implemented and locally tested as candidate 0.33.0. The existing planner and scheduling semantics are preserved; rollout and physical acceptance remain pending separate authorization.

Feature 031 rollout is now deployed and live-verified under explicit owner authorization. The existing armed schedule is unchanged after restart, including its exact export and frozen source. Larger UX phases and physical acceptance remain separate. See checkpoint 043.

## Phase 2 — Feature 032 implementation
Owner approved loading improvements and the mockup's main-page/House setup direction. Implement presentation changes to weekly preparation, room setup, report priority and Settings grouping locally. Rehearsal default changes, Phase 3 replacement/shared drafts, new reminders and rollout remain separate. Preserve the deployed armed schedule.

Feature 032 is implemented and locally verified as candidate 0.34.0: period-first landing, stable navigation, searchable room setup, daily versus whole-period planning, grouped Settings/alerts and exception-first reports. Loading now has readable fallback labels, explicit feedback, concurrent reads and throttled refresh. The authenticated bridge recovers without replaying writes. Production remains on deployed Phase 1 (0.33.0); phone resume performance and candidate deployment are not yet live-validated. See checkpoint 044.

Feature 032 / 0.34.0 is now deployed and API/file-verified under explicit authorization. The existing armed schedule is unchanged after restart, including its full export and raw frozen source. Phone loading/resume acceptance remains with the owner; live browser verification was unavailable. Phase 3 replacement/shared drafts, rehearsal-default changes and new reminder policies remain deferred. See checkpoint 045.

## Phase 3A — Feature 033, safe pre-execution replacement (local implementation complete)
The owner approved the journey and local implementation/testing. Review candidate 0.35.0 adds exact frozen-source drafts, explicit comparison/confirmation, atomic pre-execution replacement, recoverable observer effects, durable operation receipts and reminder deduplication across replacement lineage. Compiler timing, device adapters and rehearsal defaults are preserved. See feature 033 verification and checkpoint 046. Deployment is explicitly held for review; installed 0.34.0 and the existing armed schedule were not accessed. Running-plan replacement, shared drafts, new-period reuse and new reminder policies remain deferred.

Feature 033 / 0.35.0 has subsequently been deployed under explicit authorization. Upgrade/API/file verification and exact armed-schedule preservation passed (checkpoint 047). The existing plan remains armed with the same 88 actions; no replacement was exercised. Phone acceptance remains with the owner.

## 0.35.1 — compact armed summary (packaged, not deployed)
The owner-requested incremental presentation patch puts dates and next action first, collapses long included-device lists and groups secondary evidence tools. Counts and Disarm stay visible; all exact-run operations retain their behavior. RP-FR-013/014 and RP-NFR-005 pass local EN/HE mobile/keyboard verification, 110 core and 115 web tests. Package comparison proves scheduling/storage/device code unchanged from 0.35.0. See checkpoint 048. Production remains on 0.35.0 with its existing armed schedule untouched.

## Next UX priority — rehearsal before shared drafts
Owner reprioritized rehearsal ahead of shared drafts to keep the next slice small. Next review journey: choose a scheduled moment → choose rooms → simulate the room state and inspect exact device changes → explicitly apply the selected test → inspect results → separately review restoration. Propose full-moment as the initial selection, retaining transition-only as an explicit alternative and preserving an already selected mode on language changes. Keep existing A/C preservation policy, observance guards, overlapping armed-plan restrictions and separate restoration. No automatic device selection, application, restoration or arming.

Implement only this focused rehearsal slice after its concrete journey/default review; defer shared draft persistence, reusable plans and new reminder policies. Existing deployed armed-plan replacement can reopen an approved schedule on another device before its cutoff, but it is not draft synchronization: the original remains armed and unfinished edits remain local. Do not recommend arming unfinished work as a storage mechanism.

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

## Feature 035 — room use and conflict clearance
Accepted scope: sunrise-based common-area daytime windows, Late evening at candle lighting +7 hours, mapped nap nightlights and explicit Off-only clearance of incompatible shared-system members before an eligible managed start. Thermostat thresholds remain unchanged. Implemented and deployed in 0.37.0; package, served assets, saved-data preservation and new-workspace generation verified. Future physical acceptance must use a newly reviewed plan. See [requirements](../specs/035-room-use-and-conflicts/spec.md) and [verification](../specs/035-room-use-and-conflicts/verification.md).

## Feature 036 — readable climate reporting
Implemented/tested/deployed in 0.38.0: whole-house room/outdoor temperature overview before detailed activity and decision histories; future area-sensor collection with provenance and missing-source coverage. No automatic tolerance tuning or retrospective sensor backfill. Deployment tracked in [verification](../specs/036-climate-summary/verification.md).

Report navigation patch 0.38.1 (CR-FR-005): implemented current-first same-period sorting, opt-in replaced history and explicit retained-successor links. Synthetic lineage and EN/HE keyboard/mobile RTL navigation verified; deployed and live-validated on HA 2026.12.2, with startup RUNNING and saved-data preservation checks. Historical records and control settings are unchanged.

## Feature 037 — temporary sleeping areas in a dated plan
Implemented and locally verified: optional room action plus consolidated summary, bounded lighting Off/restoration, preserved night lighting, inherited sleep timing with existing zone climate policy, multiple rooms/intervals, deterministic conflict validation, saved draft/export and frozen review/PDF integration. Existing shared HVAC governance remains authoritative; no independent live override framework or permanent room reclassification. [Specification](../specs/037-temporary-room-usage/spec.md) · [Verification](../specs/037-temporary-room-usage/verification.md).

No release/deployment or household activation is authorized by this work. Physical acceptance and native phone/WebView validation remain pending. Additional usage profiles, reusable preset management and bounded controller-type transitions are future scope.

## Feature 038 — lighting review
Specified and authorized: shared draft/frozen lighting review, temporary-use outcomes, read-only moment inspection and rehearsal handoff, bilingual brochure refresh, full regression checks and subsequent preservation-verified deployment. Implementation/verification pending.

Feature 038 / 0.39.0 implementation verified: 137 core, 131 web and 422 HA tests per supported runtime; bilingual website build/link checks and fictional mobile journeys pass. Owner authorized whole-package HA deployment and commit/push for GitHub Pages publication. Rollout evidence pending. See specs/038-lighting-review/verification.md.

## Authorized rollout and publication — 2026-12-13
Owner approved the complete package, then explicitly authorized commit/push and website publication. Installed 0.39.0 after a verified on-host component/store backup. All 119 files match the archive; all five saved stores are byte-identical. Home Assistant 2026.12.2 reached RUNNING after one restart. The 73 versioned served assets match the package. Six saved execution exports and 20 rehearsal exports match the fresh baseline; frozen events, mapping, inclusion/exclusion, sealed fields and lifecycle remain intact. There was no armed or running plan at preflight. Household/climate/notification settings are unchanged. No rehearsal Apply, arm/disarm, replacement, device command or notification was invoked.

Release commit `9578cd2` is signed off with the configured noreply contributor identity. GitHub checks and both HA matrix jobs passed. The CI package is byte-identical to the installed archive. Website workflow 49084265979 published the refreshed English/Hebrew site; live browser checks confirmed version 0.39.0 and both current start guides. Website audit passed the configured high-severity threshold; the existing build dependency tree reports moderate advisories, with no dependency change in this release. Phone/WebView and physical-device acceptance remain owner follow-up.

## Candidate 0.40.0 — newcomer setup, releases and native SMS
Feature 039 adds bilingual installation/provider guidance, additive label explanations, honest My HA setup links, native HA Twilio SMS compatibility with explicit selection and no migration/fallback, and a guarded tag-to-GitHub-Release/website workflow. Local core/web/both-HA and website checks pass; no tag, publication or HA upgrade performed. Marketplace/HACS metadata and validation workflows are prepared locally, with HA 2026.8.2 as the minimum supported baseline. Apache-2.0 licensing and mandatory specification maintenance are included. Published-download and hosted validation remain pending; see docs/release-process.md.

## Functional parking lot
[Future actuator ideas](functional-parking-lot.md) tracks opt-in hot water/boiler planning for Yom Tov and shutters/trisim tied to room use, sleeping or solar times. These are discovery items only: no boiler or shutter control is implemented or enabled. See [the scope specification](../specs/040-future-actuators/spec.md).

## Published 0.40.0 and installation qualification — 2026-12-13
Feature 039 is published at v0.40.0. Core/web, all three HA compatibility jobs, hassfest and HACS pass. Fresh installation of the public release passes on isolated Linux HA 2026.12.2: 123 files match the public checksum/package, config flow loads, authenticated APIs/static assets work, and duplicate setup is rejected. README release links are evergreen and the EN/HE brochure reflects published metadata. See [verification](../specs/039-onboarding-releases/verification.md). Live HA deployment remains explicitly held; no existing household setup or saved schedule was changed. Catalog listing and physical delivery/phone acceptance remain separate.

## Bedroom comfort and lighting transitions · 2026-12-26

New plans support [nap fan inheritance](../specs/017-room-fan-bindings/spec.md), [revised climate defaults](../specs/043-climate-defaults/spec.md) and [daytime A/C and fan windows](../specs/045-daytime-and-lighting/spec.md). Each A/C can use scheduled power or temperature control. Lighting changeovers check for an incoming light before releasing the outgoing lights. [Private deployment checks](../specs/045-daytime-and-lighting/verification.md) passed. Observe actual lighting feedback, fan starts and thermal cycles during a separately approved run.

## Recurring Shabbat overnight choices · 2026-12-26

[Feature 046](../specs/046-shabbat-overnight-default/spec.md) lets a sleeping room opt into an editable overnight profile for Shabbat in new plans. Private development [rollout and preview checks](../specs/046-shabbat-overnight-default/verification.md) passed. Existing drafts keep their own times. Physical acceptance and publication remain separate.

## Weekly planning from saved choices · 2026-12-28

[My usual Shabbat](../specs/047-usual-shabbat/spec.md) supports explicit reuse of home, meals, sleeping arrangements, naps and daytime comfort with each new calendar. The detailed planner and explicit arming review remain available. The private development [installation and preview](../specs/047-usual-shabbat/verification.md) passed. Household use and public release are separate milestones.

## Seasonal dinner and evening timing

[Flexible finishes](../specs/048-finish-times/spec.md) are implemented locally for meals, evening rooms and custom activities. Family and hosting dinner preferences can be reused independently. Private installation and dated previews passed. A live seasonal check remains open.
