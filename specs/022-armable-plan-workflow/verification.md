# Verification — stage 1

Stage 1 deployed as 0.22.3 after separate owner authorization; locally tested and installed UI verified. Scheduled control remains lighting-only. No household plan or observation was modified, no device calls were made, and no run was armed.

- AW-FR-001–004: native collapsible command drawer, grouped secondary commands and read-only status cards separate draft, control, plan observation and climate study. Approved status remains explicitly not armed. Compact control listings include the next pending event without full history.
- AW-NFR-001: fictional browser fixture checked in English and Hebrew, including RTL, keyboard drawer activation, grouped menu and collapse after mobile navigation. At 360 CSS pixels the collapsed sticky bar measured approximately 61 pixels high. Initial mobile collapse does not overwrite a deliberate per-tab preference. Physical phone acceptance remains pending.
- AW-NFR-002: dedicated admin-only status operation skips inventory discovery; frontend has one in-flight request, visible-page 30-second polling and five-second focus throttle. Refresh failure retains prior data with a stale notice. Backend regression verifies discovery is not called and status performs no device service calls.
- AW-NFR-004: fictional fixtures only; no new dependencies or production operations.

Checks: 94 core unittest tests; 72 Node web tests; 19 execution tests on each of HA 2026.8.2 and 2026.11.2. All passed. Repository hygiene, generated bundle consistency and whitespace checks passed. HA test environments emit five existing deprecation warnings each.

Stages 2–4 remain pending: evidence reuse/invalidation, unattended ownership review, authoritative draft-versus-frozen comparison, qualified scheduled HVAC/fan adapters and recovery coverage, unified outcomes/adoption guidance, coordinated deployment and owner-supervised timed pilot. Existing rehearsal success is not scheduled-control qualification.

## 0.22.3 deployment

Package checksum and all 77 installed files verified. Four Shabbat Flow storage files were byte-identical immediately after installation; prior integration and stores backed up on-host. Preflight found no armed/control or active rehearsal, and observation was scheduled rather than running. One HA restart loaded the versioned panel. The planner overview then showed the same scheduled observation and no active/pending control; the new grouped action drawer rendered. No draft was saved, observation modified or control armed. Physical phone acceptance and stages 2–4 remain pending.

## Stage 2 preview-first review

AW-FR-011 regression coverage verifies that only eligible devices with scheduled events are bulk-selected, idle devices are shown separately, and questions appear once per source with fields for selected devices. The fictional approval request retains its exact device IDs, verification notes, source/device answers, and exclusion acknowledgment. Approval and arming remain separate.

Verified 94 core tests and 73 web tests. Repository hygiene, generated HA asset consistency and whitespace checks passed. A Chromium fixture at 360 CSS pixels verified keyboard selection and opening an automation disclosure in English and Hebrew RTL. Live Home Assistant and the HA compatibility matrix were outside this frontend checkpoint. Backend conflict analysis, reusable qualification evidence, and deployment remain pending.
