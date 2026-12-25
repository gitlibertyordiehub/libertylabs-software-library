# LibertyLabs v1.1.0 Stage 2C — isolated review candidate

Base archive SHA256: e76f15a8b7e7bbe72c7bc52fa4d1b62a7dc8efb4aecd819a0a3688abeec4d257

- 276 candidates (270 preserved + six desktop utilities); nine unchanged profiles; schema 2 unchanged.
- All six additions are manual-only until exact package IDs and target compatibility are verified. No installers are bundled or executed.
- New Windows Desktop Utilities category; Qalculate! also listed under Documents & Productivity.
- DesktopClock (Daniel Chalmers) and FlipClock (harrycat1494) are proposed identities, pending confirmation. T-Clock Redux Windows 11 compatibility is unresolved. FlipClock upstream reports unsigned binaries.
- Privacy metadata comes from upstream documentation, not independent behavioral testing. Unknown values are not assurances. Source URLs and dates are embedded in candidate records.
- No private infrastructure/inventory data is used. The December 3 reports archive is a network baseline, not an application inventory; inventory reconciliation remains pending.
- The previous Stage 2 review note is historical; its counts describe the base. This package uses the new STAGE2C-SHA256SUMS.txt manifest instead of the old manifest.
- Do not overlay onto production or publish before review.

## Verify and preview

    python scripts/catalog_tool.py validate
    python -m unittest discover -s tests -v
    python scripts/render_stage2_preview.py

Open preview/index.html locally. Search or filter Windows Desktop Utilities. Existing deployment plans remain unchanged. Rendering is deterministic; verify the manifest before any edits. The preview is local-only; external vendor links open only when clicked.
