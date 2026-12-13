# Checkpoint 057 — room lighting review and current brochure


137 core and 131 web tests pass. All 422 Home Assistant integration tests pass on each supported test runtime (2026.8.2 and 2026.11.2); five existing dependency warnings each. Repository hygiene, whitespace and generated package checks pass. Package SHA-256: `8e220ab0ba8a8aa27ce1c06a122561902d7f43c083479a4373701546479cdd3e`.

## Evidence
- LR-FR-001/002: pure lighting model tests cover immutable source conversion, exact event boundaries, Unknown versus excluded, category filtering, valid windows and EN/HE key parity. Frozen API tests assert copied room metadata and unchanged stored runs. Existing compiler/replacement/execution suites remain green.
- LR-FR-003/004: temporary usage's full compiler and HA regressions pass. Fictional walkthrough shows lights Off during sleeping, deferred ordinary On at its end, explicit night-light policy and civil-date labels. Appliances are omitted from lighting review.
- LR-FR-005/006: browser checks carry the same room and 08:30 target from draft and saved views into rehearsal, preserve the saved run ID on return and send no Apply. Regression test checks stale draft clears handoff scope and opening cannot apply commands. Ambiguous DST and out-of-period inspection times are rejected.
- LR-FR-007: all English/Hebrew brochure pages refreshed, including landing journey, start guide, capabilities, room options, contribution contracts, generated adoption guide and current fictional gallery. Build/check passes: 368 HTML pages, 25,685 project-relative links/assets. Desktop landing/gallery and 390px Hebrew gallery inspected; images load and no horizontal overflow.
- Mobile/keyboard: saved lighting filters operate at 390px in Hebrew with scrollWidth equal to clientWidth; exact intervals use native details/summary. No hover-only controls. Source and lifecycle label remain visible; all-device detail is a separate disclosure. Browser screenshots are fictional, under website/static/img/gallery/lighting-*.

No new runtime dependencies or scheduler changes in Feature 038. Feature 037 compiler extension ships in the same package and passes old no-assignment identity and sealed-run preservation tests. Physical phone/device acceptance remains separate. Deployment and public publication evidence follow below when completed.
