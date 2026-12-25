#!/usr/bin/env python3
"""Build/check the offline, non-published LibertyLabs site review candidate.

Uses the schema-2 master catalog and existing reviewed preview template.
No third-party dependencies, network calls, installations, or source edits.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
from pathlib import Path
import sys

from catalog_tool import PRIVACY_ENUMS, validate
from render_stage2_preview import HTML

ROOT = Path(__file__).resolve().parents[1]
FIELDS = tuple(PRIVACY_ENUMS)
ARTIFACTS = (
    "index.html", "catalog.json", "catalog.csv", "profiles.json",
    "CATALOG.md", "metadata-coverage.json", "review-backlog.csv",
    "SHA256SUMS.txt",
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def csv_cell(value):
    """Escape formula-like cells without changing the authoritative JSON."""
    text = "" if value is None else str(value)
    if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")):
        return "'" + text
    return text


def csv_bytes(headers, rows):
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(headers)
    writer.writerows([[csv_cell(v) for v in row] for row in rows])
    return out.getvalue().encode("utf-8")


def reports(data, profiles, catalog_raw, profiles_raw):
    entries = data["entries"]
    total = len(entries)
    official = sum(bool(e["official_url"]) for e in entries)
    mapped = sum(bool(e["packages"]) for e in entries)
    coverage = {
        "stage": "review-candidate",
        "catalog_sha256": sha(catalog_raw),
        "profiles_sha256": sha(profiles_raw),
        "records": total,
        "profiles": len(profiles["profiles"]),
        "official_url": {"present": official, "missing": total - official},
        "package_mapping": {"present": mapped, "manual_reference": total - mapped},
        "privacy": {
            k: {"known": sum(e["privacy"][k] != "unknown" for e in entries),
                "unknown": sum(e["privacy"][k] == "unknown" for e in entries)}
            for k in FIELDS
        },
        "evidence_recorded": sum(bool(e["privacy"]["evidence"]) for e in entries),
        "interpretation": [
            "All records are review candidates, not independently verified software.",
            "URL and package mapping presence do not establish current availability or target compatibility.",
            "Known metadata means a non-unknown catalog value with recorded evidence; not an independent guarantee.",
            "Unknown is not a safety, privacy, licensing, price or functionality assurance.",
            "Manual references may intentionally have no package mapping."
        ],
    }
    headers = ("id", "name", "aliases_json", "categories_json", "platforms_json",
               "kind", "official_url", "upstream_repository", "packages_json",
               "notes", "source_types_json", "review_status", *FIELDS,
               "evidence_json", "reviewed_on")
    rows = []
    backlog = []
    for e in entries:
        p = e["privacy"]
        rows.append([
            e["id"], e["name"], compact(e["aliases"]), compact(e["categories"]),
            compact(e["platforms"]), e["kind"], e["official_url"],
            e["upstream_repository"], compact(e["packages"]), e["notes"],
            compact(e["source_types"]), e["review_status"],
            *(p[k] for k in FIELDS), compact(p["evidence"]), p["reviewed_on"],
        ])
        unknown = [k for k in FIELDS if p[k] == "unknown"]
        if not e["official_url"] or unknown:
            backlog.append([e["id"], e["name"], "present" if e["official_url"] else "missing",
                            "candidate-mapping" if e["packages"] else "manual-reference",
                            compact(unknown), len(unknown)])
    return coverage, csv_bytes(headers, rows), csv_bytes(
        ("id", "name", "official_url_status", "package_mapping_status",
         "unknown_privacy_fields_json", "unknown_privacy_field_count"), backlog)


def md_cell(value):
    return html.escape(str(value), quote=False).replace("\\", "\\\\").replace(
        "|", "\\|").replace("\r", " ").replace("\n", " ").replace(
        "[", "\\[").replace("]", "\\]").replace("`", "\\`").replace("*", "\\*").replace("_", "\\_")


def markdown(data, coverage):
    lines = [
        "# LibertyLabs Software Library — review candidate",
        "",
        f'{coverage["records"]} catalog records; {coverage["profiles"]} candidate profiles.',
        "",
        "Generated from the master catalog. Not a public release or installation recommendation.",
        "Official-source and package-mapping fields reflect recorded candidates, not independent verification.",
        "Unknown metadata is not a positive assurance.",
        "",
        "| Name | Categories | Platforms | License | Pricing | Official source | Package mapping |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for e in data["entries"]:
        p = e["privacy"]
        parts = [e["name"], ", ".join(e["categories"]), ", ".join(e["platforms"]),
                 p["license"], p["pricing"], e["official_url"] or "Pending research",
                 "Candidate mapping" if e["packages"] else "Manual reference"]
        lines.append("| " + " | ".join(map(md_cell, parts)) + " |")
    return ("\n".join(lines) + "\n").encode("utf-8")


def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError("Reviewed preview template changed; inspect before adapting: " + before[:60])
    return text.replace(before, after, 1)


def render(data, profiles, coverage):
    total = coverage["records"]
    h = HTML
    h = replace_once(h, "LibertyLabs | Stage 2D.2 preview", "LibertyLabs | v1.1.0 generated review")
    h = replace_once(h, "LibertyLabs / v1.1.0 development preview", "LibertyLabs / v1.1.0 generated review")
    h = replace_once(h, "</head>", """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'; base-uri 'none'; form-action 'none'"><style>
