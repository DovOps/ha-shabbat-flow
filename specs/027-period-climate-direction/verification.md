# Verification — 2026-12-08

Implemented and deployed as 0.29.0 with explicit owner authorization. 108 core tests, 90 web tests and 276 HA integration tests on each supported version passed. Both locale documentation builds and 270-page / 15,934-link checks passed. No household settings, direction or schedule was changed and no device commands were issued during rollout.

- PC-FR-001/004/006: `tests/ha/test_climate_advice.py` and `tests/ha/test_climate_settings.py` cover admin access, stale revisions, persistent topology, unknown-member rejection, independent instance/period defaults, exact-date inheritance, explicit draft application, ordinary room-save preservation and failed-storage rollback. Execution remains unarmed throughout.
- PC-FR-002/003/005: `tests/test_climate_advice.py` covers cool/heat boundary decisions, mixed weather, incomplete hourly coverage, malformed/duplicate samples, Celsius/Fahrenheit, DST coverage, target fallback and invalid margins. Native tests exercise only the read-only weather service and show forecast retrieval does not save a direction or call climate controls. Existing shared-system interlock and immutable-run regressions remain applicable.
- PC-FR-004/006 / PC-NFR-001: Web tests prove forecast results do not change selection, copying advice does not save, save is explicit, old async results cannot replace newer views, incomplete advice has no Apply button, room edits block concurrent saves, and Settings prevents duplicate membership. Weekly controls cannot edit membership.
- Local Chrome with fictional data: cold forecast showed 100% day/night coverage and Heating advice while Cooling remained selected; copying and keyboard-saving made the dated Heating choice visible. English/Hebrew RTL views, Settings membership save and return navigation passed. Opening a new weekly plan inherited saved membership and dated Heat; only fixed direction/conflict controls were editable in the system section.

Native hourly forecast availability/coverage depends on the installed provider. Retrieval time is not provider issue time. Physical HVAC acceptance remains owner-run. No automatic direction selection, runtime forecast loop, new weather provider or outdoor membership inference was added.

Release package: `shabbat-flow-0.29.0.zip`, SHA-256 `7a22be15dbba3a818ede48f177de1231ff0bc9973ec66ece8063865cd34f890a`. Generated assets and repository hygiene pass. The owner subsequently authorized deployment and one restart; release verification follows.

## Release 0.29.0 deployment

- Implementation commit: `b7d8038e46fd1f2ca4fcf27777a91d08a86af96f` on main.
- [Application CI](https://github.com/DovOps/ha-shabbat-flow/actions/runs/48061704938) and [bilingual website publication](https://github.com/DovOps/ha-shabbat-flow/actions/runs/48061704854) passed.
- The downloaded CI artifact matches the release archive hash above. All 89 installed files match the archive. An on-host component and four-store rollback backup was created; all saved stores stayed byte-identical during installation.
- One authorized HA restart loaded the versioned frontend and new direction API. The served direction module matches the packaged bytes.
- Read-only live browser checks confirmed permanent outdoor-system settings, preserved existing defaults, the dated direction card and optional forecast controls. No Settings or period choice was saved. The application reported no hourly capability and disabled advice. This was later traced to the native enum detection bug documented below, not an actual provider limitation.
- Saved household, execution and rehearsal records match pre-restart hashes. No control runs exist; rehearsals remain completed. No arming, device service, rehearsal application or automation change was performed.
- HA reported RUNNING at 12:51 UTC after the single restart. The deployment checkpoint also passed 108 core tests, 90 web tests, generated-asset parity and repository hygiene.


## 0.29.1 native weather capability repair

The 0.29.0 live source warning was caused by an overly strict `type(value) is int` check in the application. Native HA weather entities can retain `WeatherEntityFeature` IntFlag values in state attributes; those serialize as integers but failed the in-process check. The provider did support hourly forecasts. The new regression reproduced the failure with the native combined Daily/Hourly flags before the fix. Discovery now accepts integer subclasses while excluding booleans and malformed values. The same request test covers plain integers and native flags and confirms no saved choice, execution run or climate control side effect.

Read-only native forecast retrieval succeeded against the existing provider. Its hourly horizon did not cover the upcoming observance period at inspection time. Coverage remains a separate condition: do not invent a suggestion from current weather or substitute daily extrema for hourly day/night coverage. Earlier deployment notes describe what the UI reported, not the provider’s actual capabilities.

Repair verification: 108 core tests, 90 web tests and 283 HA integration tests on each of HA 2026.8.2 and 2026.11.2 passed. Repository hygiene and generated-asset parity passed. Release package SHA-256: `00917f0c323b1972acb606dee59a43539fd5058f3665bc909a8065ad73810448`. Installed with all 89 file bytes verified against the archive and matching downloaded CI artifact; four saved stores stayed byte-identical and a rollback backup was created.


- Repair commit: `a0b974aa75715ab1d2bed1d371d4e30339c343d1`; [application CI](https://github.com/DovOps/ha-shabbat-flow/actions/runs/48066490653) and [bilingual docs publication](https://github.com/DovOps/ha-shabbat-flow/actions/runs/48066490595) passed.
- One restart loaded the repaired API. Live discovery now reports the existing provider as available and hourly-capable. The browser’s enabled forecast button retrieves native data successfully and displays incomplete coverage for dates outside the current hourly horizon, without selecting or saving a direction.
- The previous no-hourly-source conclusion is superseded by this confirmed repair. No new integration, API key, provider configuration or location transfer was required. Full-period live recommendation acceptance still depends on the requested dates entering the source’s hourly horizon.
- Post-restart household, execution and rehearsal record hashes match the preflight; there are no control runs. No room timing, saved weekly direction, automation or device state was changed by the repair workflow.
