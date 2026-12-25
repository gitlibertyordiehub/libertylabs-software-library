# LibertyLabs v1.1.0 — Stage 3B.2 CI review

The approved Stage 3B.1 local preview is checkpointed before this integration.
This stage adds a separate workflow and local equivalent CI runner. Existing
`library-integrity.yml`, public docs, catalog, profiles and historical tests
are unchanged.

## CI behavior

- Pushes to the development branch or main and PRs targeting either branch.
- Two independent GitHub-hosted jobs: Ubuntu and Windows, Python 3.13.
- Checkout uses read-only contents permissions; no persisted credentials.
- Git checkout and Python setup are pinned to verified upstream release SHAs:
  - https://github.com/actions/checkout/releases/tag/v7.0.1
  - https://github.com/actions/setup-python/releases/tag/v7.1.0
- Each job validates the catalog, runs all tests, generates the candidate site
  twice into separate temporary directories, independently checks all artifact
  hashes, compares every artifact byte, and confirms the source checkout is clean.
- No GitHub Pages deployment, release, package installation, artifact upload,
  repository write permission or secrets are requested by this workflow.
- Temporary generated outputs are discarded after checking. Build log digests
  are printed for reviewer comparison.
- The local equivalent is `python -B scripts/check_library_ci.py`.

## Acceptance

Stage 3B.2 integration confirms the old production checkout is unchanged and
stages only the four CI source files. The user reviews the staged changes
before committing and pushing the development branch. A push to a public
repository exposes its development branch, even without a release or Pages
deployment; review the public-safe catalog before authorizing any push.

GitHub-hosted CI is not verified by a local test. Confirm both actual jobs
after a deliberate development branch push. Compare their logged artifact
digests. The existing integrity workflow remains independent and should also
be reviewed if triggered.

The current regression suite asserts the accepted 301-record historical
baseline. Stage 3B.3 must deliberately separate historical baseline checks
from evolving metadata checks before enrichment; do not simply weaken the
regressions.