.coverage{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}.metric{background:var(--panel);border:1px solid var(--line);border-radius:9px;padding:13px}.metric strong{display:block;font-size:26px;color:var(--text)}.metric span{color:var(--muted);font-size:13px}.coverage-details{margin-top:12px}.coverage-details summary{cursor:pointer;color:var(--accent)}.coverage-details table{border-collapse:collapse;width:100%;margin-top:12px}.coverage-details th,.coverage-details td{text-align:left;padding:7px 9px;border-bottom:1px solid var(--line)}.exports{display:flex;gap:12px;flex-wrap:wrap;margin-top:14px}.filters{grid-template-columns:repeat(auto-fit,minmax(185px,1fr))}.filters label:first-child{grid-column:span 2}@media(max-width:650px){.filters label:first-child{grid-column:span 1}}:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
</style></head>""")
    h = replace_once(h, '<a href="#catalog">Catalog</a>', '<a href="#coverage">Catalog quality</a><a href="#catalog">Catalog</a>')
    metrics = [(total, "Candidate records"), (coverage["profiles"], "Candidate profiles"),
               (coverage["official_url"]["present"], "Official-source links recorded"),
               (coverage["package_mapping"]["present"], "Package mappings recorded")]
    metric_cards = "".join(f'<div class="metric"><strong>{n}</strong><span>{html.escape(label)}</span></div>' for n, label in metrics)
    table_rows = "".join(
        f'<tr><th scope="row">{html.escape(k.replace("_", " ").capitalize())}</th><td>{v["known"]}</td><td>{v["unknown"]}</td></tr>'
        for k, v in coverage["privacy"].items())
    quality = (
        '<section id="coverage"><h2>Catalog quality</h2><div class="coverage">'
        + metric_cards + '</div><p class="muted">Recorded links and package candidates are not independent verification. '
        'All entries are review candidates; unknown fields are not positive assurances.</p>'
        '<details class="coverage-details"><summary>Metadata coverage by field</summary>'
        '<table><thead><tr><th>Field</th><th>Recorded value</th><th>Unknown</th></tr></thead>'
        '<tbody>' + table_rows + '</tbody></table></details>'
        '<div class="exports" aria-label="Generated exports">'
        '<a href="catalog.json" download>Catalog JSON</a><a href="catalog.csv" download>Catalog CSV</a>'
        '<a href="profiles.json" download>Profiles JSON</a><a href="CATALOG.md" download>Markdown catalog</a>'
        '<a href="metadata-coverage.json" download>Coverage JSON</a>'
        '<a href="review-backlog.csv" download>Review backlog CSV</a>'
        '<a href="SHA256SUMS.txt" download>SHA-256 manifest</a></div></section>'
    )
    h = replace_once(h, '<section id="catalog">', quality + '<section id="catalog">')
    h = replace_once(h, '</option></select></label></div><p id="count"', '''</option></select></label><label>Platform<select id="platform"><option value="">All platforms</option></select></label><label>Official source<select id="source"><option value="">All entries</option><option value="present">Link recorded</option><option value="missing">Link missing</option></select></label><label>Package mapping<select id="mapping"><option value="">All entries</option><option value="present">Candidate mapping</option><option value="missing">Manual reference</option></select></label></div><p id="count"''')
    h = replace_once(h, "function draw(){", """for(const platform of [...new Set(d.entries.flatMap(e=>e.platforms))].sort()){$('platform').append(new Option(platform,platform))}
