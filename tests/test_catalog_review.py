import copy
import csv
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from catalog_review import (
    ALLOWED_FIELDS, apply_proposal, empty_queue_artifacts, inputs, preview_artifacts,
    public_https, reject_duplicate_keys, research_queue, sha, template,
)

# Reserved example domain used exclusively as synthetic test evidence. No
# network request is made, and this URL is never in an actual research batch.
EXAMPLE = "https://example.com/official"


class CatalogReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.profiles, cls.raw, cls.profile_raw = inputs()
        cls.entry = next(e for e in cls.data["entries"] if e["official_url"] is None
                         and e["privacy"]["license"] == "unknown")
        cls.known = next(e for e in cls.data["entries"] if e["privacy"]["license"] != "unknown")
        cls.queue = research_queue(cls.data, cls.profiles)

    def proposal(self, ident=None, field="official_url", old=None, new=EXAMPLE):
        return {"schema_version": 1, "catalog_sha256": sha(self.raw),
                "profiles_sha256": sha(self.profile_raw), "reviewed_on": "2026-12-25",
                "entries": [{"id": ident or self.entry["id"], "changes": {field: {
                    "from": old, "to": new, "evidence": [EXAMPLE],
                    "rationale": "Synthetic unit test evidence only."}}}]}

    def apply(self, p):
        return apply_proposal(p, self.data, self.profiles, self.raw, self.profile_raw)

    def test_queue_and_priority(self):
        ids = [e["id"] for e in self.queue]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual([x["priority"] for x in self.queue],
                         sorted(x["priority"] for x in self.queue))
        for e in self.queue:
            self.assertTrue(e["unknown_fields"])
            self.assertTrue(set(e["unknown_fields"]) <= ALLOWED_FIELDS)
            if e["profiles"]:
                self.assertEqual(e["priority"], "P1-profile")

    def test_empty_template_never_invents_claims(self):
        artifacts = empty_queue_artifacts(self.data, self.profiles, self.raw, self.profile_raw)
        doc = json.loads(artifacts["proposal-template.json"])
        self.assertIsNone(doc["reviewed_on"])
        self.assertTrue(all(not row["changes"] for row in doc["entries"]))
        self.assertEqual(len(doc["entries"]), 10)
        with self.assertRaises(ValueError):
            self.apply(doc)

    def test_fill_missing_url(self):
        p = self.proposal()
        candidate, diff = self.apply(p)
        self.assertEqual(len(diff), 1)
        self.assertIsNone(self.entry["official_url"])
        self.assertEqual(next(e for e in candidate["entries"] if e["id"] == self.entry["id"])["official_url"], EXAMPLE)
        self.assertEqual([e["id"] for e in candidate["entries"]], [e["id"] for e in self.data["entries"]])
        self.assertEqual([e["packages"] for e in candidate["entries"]], [e["packages"] for e in self.data["entries"]])

    def test_fill_unknown_privacy(self):
        candidate, diff = self.apply(self.proposal(field="privacy.license", old="unknown", new="open-source"))
        new = next(e for e in candidate["entries"] if e["id"] == self.entry["id"])
        self.assertEqual(new["privacy"]["license"], "open-source")
        self.assertIn(EXAMPLE, new["privacy"]["evidence"])
        self.assertEqual(new["privacy"]["reviewed_on"], "2026-12-25")
        self.assertEqual(self.entry["privacy"]["license"], "unknown")
        self.assertEqual(diff[0]["field"], "privacy.license")

    def test_stale_catalog_and_profiles(self):
        for key in ("catalog_sha256", "profiles_sha256"):
            p = self.proposal()
            p[key] = "0" * 64
            with self.assertRaisesRegex(ValueError, "stale"):
                self.apply(p)

    def test_known_metadata_cannot_be_changed(self):
        p = self.proposal(self.known["id"], "privacy.license", self.known["privacy"]["license"], "proprietary")
        p["reviewed_on"] = max(p["reviewed_on"], self.known["privacy"]["reviewed_on"])
        with self.assertRaisesRegex(ValueError, "unknown"):
            self.apply(p)

    def test_identity_and_package_changes_not_allowed(self):
        for field in ("name", "id", "packages", "categories", "notes"):
            with self.assertRaises(ValueError):
                self.apply(self.proposal(field=field))

    def test_missing_or_malformed_evidence(self):
        for invalid in ([], ["http://example.com/"], ["https://127.0.0.1/a"],
                        ["https://user:pw@example.com/a"], ["https://host.local/a"],
                        ["https://example.com/a?tracking=1"], ["https://example.com/a#private"]):
            p = self.proposal()
            p["entries"][0]["changes"]["official_url"]["evidence"] = invalid
            with self.assertRaises(ValueError):
                self.apply(p)

    def test_source_url_must_be_cited(self):
        p = self.proposal()
        p["entries"][0]["changes"]["official_url"]["evidence"] = ["https://example.org/a"]
        with self.assertRaisesRegex(ValueError, "included as evidence"):
            self.apply(p)

    def test_duplicate_records_and_json_keys(self):
        p = self.proposal()
        p["entries"].append(copy.deepcopy(p["entries"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.apply(p)
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            json.loads('{"id":"one","id":"two"}', object_pairs_hook=reject_duplicate_keys)

    def test_explicit_valid_date_and_reason(self):
        for invalid in (None, "not-a-date", "2026-02-30"):
            p = self.proposal()
            p["reviewed_on"] = invalid
            with self.assertRaises(ValueError):
                self.apply(p)
        p = self.proposal()
        p["entries"][0]["changes"]["official_url"]["rationale"] = "x"
        with self.assertRaisesRegex(ValueError, "rationale"):
            self.apply(p)

    def test_proposal_preview_preserves_source_and_manifest(self):
        p = self.proposal()
        result = preview_artifacts(p, self.data, self.profiles, self.raw, self.profile_raw)
        self.assertEqual(result, preview_artifacts(p, self.data, self.profiles, self.raw, self.profile_raw))
        self.assertEqual(result["profiles.json"], self.profile_raw)
        self.assertIn(b"Unapproved metadata proposal", result["index.html"])
        self.assertEqual(json.loads(result["proposal-review.json"])["status"], "local-proposal-not-approved")
        self.assertEqual(len(list(csv.DictReader(io.StringIO(result["field-diff.csv"].decode())))), 1)
        declared = {v.split("  ")[1]: v.split("  ")[0] for v in result["SHA256SUMS.txt"].decode().splitlines()}
        self.assertEqual(declared, {name: sha(data) for name, data in result.items() if name != "SHA256SUMS.txt"})
        self.assertEqual((ROOT / "catalog/master.json").read_bytes(), self.raw)

    def test_no_package_manager_or_external_fetch(self):
        self.assertEqual(public_https(EXAMPLE), EXAMPLE)
        with self.assertRaises(ValueError):
            self.apply(self.proposal(field="privacy.license", old="unknown", new="guaranteed-safe"))


if __name__ == "__main__":
    unittest.main()
