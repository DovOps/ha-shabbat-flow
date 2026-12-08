# Checkpoint 040 — Armed reminders and recipient settings

## Scope
0.31.0 adds opt-in reminders on Friday at 09:00 and two hours before actual candle lighting from a frozen armed plan. Settings selects several discovered Companion App devices and SMS numbers; existing installed SMS sender and language settings are shared. Existing lifecycle and generic preparation alert choices remain separate. Defaults do not enroll recipients automatically.

Delivery uses the existing private notification outbox with per-recipient deduplication and durable claims. An inactive/disarmed run cannot send; a second check after the durable claim closes the persistence/disarm race. Independent failures do not stop other recipients. Submitted/unconfirmed remains distinct from phone delivery. No late catch-up beyond two minutes and no notification after candles.

## Verification
110 core, 96 web and 300 integration tests on each HA compatibility version (2026.8.2 and 2026.11.2) passed. Bilingual docs built and checked (288 pages, 17,566 links/assets before this checkpoint was added). Generated asset, package, repository and whitespace checks passed. New tests cover timing, DST, disarm/cancel, multiple push/SMS recipients, Hebrew SMS-only configuration, legacy settings preservation, migration, failure isolation and restart uncertainty. All providers and plans in tests are fictional.

Package SHA-256: `689a0036b98a432381f256884a42b93a56cf564d27ad3b36cae8f881802760f3`.

## Rollout
Packaged, not installed. The owner's existing armed environment was not accessed or restarted, and no devices, execution state or live notification settings were changed. No real test notification was sent. Deployment and recipient configuration remain pending; this feature is not yet providing live reminders. Public documentation publication does not deploy the Home Assistant package.
