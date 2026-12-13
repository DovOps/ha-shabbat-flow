# Implementation plan
1. Add presentation-only coverage and draft-state helpers; retain bundle serialization and existing local draft keys.
2. Keep saved control status visible across household steps; route selected runs to a standalone management page using existing execution API.
3. Add frozen coverage projection without altering events, run storage or engine. Reuse it in the saved visual view.
4. Preserve language context, correct selected rehearsal policy help, consolidate guidance and exports, and handle local readiness failures.
5. Extend fictional regression tests, regenerate packaged assets, run core/web/HA/hygiene/package checks and inspect EN/HE narrow/desktop browser flows. Record actual limitations separately from deployment.

## Analysis before implementation
The planner currently hides saved status in Preview, resets workflow/components on language change, and has no persistent draft-save indicator. Armed-view Manage depends on a browser draft. Readiness errors can leave Working visible. Coverage can be projected from already available bundles without changing eligibility. The safe implementation boundary is frontend presentation plus additive read-only frozen projection. No execution store migration or production interaction is needed.

## Outcome
Implemented as local candidate 0.33.0. Source and generated frontend assets are synchronized. Read-only presentation adds friendly labels and coverage; compiler/executor files and activation contracts have no diff. Verification details and remaining live/browser limitations are in `verification.md`.

## Authorized rollout
Verify the tested archive checksum; capture execution exports and saved settings privately outside the repository; check the next scheduled action is safely beyond the restart window. Back up the installed component and integration stores on the host, install with byte-for-byte package checks and confirm stores remain unchanged during installation. Restart HA once; verify RUNNING, versioned assets, exact equality of every saved execution export and frozen schedule, household/rehearsal/notification preservation, and read-only live UI. Never replace, arm or disarm a run during rollout.

## Rollout outcome
Owner-authorized 0.33.0 installation and one restart completed. All 100 installed files match the locally tested archive; five saved stores were unchanged during installation. HA reached RUNNING, served versioned assets match, and every execution export is exactly equal to the pre-upgrade capture. Frozen bundles/sealed fields, settings, rehearsal data and notification settings/history are preserved. Live paired status, room coverage and exact-run navigation were verified read-only. See checkpoint 043. No commit or push was performed.
