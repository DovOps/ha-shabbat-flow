# Plan
1. Verify HA native Activity API on both supported versions; add a narrow failure-isolated helper.
2. Mark explicit preview generation separately from background validation.
3. Pass authenticated contexts from existing admin endpoints into persisted transition hooks; preserve duplicate/legacy semantics.
4. Make Disarm prominent and repair status navigation; add EN/HE help.
5. Test, rebuild generated assets, update documentation and record rollout hold.

All five local implementation steps completed. Verification and remaining installed-Activity acceptance are recorded in verification.md. The hold was subsequently lifted: 0.27.0 is published and installed; see verification.md for live acceptance and remaining owner-run tests.
