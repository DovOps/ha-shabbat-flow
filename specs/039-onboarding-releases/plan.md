# Plan and analysis

1. Verify registry label semantics and provider documentation; use authorized read-only provider metadata only. Expand EN/HE start/install/adoption guides and honest My HA setup links.
2. Add native SMS discovery from HA notify platform registry and named services, retaining the existing sender string: phone means custom UI provider, notify.<name> means native provider. Keep existing schemas/stores unchanged. Explicit selection prevents duplicate or fallback sends; unavailable saved selections stay visible.
3. Make existing checks reusable by a tag-only release workflow; validate version/notes/checksum/archive, publish draft then assets then final release. Never replace published assets. Add build-time latest-release metadata and explicit website reuse after publish.
4. Test native discovery/routing, old settings, missing service and deduplication; run core/web and both HA matrices. Validate workflow syntax and release failure cases. Build/check both website locales and packaged assets.
5. Report results with publication and HA deployment held separately. No tag, push, live settings change or notification send in local implementation.

Compatibility risk: native legacy notify uses HA's internal platform registry and service name; keep this lookup isolated and fail closed if unavailable. Verify against both supported versions. My HA config-flow redirect opens setup only when integration files are already installed. Weather detection means a usable entity, not guaranteed hourly forecast coverage. Native Twilio and Twilio SMS UI are distinct integrations; existing accounts do not require migration.

Owner asked about minimal-effort distribution and minimum HA. Record Marketplace/HACS as the next separately qualified installation path in docs/release-process.md, with oldest-tested baseline 2026.8.2. Do not equate public catalog inclusion with certification or claim untested older releases work. Correct setup links to the documented config_flow_start redirect. No external catalog submission, license selection or new third-party CI action in this checkpoint.

Qualification extension approved: add Apache-2.0 and packaged license notices; strengthen contributor policy and range-based CI spec gate; add HACS metadata, own-brand assets and pinned official validation actions; test isolated installer and current-stable HA. Prior deferred license/action decisions are superseded by this explicit request. Public tag/release and HA deployment remain separate from local qualification; no catalog PR is implied.

Publication authorized: commit/push the reviewed changes, resolve hosted validation failures before tagging, publish v0.40.0 through the gated workflow, download and verify public artifacts, and run fresh isolated HA setup/panel acceptance. Then update EN/HE install status and publish the verified evidence. Do not contact or change live HA.

Published-install acceptance is also made repeatable on an isolated GitHub-hosted Linux runner. Local macOS HA boots, but unrelated optional voice native-library compilation is not a suitable clean qualification baseline. GitHub Pages environment now permits version tags in addition to main so reviewed tag releases can publish the brochure.


Local-development guidance extension: document EN/HE workflow and manual development-version stamping using the current packager, distinguish persistent stores from code, and add an evidence-based restart matrix. Verify example versions with supported HA parsers and existing package-version guard; update AGENTS so unpublished deployments never masquerade as stable releases. Do not implement hot reload, change scheduling, alter the released version, deploy, or publish a new release. Automated stamping/DEV badge remain a separately implemented follow-up.
