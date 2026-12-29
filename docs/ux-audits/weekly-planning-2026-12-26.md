# Weekly planning · Start with what changed

[UX audit archive](README.md) · December 26, 2026 · [Earlier assessment](ux-assessment-2026-12-09.md)

**Four bedrooms already had overnight settings. The planner still showed 20 bedroom dropdowns before the two unanswered meal choices.** A returning planner needed to confirm dinner and lunch, then adjust only the rooms that differed that week.

This audit compares the development build available on December 26 with an offline prototype. The later [My usual Shabbat specification](../../specs/047-usual-shabbat/spec.md) records which ideas became product requirements.

## What fit on a phone

The first home question started 1,318 pixels down the English plan. On the same 390 × 844 screen, the prototype fit the meal choice, four sleep schedules and a nap shortcut for each room.

| Planner under review | Proposed weekly summary | Proposed room editor |
| --- | --- | --- |
| ![The planner opens on navigation, draft status and scheduled control.](screenshots/2026-12-26/planner-en.png) | ![A family meal shortcut sits above four bedrooms with bedtimes, wake times and nap buttons.](screenshots/2026-12-26/prototype-start-en.png) | ![Bedroom A shows an early bedtime, a nap, fan and A/C choices, and a final shutoff warning.](screenshots/2026-12-26/prototype-edit-en.png) |

### The same steps in Hebrew

| התכנון שנבדק | סיכום השבת המוצע | שינוי בחדר אחד |
| --- | --- | --- |
| ![מסך התכנון נפתח בניווט ובמצב הטיוטה.](screenshots/2026-12-26/planner-he.png) | ![בחירת סעודות ושעות שינה בארבעה חדרים, עם אפשרות להוסיף מנוחה.](screenshots/2026-12-26/prototype-start-he.png) | ![בחירת לינה מוקדמת, מנוחה ומיזוג בחדר א׳ לשבת זו בלבד.](screenshots/2026-12-26/prototype-edit-he.png) |

## The shortest route in the December 26 build

1. In **This period**, check the dates. Choose **Prepare this period** for a new week or **Continue saved draft** in the browser holding the matching draft.
2. Use the **Meals** shortcut below **Plan actions**. Answer **Evening meal** and **Lunch**. On a simple day, Family or Hosting marked someone home. If neither meal was at home, availability needed a separate answer.
3. Check overnight times and edit exceptions. Under **Bedroom naps**, choose **Add nap** for each room that needs one. All-day fan and A/C windows depended on home hours. Temperature control could leave an eligible unit off.
4. Use **Preview schedule** to check the cutoff, room times, omissions and final power behavior. **Arm this schedule** was the explicit approval step. Rehearsal was optional.

For an eligible armed schedule, **Armed plans → Make changes** opened a separate replacement review. The existing schedule stayed armed until replacement succeeded. Saving a browser draft left the armed schedule unchanged.

## Where the workflow broke down

### 1. Finding an incomplete choice

Adding a nap to Bedroom A marked someone home and inherited the sleep fan setting. Preview then found two unanswered meals. The detailed errors were inside a hidden preview and the general warning was 5,137 pixels above the visible area. In a second test, the explanation that all-day A/C needed home hours appeared 4,919 pixels below the control.

**Recommendation.** Put the unresolved decisions in view with links to dinner, lunch or home hours. Keep the nap and other edits when correcting a choice. Show the availability requirement next to daytime comfort controls. Send **Review arming** to the draft preview.

### 2. Resuming the right week

On the English phone screen, **Prepare this period** started at 761 pixels. **Continue saved draft** started at 1,000 pixels, below the first screen. Starting fresh left both meals undecided. Resuming restored the two family meals.

**Recommendation.** Lead with the action that matches the dates. Show an existing armed or running schedule first, then a matching draft. For a new week, offer the usual choices or a fresh start. Show older drafts with their dates and identify the draft that a save would replace.

