# Shabbat Flow — comprehensive UX assessment and proposed improvement plan

Date: 9 December 2026. Status: recommendations for owner review; no product changes approved or implemented by this assessment.

## Overall assessment

Shabbat Flow has a strong domain model and several unusually valuable capabilities: separate lighting and climate timing, shared-resource handling, an explicit preview-to-arm boundary, optional rehearsal, and a view of the exact frozen armed schedule. Preserve these. The visual identity is calm and the existing cards, room summaries and timeline vocabulary provide a useful foundation.

The main weakness is the amount of system knowledge required to complete an everyday task. A homeowner must understand permanent house setup, a browser workspace, a saved browser draft, a computed preview, an armed execution run, an observation and a rehearsal. These are legitimate technical distinctions, but the interface often presents them as equally important destinations. A user preparing for Shabbat chiefly wants to know:

1. Are these the correct dates and zmanim?
2. Does the plan fit our meals, sleeping arrangements and time at home?
3. What will each room actually be scheduled to do, including the lights or A/C that will be left alone?
4. Is the plan I just reviewed the one that is armed?
5. Can I make a correction without accidentally losing the working schedule?

The recommended direction is an incremental reorganization around these questions. A broad visual redesign or scheduling-engine rewrite is not justified by this review.

## Method and limits

This review combines fresh browser walkthroughs of the repository's fictional gallery harness with current source and specification inspection. It extends the earlier source-only [December review](ux-review-2026-12.md); it is not a participant usability study.

Browser-reviewed: house overview; bedroom editing and lighting phases; multi-day planning; timing disclosure; generated preview; rehearsal scenario selection and simulation; observation setup; reports list and a completed observation report; review form; climate study setup; Settings capability/error states; Hebrew planner and preview at a 390 × 844 viewport. Desktop screenshots were inspected as well. The sampled mobile page had a 390px document width at a 390px viewport; timelines used their own wider scroll areas.

Source-reviewed: the current arming/readiness UI, disarming, exact armed view and projection, PDF entry points, notification configuration, common-area controls, climate inheritance/direction and draft persistence. The gallery's execution endpoint implements an older review operation, whereas the current UI requests readiness; its notification fixture also lacks newer fields. Therefore the observed readiness and Settings failures are **harness limitations, not evidence that the installed HA integration is broken**. The failure presentation itself is still useful UX evidence.

No live HA connection, device action, automation change, notification delivery or production save was performed. Exact armed-state transitions, provider behavior, native Companion App behavior, all PDF pages and full keyboard/screen-reader operation were not freshly verified. No accessibility-conformance claim is made. Example dates and rooms are fictional and do not represent a validated religious calendar.

Evidence labels below: **Observed** = fresh browser inspection; **Source** = verified in current implementation; **Proposal** = a design recommendation requiring validation.

## Preserve deliberately

| Existing strength | Why it matters | Preservation rule |
| --- | --- | --- |
| Preview → Arm, with explicit final activation | Users can inspect before authorizing future commands | Never auto-arm on save, refresh, import, setup changes or forecast refresh; keep a single meaningful final Arm action |
| Frozen armed plan and PDF | Gives a dependable answer to what was actually authorized | Always read the selected run; never silently substitute a browser draft |
| Lighting and A/C timing are independent | Matches pre-cooling, bedtime and background-light needs | Simpler controls must retain this independence |
| Shared bathrooms and shared climate identity | Avoids duplicate physical-device planning and premature shutoff | Explain shared dependencies without flattening them into independent controls |
| Room-at-a-glance and one-room setup | More manageable than one enormous household form | Improve entry and contextual relevance, retain the model |
| Common-area categories and attention filtering | Helps find incomplete hallways/bathrooms without opening everything | Retain categories and filter; always show totals and a Show all path |
| Optional supervised rehearsal near Arm | Builds confidence without making every weekly plan a test procedure | Keep simulation, explicit real Apply and separately reviewed restore |
| Precise Disarm semantics | Makes consequences understandable | Preserve “stop future actions; leave devices as they are”; distinguish stopping observation |
| Forecast suggestion requires explicit adoption | Supports judgment without silently changing climate behavior | Do not introduce automatic mode reversal or automatic acceptance |
| English/Hebrew support and RTL layouts | Core product accessibility for the audience | Treat both languages as acceptance criteria for every changed journey |
| Explicit unknown and conditional states | Honest distinction between intention, commands and measured outcomes | Never translate unknown into Off or a temperature window into guaranteed continuous On |

