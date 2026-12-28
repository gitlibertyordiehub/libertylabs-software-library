import csv
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_library_site import (
    ARTIFACTS, FIELDS, build_bytes, check_site, csv_cell, render,
    sha, write_site,
)


class SiteBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = build_bytes()
        cls.catalog = json.loads(cls.files["catalog.json"])
        cls.profiles = json.loads(cls.files["profiles.json"])
        cls.coverage = json.loads(cls.files["metadata-coverage.json"])

    def test_exact_artifacts_and_determinism(self):
        self.assertEqual(set(self.files), set(ARTIFACTS))
        self.assertEqual(self.files, build_bytes())

    def test_source_exports_exact(self):
        self.assertEqual(self.files["catalog.json"], (ROOT / "catalog/master.json").read_bytes())
        self.assertEqual(self.files["profiles.json"], (ROOT / "profiles/candidate-profiles.json").read_bytes())

    def test_catalog_csv_complete_and_ordered(self):
        rows = list(csv.DictReader(io.StringIO(self.files["catalog.csv"].decode("utf-8"))))
        self.assertEqual([r["id"] for r in rows], [e["id"] for e in self.catalog["entries"]])
        for row, entry in zip(rows, self.catalog["entries"]):
            self.assertEqual(json.loads(row["packages_json"]), entry["packages"])
            self.assertEqual(json.loads(row["aliases_json"]), entry["aliases"])
            self.assertEqual(row["official_url"], entry["official_url"] or "")
            for field in FIELDS:
                self.assertEqual(row[field], entry["privacy"][field])

    def test_formula_like_cells(self):
        for value in ("=cmd()", "+1", "-1", "@SUM()", "  =1", "\ttext", "\rtext", "\ntext"):
            self.assertTrue(csv_cell(value).startswith("'"))
        self.assertEqual(csv_cell("Safe software"), "Safe software")
        self.assertEqual(csv_cell(None), "")

    def test_coverage_matches_source(self):
        entries = self.catalog["entries"]
        total = len(entries)
        c = self.coverage
        self.assertEqual(c["records"], total)
        self.assertEqual(c["profiles"], len(self.profiles["profiles"]))
        self.assertEqual(c["official_url"]["present"], sum(bool(e["official_url"]) for e in entries))
        self.assertEqual(c["package_mapping"]["present"], sum(bool(e["packages"]) for e in entries))
        for field in FIELDS:
            known = sum(e["privacy"][field] != "unknown" for e in entries)
            self.assertEqual(c["privacy"][field], {"known": known, "unknown": total-known})
        self.assertEqual(c["catalog_sha256"], sha(self.files["catalog.json"]))
        self.assertEqual(c["profiles_sha256"], sha(self.files["profiles.json"]))

    def test_review_backlog_matches_unknowns(self):
        rows = list(csv.DictReader(io.StringIO(self.files["review-backlog.csv"].decode("utf-8"))))
        by_id = {row["id"]: row for row in rows}
        self.assertEqual(len(rows), len(by_id))
        for entry in self.catalog["entries"]:
            unknown = [k for k in FIELDS if entry["privacy"][k] == "unknown"]
            if unknown or not entry["official_url"]:
                row = by_id[entry["id"]]
                self.assertEqual(json.loads(row["unknown_privacy_fields_json"]), unknown)
                self.assertEqual(int(row["unknown_privacy_field_count"]), len(unknown))
            else:
                self.assertNotIn(entry["id"], by_id)

    def test_manifest(self):
        expected = {name: sha(data) for name, data in self.files.items() if name != "SHA256SUMS.txt"}
        rows = [line.split("  ", 1) for line in self.files["SHA256SUMS.txt"].decode().splitlines()]
        self.assertEqual(len(rows), len(expected))
        self.assertEqual({name: digest for digest, name in rows}, expected)

    def test_html_payload_and_export_links(self):
        page = self.files["index.html"].decode("utf-8")
        payload = re.search(r'<script type="application/json" id="data">(.*?)</script>', page, re.S)
        self.assertIsNotNone(payload)
        self.assertEqual(json.loads(payload.group(1)),
                         {"entries": self.catalog["entries"], "profiles": self.profiles["profiles"]})
        for name in ARTIFACTS:
            if name != "index.html":
                self.assertIn(f'href="{name}" download', page)
        self.assertIn("connect-src 'none'", page)
        self.assertIn("No automatic installation", page)
        self.assertIn('id="platform"', page)
        self.assertIn('id="source"', page)
        self.assertIn('id="mapping"', page)
        self.assertNotRegex(page, r'<(?:script|link|img)[^>]+(?:src|href)="https?://')

    def test_inline_payload_escape(self):
        data = json.loads(self.files["catalog.json"])
        data["entries"][0]["notes"] = '</script><script>alert("test")</script>&'
        page = render(data, self.profiles, self.coverage).decode("utf-8")
        self.assertNotIn('</script><script>alert("test")', page)
        payload = re.search(r'<script type="application/json" id="data">(.*?)</script>', page, re.S)
        self.assertEqual(json.loads(payload.group(1))["entries"][0]["notes"], data["entries"][0]["notes"])

    def test_create_new_check_and_refuse_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            dest = Path(directory) / "site"
            write_site(dest, self.files)
            check_site(dest, self.files)
            with self.assertRaises(FileExistsError):
                write_site(dest, self.files)
            check_site(dest, self.files)

    def test_detect_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            dest = Path(directory) / "site"
            write_site(dest, self.files)
            (dest / "index.html").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                check_site(dest, self.files)

    def test_detect_extra_and_missing_files(self):
        with tempfile.TemporaryDirectory() as directory:
            dest = Path(directory) / "site"
            write_site(dest, self.files)
            (dest / "extra.txt").write_bytes(b"extra")
            with self.assertRaises(ValueError):
                check_site(dest, self.files)
            (dest / "extra.txt").unlink()
            (dest / "profiles.json").unlink()
            with self.assertRaises(ValueError):
                check_site(dest, self.files)


if __name__ == "__main__":
    unittest.main()
