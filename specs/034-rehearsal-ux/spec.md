# Focused rehearsal UX
Status: implemented, tested and separately authorized rollout verified. Phone rehearsal acceptance remains pending.

- **RH-FR-001**: Default to setting selected rooms as of a dated plan time; retain exact changeover mode. Allow arbitrary local date/time within the plan period (including preparation), interpreted in the plan timezone, never the phone timezone. Reject nonexistent/ambiguous local times and out-of-period requests. Never change the real clock.
- **RH-FR-002**: Changing target time, mode, room or settings policy invalidates review. Each successive target requires a fresh preview, explicit device selection and existing supervised Apply confirmation. Never auto-advance or automatically apply.
- **RH-FR-003**: Preview groups devices by selected room, showing current/proposed state and visible exclusion reasons. Shared devices appear once. Unspecified states remain untouched. No transitions offers an explicit whole-moment alternative without selecting devices.
- **RH-FR-004**: Keep default A/C settings preservation, optional remembered policy, observance/overlap/stale-review guards and separate reviewed restoration. Results retain exact evidence distinguishing confirmed, already correct, skipped and unconfirmed.
- **RH-NFR-001**: EN/HE parity, native keyboard controls, RTL/mobile wrapping and language-change choice continuity. No dependencies.
- **RH-NFR-002**: Compiler, scheduled execution, device adapters and armed stores remain unchanged. Fictional fixtures/service spies only. No production access or deployment.

Acceptance: move between two arbitrary dated moments and a changeover; check scoped last-known planned states, unknown/excluded reasons, zero preview calls, exact selected Apply and separate restore; language changes retain inputs. Test timezone/DST boundaries and preservation regressions.

Owner clarification: keep room/device scope while moving through times. Remember explicitly selected device IDs across successive previews and language changes; recheck eligibility each time. Do not enroll new devices. A changed target clears confirmation and invalidates the old review (including an in-flight preview). Rooms and target remain editable after Apply. Restore has independent selection.

## 0.36.1 — rehearsal from an armed schedule
- **RH-FR-005**: Armed status and saved-plan view link directly to a standalone bilingual rehearsal page. Load the exact run by ID; do not read/write a browser draft or create a replacement draft. Label the frozen source and provide a return link.
- **RH-FR-006**: Server projection uses saved events restricted to saved included devices, bound to the frozen bundle and mapping. Saved exclusions cannot become eligible through this entry. Reject missing/changed/non-active sources for new tests; revalidate source at Apply. Preserve separate restoration of an existing rehearsal even if the source subsequently becomes inactive.
- **RH-NFR-003**: Reuse existing observance, overlap, explicit confirmation, A/C settings and restore safeguards. Upgrade never invokes a test or changes an armed plan. Owner explicitly authorizes deployment after local verification and exact pre/post preservation checks.

## Navigation follow-up (local)
- **RH-FR-007**: Shared Armed plans navigation shows a compact count of armed/running schedules; omit the badge at zero or when a current count cannot be read. Never present a failed read as confirmed zero. Refresh on visible-page intervals and resume, coalescing requests. Count does not include drafts, approved-only, disarmed or replaced history.
- **RH-FR-008**: Saved rehearsal retains shared navigation with Armed plans active and an exact-source Return to armed plan link. Draft rehearsal returns directly to its existing editable draft without clearing selections or recompiling it. EN/HE accessible labels and mobile/RTL wrapping remain intact.

## 0.36.4 — rehearsal correctness
- **RH-FR-009**: History includes persisted feedback, rehearsal/restore kind, original target selection and restoration relationship. Saved feedback survives refresh and restart; history stays compact and does not include bundles or ledgers. Show the target time separately from the actual test time.
- **RH-FR-010**: Explicit On-only nightlight rules with external morning release are eligible for supervised rehearsal, retaining an informational external-Off warning and all other guards. Other external handoffs remain excluded. Saved exclusions remain excluded.
- **RH-FR-011**: Saved-schedule rehearsal offers an explicit scheduled-mode policy using the frozen climate contract's fixed direction. Preserve reviewed temperature/fan settings, never send temperature commands or start thermal cycling. Do not infer a fixed direction for ungoverned automatic thermal policies. Keep current/captured and remembered policies available; default remains preservation. Require a fresh preview and consent after policy changes.
- **RH-FR-012**: Scheduled-mode preview and dispatch retain frozen shared-system membership/conflict checks. Unknown, suppressed or unsupported direction fails closed. An active opposite-mode unit requires manual attention, never automatic control of unselected units. A mode mismatch cannot count as already correct. Separate restoration must restore the known original mode only where compatible with shared-system policy and unchanged ownership/settings.
- **RH-NFR-004**: Owner authorizes implementation and redeployment of these fixes. Use fictional regression fixtures, bilingual labels and narrow mobile checks. Preserve all saved schedules, household configuration, rehearsal records and notification settings/history across deployment; no automatic rehearsal Apply. Scheduled executor semantics and dependencies remain unchanged.