## Proposed information architecture

Use stable application navigation: **This Shabbat / upcoming period**, **Armed plan**, **House setup**, **Reports**, **Settings**, with contextual **Help**. The period label should adapt to Yom Tov and continuous multi-day observances. Keep Climate Study accessible under Reports/advanced tools rather than giving it precedence over weekly planning.

Within the weekly plan, retain a small sequence: **Plan → Review → Arm**. Rehearsal and observation are optional branches, not additional mandatory steps. The armed view remains a destination users can open independently of a browser draft.

The landing page should show the dated period, candle lighting/end, current armed status, and one appropriate primary action: Start plan, Continue draft, Review changes, or View armed plan. A compact notice can identify setup issues. Permanent room configuration should not fill the recurring weekly landing experience.

Use three clearly named scopes throughout:

- **House defaults:** reused when preparing future plans.
- **This period's draft:** editable; say where it is saved and whether it differs from the reviewed preview.
- **Armed schedule:** exact saved commands; show its dates, status and next action independently of the draft.

## Common journeys: current friction and recommended flow

### 1. First-time setup: “Help me prepare my home once”

**Current:** The room wizard, selected-room scope and Save & next are sound. However, the house overview mixes planning, studies, execution, inventory and persistent setup. A bedroom editor displays “Bathroom natural daylight,” a substantial explanation of Common Area behavior, and A/C meal controls under “Night, morning and meal lighting.” Room selection is reached through Choose rooms below existing room summaries. **Observed.**

**Recommended walkthrough:** Confirm calendar/timezone → select rooms → configure each room's lights/A/C/fans → choose sensible timing defaults → review the whole-house summary → prepare the first dated plan. Show only controls relevant to the selected area type, with an explicit advanced path for exceptions. Put Add or manage rooms beside Rooms at a glance. Keep labels/all-area discovery as optional setup tools. Display friendly names first, with entity identifiers available for disambiguation.

A room card should say “Configured” rather than relying on an unqualified “Ready.” Its weekly equivalent can say “Included this period.” Neither should imply that its devices are armed.

**Success:** A first-time user can add a hallway, assign main and night lights, explain its normal pattern and identify whether it has any commands in the upcoming plan, without consulting the developer guide.

### 2. Ordinary weekly preparation: “Mostly the same as usual”

**Current:** Day choices, room profiles, per-meal choices, naps and an at-a-glance summary are valuable. But the planner begins with workflow text, status panels and extensive A/C configuration before everyday weekly choices. On a phone, the first screen ends in operational status, before meals or bedrooms. **Observed.**

**Recommended walkthrough:** Open This Shabbat → confirm dates → choose home/away periods → review meals → choose sleeping rooms and bed/wake times → check common-area lighting → review the concise A/C direction summary → Review schedule.

Provide an optional guided checklist for new users and direct section navigation for returning users. Avoid forcing a wizard every week. Make “Use usual arrangements” or “Copy a previous successful plan” a later, explicit feature: remap relative timing to current dated anchors, show the differences and require fresh review. It must never copy old timestamps or carry armed status forward.

Show actual times beside Early/Standard/Late; users should not have to remember what a profile means. Name the most useful edits directly: Bedtime, Wake-up, A/C starts before bedtime, Lights change at bedtime. Keep advanced offset rules available.

**Success:** A returning user with valid setup reaches a correct review without entering House setup or Settings. Proposed usability target: ordinary unchanged preparation in approximately three minutes; measure before treating this as a release requirement.

### 3. Hosting, naps and partial absence: “This week is different”

**Current:** Meals, room uses and naps are separately editable. Selecting a room, nap or meal at home marks the day Someone home; removing it does not mark everyone away. Whole-plan common-area choices appear beneath the selected day's availability, while their explanatory text says they apply to the entire plan. **Observed/Source.**

**Recommended walkthrough:** Change the relevant day → choose Hosting and its time → see which lighting and A/C rooms that selection schedules → add a guest bedroom or nap → inspect the local change summary → Review.

