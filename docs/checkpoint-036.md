# Checkpoint 036 — persistent A/C direction settings

0.28.0 adds Heating only alongside Cooling only and Dynamic, with persistent instance defaults in Settings. All mapped units may be explicitly declared one outdoor system with fixed Heat/Cool and align/suppress behavior. New plans inherit defaults; existing drafts apply them explicitly without losing room behavior, lighting, timing or thresholds. Armed rules remain frozen and saving Settings sends no device commands.

Both languages document the settings workflow and how to find excluded areas through Choose rooms. Shared-system Dynamic arbitration and changes to actual home configuration remain outside this release. See Feature 026 verification for tests and rollout status.
