# Dependency decisions — review before integration

## Current accepted set
Python 3.11+ standard library and a modern browser. Node 18+ is a development test tool only. Official Spec Kit templates/scripts are development scaffolding, with provenance and license recorded. No HA runtime, custom integration, remote calendar service, frontend card library or copied third-party runtime/UI design is required by the preview. The original logo is a generated project asset.

## Explicit approval gate
Inspection of Good Days and other Shabbat dashboards was research only. Do not copy their source, UI design, branding or introduce mandatory/optional package dependencies without first presenting scope and alternatives to the owner. No association, endorsement or compatibility is claimed. A research candidate is not an adopted dependency.

## Proposed provider-neutral production contract (not implemented)
Setup lets the owner map existing HA entities to semantic inputs. Required planning data: dated candle-lighting, sunrise and agreed observance-end timestamps, timezone, observance category and coverage for the requested period. The preferred active-observance input is the homeowner-mapped “issur melacha in effect” binary sensor, covering Shabbat and Yom Tov. It is the live status signal, not a substitute for a dated future calendar. A current binary state alone cannot supply future schedule anchors.

Verify timestamp units/timezones, intended date, source settings, freshness, unavailable/unknown states, next-event rollover, multi-day semantics and future date coverage. Store provenance and dated snapshots. Never derive candle lighting using an unconfirmed sunset offset. An entity label does not establish its provider. Actual home entity IDs stay outside public examples.

Selected entities may come from different installed integrations without source-level coupling if they satisfy this contract. Missing required data blocks plan approval with a localized explanation. A validated frozen plan may remain usable through later sensor rollover/outage only under an explicit execution policy; that policy is deferred.

## HA dependency terminology
Integration `dependencies` in manifest.json concern HA integration setup; `after_dependencies` expresses optional ordering when applicable. Python `requirements` are separate library dependencies. Selecting an entity is not importing its custom integration. Declaring a custom integration dependency is not a promise to install/configure it for the user.

Reference: https://contributors.home-assistant.io/core/integrations/manifest/

Before R2, present actual providers, required fields, supported versions, install/configuration steps, missing-data behavior and alternatives. Obtain the owner's decision before incorporating provider-specific APIs, third-party UI designs, libraries or an executor. Read-only inspection does not change the production installation.

Multi-day planning is specified in `specs/003-multiday-observance/spec.md`: obtain the entire continuous period and its per-day anchors before approval. A status sensor remaining on across a day boundary must not prevent the next day’s preplanned meal/profile events. No provider package is selected by this requirement.

## Future optional MCP/chat adapter
Feature 005 is an approved future requirement, not an approved package selection. Evaluate the installed HA version’s MCP/LLM API extension support, scoped permissions and network/authentication requirements before deciding between HA-native exposure and a separate thin adapter. The current loopback harness remains local and unauthenticated; it is not a remote MCP server.

## Installable sample and default calendar direction
Feature 006 uses HA built-ins `frontend`, `http` and `panel_custom` only; no third-party runtime package is added. The user-selected default is HA's built-in Jewish Calendar (`jewish_calendar`), with optional startup ordering and registry-based discovery verified against HA 2026.11.2 source. Compatibility is tested with HA 2026.8.2 and 2026.11.2. Manual mode remains available without the provider. Optional selected-entity reads are an initial bridge, not a claim of full provider compatibility or multi-day future coverage.

Development compatibility tests install Home Assistant 2026.11.2, pytest 9.2.0 and pytest-asyncio 1.5.0 in an isolated Python 3.14 environment. These are test dependencies, not bundled packages. The installable sample runs within HA and uses its supplied libraries.

Feature 007 uses HA's built-in area/floor/device/entity registry helpers and `helpers.storage.Store`. No new external runtime dependency. Inventory synchronization uses visible-page polling (15 seconds and focus) against current registry snapshots, not a background service or external data store. Installation upgrade is explicitly authorized by the user.

Feature 008 uses the supported read-only `calendar.get_events` service and entity registry to read the installed Jewish Calendar daily/yearly entities. Provider selection uses registry metadata; no device service is exposed. No runtime library is added. Compatibility tests install the provider's own declared `hdate[astral]` dependency (1.2.1 for HA 2026.8.2; 1.2.2 for 2026.11.2) to exercise actual event generation. Source location, timezone, Israel/diaspora and candle/Havdalah offsets remain owned by Jewish Calendar. No changes to those settings are made.