Use explicit scope markers: “This day” and “All days in this plan.” Move whole-period settings above the day section or give them unmistakable visual boundaries. A meal card should list lights and A/C separately; choosing Hosting should visibly explain what differs from Family. Keep “No meal” distinct from “Away,” since nobody eating at home does not mean nobody is home.

When an activity changes availability, show an adjacent notice such as “Marked someone home because lunch is at home.” Offer a clear review path for contradictory home/away inputs. Expose “Home for part of the day” without requiring a JSON or low-level interval editor.

**Success:** Users can express lunch away with someone still at home, or a nap without an overnight stay, and correctly predict which common-area rules apply.

### 4. Lighting coverage: “Will the hallway and bathroom be right?”

**Current:** Common-area grouping and targeted refresh from saved room setup are useful. However, configured, included, timed and armed are separate states. The armed-view backend projects only included devices; the UI shows a global excluded count, so missing devices can disappear from a room view. **Source.**

**Recommended walkthrough:** Open a room coverage card → see Main lights, Night lights, A/C and Fans → inspect each item's scheduled/unchanged/needs-attention status → follow a direct correction link → return to the same draft → review the exact change.

Keep a separate coverage summary beside the execution timeline. Do not draw excluded devices as if they have executable actions. Where the frozen source lacks an expected device, explicitly say coverage is unavailable rather than inventing an expectation from today's changed inventory.

For an external morning shutoff, say “Shabbat Flow turns this on; existing HA automation is responsible for morning Off; cutoff not verified here.” For an item with no later Off, make that visible in the room summary. Do not change the final-Off default or take over an existing automation as a UX shortcut.

**Success:** A user looking at a hallway can identify both the scheduled lights and the lights that will receive no commands, with a reason for each known omission.

### 5. Climate choices: “Keep the rooms comfortable without understanding the engine”

**Current:** Physical outdoor-system membership lives in Settings; dated direction lives on House setup; room behavior lives in the weekly plan; applying saved A/C settings updates an existing draft explicitly. These are reasonable data boundaries but a difficult user journey. **Observed/Source.**

**Recommended walkthrough:** Within the weekly plan, show “This period: Cooling — from saved choice” or “Heating — house default,” followed by affected systems. Expand only to change direction, request optional forecast guidance, or adjust individual A/C behavior. Physical membership remains a setup concern with a contextual edit link.

Each room's compact summary should distinguish:

- Direction: heating/cooling and which shared system governs it.
- Behavior: scheduled power, temperature-triggered, or leave unchanged.
- Timing: the room/meal/activity windows that allow operation.
- Target: live thermostat target or a target frozen for this plan.

Explain temperature control with an example calculated from the selected values: “Cooling may start above X during this window and stop at Y.” Put deviation/minimum-run technical terms in the expanded controls. Do not imply that the app sends thermostat-target or fan-setting commands when it does not.

Before applying saved system settings to a draft, show the resulting changes, particularly membership or direction changes. Keep deliberate application and frozen armed behavior intact.

**Success:** Users can explain why a room's A/C might remain off within an allowed window, identify the governing direction and distinguish changing this week's plan from changing future defaults.

### 6. Review and arm: “Show me exactly what I am trusting”

**Current:** Graphical intent, chronological events and an executable readiness list provide depth. But preview can show a prominent NOT ARMED state while another run remains armed: the plan status section is hidden on Preview and execution review hides saved run cards. This is a source-confirmed presentation issue; it was not exercised with a live armed run. **Source.**

**Recommended walkthrough:** Review dates and coverage → inspect rooms or key moments → resolve actual blockers and understand omissions → optionally rehearse → Arm once → see the armed schedule identity, dates and next action.

Always show paired status when relevant: “Current schedule: Armed” and “Your changes: Draft, not armed.” Distinguish blocking errors from informational conflicts and optional tests; do not turn all warnings into new prerequisites.

Use the executable action set as the authoritative arming summary. Retain intended-plan visualization, but mark omissions and suppressions where users encounter them. Add a compact “House at this time” view for candle lighting, dinner, bedtime, morning, lunch and observance end. A room state means its planned state, not verified current state. Include the actual calendar date and timezone.

**Success:** While draft B is being reviewed and run A is armed, users correctly identify which one will execute and what Arm would change. They can identify omitted devices before activation.

### 7. Rehearsal: “Let me walk through bedtime now”

