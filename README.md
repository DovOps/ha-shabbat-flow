# Shabbat Flow

![ShabbatFlow logo](assets/logo.png)

[**Website & getting started**](https://dovops.io/ha-shabbat-flow/) · [**Installation**](https://dovops.io/ha-shabbat-flow/docs/install/) · [**Latest release**](https://github.com/DovOps/ha-shabbat-flow/releases/latest)

Configurable Shabbat and Yom Tov household planning for Home Assistant.
Multilingual by design, with **English and Hebrew supported by default**, including right-to-left layout.

[מדריך התחלה בעברית](README.he.md) · [Checkpoint review](docs/checkpoint-001.md) · [Verification evidence](specs/001-preview-planner/verification.md)

[**Latest release and downloads**](https://github.com/DovOps/ha-shabbat-flow/releases/latest) · [Release history](https://github.com/DovOps/ha-shabbat-flow/releases)

**Review lighting room by room.** Use the same lighting review for a draft or frozen saved schedule: filter bedrooms/common areas, select a dated time window, inspect a moment and carry rooms/time into an explicitly confirmed rehearsal. Temporary sleeping use changes this dated plan only; review the lighting commands at its end. Includes safe pre-execution replacement, climate summaries and the current bilingual navigation. Browser drafts remain local; viewing and upgrading never arm a schedule. [Current workflow](website/content/en/start.md) · [Verification](specs/038-lighting-review/verification.md) · [Installation](docs/installation.md).

## Plan how you’ll use your home. Let Shabbat Flow build the schedule.

Shabbat Flow is **intent-based Shabbat and Yom Tov planning** for Home Assistant. Start with life in the house: who will be home, which rooms will be used for sleeping, when meals happen and whether guests need a temporary sleeping area. The planner turns those choices into a lighting and climate schedule for you to review before explicitly arming it.

You do not have to build the week device by device. Keep detailed room/device choices, independent lighting and climate timing, and exceptions where you need them. House defaults provide the starting point; each dated plan captures this week’s arrangements. It is a deterministic planner—not AI control or inferred occupancy.

## Install in Home Assistant

[Installation and update guide](website/content/en/install.md) · [Published downloads and release notes](https://github.com/DovOps/ha-shabbat-flow/releases)

[![Marketplace / HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=DovOps&repository=ha-shabbat-flow&category=integration)

Use the repository button to add Shabbat Flow to Marketplace/HACS, then install the latest published release. The installation guide also provides a manual package route.

**Install the packaged files and restart HA first**, then open setup:

[![Add Shabbat Flow to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=shabbat_flow)

This opens integration setup on your own HA instance; it does not install files. Do not copy the whole repository. See the guide for the current Actions-artifact fallback if no release is published yet.

## Try the preview

Python 3.11+:

```sh
PYTHONPATH=src python3 -m shabbat_flow.server
```

Open **http://127.0.0.1:8765**. Select rooms and meals, adjust independent HVAC/lighting timings, switch English/עברית, and preview the schedule. Save/load/delete a draft explicitly in your browser. Exporting downloads your inputs and computed preview; keep any real configuration private. The server does not store submissions. Stop with Ctrl+C.

The new **[multi-day preview](http://127.0.0.1:8765/v2)** adds separate sleeping/recreation windows, configurable sleep profiles, per-day meals, availability windows, explicit heating/cooling, shared-load conflict checks and a combined timeline. It uses separate v2 draft storage. Adding/removing days requires supplying the corresponding dated anchors and adjusting period coverage. The default view uses day tabs, room tiles and meal choices, with a reviewed copy-previous-day action. Optional bedroom timing sliders keep HVAC and lights independent. Calendar, interval/group editors and JSON are under Advanced setup. Current fictional EN/HE desktop/mobile verification is recorded in Feature 038; physical installation acceptance remains separate.

Calendar inputs are deliberately illustrative. The original v1 preview covers a single ordinary Friday/Saturday and is not a full operational schedule. The v1 compiler is unchanged. V2 accepts supplied multi-day periods and explicit HVAC settings but the standalone server has no live HA calendar data. Neither host provides production execution, automatic v1 migration, feedback storage or boiler automation management. It cannot activate a plan.

## Develop with a coding agent

Shabbat Flow is designed for **LLM/coding-agent-assisted, specification-driven development**. Start your agent at the repository root and explicitly ask it to read [AGENTS.md](AGENTS.md), then the constitution and relevant feature specs. Update FRs/NFRs, acceptance criteria, plans and tasks before implementation; keep evidence and status current afterward. Human-only contributions follow the same process.

The [developer guide](website/content/en/contributing.md) includes the workflow and a copyable starter prompt; the [Hebrew guide](website/content/he/contributing.md) covers the same process. Agent output still requires human review, and deployment/device control needs separate authorization.

## Requirements and development

- [Constitution](.specify/memory/constitution.md)
- [Feature specification](specs/001-preview-planner/spec.md), [plan](specs/001-preview-planner/plan.md), [tasks](specs/001-preview-planner/tasks.md)
- [Dependency decision gate](docs/dependencies.md): no adopted third-party HA integration or runtime design
- [Reuse research](specs/001-preview-planner/research.md)
- [Spec Kit workflow and provenance](docs/spec-kit.md)
- [Extensible groups and room uses](specs/002-extensible-schedule-groups/spec.md) (planned)
- [Multi-day observance planning](specs/003-multiday-observance/spec.md) (planned)
- [Feedback and improvement loop](specs/004-feedback-loop/spec.md) (planned)
- [Optional MCP/chat interface](specs/005-chat-interface/spec.md) (planned)
- [Next implementation plan](specs/002-extensible-schedule-groups/plan.md)
- [Product roadmap](docs/roadmap.md)
- [UX audits and annotated screenshots](docs/ux-audits/README.md)

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
node --test tests/web.test.mjs
python3 scripts/check_repository.py
```

The preview uses Python standard libraries and browser-native modules. Node is a test tool only. No package install is needed. The optional HA package is built with `python3 scripts/build_ha.py --check --zip`; see [feature 006](specs/006-installable-preview/spec.md).

## Contributor configuration boundary

Keep real household/family details, addresses, credentials, device inventory and histories outside this repository. Generalize contributions into logical rooms/resources and fictional examples; each installer supplies their own private mappings. See [AGENTS.md](AGENTS.md). Do not copy adjacent local files into this project. Hygiene checks supplement, not replace, review.

All UI strings belong in catalogs; add language metadata and tests when adding languages. Translation review by native speakers is welcome. Current screenshots and verification are development evidence, not HA compatibility claims.

## License and attribution

The project license is pending owner selection before public release. No blanket open-source license is asserted yet. Vendored official Spec Kit scaffolding retains its [upstream license](docs/vendor/spec-kit-LICENSE). The logo was generated for this project using an image-generation tool. Research references do not imply affiliation with their authors or with Home Assistant.

Optional HA label filters simplify room setup; see [Setup tips](docs/setup-tips.md).

The planner includes bathroom daylight/night policies, room night/morning presets, meal lighting/HVAC groups, and optional final-observance shutoff (off by default). Existing workspace exports remain snapshots; create a new workspace after changing house setup.

## Website and documentation

The brochure, EN/HE guides and generated specification reference live in `website/`. Run `npm ci`, `npm run build`, `npm run check` and `npm run serve` there to preview at `http://localhost:3000/ha-shabbat-flow/`. See [website maintenance and Pages setup](docs/website.md). Public publication is owner-enabled; the integration's current device-control and validation boundaries remain explicit.

The planner supports optional temperature-triggered A/C windows and shared climate zones with independent lighting. Existing drafts retain their behavior; no automatic activation.

Temporary sleeping areas for one dated plan: [usage guide](docs/temporary-room-usage.md) · [specification and verification](specs/037-temporary-room-usage/verification.md).

Deployed lighting-review release: shared draft/frozen room timelines, temporary sleeping outcomes and read-only time inspection with an explicit rehearsal handoff. Deployment and public website publication are verified; saved plans and settings are unchanged.

## License

Original project code and documentation are licensed under [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for third-party exceptions; existing font/vendor licenses are retained.
