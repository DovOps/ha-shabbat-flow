# Checkpoint 034 — previewed power sequence

Release 0.24.0 replaces mandatory rehearsal proof and exclusive automation ownership with informational diagnostics for new activations. Preview shows the exact supported sequence; one Arm confirmation freezes it. Existing strict runs retain their sealed policy. A failed, missed or unavailable event is recorded without canceling later transitions.

Mapped native A/C power uses the displayed current or most recent retained active mode (history bounded to 90 days and registry lifetime, matching captured baseline as fallback). Mode is frozen at arming. Off sends explicit Off; no temperature, preset or fan-setting service is sent. Native fan power is also supported. Missing modes, unsupported profiles/targets and identity changes remain explicit technical exclusions. No periodic corrections or other-automation edits.

Validation: 94 core and 74 web tests; full 213-test suite on both supported HA versions plus the added temperature-profile exclusion regression. All 16 new scheduled-device tests pass on each version. EN/HE browser preview, Hebrew RTL at 390px, collapsed informational details and mode labels verified with fictional fixtures. Both website locales build; 226 pages and 12,230 relative links/assets pass checks. Repository hygiene and archive consistency pass.

Deployment evidence is recorded in feature 022 verification. No household arming or device tests are authorized by this release task.

Deployment complete: 78 archive files verified, four stores unchanged during installation, on-host backup and restart. Live 0.24.0 preview verified without activation; current/history climate modes and informational diagnostics displayed. GitHub full matrix passes (214 HA tests per version). Both languages published. See feature 022 verification for archive checksum and boundaries.
