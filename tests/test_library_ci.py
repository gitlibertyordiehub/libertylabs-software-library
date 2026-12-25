import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_library_site import build_bytes, write_site
from check_library_ci import MANIFEST, compare_builds, digest_set


class LibraryCiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.artifacts = build_bytes()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.first, self.second = root / "first", root / "second"
        write_site(self.first, self.artifacts)
        write_site(self.second, self.artifacts)

    def test_identical_builds(self):
        self.assertEqual(len(compare_builds(self.first, self.second)), 8)

    def test_tampered_content(self):
        (self.first / "index.html").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Manifest digest mismatch"):
            digest_set(self.first)

    def test_extra_and_missing_artifacts(self):
        extra = self.first / "extra.txt"
        extra.write_bytes(b"unexpected")
        with self.assertRaisesRegex(ValueError, "artifact"):
            digest_set(self.first)
        extra.unlink()
        (self.first / "catalog.json").unlink()
        with self.assertRaisesRegex(ValueError, "artifact"):
            digest_set(self.first)

    def test_duplicate_manifest_entry(self):
        path = self.first / MANIFEST
        original = path.read_bytes()
        path.write_bytes(original + original.splitlines(keepends=True)[0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            digest_set(self.first)

    def test_unsafe_manifest_path(self):
        path = self.first / MANIFEST
        path.write_bytes(path.read_bytes() + b"0" * 64 + b"  ../outside\n")
        with self.assertRaisesRegex(ValueError, "format or path"):
            digest_set(self.first)

    def test_different_valid_builds(self):
        path = self.second / "index.html"
        original, changed = path.read_bytes(), b"changed"
        path.write_bytes(changed)
        manifest = self.second / MANIFEST
        before = hashlib.sha256(original).hexdigest().encode()
        after = hashlib.sha256(changed).hexdigest().encode()
        manifest.write_bytes(manifest.read_bytes().replace(before, after))
        digest_set(self.second)
        with self.assertRaisesRegex(ValueError, "Independent builds differ"):
            compare_builds(self.first, self.second)


if __name__ == "__main__":
    unittest.main()
