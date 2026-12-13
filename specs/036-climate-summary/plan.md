# Plan and analysis

The existing observer collects all registered A/C zones and selected weather hourly, but report summaries emphasize device-minutes. Detailed PDF temperatures follow long execution tables. Add a canonical pure climate projection to exports/listings, render it prominently in EN/HE browser summaries and PDF, and move detailed execution history to the appendix. Snapshot additional area temperature sources for future observations; show unavailable rooms explicitly.

1. Specify provenance, room coverage, retained-data compatibility and thermostat-change boundary.
2. Add canonical statistics, frozen managed-policy projection and new-run area/sensor snapshot collection.
3. Add shared bilingual summary rendering to reports, observation summary and native print; integrate matching PDF overview ahead of ledgers.
4. Add meaningful synthetic unit/HA/browser tests and inspect rendered EN/HE PDFs/mobile layouts.
5. Build/deploy 0.38.0 with backups and saved-data checks; produce a completed-period PDF. Apply only an explicitly chosen future household tolerance.

Analysis: hourly samples miss brief threshold crossings. Assess the owner's tolerance using recorder transitions constrained to the frozen active window; distinguish that analysis from hourly sample minima. A larger start tolerance does not lower the thermostat's target or shorten its minimum run time. No occupancy/comfort inference is made from device readings.

Report navigation amendment: project replacement lineage read-only from retained observer records. Traverse at most the retained run count with cycle detection; only a terminal retained successor is offered. Add bilingual history checkbox, deterministic sorting and successor notice. Verify synthetic chains, gaps, cycles, preserved records and browser navigation before patch deployment. No dependencies or control behavior change.
