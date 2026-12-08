# Verification — 2026-12-08

Implemented and packaged as 0.30.0; not installed. Live HA remains on 0.29.1. No settings, saved draft, armed run or physical device was changed by this checkpoint.

- CA-FR-001: native tests prove mapped untimed lights remain in a new workspace and disabled/incomplete common areas remain in the read-only catalog. Web tests cover old drafts, missing timing and main/night role display.
- CA-FR-002: compiler tests cover reversible exclusion, physical aliases, activity windows and final shutdown. Unrelated events remain unchanged. Exclusion changes only future draft compilation; it sends no immediate command. Existing preview/frozen execution tests remain applicable.
- CA-FR-003: native tests cover admin-only access, idempotent targeted refresh, unchanged source bundle/settings, retained weekly HVAC overrides, room/meal times and inclusion choices, invalid mappings and orphaned activity targets. Web tests reject stale async replies. The panel test verifies authenticated room links without resetting ordinary iframe navigation.
- CA-FR-004: local Chrome with fictional data verified all four Preview actions and successful browser-draft saving. Print/PDF/export reuse their existing handlers. No native print dialog, physical printer or new PDF rendering acceptance was exercised.
- CA-NFR-001: local English/Hebrew checks verified the weekly section, Include/Leave unchanged, applying saved room lighting, refreshed preview events, toolbar translations and Hebrew RTL without horizontal overflow. Real household acceptance and Companion-specific testing remain pending.

Automated checks: 110 core tests and 93 web tests passed. 287 HA integration tests passed on each of HA 2026.8.2 and 2026.11.2. Generated package parity and repository hygiene passed. Bilingual documentation checks passed for 278 pages and 16,674 project-relative links/assets. Archive details are recorded in checkpoint 038.

The fictional browser fixture demonstrated an untimed entry/shelf light acquiring a schedule after explicit room refresh while an excluded hallway remained absent from Preview. No production tab was refreshed or edited. This release introduces no dependencies, automatic schedule times or implicit activation.
