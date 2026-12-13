# Checkpoint 050 — rehearsal from the saved armed plan

Owner authorized implementation and deployment. Added bilingual direct rehearsal links to saved status and the visual saved-plan view, a standalone page and an administrator-only frozen-source endpoint. Saved rehearsal projects actual saved events restricted to included devices, binds lifecycle and mapping, and keeps existing explicit Apply, observance/overlap and separate restore safeguards. No browser draft or replacement is created.

## Verification and correction
112 core and 119 web tests pass. All 353 HA tests pass on both supported runtimes (2026.8.2 and 2026.11.2), including source authorization/copy isolation, frozen projection, exclusions, source/mapping changes and restore after source disarm. Fictional EN/HE browser walkthrough verified exact-run navigation, retained target/room and 390px wrapping.

Initial 0.36.1 live verification discovered that the existing execution export omits its frozen bundle. The gallery had incorrectly supplied it. The new page failed closed without changing devices or schedules. Added the dedicated rehearsal source endpoint, corrected the gallery and added a real-API regression. Final package 0.36.2 SHA-256: `c8dd5889d1ecc0e941b37e3ce300c0461cc388f0684791f5d2ccd77ba15fe700`.

## Authorized rollout — 2026-12-10 final verification
Verified code/store backups before both installations. Each installation was followed by one requested restart; interrupted shutdown responses were not retried. An intervening connectivity failure happened before upload; read-only checks confirmed the installed version before safely retrying the corrective installation. No schedule/device operation was invoked to resolve connectivity.

Final Home Assistant 2026.8.2 state is RUNNING. All 113 installed files and 12 served versioned frontend assets match the final package. Live source, catalog and review calls return the saved source and saved actions; excluded devices remain excluded. No Apply was requested. Both saved-run exports match the original baseline across both installations. Frozen source, sealed fields, schedule events, inclusion/exclusion, mapping and armed status are unchanged. Five saved stores remain byte-identical across the corrective upgrade. Household settings, rehearsal history and notification settings/history are preserved. Private baselines and backups remain outside this repository.

No live rehearsal apply/restore, arm/disarm, replacement, device command, notification, commit or push. Owner phone acceptance remains pending; reload the HA panel to load the new versioned frontend.
