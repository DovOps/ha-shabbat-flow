# Install and update Shabbat Flow

Shabbat Flow is an experimental custom integration for Home Assistant administrators. Use Marketplace/HACS when the verified repository release is available, or install the packaged integration folder manually. Neither route requires a development environment.

## Marketplace / HACS

**Candidate 0.40.0:** repository metadata and validation are prepared locally. Publication, hosted checks and a walkthrough from the published download are still pending. Until they pass, use the manual route below for a reviewed published version.

[![Open the Shabbat Flow repository in Home Assistant](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=DovOps&repository=ha-shabbat-flow&category=integration)

After publication: open the repository link → confirm adding the custom repository → install the reviewed version → follow any restart prompt → add Shabbat Flow using step 3 below → check Settings. On HA 2026.11+ use the built-in Marketplace; on earlier supported versions install HACS first using [its official guide](https://www.hacs.xyz/docs/use/). If the link cannot open your instance, add `https://github.com/DovOps/ha-shabbat-flow` as a custom Integration repository manually. This does not imply catalog listing or HA certification.

Minimum supported HA: **2026.8.2**. The compatibility matrix also covers **2026.11.2 and 2026.12.2**. Earlier versions are unqualified, not proven incompatible. HA manages Python. For Marketplace/HACS updates, read the release notes, back up, select the reviewed update and follow restart prompts; then perform the saved-plan verification in step 4.

## Manual package installation

## 1. Download the package

Use [GitHub Releases](https://github.com/DovOps/ha-shabbat-flow/releases) for published versions, release notes, the `shabbat-flow-VERSION.zip` asset and its `.zip.sha256` checksum. Use the attached integration asset, **not** GitHub's automatically generated “Source code” ZIP. A release/tag is available only after its publishing workflow succeeds.

If no release has been published yet, the current alternative is [Actions → checks](https://github.com/DovOps/ha-shabbat-flow/actions/workflows/checks.yml): open a successful run for the reviewed version, download **shabbat-flow-preview**, and extract the artifact wrapper to find the versioned ZIP and checksum. GitHub may require sign-in for artifact downloads; artifacts have limited retention. This is why published releases are the preferred distribution route.

Check the release's tested HA versions and known limitations. Compare the downloaded ZIP's SHA-256 with its checksum file (for example, `shasum -a 256 shabbat-flow-VERSION.zip` on macOS, or `sha256sum` on Linux).

## 2. Copy the integration files

Back up Home Assistant first. Find its configuration directory—the directory containing `configuration.yaml`. On HA OS it is normally `/config`; on Container installations use the host directory mounted there. Use your existing file-transfer method, such as a configured network share or SSH/SFTP. A file-transfer extension is a convenience, not a Shabbat Flow dependency.

Extract the package and copy its `custom_components/shabbat_flow` folder into your configuration directory's `custom_components` folder. Create `custom_components` if absent. Do not copy the repository root or add an extra nested folder. The final path must be:

```text
/config/custom_components/shabbat_flow/manifest.json
```

Restart Home Assistant and wait for startup to finish.

## 3. Add the integration

After the files are installed and HA has restarted:

[![Open Shabbat Flow setup in Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=shabbat_flow)

**This button opens setup; it does not download or install files.** My Home Assistant asks which instance to open. You must be able to reach it and sign in. Alternatively, use **HA Settings → Devices & services → Add integration → Shabbat Flow**. Older screens may call it ShabbatFlow Preview. If it is not found, check the folder path, restart and inspect HA logs.

Open the sidebar panel as an administrator. Visit **Shabbat Flow → Settings → Connection health**, then follow [Get started](start.md) for calendar, weather, optional notifications and room setup. Start with one room. Setup, saving and previewing never arm devices.

## 4. Update an existing installation

Read the release notes and make a fresh HA backup including configuration and Shabbat Flow saved data; export browser drafts separately. Keep the previous integration folder outside `custom_components` as a rollback copy. Replace only `custom_components/shabbat_flow` with the new packaged folder and restart. Do not delete `.storage`, remove the integration entry or add a duplicate entry.

Refresh the panel, check the version and Settings status, and reopen saved plans to verify dates, devices and schedule. An upgrade does not authorize replacement or arming. Schedule restarts outside execution windows where possible; missed commands are subject to existing execution safeguards, not guaranteed replay. For rollback, follow that release's compatibility notes and restore the appropriate backup if needed.

## About the setup button

[My Home Assistant](https://www.home-assistant.io/integrations/my/) is HA's official way to link documentation to a visitor's own instance. It normally comes with HA's default configuration. If it is disabled or the browser cannot reach your HA, use the manual setup steps above. This independent project is not an official Home Assistant product.
