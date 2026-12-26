# Verification

## Combined development build

The combined development build passed 158 engine tests, 186 Node tests and 444 Home Assistant 2026.12.3 tests. The Home Assistant suite emitted five dependency deprecation warnings.

- DL-FR-001–002. [Engine cases](../../tests/test_daytime.py) and [integration cases](../../tests/ha/test_daytime_and_lighting.py) cover no selected sleep, separate dated overrides, partial home availability, merged requests, shared A/C, a fan Off exception, tracked controls and conflicting A/C actions in either profile order.
- DL-FR-003–004. Synthetic HA service calls confirmed the order of the night and morning transitions, delayed feedback across reload, retention of the outgoing light on missing feedback, explicit exclusions and the immediate rehearsal path. The continuous bathroom fixture had no midday shutoff. The earlier format kept its previous event order.
- DL-FR-005. A simulated thermostat already at its target received a scheduled power command with an inactive temperature preset. Simultaneous active and inactive policies were rejected. Review alone issued no service calls.
- DL-NFR-001. Keyboard checks with a fictional shared unit at 320, 360 and 1280 CSS pixels in English and Hebrew covered the bedroom shortcut and weekly editor, draft reload, changing days and restoring the temperature settings.

## Private development deployment

After approval, the previous component and stored data were backed up. The new installation passed configuration validation, restart, comparison of 132 component files and all 81 served assets, and verification of five unchanged stores. Existing execution and rehearsal exports, observations, layout and notification settings matched the baseline.

A separate authorized settings save was verified through the settings API and persistent storage. Fresh workspaces matched the expected inputs. The installed preview and readiness APIs agreed with local compilation for daytime only, scheduled power, nap only and overnight plus nap scenarios before and after saving. With final shutoff disabled, through-end fan and scheduled power requests had no final Off. Temperature control retained its window-end stop. No new schedule was armed and no device commands were requested. Physical lighting feedback, climate performance and fan operation remain unverified. No public release.

## Scoped source checks

In a clean checkout with only features 017, 043, 045 and 046 applied to the published specifications, 156 core tests, 144 Node tests and 446 Home Assistant 2026.12.3 tests passed. The HA suite emitted five dependency deprecation warnings. Generated assets, package assembly, repository hygiene and whitespace checks passed.

Fictional Chrome checks at 360 CSS pixels covered English and Hebrew, keyboard focus, daytime overrides, switching A/C behavior, nap fan choices, locally compiled preview events and print output. [Room setup checks](../046-shabbat-overnight-default/verification.md#repeat-saves-in-house-setup) also covered repeated edits. These checks used simulated inputs without any physical devices. The private development rollout above covered a larger build and preceded the repeat-save fix.
