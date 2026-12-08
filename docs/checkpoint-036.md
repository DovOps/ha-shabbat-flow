# Checkpoint 036 — persistent A/C direction settings

0.28.0 adds Heating only alongside Cooling only and Dynamic, with persistent instance defaults in Settings. All mapped units may be explicitly declared one outdoor system with fixed Heat/Cool and align/suppress behavior. New plans inherit defaults; existing drafts apply them explicitly without losing room behavior, lighting, timing or thresholds. Armed rules remain frozen and saving Settings sends no device commands.

Both languages document the settings workflow and how to find excluded areas through Choose rooms. Shared-system Dynamic arbitration and changes to actual home configuration remain outside this release. See Feature 026 verification for tests and rollout status.

Published to main and installed with an on-host rollback backup. The 86 installed files match the CI artifact; four saved stores were unchanged by installation. Both GitHub checks passed. Live Settings and excluded-room selection are verified read-only; no household policy was selected and no schedule or rehearsal was activated. See Feature 026 verification for artifact and CI evidence.

HA completed startup and reported RUNNING after the single restart. Published English and Hebrew guides include the new A/C settings and excluded-area instructions. Owner-supervised timed hardware acceptance remains separate.
