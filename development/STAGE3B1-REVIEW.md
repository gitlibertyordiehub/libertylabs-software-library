# LibertyLabs v1.1.0 — Stage 3B.1 generated site review

Based on the accepted local development commit
`5e150fe3927e3c39d1a6edfd7be3959dbba912ff`.
The current public site, integrity workflow and existing cybersecurity module
remain unchanged. This is a review candidate, not a release or installation
recommendation.

## Automated build

Run from the development worktree with Python 3:

    python -B scripts/build_library_site.py --output <new-preview-directory>
    python -B scripts/build_library_site.py --output <same-directory> --check
    python -B -m unittest discover -s tests -v

The destination must be new for a build. Check mode makes no writes. The
builder uses only the validated master catalog, candidate profiles, and
existing Stage 2 preview template. It requires no network or third-party
dependencies. It never executes package managers. The accepted Stage 2 preview
and its integrity manifest remain historical and unchanged.

Generated artifacts: index.html, catalog.json, catalog.csv, profiles.json,
CATALOG.md, metadata-coverage.json, review-backlog.csv and SHA256SUMS.txt.
The two JSON data exports retain the source bytes. CSV formula-like cells
are prefixed with a single quote for spreadsheet safety; JSON is authoritative.
The seven generated content files are covered by the SHA-256 manifest.
No wall-clock timestamps or absolute source paths are embedded.

The website retains the catalog and validation-only profile builder, adds
platform, source-presence, and package-mapping filters, metadata coverage,
additional privacy fields, and download links. It is designed for offline
file-based review. Recorded upstream links open only when intentionally
clicked. Unknown metadata is not a positive assurance.

## Baseline coverage

301 records; 9 profiles; 68 official URLs recorded (233 missing);
60 candidate package mappings (241 manual references). These are not
verification of present availability, package compatibility or suitability.
Privacy values recorded: licensing 27, pricing 24, account 4, internet 2,
offline 2, telemetry 3, self-hosting 0, maintenance 0. Manual-only entries
may be intentional and do not all need a package mapping. The generated
backlog identifies missing links and unknown fields, not a publication
approval or requirement to fill unknowns without evidence.

## Acceptance gates

- All old tests remain passing, alongside new generator tests.
- Deterministic bytes repeat and manifest matches; altered/extra/missing files fail.
- Review the local preview, filters, download links and candidate profile planner.
- Original production main and public docs are unchanged.
- No commit, push, public release or installation during this integration.
- CI workflow design and public site migration are separate follow-on stages.
