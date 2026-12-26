# Verification

## Local checks

OD-FR-001–003 and OD-NFR-001 passed the [Home Assistant cases](../../tests/ha/test_shabbat_overnight.py) and [setup and dated plan tests](../../tests/overnight-default.test.mjs). The mixed calendar fixture covered Shabbat following two Yom Tov segments, an after-midnight start, a candle time change and the light Off at the selected start. Checks also covered an unset, invalid, disabled, unfinished or non-sleeping room, independent home availability, draft reload and explicit removal.

The larger development build passed all 158 core, 189 Node and 449 Home Assistant tests with five dependency deprecation warnings. Fictional setup checks in Chrome covered saving and clearing the selection, keyboard access, both languages and layout at 320 and 1280 CSS pixels. Generated files, repository hygiene and whitespace checks passed.

## Private development rollout

The authorized installation was backed up before the change. Configuration validation, restart, all 132 installed file comparisons and 81 served assets passed. Five stores were unchanged by the deployment. During a separate authorized room preference save only the chosen preference and household revision changed. A new workspace contained exactly the expected overnight use. Preview and readiness matched local compilation and confirmed the main light Off at sleep start. Previously saved histories and layout were unchanged. No plan was armed, physical test conducted or release published.

## Repeat saves in House setup

An isolated Chrome check reproduced a stale second save after selecting Early. The form kept callbacks bound to the previous room object. With controls rebuilt from the saved draft, Early and then No default produced the correct consecutive requests in the same form. The test used fictional rooms and simulated responses in English and Hebrew at 320 and 1280 CSS pixels. Both languages also passed checks for keyboard focus, daytime preferences and sleep fan settings. A Node regression covers the two requests and checks that controls are enabled when refreshed. This correction was tested locally after the development rollout. See the [scoped verification](../045-daytime-and-lighting/verification.md#scoped-source-checks).
