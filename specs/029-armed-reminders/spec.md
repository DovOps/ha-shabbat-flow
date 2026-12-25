# Feature 029 — Armed schedule reminders

## Requirements
- **AR-FR-001**: Opt-in reminders at Friday 09:00 and two hours before Friday candle lighting, in the frozen execution plan's timezone. Use dated Friday candle anchors from the armed snapshot, not a draft or a refreshed calendar. Check every minute, with a two-minute lateness allowance; never send past candles or backfill old reminders. Adjacent holiday periods use their actual Friday candle anchor.
- **AR-FR-002**: Send only for an armed/running schedule, never an approved draft, rehearsal, stopped, completed or disarmed run. Recheck immediately before dispatch. Disarming cancels queued/future reminders; an already submitted provider call cannot be recalled. Notification setup cannot alter a run or actuate devices.
- **AR-FR-003**: Settings offers an explicit enable switch, multiple discovered Companion App devices and multiple E.164 SMS numbers with an existing configured SMS sender. Defaults are disabled and no recipients. Saving sends no test. Preserve lifecycle alerts and generic preparation reminders separately. Existing SMS provider required; no installation or credentials collection.
- **AR-FR-004**: Deduplicate each run/Friday/reminder/channel/recipient with durable claims. A failure for one recipient must not prevent the others. Interrupted delivery stays unknown and is not retried. Surface individual outcomes without claiming handset delivery.
- **AR-FR-005**: Migrate existing valid notification stores without losing settings or history; validate checksum before migration. Keep recipients private. English and Hebrew UI/messages, keyboard accessible selections, readable phone numbers in RTL.
- **AR-NFR-001**: No new dependency, actuator call, execution-store write or immediate live notification. Initial implementation excludes deployment/restart; a later owner-authorized rollout must back up saved data and verify the armed plan is unchanged after restart. Synthetic providers test delivery semantics. Missing notification providers do not block execution.

## Acceptance
Test both due times and timezone/DST behavior, Friday candle vs preparation/start distinction, non-Friday omission, disarm before dispatch, stale reminders, multiple channels/recipients, per-recipient failure, restart dedup, store migration, invalid targets, bilingual Settings selection and saving. Keep deployment/live delivery explicitly pending.

## Frozen view link follow-up (feature 030)
- **AR-FR-006**: Armed reminders link to the exact execution run, using an authenticated relative Companion App link and a configured secure external URL for SMS. A disarmed/missing run must not silently resolve to another plan. Existing reminder eligibility, recipients and timing remain unchanged. Verified by reminder payload and panel-routing tests; live link delivery awaits rollout and a configured due reminder.
