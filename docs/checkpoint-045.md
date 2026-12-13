# Checkpoint 045 — Phase 2 deployment and armed-plan preservation

Date: 2026-12-09. Owner explicitly authorized deployment of Phase 2 and before/after preservation checks.

## Upgrade verification
Installed the tested 0.34.0 archive (108 files), SHA-256 `0faaf9f6b21fcee5917a88cf767083e1250796327d14ebb913ae9214fd8c8305`. A rollback backup of the previous component and saved stores was created and verified. All five stores were byte-identical during installation. Runtime Python modules other than version constants and package dependencies match the previously installed Phase 1 release.

After one requested restart, HA 2026.8.2 reached RUNNING. Versioned 0.34.0 home, household, navigation, loading, transport, panel, saved-schedule and planner assets match the package. The final filesystem check after RUNNING verifies all 108 installed files.

## Armed-schedule verification
The complete private armed execution export matches the pre-upgrade baseline exactly. Active status, selected/excluded devices, mapping, event IDs/times/actions and visual coverage are unchanged. Raw saved frozen bundle and sealed fields also match after startup. Household settings, rehearsal data, notification settings and notification history are preserved.

No arming/disarming, plan replacement, device test, notification, commit or push occurred. Private baseline and rollback details remain outside the reusable repository.

## Remaining acceptance
Browser access was unavailable during rollout. The owner will test loading/resume behavior on their phone. Reopen or fully reload the HA page once to load the new frontend before that test. API/file verification is complete; phone UX acceptance and the earlier final narrow landing recheck remain separate.
