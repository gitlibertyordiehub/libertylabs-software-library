"""Release snapshot contract: deterministic artifacts, unchanged legacy mirror, UI navigation."""
import csv
import hashlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from build_public_library import public_bytes, ARTIFACTS, VERSION, check_site, write_site
from build_library_site import build_bytes, sha

class PublicLibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files=public_bytes(ROOT)
        cls.review=build_bytes(ROOT)
        cls.coverage=json.loads(cls.files["metadata-coverage.json"])

    def test_public_build_reproducible(self):
        self.assertEqual(set(self.files),set(ARTIFACTS))
        self.assertEqual(self.files,public_bytes(ROOT))

    def test_tracked_release_bytes(self):
        check_site(ROOT/"docs/library",self.files)

    def test_source_and_data_exports_unchanged(self):
        for name in ("catalog.json","catalog.csv","profiles.json","review-backlog.csv"):
            self.assertEqual(self.files[name],self.review[name])
        self.assertEqual(self.files["catalog.json"],(ROOT/"catalog/master.json").read_bytes())
        self.assertEqual(self.files["profiles.json"],(ROOT/"profiles/candidate-profiles.json").read_bytes())

    def test_coverage_and_candidate_semantics(self):
        old=json.loads(self.review["metadata-coverage.json"])
        new=dict(self.coverage)
        self.assertEqual(new.pop("release_version"),VERSION)
        self.assertEqual(new.pop("stage"),"release-snapshot")
        old.pop("stage")
        self.assertEqual(new,old)
        self.assertEqual((new["records"],new["profiles"],new["official_url"]["present"],new["package_mapping"]["present"],new["evidence_recorded"]),(301,9,120,60,91))
        for entry in json.loads(self.files["catalog.json"])["entries"]:
            self.assertEqual(entry["review_status"],"candidate")

    def test_manifest_covers_exact_artifacts(self):
        manifest={name:digest for digest,name in (line.split("  ",1) for line in self.files["SHA256SUMS.txt"].decode("ascii").splitlines())}
        self.assertEqual(manifest,{k:sha(v) for k,v in self.files.items() if k!="SHA256SUMS.txt"})

    def test_navigation_and_offline_payload(self):
        page=self.files["index.html"].decode("utf-8")
        for path in ("../index.html","../catalog.html",*(name for name in ARTIFACTS if name!="index.html")):
            self.assertIn(f'href="{path}"',page)
        self.assertIn("No automatic installation",page)
        self.assertIn("connect-src 'none'",page)
        self.assertNotIn("not a released website",page)
        self.assertNotRegex(page,r'<(?:script|link|img)[^>]+(?:src|href)="https?://')
        payload=re.search(r'<script type="application/json" id="data">(.*?)</script>',page,re.S)
        self.assertEqual(json.loads(payload.group(1)),{"entries":json.loads(self.files["catalog.json"])["entries"],"profiles":json.loads(self.files["profiles.json"])["profiles"]})

    def test_existing_landing_and_readme_link(self):
        page=(ROOT/"docs/index.html").read_text(encoding="utf-8")
        self.assertEqual(page.count('href="library/index.html"'),1)
        readme=(ROOT/"README.md").read_text(encoding="utf-8")
        self.assertIn("[Unified catalog source and exports](docs/library/)",readme)
        self.assertIn("[v1.1.0 release notes](docs/library/RELEASE-NOTES.md)",readme)

    def test_legacy_integrity_preserved(self):
        folder=ROOT/"modules/cybersecurity"
        self.assertEqual((ROOT/"docs/catalog.html").read_bytes(),(folder/"index.html").read_bytes())
        self.assertTrue((ROOT/"docs/.nojekyll").is_file())
        expected={"CATALOG.md","Install-CyberProfile.ps1","README.md","RECOVERY.md","catalog.csv","catalog.json","index.html","profiles.json"}
        found=set()
        for row in (folder/"SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
            if not row.strip():
                continue
            match=re.fullmatch(r"([0-9a-fA-F]{64})  (.+)",row)
            self.assertIsNotNone(match)
            digest,name=match.groups()
            self.assertIn(name,expected)
            self.assertNotIn(name,found)
            self.assertEqual(sha((folder/name).read_bytes()),digest.lower())
            found.add(name)
        self.assertEqual(found,expected)

    def test_release_notes_do_not_promise_installation(self):
        note=self.files["RELEASE-NOTES.md"].decode("utf-8")
        for text in ("301 catalog resources","9 candidate deployment profiles","120 recorded official-source links",
                     "60 candidate package mappings","241 manual-reference resources","254 approved metadata field proposals",
                     "No unified Windows or Linux installation engine"):
            self.assertIn(text,note)

    def test_tamper_and_overwrite_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/"public"
            write_site(dest,self.files)
            check_site(dest,self.files)
            with self.assertRaises(FileExistsError):
                write_site(dest,self.files)
            (dest/"catalog.json").write_bytes(b"tampered")
            with self.assertRaises(ValueError):
                check_site(dest,self.files)

if __name__=="__main__":
    unittest.main()
