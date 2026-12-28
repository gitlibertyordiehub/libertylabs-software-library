#!/usr/bin/env python3
"""Generate/check the public v1.1.0 catalog snapshot without installation or network."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
from build_library_site import build_bytes, json_bytes, sha, check_site, write_site

ROOT = Path(__file__).resolve().parents[1]
VERSION = "v1.1.0"
ARTIFACTS = ("index.html","catalog.json","catalog.csv","profiles.json","CATALOG.md",
             "metadata-coverage.json","review-backlog.csv","RELEASE-NOTES.md","SHA256SUMS.txt")

def once(data,old,new):
    old,new=old.encode("utf-8"),new.encode("utf-8")
    if data.count(old)!=1:
        raise ValueError("Expected unique release template anchor: "+old.decode("utf-8")[:70])
    return data.replace(old,new,1)

def release_notes(c):
    return (f"""# LibertyLabs Software Library {VERSION}

## Unified catalog

- {c['records']} catalog resources across the software library.
- {c['profiles']} candidate deployment profiles.
- {c['official_url']['present']} recorded official-source links.
- {c['package_mapping']['present']} candidate package mappings.
- {c['package_mapping']['manual_reference']} manual-reference resources.
- {c['evidence_recorded']} records with evidence references.
- 60 package-mapped applications researched and 254 approved metadata field proposals integrated; the values and source ledgers remain auditable in the repository.

This release publishes a searchable schema-2 catalog, reusable JSON/CSV exports, metadata coverage and review backlog, a read-only deployment-plan builder and deterministic SHA-256 manifests. All catalog records remain candidates, not independently verified software or a security certification. Recorded package identifiers are not guarantees of availability or compatibility. Unknown metadata remains unknown.

The original cybersecurity catalog, its checksum manifest and existing installer remain separate and unchanged. No unified Windows or Linux installation engine is introduced by this release. Use plans for review; verify package/source identity, license, platform and permissions before executing any installation yourself.

## Getting started

- [Browse the unified catalog](index.html)
- [Download the catalog JSON](catalog.json)
- [Candidate profiles](profiles.json)
- [Metadata coverage](metadata-coverage.json)
- [SHA-256 manifest](SHA256SUMS.txt)
- [Original cybersecurity catalog](../catalog.html)

## Next development milestones

Windows deployment engine, then Linux deployment engine, then automated maintenance. These are planned, not included in {VERSION}.
""").encode("utf-8")

def public_bytes(root=ROOT):
    result=build_bytes(root)
    c=json.loads(result["metadata-coverage.json"])
    expected=(301,9,120,60,241,91)
    actual=(c["records"],c["profiles"],c["official_url"]["present"],c["package_mapping"]["present"],
            c["package_mapping"]["manual_reference"],c["evidence_recorded"])
    if actual!=expected:
        raise ValueError("v1.1.0 coverage differs from accepted release snapshot; stage an explicit future version.")
    h=result["index.html"]
    h=once(h,"<title>LibertyLabs | v1.1.0 generated review</title>",
           "<title>LibertyLabs | Software Library v1.1.0</title>")
    h=once(h,"LibertyLabs / v1.1.0 generated review","LibertyLabs / v1.1.0")
    h=once(h,"Local review candidate — not a released website. Unknown privacy information is not a positive assurance.",
           "Release snapshot. Catalog records and deployment plans remain candidates. Unknown metadata is not a positive assurance.")
    h=once(h,'<nav><a href="#coverage">Catalog quality</a>',
           '<nav aria-label="Library navigation"><a href="../index.html">Home</a><a href="../catalog.html">Cybersecurity catalog</a><a href="#coverage">Catalog quality</a>')
    h=once(h,'<a href="SHA256SUMS.txt" download>SHA-256 manifest</a>',
           '<a href="SHA256SUMS.txt" download>SHA-256 manifest</a><a href="RELEASE-NOTES.md" download>Release notes</a>')
    result["index.html"]=h
    result["CATALOG.md"]=once(result["CATALOG.md"],"# LibertyLabs Software Library — review candidate",
                               "# LibertyLabs Software Library v1.1.0 — catalog snapshot")
    result["CATALOG.md"]=once(result["CATALOG.md"],"Generated from the master catalog. Not a public release or installation recommendation.",
                               "Generated from the master catalog for v1.1.0. Not an installation recommendation.")
    c["stage"]="release-snapshot"
    c["release_version"]=VERSION
    result["metadata-coverage.json"]=json_bytes(c)
    result["RELEASE-NOTES.md"]=release_notes(c)
    del result["SHA256SUMS.txt"]
    result["SHA256SUMS.txt"]="".join(f"{sha(raw)}  {name}\n" for name,raw in sorted(result.items())).encode("ascii")
    if set(result)!=set(ARTIFACTS):
        raise ValueError("Unexpected public artifact set.")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=ROOT/"docs/library")
    p.add_argument("--check",action="store_true")
    a=p.parse_args()
    try:
        target=a.output.absolute()
        if target.resolve()!=target or target.is_symlink():
            raise ValueError("Redirected output path.")
        files=public_bytes()
        if a.check:
            check_site(target,files)
        else:
            write_site(target,files)
        print("v1.1.0 public catalog snapshot:",len(files),"artifacts; 301 records; 9 profiles")
        print("RESULT: LIBERTYLABS_PUBLIC_LIBRARY_BUILD_VERIFIED")
    except (OSError,ValueError,KeyError) as e:
        print("STOP:",e,file=sys.stderr)
        return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
