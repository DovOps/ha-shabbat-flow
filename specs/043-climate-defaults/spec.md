# Feature 043 — Climate defaults for new plans

## Scope and clarifications

This revision supersedes only the starting values in [Feature 023](../023-shared-climate-control/spec.md) SC-FR-003 and SC-FR-005 and the initial dwell times in [Feature 014](../014-flexible-activity-comfort/spec.md) AC-FR-009. The threshold is an editable starting suggestion. The existing policy uses one deviation for both directions. A 0.5 °C reduction keeps a full degree between the new start and stop thresholds. The separate activity comparison already uses a smaller 1 °C tolerance, so it keeps that tolerance.

## Requirements

- **CD-FR-001** — New temperature policies in House setup, weekly planning and the household fallback use 60 minutes minimum On, 30 minutes minimum Off and a 1.5 °C start deviation. Keep the 0.5 °C stop deviation, strict start comparison, live target default, unit conversion and chosen direction. New activity comfort drafts use the same minimum times.
- **CD-FR-002** — New rooms use 15 minutes of HVAC preconditioning. A nap inherits its saved rest defaults or the room lead when provided. A new nap with no defaults starts with 15 minutes of lead. Lighting and fan timing stay independent.
- **CD-FR-003** — Preserve explicitly configured values, including zero lead, the previous defaults and overrides. Keep existing drafts, saved runs, climate ownership and permitted windows intact. Window closure still takes priority over minimum On under SC-FR-017. Activity comparisons retain their existing execution limits.
- **CD-NFR-001** — English and Hebrew show identical timing and ranges. Introduce no services, schema migration or new dependency. Use only fictional tests.

## Acceptance

1. New policy summaries and form fields show 60/30. With a 23 °C target, cooling is eligible above 24.5 °C, stays off at 24.5 °C, and can stop at or below 23.5 °C after the minimum On time.
2. With demand and a freshly stopped unit, wait 30 minutes to start. A temperature drop in minute 31 cannot end cooling until minute 90 if the window remains open. After stopping, wait another 30 minutes before restarting.
3. A new room and a nap with no room defaults show 00:15. An explicit zero or longer lead remains as entered.
4. Revisiting a weekly plan with a saved 2 °C deviation and 5/5 minutes preserves those values. A newly created activity starts with 60/30 and stays independent of the saved plan.
