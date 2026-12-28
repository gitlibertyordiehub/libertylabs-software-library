#!/usr/bin/env python3
"""Offline evidence-backed proposal queue and candidate preview; never edits master."""
from __future__ import annotations

import argparse
import copy
from datetime import date
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from catalog_tool import PRIVACY_ENUMS, validate
from build_library_site import csv_bytes, json_bytes, reports, render, markdown

ROOT = Path(__file__).resolve().parents[1]
PRIVATE_SUFFIXES = (".local", ".lan", ".internal", ".localhost", ".home", ".invalid", ".test", ".example")
PRIVACY_FIELDS = tuple(PRIVACY_ENUMS)
ALLOWED_FIELDS = {"official_url", *("privacy." + k for k in PRIVACY_FIELDS)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inputs(root=ROOT):
    catalog_raw = (root / "catalog/master.json").read_bytes()
    profiles_raw = (root / "profiles/candidate-profiles.json").read_bytes()
    data, profiles = json.loads(catalog_raw), json.loads(profiles_raw)
    validate(data, profiles)
    return data, profiles, catalog_raw, profiles_raw


def public_https(url):
    require(isinstance(url, str) and bool(url) and not any(ch.isspace() or ord(ch) < 32 for ch in url),
            "Evidence/source must be a non-empty HTTPS URL")
    p = urlsplit(url)
    host = p.hostname or ""
    require(p.scheme == "https" and host and not p.username and not p.password
            and p.port in (None, 443) and not p.query and not p.fragment,
            "New evidence/source must be canonical HTTPS without credentials, custom port, query or fragment")
    require("." in host and not host.endswith(PRIVATE_SUFFIXES) and not host.endswith(".")
            and re.fullmatch(r"[a-z0-9.-]+", host) and all(
                label and not label.startswith("-") and not label.endswith("-") for label in host.split(".")),
            "Evidence/source host must be a public-looking domain")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        raise ValueError("Literal IP addresses are not accepted as evidence")
    return url


def unknown_fields(entry):
    return [*(['official_url'] if not entry["official_url"] else []),
            *("privacy." + k for k in PRIVACY_FIELDS if entry["privacy"][k] == "unknown")]


def research_queue(data, profiles):
    membership = {}
    for profile, p in profiles["profiles"].items():
        for ident in p["ids"]:
            membership.setdefault(ident, []).append(profile)
    items = []
    for e in data["entries"]:
        missing = unknown_fields(e)
        if not missing:
            continue
        p = sorted(membership.get(e["id"], []))
        priority = "P1-profile" if p else "P2-package" if e["packages"] else "P3-reference"
        items.append({
            "id": e["id"], "name": e["name"], "priority": priority,
            "profiles": p, "official_url": e["official_url"],
            "unknown_fields": missing, "candidate_mapping": bool(e["packages"]),
        })
    items.sort(key=lambda x: (x["priority"], "official_url" not in x["unknown_fields"],
                              -len(x["unknown_fields"]), x["id"]))
    return items


def template(items, catalog_raw, profiles_raw, limit=10):
    require(type(limit) is int and 1 <= limit <= 50, "Batch size must be 1–50")
    return {
        "schema_version": 1,
        "catalog_sha256": sha(catalog_raw),
        "profiles_sha256": sha(profiles_raw),
        "reviewed_on": None,
        "entries": [{"id": e["id"], "changes": {}} for e in items[:limit]],
    }


def empty_queue_artifacts(data, profiles, catalog_raw, profiles_raw, limit=10):
    queue = research_queue(data, profiles)
    counts = {p: sum(x["priority"] == p for x in queue) for p in ("P1-profile", "P2-package", "P3-reference")}
    summary = {
        "records": len(data["entries"]), "records_with_unknown_fields": len(queue),
        "priority_counts": counts,
        "fields_missing": {field: sum(field in x["unknown_fields"] for x in queue)
                           for field in sorted(ALLOWED_FIELDS)},
        "catalog_sha256": sha(catalog_raw), "profiles_sha256": sha(profiles_raw),
        "note": "Research priority is not a software safety or quality ranking. No evidence or facts are invented.",
    }
    rows = [[x["id"], x["name"], x["priority"], json.dumps(x["profiles"], ensure_ascii=False),
             x["official_url"], x["candidate_mapping"], json.dumps(x["unknown_fields"], ensure_ascii=False)]
            for x in queue]
    return {
        "research-queue.csv": csv_bytes(("id", "name", "priority", "profiles_json", "official_url",
                                         "candidate_mapping", "unknown_fields_json"), rows),
        "research-summary.json": json_bytes(summary),
        "proposal-template.json": json_bytes(template(queue, catalog_raw, profiles_raw, limit)),
    }


def reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def exact_fields(value, expected, label):
    require(isinstance(value, dict) and set(value) == set(expected), f"Invalid {label} fields")


def apply_proposal(proposal, data, profiles, catalog_raw, profiles_raw):
    """Return a candidate copy/diff only; no network, and no source writes."""
    exact_fields(proposal, ("schema_version", "catalog_sha256", "profiles_sha256",
                            "reviewed_on", "entries"), "proposal")
    require(type(proposal["schema_version"]) is int and proposal["schema_version"] == 1, "Unknown proposal schema")
    require(proposal["catalog_sha256"] == sha(catalog_raw) and proposal["profiles_sha256"] == sha(profiles_raw),
            "Proposal is stale: input byte hashes changed")
    review_date = proposal["reviewed_on"]
    require(isinstance(review_date, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", review_date),
            "An explicit review date is required")
    date.fromisoformat(review_date)
    changesets = proposal["entries"]
    require(isinstance(changesets, list) and 1 <= len(changesets) <= 50,
            "Proposal must contain 1–50 completed records")
    candidate = copy.deepcopy(data)
    by_id = {e["id"]: e for e in candidate["entries"]}
    seen, diff = set(), []
    for item in changesets:
        exact_fields(item, ("id", "changes"), "record proposal")
        ident = item["id"]
        require(isinstance(ident, str) and ident in by_id and ident not in seen,
                "Unknown or duplicate record ID")
        seen.add(ident)
        changes = item["changes"]
        require(isinstance(changes, dict) and bool(changes) and set(changes) <= ALLOWED_FIELDS,
                "Changes must be completed and limited to source URL or privacy metadata")
        entry = by_id[ident]
        existing_date = entry["privacy"]["reviewed_on"]
        require(not existing_date or review_date >= existing_date, "Review date precedes existing record review")
        for field, change in sorted(changes.items()):
            exact_fields(change, ("from", "to", "evidence", "rationale"), "field proposal")
            evidence = change["evidence"]
            require(isinstance(evidence, list) and 1 <= len(evidence) <= 10, "Each field requires 1–10 evidence URLs")
            evidence = [public_https(url) for url in evidence]
            require(len(set(evidence)) == len(evidence), "Duplicate field evidence")
            rationale = change["rationale"]
            require(isinstance(rationale, str) and 12 <= len(rationale.strip()) <= 500
                    and not any(ord(ch) < 32 for ch in rationale), "A concise single-line evidence rationale is required")
            new = change["to"]
            if field == "official_url":
                old = entry["official_url"]
                require(old is None and change["from"] is None, "Only missing official URLs may be filled")
                public_https(new)
                require(new in evidence, "New official URL must be included as evidence")
                entry["official_url"] = new
            else:
                key = field.split(".", 1)[1]
                old = entry["privacy"][key]
                require(old == "unknown" and change["from"] == "unknown", "Only unknown privacy values may be filled")
                require(isinstance(new, str) and new in PRIVACY_ENUMS[key] and new != "unknown",
                        "Invalid or unresolved privacy value")
                entry["privacy"][key] = new
            entry["privacy"]["evidence"] = list(dict.fromkeys([*entry["privacy"]["evidence"], *evidence]))
            entry["privacy"]["reviewed_on"] = review_date
            diff.append({"id": ident, "field": field, "from": old, "to": new,
                         "evidence": evidence, "rationale": rationale, "reviewed_on": review_date})
    validate(candidate, profiles)
    # Immutable identities, mappings and profile membership are intentional.
    for before, after in zip(data["entries"], candidate["entries"]):
        for key in before:
            if key not in ("official_url", "privacy"):
                require(before[key] == after[key], f"Protected field changed: {before['id']}/{key}")
        for field in PRIVACY_FIELDS:
            if before["privacy"][field] != "unknown":
                require(before["privacy"][field] == after["privacy"][field], "Known metadata changed")
    return candidate, diff


def preview_artifacts(proposal, data, profiles, catalog_raw, profiles_raw):
    candidate, diff = apply_proposal(proposal, data, profiles, catalog_raw, profiles_raw)
    candidate_raw = json_bytes(candidate)
    coverage, catalog_csv, backlog = reports(candidate, profiles, candidate_raw, profiles_raw)
    before, _, _ = reports(data, profiles, catalog_raw, profiles_raw)
    page = render(candidate, profiles, coverage).decode("utf-8")
    marker = '<section id="coverage">'
    require(page.count(marker) == 1, "Candidate preview template changed")
    page = page.replace(marker, '<section class="panel"><h2>Unapproved metadata proposal</h2><p>This isolated candidate does not change the master catalog. Review the evidence before approval.</p><div class="exports"><a href="field-diff.csv" download>Field-level diff</a><a href="proposal-review.json" download>Proposal review JSON</a></div></section>' + marker, 1)
    result = {
        "index.html": page.encode("utf-8"),
        "catalog.json": candidate_raw,
        "catalog.csv": catalog_csv,
        "profiles.json": profiles_raw,
        "CATALOG.md": markdown(candidate, coverage),
        "metadata-coverage.json": json_bytes(coverage),
        "review-backlog.csv": backlog,
        "field-diff.csv": csv_bytes(("id", "field", "from", "to", "evidence_json", "rationale", "reviewed_on"),
                                   [[x["id"], x["field"], x["from"], x["to"], json.dumps(x["evidence"]),
                                     x["rationale"], x["reviewed_on"]] for x in diff]),
        "proposal-review.json": json_bytes({
            "status": "local-proposal-not-approved",
            "catalog_before_sha256": sha(catalog_raw), "candidate_sha256": sha(candidate_raw),
            "profiles_sha256": sha(profiles_raw), "coverage_before": before, "coverage_after": coverage,
            "field_changes": diff,
            "note": "Evidence references and assertions are structurally validated only; human source review is required.",
        }),
    }
    result["SHA256SUMS.txt"] = "".join(f"{sha(result[n])}  {n}\n" for n in sorted(result)).encode("ascii")
    return result


def write_new(output, artifacts):
    # Reports and candidate previews must live outside the Git worktree.
    output = output.absolute()
    require(output.resolve() == output and not output.is_symlink(), "Redirected output path")
    require(output != ROOT and ROOT not in output.parents and output not in ROOT.parents,
            "Output must be a separate directory outside the repository")
    require(output.parent.is_dir(), "Output parent must exist")
    output.mkdir(exist_ok=False)
    for name, data in artifacts.items():
        with (output / name).open("xb") as f:
            f.write(data)
    require({p.name for p in output.iterdir()} == set(artifacts)
            and all((output / name).read_bytes() == content for name, content in artifacts.items()),
            "Output verification failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    q = subs.add_parser("queue", help="Create a research queue and empty proposal template")
    q.add_argument("--output", type=Path, required=True)
    q.add_argument("--batch-size", type=int, default=10)
    p = subs.add_parser("preview", help="Validate a completed proposal and generate a local candidate")
    p.add_argument("--proposal", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        data, profiles, catalog_raw, profiles_raw = inputs()
        if args.command == "queue":
            artifacts = empty_queue_artifacts(data, profiles, catalog_raw, profiles_raw, args.batch_size)
            summary = json.loads(artifacts["research-summary.json"])
            print("Research queue:", summary["records_with_unknown_fields"], "candidate records")
            print("Priority counts:", summary["priority_counts"])
            print("Missing field counts:", summary["fields_missing"])
        else:
            proposal = json.loads(args.proposal.read_bytes(), object_pairs_hook=reject_duplicate_keys)
            artifacts = preview_artifacts(proposal, data, profiles, catalog_raw, profiles_raw)
            review = json.loads(artifacts["proposal-review.json"])
            print("Proposed field changes:", len(review["field_changes"]))
            print("Candidate only; evidence content must be reviewed by a human.")
        write_new(args.output, artifacts)
        require((ROOT / "catalog/master.json").read_bytes() == catalog_raw
                and (ROOT / "profiles/candidate-profiles.json").read_bytes() == profiles_raw,
                "Source bytes changed unexpectedly")
        print("Original catalog and deployment profiles unchanged.")
        print("RESULT: LIBERTYLABS_STAGE3B3A_" + ("QUEUE_VERIFIED" if args.command == "queue" else "PROPOSAL_PREVIEW_VERIFIED"))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("STOP:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