**Current:** The optional entry point and explicit Apply/restore boundary are excellent. The default test type is “Run this transition only,” which can produce no useful state at the first candle-lighting moment. In the sampled simulation all devices were in Cannot be included; the fixture also intentionally prohibits real Apply. The selected preserve-settings policy was followed by unconditional “No capture required” remembered-settings help. **Observed/Source.**

**Recommended walkthrough:** Choose a meaningful moment → select rooms → simulate their planned state → inspect current versus desired state → select devices → explicitly Apply now → inspect results → review restore → return to Preview.

Default this walk-through to “Set rooms as planned at this time.” Keep transition-only as an advanced choice. This changes the default test scope and therefore must be reviewed as a behavioral choice; it must not preselect devices or authorize Apply. Where no planned state is known, say so and offer the next meaningful moment, rather than implying everything should be Off. Summarize related/shared areas before simulation.

Match helper text to the selected A/C/fan policy. Keep the distinction between testing power and exercising temperature-triggered scheduling visible.

**Success:** Users can test bedtime without learning the word transition, know which devices might change, and understand that neither entering the screen nor simulating arms or operates anything.

### 8. Correcting an armed schedule: “Move bedtime without losing the working plan”

**Current:** Draft edits leave armed runs unchanged, correctly. The armed-view Manage link returns to a saved browser draft path rather than carrying the selected run identity into a dedicated management flow. Current documentation describes explicit Disarm followed by Arm of a replacement. **Source.**

**Recommended immediate improvement:** Make run management address the selected run even when there is no local draft. Keep current Disarm behavior and explain the replacement sequence clearly.

**Recommended separate feature:** “Prepare changes to this armed plan” copies the frozen source into a new draft. Show added, removed and retimed actions. “Replace armed schedule” must be a server-supported operation with overlap, stale-review, restart, failure and in-flight-command handling. It cannot be implemented merely as a UI button that performs Disarm then Arm.

The old plan should remain authoritative until the replacement commits successfully; abandonment or failed validation must leave it unchanged. A request timeout must lead to status verification, not a blind retry. Define what happens when execution has already begun before offering replacement in that state.

**Success:** Abandoning an edit, losing the connection or failing replacement cannot silently leave the household with neither plan or two overlapping plans.

### 9. Friday reassurance and multi-day holidays

**Current:** Armed reminders link to the exact frozen schedule, a valuable capability. They apply to armed/running schedules at the specified Friday times. They do not provide a general reminder that an unarmed draft needs arming. Additional Yom Tov reminder policy is explicitly deferred in feature 030. **Source.**

**Recommended:** Show a plain-language reminder summary with recipients, language, eligible dates and next due reminder. Separate “Armed schedule reminders” from observation/study lifecycle notifications. Preserve submitted/unconfirmed versus delivered semantics.

An optional “You have not armed a plan” reminder is a separate future feature requiring an explicit opt-in and calendar/observance-aware policy. Do not silently reinterpret existing notifications or extend Friday timing to Yom Tov.

For multi-day plans, show the continuous period across the top and label each day with both its observance identity and civil span, including the preceding evening. Retain reviewed copy-previous-day behavior. Indicate which days still need decisions and show every overnight handoff and final boundary in review. Avoid implying that an intermediate candle event is the end of the whole plan.

**Success:** Users can tell which evening belongs to which day, which choices apply throughout, and what reminders they will and will not receive.

### 10. After Shabbat: “What should I improve next time?”

**Current:** Reports provide filters, exports, expected-versus-observed distinctions and feedback. The example headline is “Agreement among assessed device-minutes: 95.9%”; the review form includes six selectors before its narrative fields. Scheduled and still-observing cards can already say Needs review. Climate Study exposes a long zone list in the large fictional fixture. **Observed.**

**Recommended walkthrough:** Open the period → see exceptions by room → distinguish command outcomes from observed state agreement → record what worked and one adjustment → explicitly apply that adjustment to a future draft when supported.

Lead with concrete exceptions and coverage: “One sampled event differed; ten device-minutes were unknown,” with the timing and device when available. Keep percentages, full series and technical evidence under Details. Do not equate a high agreement percentage with comfort or successful command delivery.

Make “What worked?” and “What should change next time?” the primary review. Keep classification, requirements routing and follow-up status optional. Mark an ongoing report In progress; request a retrospective review after completion. Search/group climate zones for larger installations and keep this expert tool discoverable from Reports.

