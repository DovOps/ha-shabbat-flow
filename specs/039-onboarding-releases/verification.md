# Verification — published 0.40.0

## Publication and hosted checks

Owner authorized commit/push, release publication and isolated installation qualification on 2026-12-13, explicitly excluding live HA deployment. All new commits use the configured contributor DCO sign-off.

- [Published v0.40.0](https://github.com/DovOps/ha-shabbat-flow/releases/tag/v0.40.0), tagged at b7222a2. ZIP and SHA-256 assets are immutable and match the tested package.
- [Release workflow](https://github.com/DovOps/ha-shabbat-flow/actions/runs/49099608821) passes: core/web, HA matrix, hassfest, HACS, bilingual website and publication. Pages initially rejected tag deployment; its environment now permits main and v* tags. Retrying only the failed deployment succeeded without rebuilding/replacing release assets.
- Core: 145 passing tests, including release/version/checksum/metadata guards and spec-delta enforcement. Browser: 131 passing tests including EN/HE native sender selection.
- HA 2026.8.2: 426 passing tests; the Marketplace-only test is skipped because that core version lacks Marketplace. HA 2026.11.2 and 2026.12.2: 427 passing tests each, including actual installer upgrade/rollback and saved-store byte preservation. Existing dependency deprecation warnings remain.
- Local hygiene, generated-asset drift, package checks, actionlint and whitespace checks pass. Both locale website builds pass, including canonical specification coverage and internal links.

## Published fresh installation (ON-NFR-003/005)

[Successful Linux qualification run](https://github.com/DovOps/ha-shabbat-flow/actions/runs/49101287201) uses a fresh Python virtual environment and temporary HA 2026.12.2 configuration on a GitHub-hosted runner. It downloads the public release assets and tagged repository archive, exercises the actual Marketplace archive download/write code and completes the actual integration config flow. No household credentials, files, mappings or devices are supplied; HTTP binds to loopback only.

Results, also retained in published-install.json and the workflow report artifact:
- SHA-256: `7eb46dc85324e5d79b8a325080100191233cc54a2b6ff3aa09c81f23ce635e14`.
- All 123 Marketplace-installed integration files match the public ZIP byte for byte, including LICENSE, NOTICE and branding. Imported integration code is confirmed to come from the temporary installed directory, not the checkout.
- Fresh setup creates a loaded 0.40.0 entry. Duplicate setup is rejected.
- Authenticated catalog, sample, household, calendar, execution and rehearsal reads return HTTP 200; unauthenticated catalog access returns 401.
- Served panel.js, period.html and EN/HE catalog bytes match installed assets. Integration unload and HA shutdown succeed.
- Future release workflows call this reusable qualification after package publication and before website deployment; it can also be dispatched manually for a published tag.

The first hosted attempt hit GitHub's unauthenticated metadata rate limit. Metadata now uses the workflow's read-only token only for the exact release endpoint; public downloads remain unauthenticated. A subsequent global-Python attempt could not import HA's newly installed user-site dependencies; using a real virtual environment fixed the harness. Local macOS testing verified public archive/file identity and isolated HA startup, but unrelated optional voice-library compilation failed. The successful Linux run above is the installation acceptance baseline. The generic runner lacks optional FFmpeg/libturbojpeg media support; HA logs related camera/media warnings, outside the tested Shabbat Flow paths. Checkout no longer targets Node.js 20; existing setup-python/upload-artifact actions still emit separate upstream runtime warnings. No release integration code changed during these harness corrections.

## Functional and presentation checks

ON-FR-001/002: English/Hebrew guides explain additive labels, stable registry mappings, provider setup, Settings discovery, Marketplace/HACS repository installation, manual fallback and upgrades. Actual provider identities were checked read-only earlier; no private names, IDs, credentials or locations were imported. Original work is Apache-2.0; third-party notices remain separate.

ON-FR-005: Synthetic native Twilio tests cover platform attribution, rejection of arbitrary notify services, explicit selection, target/message payload, no save-time send, missing service without fallback, restart/deduplication and unchanged frozen schedules. No real SMS or push notification was sent.

ON-FR-008/009: Hosted validators pass after declaring optional logbook/recorder ordering, local-push classification, categories and repository topics, canonical manifest ordering and correctly sized own-brand assets. Checkout uses v7.0.1 with Node.js 24. EN/HE README/brochure explain intent-based planning and reuse the candle favicon without redesigning the main logo.

ON-FR-010/011: Both READMEs prominently link the locale's brochure/install guide and GitHub releases/latest. No manually maintained current-release announcement is needed. The live EN/HE brochure exposes the published 0.40.0 download and notes links from GitHub metadata. Earlier local rendered checks covered the English install badge and Hebrew mobile RTL at 390px without horizontal overflow.

Feature 040 remains a documentation-only parking lot for boilers/hot water and shutters/trisim. No actuator implementation is included.

## Boundaries

Live HA remains on its previously deployed version; no live HA access or change occurred during this publication/qualification. No plan was armed, replaced, disarmed or rehearsed. Native SMS delivery, physical-device behavior and phone acceptance remain installation-specific. Catalog submission and a manual click-through of older standalone HACS are not claimed. Fresh installation acceptance is automated through HA's real installer/config-flow/API machinery, not a mouse-driven Marketplace UI test.


## Local-development guidance extension (not yet published)
ON-FR-012/013 and ON-NFR-006: added EN/HE contributor workflow, install-guide cross-links, explicit development-version policy and restart matrix; AGENTS enforces distinct unpublished versions. Inspected HA 2026.12.2 Marketplace first-install/known-domain restart decisions and Shabbat Flow's retained registrations/catalogs, and checked the official HA restart guidance.

The example development version is accepted as PEP 440 by the version parsers in the HA 2026.8.2 and 2026.12.2 environments. Using a temporary copy of the component, the existing packager builds a development ZIP with matching manifest/constant/static path and rejects a deliberately mismatched constant. The example-only test archive was removed; repository release constants remain 0.40.0. Automatic stamping/DEV badge are not implemented.

145 core tests and 131 browser tests pass; repository hygiene and whitespace checks pass. Both locale website builds pass: 380 pages and 27,541 project-relative links/assets. No application behavior, stable release artifact, Git tag, published site or live HA installation changed in this extension.
