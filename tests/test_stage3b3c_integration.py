"""Stage 3B.3C evidence replay and preserved deployment invariants."""
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from catalog_review import apply_proposal, reject_duplicate_keys
from catalog_tool import PRIVACY_ENUMS, plan, validate
from build_library_site import json_bytes, reports

BASE = "6159f49f31d8ba56057cd6e9c1614be08bd06815fac2a91dad7bce0deda1515e"
PROFILES = "854d70c9b7ea975e27bd23df858beb6b50487fb99169b4c23ab6a4a588cef683"
PREVIEW = "02beb64d387c66a85c0f18c636fb34b140be1ce765c60233e5cc24a1537c45b8"
BATCH05 = "9f48566032d60b84a271f7ccfbfb1617d2be70304aff629851c27d83094f3745"
BATCH06 = "e5463bec90d67fef52782ee75b33ed9990f93b188f76abaadc4b5b826637c332"
CANDIDATE = "eb8e1f39343daf0284e643258ed8875374188341b9920e1c199fbd5260577174"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

class Stage3B3CIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT / "development/baselines/STAGE2D2-master.json").read_bytes()
        cls.profile_raw = (ROOT / "profiles/candidate-profiles.json").read_bytes()
        cls.current_raw = (ROOT / "catalog/master.json").read_bytes()
        cls.b5_raw = (ROOT / "development/STAGE3B3C-BATCH05.json").read_bytes()
        cls.b6_raw = (ROOT / "development/STAGE3B3C-BATCH06.json").read_bytes()
        cls.base, cls.profiles, cls.current, cls.b5, cls.b6 = [
            json.loads(raw, object_pairs_hook=reject_duplicate_keys)
            for raw in (cls.raw, cls.profile_raw, cls.current_raw, cls.b5_raw, cls.b6_raw)
        ]
        cls.before = validate(cls.base, cls.profiles)
        cls.after = validate(cls.current, cls.profiles)

    def replay(self):
        pieces = []
        diffs = []
        for prop in (self.b5, self.b6):
            piece, diff = apply_proposal(prop, self.base, self.profiles, self.raw, self.profile_raw)
            pieces.append({e["id"]: e for e in piece["entries"] if e["id"] in {p["id"] for p in prop["entries"]}})
            diffs.append(diff)
        self.assertFalse(set(pieces[0]) & set(pieces[1]))
        changes = {**pieces[0], **pieces[1]}
        merged = copy.deepcopy(self.base)
        merged["entries"] = [changes.get(e["id"], e) for e in merged["entries"]]
        return merged, [*diffs[0], *diffs[1]]

    def test_frozen_historical_inputs(self):
        self.assertEqual(sha(self.raw), BASE)
        self.assertEqual(sha(self.profile_raw), PROFILES)
        self.assertEqual(sha((ROOT / "preview/index.html").read_bytes()), PREVIEW)

    def test_sealed_independent_proposals(self):
        self.assertEqual(sha(self.b5_raw), BATCH05)
        self.assertEqual(sha(self.b6_raw), BATCH06)
        self.assertEqual([len(p["entries"]) for p in (self.b5, self.b6)], [49, 11])
        self.assertEqual([sum(len(e["changes"]) for e in p["entries"]) for p in (self.b5, self.b6)], [179, 75])
        a, b = [{e["id"] for e in p["entries"]} for p in (self.b5, self.b6)]
        self.assertFalse(a & b)
        self.assertEqual(a | b, {e["id"] for e in self.base["entries"] if e["packages"]})

    def test_exact_replay_and_bytes(self):
        merged, diff = self.replay()
        self.assertEqual(len(diff), 254)
        self.assertEqual(len({(d["id"],d["field"]) for d in diff}), 254)
        self.assertEqual(json_bytes(merged), self.current_raw)
        self.assertEqual(sha(self.current_raw), CANDIDATE)

    def test_identity_order_and_protected_fields(self):
        self.assertEqual(list(self.before), list(self.after))
        self.assertEqual(len(self.after), 301)
        for ident, old in self.before.items():
            new = self.after[ident]
            for key in old:
                if key not in ("privacy", "official_url"):
                    self.assertEqual(old[key], new[key], (ident, key))

    def test_manual_records_byte_equivalent(self):
        manual = [ident for ident, e in self.before.items() if not e["packages"]]
        self.assertEqual(len(manual), 241)
        for ident in manual:
            self.assertEqual(json_bytes(self.before[ident]), json_bytes(self.after[ident]), ident)

    def test_preexisting_known_values_preserved(self):
        for ident, old in self.before.items():
            new = self.after[ident]
            if old["official_url"] is not None:
                self.assertEqual(new["official_url"], old["official_url"], ident)
            for field in PRIVACY_ENUMS:
                if old["privacy"][field] != "unknown":
                    self.assertEqual(new["privacy"][field], old["privacy"][field], (ident, field))

    def test_evidence_and_review_dates_exact(self):
        for prop in (self.b5, self.b6):
            for item in prop["entries"]:
                old = self.before[item["id"]]
                new = self.after[item["id"]]
                expected = list(old["privacy"]["evidence"])
                for field, change in sorted(item["changes"].items()):
                    expected.extend(change["evidence"])
                    actual = new["official_url"] if field == "official_url" else new["privacy"][field.split(".", 1)[1]]
                    self.assertEqual(actual, change["to"], (item["id"], field))
                self.assertEqual(new["privacy"]["evidence"], list(dict.fromkeys(expected)), item["id"])
                self.assertEqual(new["privacy"]["reviewed_on"], prop["reviewed_on"])

    def test_deployment_plan_output_unchanged(self):
        self.assertEqual(len(self.profiles["profiles"]), 9)
        groups = {}
        for name, profile in self.profiles["profiles"].items():
            groups.setdefault(profile["manager"], []).append(name)
            self.assertEqual(plan(self.base, self.profiles, [name]), plan(self.current, self.profiles, [name]))
        for names in groups.values():
            self.assertEqual(plan(self.base, self.profiles, names), plan(self.current, self.profiles, names))

    def test_coverage_and_candidate_status(self):
        coverage, _, _ = reports(self.current, self.profiles, self.current_raw, self.profile_raw)
        self.assertEqual((coverage["records"], coverage["profiles"], coverage["official_url"]["present"], coverage["package_mapping"]["present"], coverage["evidence_recorded"]), (301, 9, 120, 60, 91))
        self.assertEqual({k: v["known"] for k, v in coverage["privacy"].items()},
                         {"license":80,"pricing":58,"account":37,"internet":34,"offline":31,"telemetry":10,"self_hosting":5,"maintenance":9})
        for e in self.current["entries"]:
            self.assertEqual(e["review_status"], "candidate")
            if e["packages"]:
                self.assertTrue(e["official_url"] and e["privacy"]["evidence"], e["id"])

    def test_stale_review_date_still_rejected(self):
        e = next(e for e in self.current["entries"] if e["privacy"]["reviewed_on"] == "2026-12-27" and e["privacy"]["telemetry"] == "unknown")
        prop = {"schema_version":1,"catalog_sha256":sha(self.current_raw),"profiles_sha256":sha(self.profile_raw),
                "reviewed_on":"2026-12-26","entries":[{"id":e["id"],"changes":{"privacy.telemetry":{
                    "from":"unknown","to":"optional","evidence":["https://example.com/"],"rationale":"Synthetic unit test evidence only."}}}]}
        with self.assertRaisesRegex(ValueError, "Review date precedes existing record review"):
            apply_proposal(prop, self.current, self.profiles, self.current_raw, self.profile_raw)

if __name__ == "__main__":
    unittest.main()