**Success:** A user can identify one meaningful adjustment without interpreting device-minutes or filing an application requirement.

## Cross-cutting findings and recommendations

| ID | Priority | Finding and evidence | Proposed treatment |
| --- | --- | --- | --- |
| UX-01 | High | Active run can disappear while a different preview says not armed. Source: `period.mjs`, `execution.mjs` | Persistent, independently refreshed draft/armed status; errors show unknown status rather than no active plan |
| UX-02 | High | Armed view omits room-level coverage of excluded devices. Source: `armed_plan.py`, `armed-plan.mjs` | Coverage summary separate from executable timeline; explain exclusions and intentional nonparticipation |
| UX-03 | High | Managing a selected armed run depends on the browser-draft route. Source: `armed-plan.html` | Direct run-specific management; later reviewed replacement feature |
| UX-04 | High | Weekly plan is below status/configuration detail. Observed | Period-first landing and task-first planner order; compact operational summary |
| UX-05 | High | Draft save is explicit local storage; weekly editor lacks the house editor's unsaved-navigation guard. Source: `period.mjs`, `household.mjs` | Persistent unsaved/saved timestamp and storage scope; recoverable draft protection; cross-device storage as separate feature |
| UX-06 | Medium | Whole-period and per-day controls are visually interleaved. Observed/Source | Explicit scope grouping and change summaries |
| UX-07 | Medium | Room setup contains irrelevant type-specific copy and cross-category controls. Observed | Contextual fields, accessible advanced disclosures and clearer light/A/C grouping |
| UX-08 | High | Climate direction, membership, behavior and inheritance require several destinations. Source | Weekly summary with origin labels and contextual edit/apply paths |
| UX-09 | Medium | Rehearsal default does not match a room-state walk-through; help contradicts selected policy. Observed/Source | Full-moment default proposal, conditional policy help, meaningful empty states |
| UX-10 | Medium | Language change from Preview returns to Plan. Observed/Source | Preserve workflow step, selected day, filters, draft and review context |
| UX-11 | Medium | Large explanations and repeated workflow sentences compete with decisions. Observed | One-sentence operational explanation beside the action; detailed rationale under Help |
| UX-12 | Medium | Export PDF / Print, Browser print and JSON have similar visual prominence. Observed | Primary Download PDF, secondary Print and advanced export; explicitly retain full-versus-filtered scope |
| UX-13 | Medium | Fixture readiness failure showed a raw code and left Working visible below. Observed; unavailable backend operation is fixture-specific | Clear local failure state, Retry, retained draft and separate current-run status; unknown-code fallback |
| UX-14 | Medium | Initial phone screen contains no weekly decisions; timelines require local scrolling. Observed | Reduce introductory height; stable section navigation; tap-to-read room/moment list alternative |
| UX-15 | Medium | Reports prioritize technical aggregates and review classification. Observed | Exceptions first, evidence second, lightweight feedback |
| UX-16 | Medium | Notification families share a long form; Friday armed reminders have narrower meaning than “remind me to prepare.” Source | Distinct groups, next-due summary, explain eligibility; optional unarmed reminder separately |
| UX-17 | Medium | Many names for similar concepts: HVAC/A/C, schedule/control/run, Arm/activation. Observed/Source | Consistent consumer vocabulary, with technical identifiers in details; validate Hebrew terminology with users |
| UX-18 | Medium | Dense Settings capability cards dominate general settings, and missing provider errors have limited recovery context. Observed/Source | Group Planning, A/C systems, Notifications, Connection health; each failure says what still works and the next action |

Priority describes user impact, not a measured incidence or a claim that every finding is a production defect.

## Visual, language and accessibility direction

Keep the logo, restrained colors, readable cards and action-state colors. Spend design effort on hierarchy rather than decorative replacement. Use one primary action per task section. Reduce duplicate introductory text and use compact, plainly named statuses: Configured, Draft saved, Needs review, Armed, Running, Completed, Disarmed and Status unavailable. Do not compress these into a generic green Ready.

Timeline colors must have text/pattern equivalents. Maintain the difference between no command yet, explicitly Off, planned On and temperature control allowed. Pair the chart with a phone-friendly text sequence. A room or moment selection should reveal exact timestamps on tap and keyboard, not rely on hover.

