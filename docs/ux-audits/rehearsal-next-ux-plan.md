# Next UX slice: rehearsal

Owner priority: rehearsal first, shared drafts afterward. Keep this review small and reuse the existing rehearsal engine. The focused journey is implemented and deployed in 0.36.0 with armed-schedule preservation verified; owner phone rehearsal acceptance remains pending. See specs/034-rehearsal-ux.

## Proposed screen sequence
1. **Try a moment from your schedule** — choose any dated time within the plan and rooms, or a scheduled changeover. Retain explicitly selected devices across successive target times, rechecking eligibility and requiring fresh Apply confirmation. Default: **Whole room at this moment**; alternative: **Only actions scheduled at this time**. Show the explanation for the selected mode.
2. **Preview this test** — room-by-room rows showing current state, proposed state and devices left unchanged, including reasons. Preview changes no devices. Device inclusion stays explicit.
3. **Apply selected test changes** — clearly identify real changes before the existing explicit confirmation. Preserve current A/C settings by default and retain the existing optional remembered-settings policy.
4. **Check the result** — distinguish confirmed, already correct, skipped and unconfirmed outcomes. Offer **Review restoration** separately; never automatically restore.

## Preservation and acceptance
- Preserve the armed schedule, compiler, device adapters, observance and overlap guards. A/C power rehearsal remains distinct from temperature-triggered control.
- Keep user mode, room and device choices across language changes; material edits invalidate review.
- A moment with no transitions should explain why and offer whole-moment simulation, rather than silently changing mode or selecting devices.
- Verify EN/HE, phone layout, simulation-only navigation, exact explicit apply, skipped/unavailable devices and separate restore. Use fictional fixtures and service spies; no live test or deployment in the design review.

## Scope order
Rehearsal journey/default review → focused implementation/tests → separately authorized rollout. Shared drafts next. Existing 0.35.1 compact armed-summary patch is already packaged and not yet deployed.
