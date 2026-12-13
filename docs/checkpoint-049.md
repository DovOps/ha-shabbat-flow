# Checkpoint 049 — rehearsal rollout

Owner explicitly authorized deployment of reviewed 0.36.0 and preservation verification. Installed archive SHA-256 `4697121f2211bdfe5144c1d73a97efd9afa3279c176d5f47e46955c3145201ff` after verifying an on-host component and five-store backup. All 111 installed files match before and after restart. Five saved stores remain byte-identical to the backup after Home Assistant reaches RUNNING.

One restart was requested; the HTTP connection was interrupted during shutdown and no duplicate restart was sent. Startup took several minutes, including a slow unrelated media-player setup. Home Assistant 2026.8.2 subsequently reached RUNNING. ShabbatFlow is loaded, its execution store reports no error, and eight served versioned assets match the package.

Both complete saved-run exports match the private baseline exactly. Current armed schedule status, dates/times, event IDs/actions, mappings, inclusions/exclusions, frozen source and sealed fields are unchanged. Household configuration, rehearsal data and notification settings/history are preserved. No rehearsal apply/restore, arm/disarm, replacement, device command or notification was invoked. Private artifacts stay outside this repository.

112 core tests and 117 web tests were rerun and pass. Generated asset parity, repository hygiene and diff checks pass. Existing compatibility evidence includes 36 rehearsal/HVAC tests on each supported HA version. No new behavior was introduced during rollout.

Phone rehearsal validation is left to the owner; reload the HA panel to obtain the new versioned assets. No commit or push was performed.
