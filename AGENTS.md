# Shabbat Flow contributor instructions

This is the entry point for coding agents working from the repository root. Read these instructions before editing; then read the constitution and active feature. The public developer guide in `website/content/en/contributing.md` (Hebrew: `website/content/he/contributing.md`) explains the recommended agent-assisted workflow and a starter prompt. Human contributors follow the same requirements.

- Read `.specify/memory/constitution.md` and the active `specs/` feature before edits.
- Read `docs/dependencies.md`: third-party source, design and dependencies require the owner's review of an exact proposal. Research references are not adopted dependencies.
- Follow specification → clarification → plan → tasks → analysis → implementation → verification. Update requirements and tests together.
- Never read/import sibling household backups, credentials, logs, inventory or personal history into this repository. Use only fictional fixtures. No identifying household names, addresses, document IDs, home locations or workstation paths in tracked files.
- No Home Assistant device calls, production installation or automation modifications without a separately reviewed authorization. Preview code has no execution adapter.
- English and Hebrew are first-class. Translate every user-facing string and validate RTL and keyboard behavior. Stable machine codes remain language-independent.
- Do not infer occupancy, identity or religious affiliation from device use.
- Commit or push only within the user’s authorization. When the user authorizes ongoing checkpoint commits, do not request confirmation for each routine commit. A commit authorization alone does not authorize a push. When later committing, use the configured GitHub alias/noreply identity; never substitute a personal email.
- Run `PYTHONPATH=src python3 -m unittest discover -s tests -v`, `node --test tests/web.test.mjs`, and `python3 scripts/check_repository.py` before proposing a checkpoint.
- Document actual verification and remaining limitations; do not mark HA deployment or future roadmap features complete.

## Required specification maintenance at every checkpoint
- **Every change MUST be backed by a meaningful change under `specs/` in the same pull request or contributor change set.** This includes implementation, bug fixes, tests, documentation, UI/assets, build/release/CI, dependency and governance changes. Update the relevant specification before implementation and keep its plan, task status and verification evidence synchronized with the final change.
- For behavior changes, update functional/nonfunctional requirements and acceptance cases. For nonbehavioral changes, record the scope and rationale in the relevant spec/plan and the actual verification in that feature's verification record; do not invent a behavior requirement. Link affected requirement IDs in the PR description.
- A roadmap entry, generated website copy, spec deletion or cosmetic/no-op spec edit does not satisfy this rule. CI checks for a spec delta; contributors and reviewers remain responsible for its substance. Do not waive this requirement for small or documentation-only changes.
- Update `docs/requirements-status.md` and the roadmap when feature scope or rollout state changes. Distinguish specified, implemented/tested, deployed and live-validated; none implies the next.
- Keep household-only observations out of reusable specs. Sample reports must use explicitly fictional data. Do not mark an entire feature complete while known acceptance or deployment checks remain pending.
