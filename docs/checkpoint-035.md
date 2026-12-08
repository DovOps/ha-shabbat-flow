# Checkpoint 035 — shared outdoor systems and workflow Activity

Release 0.27.0 adds explicit outdoor-system membership and a one-system shortcut, frozen Heat/Cool/manual-forecast priority, suppression or alignment, and runtime compatibility checks. Indoor climate zones and lighting remain separate. Existing drafts are not automatically grouped; the owner must confirm physical membership. External controllers and immediate rehearsals remain outside shared-system governance.

Native Home Assistant Activity records explicit previews and persisted arm/disarm, observation/study and rehearsal/restore starts/stops. Background checks stay quiet. Logging is best effort and cannot prevent disarming. The Plan status link opens Armed status, with Disarm before diagnostics and clear continuing-observation/in-flight semantics.

Tests passed before release: 100 core, 85 web, and 267 integration cases on each supported HA version. EN/HE local browser, keyboard, generated assets, hygiene and documentation checks passed. Final package matches the successful GitHub CI artifact. Both language guides include a supervised pre-weekend acceptance checklist.

The owner authorized publication, backup, installation and restart. No household schedule will be armed, no device test applied, and no physical grouping or automation configuration changed. Installation and read-only live verification are complete: HA is RUNNING, the planner generates its preview, and native Activity shows the attributed preview entry. Saved household settings, execution records and rehearsal history are unchanged. See the feature verification records for artifact, backup and CI evidence.
