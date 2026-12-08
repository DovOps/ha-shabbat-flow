# Verification — 2026-12-08

Implemented locally, not deployed. 108 core tests, 90 web tests and 276 HA integration tests on each supported version passed. Both locale documentation builds and 270-page / 15,934-link checks passed. No household settings, direction, schedule or device state changed.

- PC-FR-001/004/006: `tests/ha/test_climate_advice.py` and `tests/ha/test_climate_settings.py` cover admin access, stale revisions, persistent topology, unknown-member rejection, independent instance/period defaults, exact-date inheritance, explicit draft application, ordinary room-save preservation and failed-storage rollback. Execution remains unarmed throughout.
- PC-FR-002/003/005: `tests/test_climate_advice.py` covers cool/heat boundary decisions, mixed weather, incomplete hourly coverage, malformed/duplicate samples, Celsius/Fahrenheit, DST coverage, target fallback and invalid margins. Native tests exercise only the read-only weather service and show forecast retrieval does not save a direction or call climate controls. Existing shared-system interlock and immutable-run regressions remain applicable.
- PC-FR-004/006 / PC-NFR-001: Web tests prove forecast results do not change selection, copying advice does not save, save is explicit, old async results cannot replace newer views, incomplete advice has no Apply button, room edits block concurrent saves, and Settings prevents duplicate membership. Weekly controls cannot edit membership.
- Local Chrome with fictional data: cold forecast showed 100% day/night coverage and Heating advice while Cooling remained selected; copying and keyboard-saving made the dated Heating choice visible. English/Hebrew RTL views, Settings membership save and return navigation passed. Opening a new weekly plan inherited saved membership and dated Heat; only fixed direction/conflict controls were editable in the system section.

Native hourly forecast availability/coverage depends on the installed provider. Retrieval time is not provider issue time. Physical HVAC acceptance remains owner-run. No automatic direction selection, runtime forecast loop, new weather provider or outdoor membership inference was added.

Release candidate: `shabbat-flow-0.29.0.zip`, SHA-256 `7a22be15dbba3a818ede48f177de1231ff0bc9973ec66ece8063865cd34f890a`. Generated assets and repository hygiene pass. This checkpoint does not deploy or restart HA.
