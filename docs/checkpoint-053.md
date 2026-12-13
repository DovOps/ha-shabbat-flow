# Checkpoint 053 — temperature-window dwell credit

A new conditional window previously reset the dwell timer, consuming the preconditioning lead even when a unit had already been Off for hours. Version 0.36.5 credits the current mode’s reported `last_changed` duration, limited by newer persisted or observed transitions. Missing/restored/invalid evidence remains conservative. Minimum On is not a maximum runtime; window end and existing manual, sensor, outdoor-system and restart guards remain.

No frozen plan or device-setting migration, new dependency, target/fan command or immediate physical trial. Automated verification passes: 112 core, 121 web, and 388 HA tests on each supported version (2026.8.2 and 2026.11.2); repository hygiene and package build pass.

The authorized deployment backed up the component and all five saved stores, verified all 113 package files and preserved each store byte for byte during installation. After one restart, the live panel serves 0.36.5 and the same plan remains armed with unchanged revision and action count. Post-restart comparison verifies that all 113 files match the package and all five saved stores remain byte-identical to the backup, including the complete armed execution record; its ledger remains empty. No physical heating trial was performed.
