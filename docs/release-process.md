# Publishing and installation distribution

## Release publishing

The existing checks workflow builds a deterministic installable ZIP/checksum. The release workflow reuses all core/web/HA checks plus the bilingual website build. A maintainer deliberately creates/pushes a reviewed vMAJOR.MINOR.PATCH tag matching the manifest, constants and docs/releases/VERSION.md. Manual workflow dispatch must also select an existing version tag. No automatic tagging, version bumps or HA deployment occur.

The publishing job verifies the tested archive, creates/resumes a draft release, uploads ZIP/checksum and only then publishes. A published release is never overwritten; use a new version. If upload fails, rerun against the unpublished draft. If release publication succeeds but Pages fails, rerun the website workflow from main; rerunning the publishing job intentionally rejects the already-published release. Check both jobs before announcing availability. GitHub token-created release events do not reliably trigger another workflow, so release calls the reusable website workflow explicitly.

Website builds read actual latest published release metadata from GitHub, with required package/checksum assets. A repository with no release shows a general releases link; branch manifest version is labeled documented app version, not latest published release. Local builds without fetched metadata use the same honest fallback. API errors other than no release fail CI rather than invent a version.

The website/README setup button uses the official My HA config_flow_start redirect. It opens setup only after custom-component files are installed. Manual copying remains the qualified fallback. No file copying through a generic setup link is promised.

## Marketplace/HACS custom-repository installation

HA 2026.11+ includes Marketplace, retaining HACS catalog/metadata conventions; earlier supported HA versions use standalone HACS. We are a custom integration, not an HA OS app/add-on. Custom-repository distribution does not require joining core or Works with Home Assistant certification. Catalog inclusion is a separate submission after validation.

Available from 0.40.0:
- Root hacs.json declares HA 2026.8.2 as the minimum. The default repository-tree installation uses custom_components/shabbat_flow; generated assets must be committed. The manual ZIP is a separate distribution format.
- Existing candle icon and logo supply integration brand assets and the brochure favicon. Original work is Apache-2.0; LICENSE/NOTICE are included in installed packages and third-party notices retained.
- Official hassfest and HACS checks gate release publication without ignored errors. Action wrappers are pinned; upstream Docker images remain upstream-managed. The matrix includes HA 2026.8.2, 2026.11.2 and 2026.12.2.
- An isolated regression test exercises HA's actual Marketplace archive writer with synthetic downloads: install, upgrade, obsolete-file removal, failed-update rollback, minimum-version rejection and saved-store byte preservation. This is not a real published GitHub download or a catalog approval.
- Bilingual guides provide the repository link, setup link and manual fallback. The repository link does not bypass confirmation or install files by itself.

Publication requires authorized commit/push and a deliberate reviewed version tag. GitHub Pages permits main and v* tags; the release workflow validates exact vMAJOR.MINOR.PATCH tags before publishing. Official HACS/hassfest, compatibility tests and bilingual website checks gate the public package. The follow-up published-install-qualification workflow can be run manually with a release tag, and future releases call it after publication before website deployment. It runs on an isolated GitHub-hosted Linux runner, verifies the public checksum and source-tree/package identity, and exercises fresh setup and authenticated panel APIs. Only a nonsecret result report is uploaded; no HA credentials or private stores are supplied.

0.40.0 is published. Catalog submission is optional and separate. No catalog submission or production HA deployment has been performed by this work. See feature 039 verification for the final qualification evidence.

README links use releases/latest so maintainers do not edit a current-version announcement for every release. Curated version-specific notes live under docs/releases; the website reads actual latest release metadata during CI.

References: [custom integration publishing](https://contributors.home-assistant.io/marketplace/guides/integrations/), [catalog and repository links](https://contributors.home-assistant.io/marketplace/guides/catalog/), [hacs.json](https://contributors.home-assistant.io/marketplace/reference/hacs-json/), [HACS transition](https://github.com/hacs/documentation/blob/main/source/docs/marketplace.md).
