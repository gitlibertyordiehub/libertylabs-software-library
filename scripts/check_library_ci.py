#!/usr/bin/env python3
"""Validate, test and reproduce the LibertyLabs candidate without publishing."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from build_library_site import ARTIFACTS

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "SHA256SUMS.txt"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest_set(directory):
    """Independently check exact artifact set, file types and manifest bytes."""
    directory = Path(directory)
    require(directory.is_dir() and not directory.is_symlink(),
            "Missing or redirected artifact directory")
    names = {p.name for p in directory.iterdir()}
    require(names == set(ARTIFACTS), "Missing or unexpected build artifacts")
    content = {}
    for name in ARTIFACTS:
        path = directory / name
        require(path.is_file() and not path.is_symlink(), f"Not a regular artifact: {name}")
        content[name] = path.read_bytes()
    expected = set(ARTIFACTS) - {MANIFEST}
    declared = {}
    for row in content[MANIFEST].decode("ascii").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  ([A-Za-z0-9_.-]+)", row)
        require(match is not None, "Invalid manifest format or path")
        digest, name = match.groups()
        require(name in expected and name not in declared, "Unexpected or duplicate manifest entry")
        declared[name] = digest
    require(set(declared) == expected, "Manifest artifact set differs")
    for name, digest in declared.items():
        require(sha(content[name]) == digest, f"Manifest digest mismatch: {name}")
    return {name: sha(data) for name, data in content.items()}


def compare_builds(first, second):
    """Both manifests must match actual bytes, and all eight files match."""
    one, two = digest_set(first), digest_set(second)
    require(one == two, "Independent builds differ")
    for name in ARTIFACTS:
        require((Path(first) / name).read_bytes() == (Path(second) / name).read_bytes(),
                f"Independent artifact bytes differ: {name}")
    return one


def run_python(*arguments):
    print("+ python -B " + " ".join(str(a) for a in arguments), flush=True)
    subprocess.run([sys.executable, "-B", *map(str, arguments)], cwd=ROOT, check=True)


def check():
    print("=== LIBERTYLABS CI: VALIDATE AND TEST ===", flush=True)
    run_python("scripts/catalog_tool.py", "validate")
    run_python("-m", "unittest", "discover", "-s", "tests", "-v")
    print("\n=== LIBERTYLABS CI: INDEPENDENT BUILDS ===", flush=True)
    with tempfile.TemporaryDirectory(prefix="libertylabs-ci-") as temp:
        root = Path(temp).resolve()
        first, second = root / "first", root / "second"
        for path in (first, second):
            run_python("scripts/build_library_site.py", "--output", path)
            run_python("scripts/build_library_site.py", "--output", path, "--check")
        digests = compare_builds(first, second)
        for name in sorted(digests):
            print(f"PASS: {name}  {digests[name]}", flush=True)
        coverage = json.loads((first / "metadata-coverage.json").read_bytes())
        print(f'Coverage: {coverage["records"]} records; {coverage["profiles"]} profiles; '
              f'{coverage["official_url"]["present"]} official links; '
              f'{coverage["package_mapping"]["present"]} candidate mappings')
    print("Independent builds and manifests: byte-for-byte PASS")
    print("Temporary output removed; no upload, installation, or publication.")
    print("RESULT: LIBERTYLABS_UNIFIED_CI_VERIFIED", flush=True)


def main():
    try:
        check()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print("CI FAILED:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
