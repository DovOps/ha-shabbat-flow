# Verification

Locally verified for 0.31.0:
- 110 core unit tests and 96 web tests pass.
- 300 HA integration tests pass on each supported version, 2026.8.2 and 2026.11.2. Existing HA/backoff deprecation warnings only.
- Synthetic armed-reminder tests cover both due times, actual candle vs preparation timestamps, winter/summer timezone offsets, Friday anchors in adjacent holiday periods, inactive/rehearsal omission, stale due times, disarm after queue and after durable claim, independent recipient failure, missing providers, SMS-only Hebrew messages, migration, legacy-client preservation and restart deduplication. Service spies permit notification calls only; execution state is unchanged.
- English/Hebrew DOM tests select multiple devices and SMS numbers, deduplicate entries and save without sending; recipient inputs remain LTR with native keyboard-operable labels/fieldset controls.
- Bilingual website build/link check passes: 288 pages and 17,566 links/assets before final checkpoint text updates.
- Reproducible package and repository hygiene checks pass. No dependencies added.

Not deployed or live delivery-tested. No production configuration, execution run or device was changed. Real notification settings default disabled until an administrator selects recipients and enables the new reminders after installation. Device notification permissions, connectivity and SMS provider delivery remain live acceptance items. No real push or SMS message was sent.

Final copy review renamed the Settings entry to “Alerts and reminders” in both languages and removed the obsolete study-only hint. All 96 web tests, generated assets and hygiene checks passed after that copy change.