The sampled Hebrew screens mirror correctly and avoid page-level horizontal overflow. This is a good base, not completion of an accessibility audit. Verify focus order, visible focus, labels with room context, errors near fields, keyboard-operated disclosures and day switching, long Hebrew names, mixed-direction entity IDs/times, text enlargement and native HA/Companion App behavior. The preview focuses a very large container whose accessibility description contains extensive schedule content; test whether focusing its heading and announcing a short result is less burdensome.

Consider friendlier Hebrew explanations alongside technical terms such as דריכה. Validate comprehension with native speakers before renaming established controls. Language switching must preserve the user's place and must never reinterpret schedule semantics.

Remove contributor-facing instructions from ordinary product copy. For example, report sharing can simply explain that exports contain household information; guidance about generalizing data before filing public requirements belongs in contributor help.

## Proposed implementation plan for approval

### Phase 1 — Make the current behavior understandable

Scope: UX-01/02/03 (direct management only), UX-05 (save-state/leave protection), UX-09 (contradictory helper text only), UX-10/11/12/13/17. Add room coverage to preview/armed review, maintain active status during draft work, link management to the selected run, clarify save scope and errors, preserve locale continuity and simplify terminology/export choices.

This phase should preserve emitted events, timing rules, device inclusion decisions, final-Off defaults, climate contracts and activation semantics. Coverage projection may require additional read-only data; do not infer missing frozen data from current setup. No new runtime dependency is proposed.

Acceptance: review B while A is armed; review a room with scheduled and omitted lights; open run management without a local draft; switch language on Preview; navigate with unsaved edits; fail readiness/status independently; distinguish full PDF from filtered print. All must work in English and Hebrew.

### Phase 2 — Make weekly preparation faster

Scope: UX-04/06/07/08/14/15/16/18, plus the separately reviewed full-moment rehearsal default. Introduce period-first landing, stable navigation, task-first section order, type-specific room setup, climate summaries and contextual correction paths. Simplify reports and notification grouping. Preserve direct access for experienced users; do not impose a mandatory wizard.

Acceptance: ordinary week, hosting with guest room, meal away while someone remains home, nap without overnight use, hallway excluded intentionally, incomplete common-area setup, shared climate system and three-day continuous period. Validate desktop/mobile and both languages with representative users.

### Phase 3 — Add separately specified capabilities

Candidate features: transactional armed-plan replacement, drafts shared across devices with revision/conflict handling, explicit reuse of a previous successful plan, and opt-in reminders for missing/unarmed plans with holiday-aware delivery policy. These add persistence or execution behavior and should be approved independently of presentation cleanup.

Replacement acceptance must cover failure before/after commit, request timeout, restart, competing edits, overlapping devices and commands already in flight. Shared drafts must distinguish server-save state from browser-local recovery and never overwrite a newer draft silently. Reuse must regenerate dated timing and preserve explicit review before arming.

## Validation and decision gate

Before implementation, turn the approved phase into a feature specification, clarification decisions, plan, tasks and acceptance matrix following the repository workflow. Preserve existing in-progress requirements changes. Do not treat this assessment as authorization to deploy, arm, disarm or change household automations.

Test with at least a first-time household administrator and a returning weekly planner; include English and Hebrew use and phone operation. Suggested formative targets, to be measured rather than claimed achieved:

- Every participant correctly identifies the active schedule while a different draft is open.
- Every participant notices a deliberately omitted hallway/nightlight and understands why.
- Every participant understands that Save, Preview and language switching do not arm anything.
- Every participant explains Disarm and the separate status of observation correctly.
- A returning user completes an ordinary valid week without opening setup/settings and with little or no assistance.
- Users can find exact bedtime/morning behavior and explain conditional A/C without reading technical documentation.
- No approved presentation-only change alters the compiled event set or frozen armed plan.

Use task completion, time, backtracking, assistance and comprehension as evidence. Do not add household usage telemetry merely to measure UX. Run the repository's required verification for any subsequent implementation, with behavioral tests matched to the approved change.

**Recommended approval:** Phase 1, followed by a focused Phase 2 flow prototype for review. Retain the existing visual identity and scheduling foundations. Keep Phase 3 capabilities as separate decisions.
