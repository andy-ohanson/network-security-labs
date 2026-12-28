"""Exercise file changes in a fresh temporary directory for each test."""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import file_integrity as integrity


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        for name, data in integrity.SAMPLES.items():
            (self.directory / name).write_bytes(data)
        self.baseline = integrity.REFERENCE.copy()
        self.clean = dict.fromkeys(self.baseline, "unchanged")

    def verify(self):
        return integrity.verify(self.directory, self.baseline)

    def test_clean_inventory_matches_report(self):
        self.assertEqual(integrity.inventory(self.directory), self.baseline)
        self.assertEqual(self.verify(), self.clean)

    def test_same_size_edit(self):
        (self.directory / "employee.txt").write_bytes(b"Employee DatabasE\n")
        self.assertEqual(self.verify(), {**self.clean, "employee.txt": "modified"})

    def test_missing_file(self):
        (self.directory / "policy.txt").unlink()
        self.assertEqual(self.verify(), {**self.clean, "policy.txt": "missing"})

    def test_untracked_copy_with_identical_content(self):
        (self.directory / "copy.txt").write_bytes(integrity.SAMPLES["employee.txt"])
        self.assertEqual(self.verify(), {**self.clean, "copy.txt": "untracked"})

    def test_restoration_preserves_other_findings(self):
        server = self.directory / "server.conf"
        server.write_bytes(b"changed")
        (self.directory / "policy.txt").unlink()
        (self.directory / "extra.txt").touch()
        expected = {**self.clean, "policy.txt": "missing", "extra.txt": "untracked"}
        self.assertEqual(self.verify(), {**expected, "server.conf": "modified"})
        server.write_bytes(integrity.SAMPLES["server.conf"])
        self.assertEqual(self.verify(), expected)

    def test_uppercase_digest(self):
        self.baseline["server.conf"] = self.baseline["server.conf"].upper()
        self.assertEqual(self.verify(), self.clean)

    def test_malformed_baselines(self):
        digest = "a" * 64
        invalid = [
            None, {}, ["entry"], {"": digest}, {"..": digest}, {"../file": digest},
            {"dir\\file": digest}, {"C:file": digest}, {"file": None},
            {"file": "a" * 63}, {"file": "g" * 64}, {"file": digest + "\n"},
        ]
        for baseline in invalid:
            with self.subTest(baseline=baseline), self.assertRaises(ValueError):
                integrity.verify(self.directory, baseline)

    def test_directory_rejected(self):
        (self.directory / "nested").mkdir()
        with self.assertRaisesRegex(ValueError, "Unsupported entry"):
            self.verify()

    def test_read_error_propagates(self):
        with patch.object(Path, "open", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                self.verify()

    def test_demo_verifies_all_stages(self):
        with redirect_stdout(io.StringIO()) as output:
            integrity.main()
        self.assertIn("4/4 reference hashes matched", output.getvalue())
        self.assertIn("backdoor.txt: untracked", output.getvalue())
        self.assertIn("All integrity checks passed", output.getvalue())

    def test_demo_rejects_wrong_reference(self):
        with patch.dict(integrity.REFERENCE, {"server.conf": "0" * 64}):
            with self.assertRaisesRegex(SystemExit, "Baseline differs"):
                integrity.main()
