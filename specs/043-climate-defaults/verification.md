# Climate defaults verification

Initial local snapshot of the combined development build, 26 December 2026. All data was fictional.

- The core unittest suite passed 151 tests. Climate defaults tests cover CD-FR-001 and CD-FR-003, including strict start and stop boundaries and a saved policy using the previous values.
- The web suite passed 160 tests. Tests cover CD-FR-001–003 and CD-NFR-001 through weekly controls, English and Hebrew summaries, Celsius and Fahrenheit ranges, saved values, activity drafts and room and nap leads.
- An isolated generated package passed 56 Home Assistant 2026.12.2 tests in the temperature control and platform control suites plus the thermal replacement test. For CD-FR-001 and CD-FR-003 the simulated unit starts at minute 30, stops at minute 90, and restarts at minute 120. Tests include the household fallback, saved values, platform interlocks and the scheduled end of a window.
- The repository hygiene and whitespace checks passed. Website content preparation reproduced both room guides.

No physical device, approved schedule, production installation or published site was changed. Physical comfort and actual compressor behavior remain unverified.

## Subsequent private development rollout

The [combined development deployment](../045-daytime-and-lighting/verification.md) included CD-FR-001–003 and CD-NFR-001. A separately authorized settings update applied the new values to selected existing controls. New workspace and preview checks verified 15-minute preconditioning, 1.5/0.5 °C thresholds, 60/30-minute minimum times and the unchanged shared direction. Switching to scheduled power removed the active thermal contract. Physical comfort remains untested.

The [scoped verification](../045-daytime-and-lighting/verification.md#scoped-source-checks) covers the source changes for climate defaults alongside sleep and daytime settings.
