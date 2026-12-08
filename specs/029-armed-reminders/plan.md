# Plan
1. Extend the existing private notification settings/outbox with backward-compatible migration and discovered mobile device labels.
2. Add frozen-run Friday reminder generation and recipient-aware durable dispatch to the existing timer; keep execution immutable.
3. Add an independent bilingual armed-reminder section in Settings using the existing alert provider and sender.
4. Verify synthetic timing, cancellation, migration, dispatch, UI and supported HA versions; update public docs and status. Commit/push without installing or restarting the owner's armed environment.
