# Checkpoint 054 — room-use presets and conflict clearance

Feature 035 / release 0.37.0 implements the accepted Morning, Late morning, All day and Late evening presets, optional new-bundle nap nightlights, and explicit shared-system Off-only clearance for excluded as well as managed members. No thermostat tuning or automatic light enrollment. Existing frozen schedules preserve their original compiler semantics and policy.

Clearance requires current eligible demand and fresh frozen member identities. It persists intent, observes Off, waits 60 seconds, and rechecks before starting. Failed or uncertain commands are not replayed; a peer reactivated after clearance blocks instead of triggering repeated stops. Lifecycle changes cancel further work. Scheduled grace and managed-unit dwell remain intact.

Verification: 113 core tests, 122 browser tests, 411 integration tests on each supported HA version (2026.8.2 and 2026.11.2), repository hygiene and package checks passed. English/Hebrew mobile, RTL, keyboard focus and chosen preset retention inspected with fictional data. No new dependencies.

Deployment: Home Assistant 2026.12.2 reached RUNNING after the single restart. Owner-authorized upgrade from 0.36.5 to 0.37.0, private component/store backup, 114 installed files and 69 served assets matched the verified archive. Five saved stores were byte-identical after restart. Saved conflict clearance was then enabled separately; only the intended household-default flag and revision changed, with four other stores byte-identical. Retained execution/rehearsal exports remain exact. New live workspace generation exposes the accepted presets, nap capability and clearance policy without changing room mappings, timing or temperature thresholds. No plan armed and no device test sent.

Physical acceptance remains pending with newly reviewed plans and owner-configured Nightlights room roles. See [requirements](../specs/035-room-use-and-conflicts/spec.md) and [verification](../specs/035-room-use-and-conflicts/verification.md). No commit or push performed.
