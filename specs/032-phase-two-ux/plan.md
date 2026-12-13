# Plan and pre-implementation analysis

## Loading investigation
The screenshot matches household.html's empty data-i18n elements. Boot awaits the catalog, household, calendar and upcoming period serially before render populates labels. Focus and interval refresh lack a shared in-flight guard. Planner boot separately waits for a second household request and serial per-entity icon hashes. The HA bridge sends its first ready message only once. These are source-confirmed opportunities; the precise mobile background-discard trigger is not yet measured.

## Implementation
1. Add shared loading/refresh utilities, static fallback labels, independent parallel initialization and explicit failure/retry states. Preserve ready content during refresh; prevent overlapping/stale reads; hydrate icons off the critical path. Harden initial/recovery bridge handshake without mutation replay.
2. Build the period-first home dashboard from existing read APIs. Route the default panel there, retain setup-room/armed/report deep links, and install a consistent navigation bar.
3. Reorganize House setup into room overview plus focused room editor, with grouped lighting/comfort/shared facilities and disclosed global configuration. Keep existing change/save/validation handlers.
4. Reorder weekly planning by user task and explicit daily/whole-period scopes. Group Settings/notifications and emphasize report exceptions/feedback without schema changes.
5. Add regression tests for delayed/failed loading, refresh races, bridge safety, route continuity, dashboard unknown states and unchanged model payloads. Use fictional browser fixtures to inspect EN/HE desktop/mobile, keyboard and foreground recovery. Regenerate package, run core/web/HA/hygiene checks; record measured limits and no-deployment boundary.

## Risks
Never replay an uncertain write; reconnect only establishes a channel for future requests. A disconnected/reloaded iframe may need fresh reads, but labels must not disappear while it waits. Calendars and armed status are independent; missing one cannot imply absence of the other. Hide presentation controls only, never delete underlying choices. Preserve existing uncommitted Phase 1 work.

## Implementation outcome
Completed as local candidate 0.34.0. New home and saved-schedule destinations reuse existing read/preview contracts; room and weekly layouts reuse existing change handlers. Added per-source refresh gates, static first-paint text, localized loading/retry and connection-specific handshakes. Optional icon hashes run concurrently using the already requested inventory. Settings health refresh no longer reconstructs edited forms. Language selection is enabled after initialization and retained across the updated pages. No new dependency, backend scheduling change, persistence migration or production action. Verification and remaining live checks are recorded separately.

## Authorized deployment outcome
The owner subsequently authorized rollout. Installed the unchanged tested 0.34.0 archive, verified all 108 files and five byte-identical stores during installation, and restarted once. HA reached RUNNING. Versioned assets match; full armed export and raw frozen/sealed fields remain identical. Household/rehearsal/notification data are preserved. Browser access was unavailable; phone loading/resume acceptance remains with the owner. See checkpoint 045.
