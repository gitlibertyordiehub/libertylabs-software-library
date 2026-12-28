# LibertyLabs v1.1.0 Stage 2 — local review only

Supersedes Stage 1 candidate files, not the live website or v1.0.0 release. The original Stage 1 checksum manifest is intentionally not carried forward; use STAGE2-SHA256SUMS.txt instead. Do not overlay this bundle onto the live repository. Do not push any branch before privacy, licensing and source review.

- 270 candidate records: 268 Stage 1 + SignCut Draw and PlasmaCAM / DesignEdge. Inkscape and Have I Been Pwned are enriched/credited in place. No contributor identity or personal breach details included.
- Nine profiles: eight preserved plus linux-maker-vector (Inkscape and GIMP). The two new records are manual-only. Package availability and version compatibility remain unverified.
- Schema 2 introduces structured privacy fields; unknown is not equivalent to no account, no telemetry or free. Only documented claims have evidence URLs and a review date. No license is granted to third-party software.
- The preview is generated from the canonical JSON and profiles, and is local-only. It uses no external scripts, telemetry or remote API calls. External links open vendor sites only if clicked. Deployment output is validation-only. No package manager is executed by this build.
- Profile selection is deduplicated by application ID and package ID. Do not treat APT as uniform across distributions. Refresh/validate package indexes on the intended target separately; actual install is not implemented.

## Rebuild and test
From this review directory, using Python 3.9+:

    python scripts/catalog_tool.py validate
    python -m unittest discover -s tests -v
    python scripts/catalog_tool.py plan linux-core linux-networking linux-security
    python scripts/render_stage2_preview.py

Regeneration updates preview/index.html only. Regenerate the Stage 2 integrity manifest if source files are intentionally changed. The build script produces a fresh output bundle with a matching manifest. Existing public docs/ files and CI are not touched. Further source/link research, full privacy review, branch integration, target testing and CI migration remain pending.