Feature 009 reuses the existing HA registry/state reads and Store. Current HVAC reads are limited to mode, target temperature and supported fan setting. The wizard and bathroom demand policies add no external package or third-party design dependency.

Feature 009 power-only follow-up reads HA's `ClimateEntityFeature.TURN_ON/TURN_OFF` state flags as diagnostics. Inspection of the installed test runtime's HA 2026.8.2 `components/climate/__init__.py` confirms that the base `async_turn_on` can choose a mode. Flags therefore do not establish resume semantics. Typed `hvac_power` preview actions contain only on/off state; any future executor must verify a provider-specific adapter. No executor or extra dependency is introduced.

Feature 009 label filtering reads HA's built-in label registry and direct area/device/entity memberships. No external dependency, registry writes or third-party design is introduced.

Preview 0.7.0 reuses the accepted Jewish Calendar daily event feed for optional Shkia/sunset timestamps. Actual provider event generation is tested on both supported HA versions. No astronomical calculator, new external library, actuator or third-party design is added.

PDF export uses browser-native printing and the existing logo and language catalogs. No PDF library, external service or new runtime dependency is introduced.

## Feature 010 execution direction (accepted; observe-only checkpoint)
The proposed executor runs inside the existing HA integration using built-in storage, UTC event helpers and allowlisted service adapters. No third-party package or source is proposed. Review `specs/010-controlled-execution/spec.md` and `plan.md` before introducing execution. Native HVAC resume must be qualified per provider and installed unit; the generic HA climate fallback is insufficient. Automation introspection completeness and durable recovery guarantees require a compatibility spike. Preparing this specification authorizes no device or automation changes.

Observe-only 0.12.0 uses the HA automation component raw_config source behind its admin websocket, guarded for unavailable access, and HA’s built-in sun helper for external sun-trigger forecasts. No new package or source design is incorporated. Observation persistence uses Python standard-library atomic file replacement because the checked HA Store implementation can consume write errors. Native resume qualification and live execution remain deferred.

Forecast 0.12.1 also uses HA’s existing read-only target helper for literal label/area/device membership. Tested on both supported versions; no service dispatch, registry writes or new package.

Hourly thermal evidence (0.13.0) uses the existing HA state machine and entity/device/area registries only. Current weather temperature comes from a selected installed weather entity; no new provider, weather API call or dependency is introduced.

Feature 011 standalone climate studies reuse HA registries/state reads and the existing atomic observer storage, SVG renderer and native printing. No calendar service, new runtime dependency, external delivery or actuator is introduced.

## Feature 012 — optional lifecycle notification channels
User authorized discovery-based SMS and Companion App push implementation. The installed Twilio SMS UI 1.0.3 contract uses `twilio_sms_ui.send_message` with configured `from_number`, `target`, `message`; no third-party source copied or package installed. A completed service call is submitted/unconfirmed because this provider may catch upstream errors. Optional HA-native `notify.mobile_app_*` push uses the already-installed Companion App, selected explicitly. Uses documented iOS `url` / Android `clickAction` relative report paths: https://companion.home-assistant.io/docs/notifications/notifications-basic/ . No Nabu Casa subscription requirement is introduced by ShabbatFlow; remote report access depends on the user's existing HA connection.

Notifications are a separately opted-in outbound side effect; observe/preview still make zero actuator or automation-mutation calls. Both channels default off. Missing optional providers disable that channel without blocking planning/studies. Dedicated Settings performs read-only capability discovery, distinguishes requirement scopes and never installs/configures dependencies automatically. Jewish Calendar remains preferred with manual fallback.

## Feature 013 — requested Docusaurus website
The owner requested Docusaurus with a local preview and GitHub Pages deployment. Adopt Docusaurus core/classic preset 3.10.2, React/React DOM 18.3.1 and their npm lockfile solely in website/. No HA package dependency or borrowed third-party product design. Node 22 is the CI build runtime. Use official GitHub Pages artifact/deployment actions and OIDC, with owner-enabled publication. This approval does not assert official HA verification or change repository visibility.