function draw(){""")
    h = replace_once(h, "&&(!cat||e.categories.includes(cat))&&", """&&(!cat||e.categories.includes(cat))&&(!$('platform').value||e.platforms.includes($('platform').value))&&(!$('source').value||($('source').value==='present')===Boolean(e.official_url))&&(!$('mapping').value||($('mapping').value==='present')===Boolean(Object.keys(e.packages).length))&&""")
    h = replace_once(h, "['search','category','license','account','pricing','offline']", "['search','category','license','account','pricing','offline','platform','source','mapping']")
    h = replace_once(h, "if(e.notes)a.append", """a.append(el('p',`Internet: ${e.privacy.internet} | Telemetry: ${e.privacy.telemetry} | Self-hosting: ${e.privacy.self_hosting} | Maintenance: ${e.privacy.maintenance}`));if(e.notes)a.append""")
    # Inline JSON always escapes HTML delimiters, including closing script tags.
    payload = json.dumps({"entries": data["entries"], "profiles": profiles["profiles"]},
                         ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return replace_once(h, "__PAYLOAD__", payload).encode("utf-8")


def build_bytes(root=ROOT):
    catalog_raw = (root / "catalog/master.json").read_bytes()
    profiles_raw = (root / "profiles/candidate-profiles.json").read_bytes()
    data = json.loads(catalog_raw)
    profiles = json.loads(profiles_raw)
    validate(data, profiles)
    coverage, catalog_csv, backlog_csv = reports(data, profiles, catalog_raw, profiles_raw)
    result = {
        "index.html": render(data, profiles, coverage),
        "catalog.json": catalog_raw,
        "catalog.csv": catalog_csv,
        "profiles.json": profiles_raw,
        "CATALOG.md": markdown(data, coverage),
        "metadata-coverage.json": json_bytes(coverage),
        "review-backlog.csv": backlog_csv,
    }
    result["SHA256SUMS.txt"] = "".join(
        f"{sha(result[name])}  {name}\n" for name in sorted(result)
    ).encode("ascii")
    if set(result) != set(ARTIFACTS):
        raise ValueError("Unexpected artifact list")
    return result


def write_site(destination, artifacts):
    # Explicit new-directory-only behavior, never replace prior preview files.
    destination.mkdir(parents=False, exist_ok=False)
    for name, content in artifacts.items():
        with (destination / name).open("xb") as stream:
            stream.write(content)


def check_site(destination, artifacts):
    if not destination.is_dir() or destination.is_symlink():
        raise ValueError("Missing or redirected generated site")
    actual = {p.name for p in destination.iterdir()}
    if actual != set(artifacts):
        raise ValueError("Generated artifact list differs (missing or unexpected file)")
    for name, content in artifacts.items():
        path = destination / name
        if not path.is_file() or path.is_symlink() or path.read_bytes() != content:
            raise ValueError(f"Generated artifact differs: {name}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path,
                        help="Explicit output directory (must be new for build).")
    parser.add_argument("--check", action="store_true", help="Compare an existing site without modifying it.")
    args = parser.parse_args(argv)
    try:
        dest = args.output.absolute()
        if dest.resolve() != dest or dest.is_symlink():
            raise ValueError("Output destination uses a redirected path")
        if ROOT == dest or dest in ROOT.parents or dest in (ROOT / "docs", ROOT / "preview") or (ROOT / "docs") in dest.parents or (ROOT / "preview") in dest.parents:
            raise ValueError("Output must not replace the repository, docs, or accepted preview")
        if (ROOT / ".git") in dest.parents or dest == ROOT / ".git":
            raise ValueError("Output must not touch Git metadata")
        if ROOT in dest.parents and dest.parent != ROOT:
            raise ValueError("Use a separate preview directory or a new top-level build directory")
        artifacts = build_bytes()
        if args.check:
            check_site(dest, artifacts)
            print("Deterministic artifact check: PASS")
        else:
            write_site(dest, artifacts)
            check_site(dest, artifacts)
            print("Generated and checked 8 artifacts:", dest)
        coverage = json.loads(artifacts["metadata-coverage.json"])
        print(f'Catalog: {coverage["records"]} records; {coverage["profiles"]} profiles')
        print(f'Official URLs: {coverage["official_url"]["present"]}; candidate mappings: {coverage["package_mapping"]["present"]}')
        print("RESULT: LIBERTYLABS_STAGE3B1_BUILD_VERIFIED")
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("STOP:", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
