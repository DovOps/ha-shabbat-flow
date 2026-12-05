# Implementation plan
Use website/ as an isolated Docusaurus 3.10.2 + React static site with the classic docs/theme preset and no blog. Generate docs from authored EN/HE guides plus canonical specs and selected maintained repository docs, with source links. Copy the existing logo at build time; derive version metadata from the integration manifest. Build both locales with a fixed project baseUrl and strict broken links. Add Pages artifact/deploy workflow with PR validation and owner-controlled enablement. Verify production build, links, desktop/mobile/RTL UI and standard repository checks; leave a local preview running for review. Do not change HA or repository visibility.

Follow-up: expand the existing localized contributor page into a prominent developer guide and README entry; add reviewed fictional application captures in an EN/HE gallery with provenance/version captions. Strengthen active website navigation. Coordinate display-name cleanup and app navigation/status presentation with feature 009; package HA changes separately from website publication, without implying an installed HA upgrade.

Refresh the gallery with EN/HE pairs from a loopback fictional fixture server, ordered setup → planning → schedule → reports. Add a user-facing option guide sourced from the same explanatory copy; verify all asset links in both locale builds.

0.16.2: Capture production Settings in both locales with the loopback fictional provider, add provenance and gallery entries, and clarify current observe versus future control status in the hero.

Gallery follow-up 0.16.4: add an opt-in fictional activity/status fixture mode; capture the production home page and focused room-readiness strip in both locales. Add paired gallery cards with version/provenance, build both locales, review resulting gallery and publish through the existing main-branch Pages workflow. No HA package/deployment change.

Audit repair: owner explicitly authorized completing dependency remediation and public publication. Pin cross-spawn 7.1.1, terser 5.51.4 and websocket-driver 0.8.3 as website-only overrides. Keep Docusaurus/React pins and the audit gate. Refresh lockfile, perform npm ci/audit, verify EN/HE builds and links, smoke-test the development WebSocket path, then sign off, push and verify the deployed site.
