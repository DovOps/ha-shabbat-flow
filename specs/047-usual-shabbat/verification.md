# Verification

## Local behavior · 2026-12-28

- US-FR-001 passed [dated home tests](../../tests/usual-home.test.mjs) for fresh, matching and older drafts, armed and running periods, mixed calendars, changed preferences and storage failures.
- US-FR-002 passed [isolated Home Assistant tests](../../tests/ha/test_usual.py) for administrative access, strict validation, create, update, delete, reload, concurrent revisions and failure handling. Read and write paths are separate from activation.
- US-FR-003–004 passed [model tests](../../tests/usual.test.mjs) comparing a manually prepared plan to a fresh application. Changes to anchors and setup are resolved each week. Sensitive or unsupported choices cannot be stored. Invalid rooms and stale choices stop application.
- US-FR-005–006 and US-NFR-001 use [fictional browser fixtures](../../tests/usual.browser.cjs) with the real schedule compiler. In Chromium at 390 and 1280 CSS pixels, English and Hebrew checks cover incomplete decisions, focused recovery, editing between views, actual nap times and fans, weekly changes, dated resume, stale preferences, conflicting browser saves and a fresh week's recomputed times. The fixture rejects activation. An additional four-bedroom walkthrough checked the compact controls and editing at 320 pixels.
- Both language guides describe the same controls. Packaging uses the existing source and archive allowlists.

## Boundaries

A weekly review groups times, changes, coverage counts and the arming deadline. The last-command warning is based on eligible actions, excluding suppressed starts and temperature-controlled windows. It cannot verify a physical state. A user can expand the ready timeline and the room details. Replacements retain their separate review. Saving a pattern never confers permission to activate a dated schedule.

## Source distribution

The isolated source build passed 156 core tests, 161 web tests, 451 integration tests with Home Assistant 2026.12.3 and eight browser scenarios. Five dependency deprecation warnings were reported. The schedule tests use fictional room IDs, two languages, changed device assignments, and winter and summer offsets in a second time zone. A household with no saved pattern starts with its own setup. The browser test uses an externally supplied Playwright Core and Chromium. No application or package dependencies were added.

## Private development installation

A separate build containing this feature passed backup, restart, asset verification and read-only preview checks. Stored settings and run histories were unchanged. These checks did not save a household preference, arm a schedule or exercise physical devices. They do not constitute a public release.

## UX audit archive

The [weekly audit](../../docs/ux-audits/weekly-planning-2026-12-26.md) documents the measured layout, recovery cases and prototype separately from the later implementation. The three earlier documents match their original contents byte for byte. All three images embedded in the December 26 audit match the archived phone captures.

The archive links eleven PNGs, including English and Hebrew examples. Visual inspection confirmed fictional labels. The PNGs contain no text or EXIF metadata. Repository links from the archive and the new references resolve to tracked files. The publication includes only Markdown and PNG changes. Raw logs, executable prototypes, local scripts and test data remain outside the archive.
