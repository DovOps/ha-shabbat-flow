# Implementation plan
Use website/ as an isolated Docusaurus 3.10.2 + React static site with the classic docs/theme preset and no blog. Generate docs from authored EN/HE guides plus canonical specs and selected maintained repository docs, with source links. Copy the existing logo at build time; derive version metadata from the integration manifest. Build both locales with a fixed project baseUrl and strict broken links. Add Pages artifact/deploy workflow with PR validation and owner-controlled enablement. Verify production build, links, desktop/mobile/RTL UI and standard repository checks; leave a local preview running for review. Do not change HA or repository visibility.

Follow-up: expand the existing localized contributor page into a prominent developer guide and README entry; add reviewed fictional application captures in an EN/HE gallery with provenance/version captions. Strengthen active website navigation. Coordinate display-name cleanup and app navigation/status presentation with feature 009; package HA changes separately from website publication, without implying an installed HA upgrade.

Refresh the gallery with EN/HE pairs from a loopback fictional fixture server, ordered setup → planning → schedule → reports. Add a user-facing option guide sourced from the same explanatory copy; verify all asset links in both locale builds.

0.16.2: Capture production Settings in both locales with the loopback fictional provider, add provenance and gallery entries, and clarify current observe versus future control status in the hero.

Gallery follow-up 0.16.4: add an opt-in fictional activity/status fixture mode; capture the production home page and focused room-readiness strip in both locales. Add paired gallery cards with version/provenance, build both locales, review resulting gallery and publish through the existing main-branch Pages workflow. No HA package/deployment change.

Audit repair: owner explicitly authorized completing dependency remediation and public publication. Pin cross-spawn 7.1.1, terser 5.51.4 and websocket-driver 0.8.3 as website-only overrides. Keep Docusaurus/React pins and the audit gate. Refresh lockfile, perform npm ci/audit, verify EN/HE builds and links, smoke-test the development WebSocket path, then sign off, push and verify the deployed site.

## Feature 041 brochure refresh
Add a release-aware visual-review introduction to the homepage and capabilities, starting and room-option guides, paired fictional Rooms, Floorplan and whole-period HVAC captures to the gallery, and provenance for reproduction. Retain existing gallery workflow captures and their capture versions. Derive availability wording from published release metadata and the 0.41.0 feature milestone. Verify built links, locale parity and screenshots without touching the application release versions or publishing a package.

Refine the public fictional layout using the visual treatment of an owner-supplied architectural drawing as inspiration. Create independent simplified geometry with generic room labels and invented device placement. Use the same synthetic plan for both language captures and retain no owner-specific drawing, identifiers or artwork in the gallery assets.

Add localized generic room titles to the fictional floorplan artwork for the brochure, using matching EN/HE layouts with identical geometry and device placements. The titles are part of the example artwork and the app's numbered markers and room key remain visible.

Publish the brochure, fictional captures and layout fixtures, and linked development guide as a documentation-only checkpoint on the published 0.40.0 baseline. Verify this exact commit independently of the active integration development checkout. The 0.41.0 feature code remains a separate release decision.

The owner approved the December audit remediation and website publication. Keep Docusaurus/React pinned, override domutils 4.1.2, css-what 8.1.0 and parse5 8.1.1, and restore the legacy CommonJS `isTag` export with the existing DomHandler implementation at website CLI startup. Require Node 20.19+ on the 20.x line or Node 22.12+ for CommonJS access to the patched ESM packages. Extend the existing output check with direct consumer smoke tests. Verify a clean install, audit, production build in both locales, development startup, package preservation and Pages deployment.

Technical reference readability — Use one bullet per consecutive requirement, with its numbered ID in bold so readers can scan individual entries.