The website lockfile overrides vulnerable transitive versions with tinypool 2.2.0, serialize-javascript 7.1.4 and uuid 11.1.1. Both locale production builds and npm audit verify this combination; review overrides on upgrades. No externally hosted fonts, analytics, form backend or additional hosting platform is used.

0.16.0 icon presentation reads HA registry/state icon names and uses the existing same-origin HA frontend `ha-icon` element when available. No icon library, CDN, remote font or additional package is introduced. The local standalone harness uses decorative fallback symbols; labels remain authoritative. Native HA icon rendering remains a production verification item.

Existing-automation issur forecasting uses the already accepted Jewish Calendar registry and saved provider-sourced continuous snapshot. Local inspection of HA's `issur_melacha_in_effect` adapter and its hdate implementation confirms candle-lighting/final-Havdalah boundaries remain continuous across adjacent observance days. No new calendar package or runtime control is added. Predictions remain conditional on saved anchors; current sensor state alone is never projected into the future.

0.16.2 retains HA’s own icon renderer in its owning same-origin document and copies/caches its SVG output for iframe display. No third-party icon dependency, CDN or service is added. Render waits are bounded; unavailable graphics retain labeled fallbacks.

0.18.0 Reports and owner reviews reuse authenticated admin HTTP, existing observer atomic storage, standard-library projections and native browser printing. No new package, provider, AI service or device call. Website additions use the existing Docusaurus/Pages workflow.

## Feature 016 — proposed, not adopted
ReportLab 5.1.0 with bidi/shaping extras is proposed for server-side stored PDF rendering (Pillow, charset-normalizer, rlbidi, uharfbuzz transitives). Alternative: headless Chromium with higher deployment cost. Current browser printing remains available but cannot satisfy mobile generation. Exact compatible transitive versions and Hebrew rendering must be verified before installation; owner decision pending. Sources: https://pypi.org/project/reportlab/5.1.0/ and https://docs.reportlab.com/rl-arabic/.

## Feature 016 — approved implementation
Owner approved ReportLab and Hebrew support dependencies. Uses `reportlab==5.1.0` and `python-bidi==0.6.12` from PyPI. ReportLab's `bidi` extra could not resolve: `rlbidi` is absent from the normal registry, so Unicode bidi ordering uses the approved-purpose python-bidi dependency instead; no extra index or HarfBuzz is needed for the default Hebrew/English text. ReportLab requires Pillow >=9 and charset-normalizer; test environment resolves Pillow 13.0.0 and charset-normalizer 3.5.2 (HA owns compatible transitive resolution).

Embedded DejaVu Sans 2.37 regular/bold supports both default languages. Official release archive: https://github.com/dejavu-fonts/dejavu-fonts/releases/download/version_2_37/dejavu-fonts-ttf-2.37.zip ; SHA-256 `7576310b219e04159d35ff61dd4a4ec4cdba4f35c00e002a136f00e96a908b0a`. Unmodified fonts and full Bitstream Vera/Arev license are in `custom_components/shabbat_flow/fonts/`. Rendering uses local assets only. No browser binary or cloud renderer is installed.

## Feature 018 — explicitly authorized native lighting execution
The owner requested implementation and deployment of a separate armable execution path. It uses existing HA built-in services, contexts, registries, UTC timers and standard-library atomic storage. No external package or copied integration is added. Only individually reviewed lighting On/Off targets are eligible; native HVAC qualification remains pending. Deployment is not approval or arming of a household plan.

## Feature 019 — exact-plan rehearsal
Reuses the approved native lighting adapter and HA service/context APIs, standard-library persistence and existing frontend. No new dependency or third-party implementation. Simulation never calls devices; immediate supervised tests require explicit reviewed target confirmation and cannot arm a weekend schedule.

## Feature 020 — explicitly requested rehearsal HVAC/fans
Owner requested supervised HVAC/fan tests preserving current settings. Reuses installed HA climate/fan services and capability constants; no new package. This extends only immediate rehearsal, not scheduled execution. Current-state baseline capture is read-only with respect to devices.

## Feature 021 — adoption guide
Uses bundled static HTML/CSS/JavaScript and localized JSON; the existing Docusaurus build generates public guide pages from the same content. No new dependencies, external help host, execution scope or tracking.

