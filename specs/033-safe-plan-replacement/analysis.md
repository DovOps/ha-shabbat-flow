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

## Draft editing and review follow-up
Changing weekly behavior clones the draft and redraws the form, discarding its open disclosure and active control. The replacement selection intentionally survives edits, including removal of the last command for a device. Review rejects every selected ID with missing or blocked readiness. The UI must reconcile these two views before requesting review and keep the server's independent validation for races. Automatic exclusions or additions would violate explicit scope.

RP-FR-017 uses the compiler's existing aggregation by physical ID across all rooms, aliases and days. A missing row is a mapping failure. The no-events code can also describe unsupported actions, so require empty event bounds and no additional failures. The server already compares every previously included device against the exact candidate. No scheduling, storage, controller or API change is needed.

Timing failures currently collapse into one code. Keep that code for existing callers and add explicit validation context before compiler-generated activity or rule identifiers can obscure the edited item. A server log reference can correlate a failure without copying configuration into logs. Saving an invalid draft is safe because review and confirmation still validate independently.

An authenticated API response can carry timing detail while the panel still displays the generic error. The panel proxy explicitly rebuilds failed responses, so the same-origin iframe harness must exercise a rejected API call through that proxy.

Timing details previously supplied the evidence but left users to locate a control and infer a valid adjustment. A guided jump works even when the compiler rejected a derived time. Proposed changes must compare the reported dates with the backing draft field to avoid clamping stale or derived input.
