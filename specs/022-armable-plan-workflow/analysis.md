# Analysis

0.32.1: strict pilot review attaches execute_handoff before command-sequence review. That inherited gate still excluded explicit native nightlight On-only events. Limit relaxation to role=night_lights with state On external-release rules; native mapping/services and unsupported-domain checks still apply. Command-sequence recovery already monitors differences without corrective dispatch. Existing frozen event arrays are never recompiled at startup.