0.23.0 bounded script ownership inspection reuses HA's internal script EntityComponent raw_config (the same guarded read source exposed by its admin script/config websocket), verified locally against both supported HA versions. No new package or service call; missing or changed access remains unresolved.

## Approved documentation audit repair
Owner explicitly requested repairing the documentation audit and completing publication. Website-only overrides: cross-spawn 7.1.1 (stays on major 7), terser 5.51.4, websocket-driver 0.8.3. npm registry metadata and the maintainer changelog confirm patched releases: https://github.com/faye/websocket-driver-node/blob/main/CHANGELOG.md . The WebSocket update disables obsolete draft protocols by default; current browser RFC-6455 transport is verified separately. Docusaurus 3.10.2 and React 18.3.1 remain pinned. No HA runtime dependency or audit exemption is introduced.


## 0.24.0 scheduled power sequence
Owner explicitly requested informational conflicts/evidence and last-used-mode A/C power. No new dependency: use existing HA climate.set_hvac_mode, fan.turn_on/turn_off and recorder APIs. The read-only recorder query uses installed HA States/StatesMeta and session_scope on the recorder executor, bounded to 90 days and the current registry entity lifetime. SQLAlchemy is already supplied by HA; no new install, direct database path or copied third-party code. Verify the exact supported HA 2026.8.2/2026.11.2 schema and service behavior with fictional database rows and service spies.

0.24.1 Cool fallback and neutral unscheduled-device guidance add no dependencies or new service APIs. Proposed temperature-band control references HA climate attributes and generic thermostat hysteresis/minimum cycle semantics as research only: https://www.home-assistant.io/integrations/climate/ and https://www.home-assistant.io/integrations/generic_thermostat/ . No thermostat integration or runtime controller is adopted in this checkpoint.

0.25.0 uses the existing climate.set_hvac_mode service and climate state attributes with standard-library hysteresis/timers; no new dependency, provider integration or external source adoption. Local planning areas do not mutate HA registries.

## Feature 024 — shared outdoor-system governance
Uses existing native climate state/registry reads, sealed execution contracts and standard-library validation. No new dependency, external weather API or vendor adapter. Weather priority uses a manually entered, period-bound forecast reference and explicit fallback; this is not automatic forecast retrieval. No service calls are added to preview or setup.


## Feature 025 — workflow Activity
Reuses native Home Assistant Activity via `homeassistant.components.logbook.async_log_entry`, verified in installed HA 2026.8.2 and 2026.11.2. Emits a `logbook_entry` event with the authenticated `Context`, domain `shabbat_flow` and a fixed localized outcome. No service call, external analytics, new dependency or new database. Activity storage follows HA Recorder retention and include/exclude filters; the workflow stores remain authoritative. References: https://www.home-assistant.io/integrations/logbook/ and https://www.home-assistant.io/actions/logbook.log/ .

## Feature 027 — owner-requested forecast advice
Uses existing HA weather entities and native `weather.get_forecasts` with `type: hourly` and response data, solely on explicit advice requests. No new package/provider, outbound location transfer to a new service, or runtime forecast loop. Source: https://www.home-assistant.io/integrations/weather/ . Verify response and capability behavior against both supported installed HA versions. Forecasting is an optional decision aid; the owner saves a fixed direction separately.

## Feature 029 — armed reminders
Reuses the installed Twilio SMS UI send service, registered Companion App notify services, HA minute timer, frozen execution calendar and existing private atomic notification store. No new package or provider. Device display names use mobile_app config entries and HA's existing target-service slug convention, with registered-service fallback. Development uses synthetic providers only; no SMS or push tests are sent to a household.

## Feature 030 — Frozen armed-plan view
Reuses the approved private ReportLab/python-bidi renderer, embedded fonts, HA authentication and notification providers. Native HTML/CSS/JavaScript timelines add no runtime package, external resource or third-party design. Household exports remain outside the repository.

0.32.1 On-only nightlights reuse the existing binary command adapter and frozen-view renderer. No new dependency or automation discovery/control is added.

## Feature 031 — Phase 1 UX clarity
Uses existing native browser controls, browser-local draft storage, authenticated execution APIs and read-only frozen projections. No package, provider, design source or execution adapter is added. Compatibility verification reuses the approved pinned HA/test environments.