### 3. Changing a single room

The English plan occupied 8,427 pixels and exposed 48 controls and disclosures, including 25 dropdowns. The Meals shortcut let the reviewer skip ahead. Naps had no equivalent shortcut.

| Section | Position from the top |
| --- | ---: |
| First home question | 1,318 px |
| Bedroom naps | 5,069 px |
| Meals | 5,807 px |

**Recommendation.** Show each room’s actual bedtime and wake time. Give every room a direct nap button and show when its fans will run. Explain the effect of temperature control, scheduled power and shared A/C units in the room editor. Retain exact lighting times, individual fan overrides, guests, activities and partial-day arrangements in the full planner.

### 4. Reviewing the schedule before arming

The simulated ready action list alone occupied 5,558 pixels. The optional rehearsal came before the final approval button. A person comparing an omission with a change in another room had to scroll between them.

**Recommendation.** Group the dates, deadline, changed rooms, exclusions and devices with no later Off command. Keep the timeline, visual review, exports and rehearsal accessible. Require current readiness checks and explicit approval to arm. Edits invalidate the previous review. Replacing an armed schedule needs its own confirmation.

## Walkthrough of one exception

In the prototype, selecting both family meals and changing Bedroom A left the other three rooms at their saved times. Bedroom A moved to 20:40–07:00 with a 14:00–16:00 nap. The example used scheduled A/C power and disabled final shutoff, so the review warned that the fan and A/C had no later Off command. These times and choices belong to the fictional example.

| Step | English | עברית |
| --- | --- | --- |
| Check which room changed | [Weekly summary](screenshots/2026-12-26/prototype-changed-en.png) | [סיכום השינויים](screenshots/2026-12-26/prototype-changed-he.png) |
| Inspect the final power warning | [Review screen](screenshots/2026-12-26/prototype-review-en.png) | [בדיקת התוכנית](screenshots/2026-12-26/prototype-review-he.png) |

## What should repeat

Use the current House setup and the new calendar each week. Let the planner deliberately save meal choices, room preferences and regular naps. Keep temporary guests, custom times, forced power and one-time exclusions with the dated plan. Confirm when someone will be home. Never carry an earlier approval into a new week.

## How to evaluate the change

- On a 390-pixel phone, find both meals and four saved room times before scrolling.
- Reach review for a typical week with one meal choice and one Review tap.
- Add a nap in one tap and immediately see the fan setting.
- Resolve every missing choice without losing other edits.
- Compare schedules, device scope and exclusions for equivalent choices in the summary and full planner.

See the [subsequent verification record](../../specs/047-usual-shabbat/verification.md) for implementation checks.

## Test conditions and limits

The Chrome walkthrough used a fictional January 8–9, 2027 weekend with four bedrooms, a family room and a bathroom. Bedrooms had Standard overnight profiles, fans and temperature-controlled A/C. No rooms were assigned to meals. The actual planner generated the workspace and compiled the schedule. Simulated responses supplied Home Assistant data and readiness. No plan was activated.

The Hebrew phone plan measured 8,314 pixels in height. The English desktop plan measured 5,452 pixels at a width of 1,366 pixels. These measurements describe page layout in this example. They do not measure how long a household took to complete a task.

The separate prototype covered a weekend at home and selected exceptions. It stopped at review and omitted saving, arming and complex scheduling. Its English and Hebrew walkthroughs covered widths of 320, 390 and 1,280 pixels.

## Related source

The [start page](../../src/shabbat_flow/web/home.mjs) handles preparation and resume. The [planner](../../src/shabbat_flow/web/period.mjs) and [plan model](../../src/shabbat_flow/web/period-model.mjs) handle weekly decisions. The [readiness view](../../src/shabbat_flow/web/execution.mjs) and [replacement review](../../src/shabbat_flow/web/replacement.mjs) handle separate approvals. These links follow the current source.
