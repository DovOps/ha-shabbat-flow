# Verification — 2026-12-08

Implemented and tested locally. No commit, push, deployment, restart, production Activity injection, schedule activation or physical device operation was performed for this feature. The deployed version remains 0.26.1; this workspace also contains the separate uncommitted Feature 024 work.

| Requirement | Evidence |
| --- | --- |
| UA-FR-001 native API and attribution | `tests/ha/test_activity.py` captures real HA `logbook_entry` events and checks authenticated user context, domain/name and localized messages. Both supported runtimes export the same native `async_log_entry` signature. |
| UA-FR-002 explicit preview intent | Generated vs background preview, unchanged compiler response/bundle, incomplete/rejected generation, malformed metadata, non-admin rejection and retry deduplication tests. JavaScript verifies intent is sent only by explicit preview, never forecast/background validation. |
| UA-FR-003 persisted outcomes | API arm/disarm, scheduled/immediate observation, study and rehearsal/restore transitions; idempotent retries; observer reload; no duplicate internal observation. Failed storage produces no success entry. Rehearsal uses fictional service spies, with start described as acceptance rather than confirmation. |
| UA-FR-004/005 disarm semantics and access | Integration tests preserve observation and prevent future dispatch after disarm. JavaScript checks Disarm before exports, correct run/revision, in-flight count and confirmed disarmed heading even if subsequent refresh fails. Chrome keyboard activation of Plan status link opens and focuses Armed status; fictional Disarm displays confirmation with continuing-observation semantics. English and Hebrew layout verified visually. |
| UA-FR-006 constrained data/locales | Tests assert no load/entity lists or study notes in Activity; only fixed localized text and server identifiers/counts/bounds. EN/HE key parity. |
| UA-NFR-001 failure isolation | Native emitter failure cannot undo saved disarm; store failure produces no Activity success. Generic one-time warning, no raw exception output. |
| UA-NFR-002 compatibility and regression | 100 core unittest tests, 85 JavaScript tests, 267 HA pytest tests on each of HA 2026.11.2 and 2026.8.2. Repository hygiene, generated asset parity and diff whitespace pass. Bilingual website build/check passes, including project-relative links/assets and canonical specification coverage. |

New coverage: ten HA test cases and three JavaScript cases. Existing full-suite tests include disarming an in-flight command and suppressing subsequent commands. Test runtimes report existing upstream HTTP/backoff deprecation warnings only.

The browser fixture was loopback-only and disconnected from Home Assistant. Its fake saved run and simulated Disarm response do not represent any household run. Native Recorder retention/filter integration and real installed Activity presentation remain deployment acceptance checks; this checkpoint validates emitted native events, not a production Activity screen. There is no exactly-once guarantee across a crash between persistence and publication, and no automatic lifecycle/device-event stream in this scope.


## Release 0.27.0 authorized
The owner authorized commit, push, installation and restart of Features 024 and 025. Prior deployment holds are superseded. Local verification passed; final release checks, backup, installation and live read-only acceptance are in progress. No household grouping, arming or physical rehearsal is authorized by deployment.


## Release 0.27.0 installed — 2026-12-08
Published to main in signed-off commit `ac6ba7ab7645797d8791bb4130a54820c7f7d96c`. [Application checks](https://github.com/DovOps/ha-shabbat-flow/actions/runs/48050754832) and [bilingual documentation publication](https://github.com/DovOps/ha-shabbat-flow/actions/runs/48050754773) passed. Final checks: 100 core tests, 85 web tests, and 267 integration tests on each supported HA version (2026.8.2 and 2026.11.2); zero dependency audit findings; 254 documentation pages and 14,502 relative links/assets checked.

The installed archive is byte-identical to the CI artifact, SHA-256 `d8201a609aa079e2f365c0a9c0948d663309623ba61d4d1a5e68956f3d7a1a64`. All 85 installed files match. A rollback copy of the previous component and four saved-data stores was retained; those stores were byte-identical across installation. One authorized restart was sent. The live planner loads the new module and generates its graphical/executable preview; household settings, execution records and rehearsal history remain unchanged. Shabbat Flow reports loaded and no schedule is armed.

Home Assistant reached RUNNING after startup. A real explicit preview was verified in the native Recorder-backed Activity API and visible Activity screen, with authenticated user attribution and no arming. No grouping or policy was selected on behalf of the household; no physical rehearsal, arming or device command was performed. The published start guides include a supervised pre-weekend checklist. Physical timed execution, shared-system behavior, thermal thresholds and disarm acceptance remain owner-run checks; immediate room rehearsal does not exercise shared-system or temperature-triggered scheduling.
