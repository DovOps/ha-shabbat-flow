# Verification — Phase 2 candidate 0.34.0

Date: 2026-12-09. Local implementation/testing only; production remains on Phase 1, 0.33.0.

## Preservation boundary
No live Home Assistant connection, installation, restart, household write, notification, arming/disarming, device call, commit or push was performed for this feature. No household data was imported. Browser work used the loopback fictional gallery only. Its execution adapter rejects activation/control requests.

The compiler, schedule model, household persistence, execution engine and reminder scheduler are unchanged. Existing Phase 1 changes already in the working tree were preserved. This candidate adds presentation and loading changes; it does not migrate settings or replace frozen runs. No existing armed schedule is updated by page load, refresh, navigation, preview or language selection. A future rollout must repeat the exact live armed-export/store comparisons used for Phase 1.

## Automated checks
| Check | Result |
| --- | --- |
| Core unittest discovery with `PYTHONPATH=src` | 110 passed |
| `node --test tests/web.test.mjs` | 111 passed |
| HA suite on 2026.8.2 / hdate 1.2.1 | 306 passed |
| HA suite on 2026.11.2 / hdate 1.2.2 | 306 passed |
| `python3 scripts/check_repository.py` | Passed |
| `git diff --check` | Passed |
| `python3 scripts/build_ha.py --check --zip` | Passed; source/generated assets match |

HA suites emit five dependency deprecation warnings (aiohttp/backoff); no test failure. No new dependency was adopted. Pure engine and integration tests retain coverage for hosting, away, naps, shared climate, omitted common-area lighting, frozen schedules, restart behavior and notifications.

## Requirement evidence
| Requirement | Evidence |
| --- | --- |
| P2-FR-001/002 | Static meaningful labels and disabled data-dependent controls; loading/retry status; new deferred-calendar test renders usable House setup before either calendar read completes. Manual date edits survive late responses. Refresh-gate test proves one in-flight read across focus/poll/manual bursts, hidden-tab skipping and queued explicit discard. Existing dirty-draft/stale-settings tests pass. |
| P2-FR-003 | Missed initial handshake retries; foreign origin and unrelated replies cannot complete requests. Connection IDs prevent queued handshake reuse. A timed-out POST rejects and is not replayed when a later GET reconnects. Panel routing tests retain requested-room/armed links and ordinary iframe navigation. |
| P2-FR-004/005 | Landing independently reads household/upcoming while saved execution status uses its existing independent GET. Test covers pending/unavailable calendar, unreadable draft, read-only rendering and no false preparation action. Browser confirms separate draft and armed status, exact-run view and stable destinations. |
| P2-FR-006 | Browser room search narrows to one room; direct bedroom editor retains checked devices, with Lighting/A/C/Fans/shared facilities grouped. Ready/draft/blocked fixture cards stay distinct. Type policy, selection, ownership, stale settings and save contracts remain covered by existing web/core/integration tests. |
| P2-FR-007 | Browser multi-day fixture starts with daily arrangements; whole-period common lighting/climate have their own heading and jump link. Preview succeeds with the independently armed run still visible. Existing model tests pass without schedule changes. |
| P2-FR-008 | Browser list/detail show differing and unknown device-minutes before detailed report evidence. Worked/differed/next-change text comes before optional classifications. Unit test distinguishes absent data from zero, verifies EN/HE, and leaves input evidence unchanged. |
| P2-FR-009 | Browser Settings separates planning, A/C, armed Friday recipients, observation/preparation alerts, shared sender/language and connection health. Existing exact Friday timing text and notification payloads remain. Refreshing connection health no longer rebuilds editable forms. |
| P2-NFR-001/002 | No scheduling or store-schema change; all regression suites pass. Updated pages preserve language across navigation; EN/HE catalogs have parity. Native keyboard navigation/disclosures remain. Reduced-motion loading style and responsive layouts are included. |

## Browser checks and measured limits
- Chrome, fictional data only: desktop House overview/search, grouped bedroom editor, landing with no saved draft, multi-day upcoming dates, separate armed schedule, Prepare → Plan → Preview, Settings, reports and optional review sections.
- A gallery with an eight-second artificial calendar delay showed room search and editing available while the calendar still displayed its loading state. This demonstrates removal of the calendar from the House editor's critical path, not a measured improvement on the owner's phone.
- At 390px, Hebrew House setup had a 362px search field and document width/scroll width both 390px. A narrow report overflow found during review was corrected; the report then measured 390px/390px. Updated navigation retained Hebrew between House setup, saved schedules and reports. Keyboard Tab reached the navigation and controls.
- No console errors were returned during the completed desktop planning, Settings, saved-schedule and report checks.
- The final narrow landing-page recheck was interrupted by browser-control timeouts; three recovery attempts failed. Desktop landing and narrow House/report checks completed. This specific recheck remains pending; it is not claimed as passed.
- Long background suspension/discard and real HA/network latency on the owner's device were not measured. The bridge and foreground behavior are covered in controlled tests; live mobile acceptance follows an authorized deployment.

## Candidate artifact
`dist/shabbat-flow-0.34.0.zip`: 108 packaged files.

SHA-256: `0faaf9f6b21fcee5917a88cf767083e1250796327d14ebb913ae9214fd8c8305`

The same checksum was produced by generation and the subsequent check build. Deployment, real phone timing and physical acceptance remain separate. No automatic replacement/arming, changed rehearsal default, shared-draft backend or new reminder policy is included.

## Subsequent authorized deployment — 2026-12-09
The owner explicitly requested Phase 2 deployment and preservation verification. The exact candidate archive above was installed on HA 2026.8.2. All 108 files match and all five saved stores were byte-identical during installation; a verified rollback backup was retained. Python runtime modules other than the version constants and package dependencies were confirmed identical to the installed Phase 1 release.

One restart was requested. HA progressed through startup to RUNNING; authenticated versioned 0.34.0 assets match the packaged files. The full execution export, active status, included/excluded devices, event sequence and exact-run visual projection match the private pre-upgrade baseline. A final check after RUNNING confirms raw frozen bundle and sealed fields are identical on disk. Household settings, rehearsal records, notification settings and notification history also match. No arm/disarm, replacement, device test or notification was issued.

Live browser access was unavailable; authenticated API/file checks are complete, while phone loading/resume and visual acceptance remain pending the owner's test. No commit or push was performed. Private baseline, rollback location and household evidence remain outside this repository. See checkpoint 045.