## Feature 033 — safe armed-plan replacement
Owner approved the repository-native journey and local implementation. Uses standard-library asyncio shielding, hashing, UUIDs and existing atomic storage, HA administrator APIs, native browser controls, frozen timeline/PDF renderer and reminder providers. No new package, service, third-party design or actuator adapter. Tests use existing approved environments and fictional device/notification spies only.

0.35.1 summary polish uses existing native HTML details/summary controls and scoped CSS. No new dependency, external design asset, backend API or service call.

Feature 034 uses existing Python standard-library zoneinfo and native datetime-local controls. No new package, service, third-party design or device adapter.

0.36.1 saved-schedule rehearsal reuses the existing authenticated export and rehearsal APIs, native frontend and frozen event records. No new package or provider is introduced.

0.36.4 rehearsal correctness reuses existing storage, native climate.set_hvac_mode and shared-system guards. No new dependency, service API or temperature-control loop.

## Feature 035 — room use and conflict clearance
Uses existing native climate.set_hvac_mode Off, HA state/registry/context APIs, asyncio locks/timeouts, private atomic execution storage and native browser controls. No new package, provider, service API or third-party design. Clearance never adjusts temperature/fan settings or invokes external automations.

Feature 036 reuses HA registry/state reads, hourly observation, pure Python statistics and the approved ReportLab/python-bidi renderer. No new runtime dependency, external service or device-control API.

## Feature 037 — temporary room usage
Reuses the standard-library compiler, existing browser controls, approved PDF renderer and HA storage/execution contracts. No new dependency, provider, third-party design, runtime automation or production access. Optional dated assignment metadata is sealed with newly approved runs; legacy runs without assignments retain their existing compilation and seals.

Feature 038 uses native browser controls/CSS, existing timezone utilities, frozen read APIs and the existing Docusaurus site. No new dependency or external service.

## Candidate 0.40.0 onboarding/distribution and native SMS
The owner explicitly requested built-in Twilio SMS support alongside the existing UI provider. This reuses the already-installed HA twilio_sms notify platform; no Twilio library, credentials or integration is installed by Shabbat Flow. Isolated discovery reads the native notify platform registry on supported HA versions and fails closed if no attributed service exists. No automatic provider fallback. Official HA/Met.no/Twilio/My HA instructions are research links, not adopted runtime dependencies. The owner requested My HA buttons; use official setup badges with explicit install-files-first wording, never as product branding. Release workflow adds only official GitHub download-artifact action alongside existing workflow tooling. The owner subsequently approved Marketplace qualification, including official HACS and hassfest CI validation. Workflow action wrappers are pinned to home-assistant/actions/hassfest 9e9565e68f5a70d874202871f4c4064d23814235 and hacs/action 1ebf01c408f29afcb6406bd431bc98fd8cbb15aa; their upstream Docker images remain upstream-managed. No runtime dependency is added. Brand assets reuse our existing candle icon and logo. Original project code is Apache-2.0; bundled font/vendor notices remain separate.

Publication qualification: owner explicitly requested upgrading actions/checkout to its Node.js 24 v7.0.1 action. Optional HA logbook/recorder manifest ordering describes existing API use without installing or enabling either integration. Marketplace logo is resized from the existing project asset to satisfy official validation.

Published installation qualification reuses the already-approved HA 2026.12.2/runtime dependencies in a fresh Python virtual environment on a GitHub-hosted Linux runner. Only a read-only GitHub token is supplied for release metadata; no HA credentials or private data. No additional application/runtime dependency is introduced.

## December 2026 website audit repair

Owner approved website-only overrides for domutils 4.1.2, css-what 8.1.0 and parse5 8.1.1 to clear the December audit findings. See the [domutils advisory](https://github.com/advisories/GHSA-f3vc-4w2g-4762), [css-what advisory](https://github.com/advisories/GHSA-2xp8-p559-r942) and [parse5 advisory](https://github.com/advisories/GHSA-wp8c-jm64-5g84). Docusaurus 3.10.2 and React remain pinned. The local compatibility preload restores the `isTag` helper from the patched parser's existing DomHandler dependency for CommonJS consumers. Its direct compatibility checks cover Cheerio, SVGO and PrettyError/Renderkid. Use Node 20.19+ on the 20.x line or Node 22.12+. The existing audit gate and Home Assistant runtime dependency set are preserved.
