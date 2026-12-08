# Checkpoint 040 — Armed reminders and recipient settings

## Scope
0.31.0 adds opt-in reminders on Friday at 09:00 and two hours before actual candle lighting from a frozen armed plan. Settings selects several discovered Companion App devices and SMS numbers; existing installed SMS sender and language settings are shared. Existing lifecycle and generic preparation alert choices remain separate. Defaults do not enroll recipients automatically.

Delivery uses the existing private notification outbox with per-recipient deduplication and durable claims. An inactive/disarmed run cannot send; a second check after the durable claim closes the persistence/disarm race. Independent failures do not stop other recipients. Submitted/unconfirmed remains distinct from phone delivery. No late catch-up beyond two minutes and no notification after candles.

## Verification
110 core, 96 web and 300 integration tests on each HA compatibility version (2026.8.2 and 2026.11.2) passed. Bilingual docs built and checked (288 pages, 17,566 links/assets before this checkpoint was added). Generated asset, package, repository and whitespace checks passed. New tests cover timing, DST, disarm/cancel, multiple push/SMS recipients, Hebrew SMS-only configuration, legacy settings preservation, migration, failure isolation and restart uncertainty. All providers and plans in tests are fictional.

Package SHA-256: `689a0036b98a432381f256884a42b93a56cf564d27ad3b36cae8f881802760f3`.

## Rollout
The owner subsequently authorized installation and restart, requiring the existing armed schedule to remain intact. Both GitHub workflows passed for `97c6e1d`, and the downloaded artifact matched the local package. All 90 installed files matched; a rollback component and all five saved stores were backed up. Saved stores were byte-identical immediately after installation.

HA reached RUNNING after one restart. Full execution exports and listing matched their pre-update captures exactly, including armed status, events, approval/revision and dispatch ledger. Household and rehearsal data were unchanged. Existing notification choices and history were preserved; new reminder options remained off with no recipients. The served module matched the package, and browser checks showed the armed state plus app-device and SMS controls in Settings. The settings tab was left open for the owner.

No activation, disarm, actuator command, recipient save or test notification was performed. Actual delivery remains unverified until the owner configures recipients and a reminder becomes due.
