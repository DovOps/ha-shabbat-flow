# Checkpoint 048 — compact armed-plan summary

2026-12-09 · 0.35.1 · packaged, not deployed

The saved execution card now leads with status, local dates/timezone and next action. Included/excluded counts remain visible; a native disclosure opens an alphabetized device list. View schedule/PDF and Make changes form the main action row. Reports, inline saved actions and ledger download are grouped in a secondary disclosure. Disarm is always outside disclosures with unchanged wording, consequences and exact-run/revision callback. The redundant integrated saved-draft notice is removed.

Verified 110 core and 115 web tests. Actual local browser checks used 38 fictional devices and 15 exclusions at desktop, 390px English and 320px Hebrew: all names accessible, native keyboard Enter works, expanded state survives status refresh, no horizontal overflow, no console errors. The existing Disarm failure-feedback and exact-run regressions pass.

The 111-file package differs from 0.35.0 only in `www/execution.mjs`, `www/style.css`, `const.py` and `manifest.json`. All scheduling, replacement, storage and device-adapter bytes are identical. Generated parity, hygiene and diff checks pass. No HA suites were rerun because no backend behavior changed.

Artifact: `dist/shabbat-flow-0.35.1.zip`
SHA-256: `256b01fa215151c7f3dd1852e17faf259fdeac32e7dd266820a7bac4a731b5cf`

No production access, deployment, restart, armed-plan change, device call, notification, commit or push. Production remains on deployed 0.35.0; 0.35.1 is ready for rollout.
