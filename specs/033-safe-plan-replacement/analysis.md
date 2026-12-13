# Implementation decisions

Owner approved local implementation and tests on 2026-12-09. Deployment, production access, commits and pushes remain excluded.

- Reuse the existing compiler and command-sequence readiness/dispatch adapters unchanged. Replacement is a separate lifecycle coordinator.
- Lock order: executor tick lock → executor lifecycle lock → observer lock. Rehearsal already takes executor lock before its own lock. Notification code never acquires executor locks. Shutdown sets closed before waiting on the tick lock; replacement checks closed again after awaited preparation.
- Store replacement receipts alongside execution authority. Retain receipts without time-based pruning (bounded to 200 operations; refuse further operations when full), including rejected outcomes, so a replay cannot acquire a fresh successor after history pruning. Keep lineage runs while any member is active; terminal lineages retain the existing 90-day history window. Old packages cannot load a replaced status: rollback requires an explicitly reviewed data-compatible recovery, never an old binary over replaced data or automatic restoration of an obsolete armed schedule.
- Review is a deterministic server-bound digest, not a shared server draft. Validate source revision/hash/approval, entire frozen dated snapshot, selected scope and material contracts again at commit. Source config and plan are copied into a distinct browser draft key.
- Stage observation without collection or notifications. One authoritative save publishes replacement plus a pending observer effect. Reconcile before returning success, on outcome reads and startup; dispatch is gated while effects are pending. Failed durable publication is reconciled from disk and fsynced again before resuming, otherwise fail closed with an unknown result.
- Reminder keys use stable root lineage; pending legacy keys resolve the current successor at send time, while claimed/submitted records prevent duplicate claims. Replacement generates no immediate notification.
- A request not seen by the server remains unconfirmed, never rejected based solely on absence. Only persisted rejected receipts are terminal. UI saves the operation identity before POST and never resubmits automatically.

Cancellation proof: the coordinator is shielded from HTTP/request cancellation; its caller waits for completion before cancellation propagates. Durable publication separately waits for its executor worker and disk reconciliation. This prevents a cancelled await from releasing a lock while an fsync/file replacement continues in a worker thread.

Activity is best-effort after durable commitment. Receipts survive an activity failure/process interruption, but the native activity event itself is not a transactional outbox and may be absent in that crash window.
