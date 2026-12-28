"""Check the portfolio calculations against independent reference values."""

import hashlib
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from scripts import hash_experiments as hashes


class HashTests(unittest.TestCase):
    def test_all_algorithms_and_repeatability(self):
        with redirect_stdout(io.StringIO()) as output:
            hashes.main()
        for name, bits in {"md5": 128, "sha1": 160, "sha256": 256, "sha512": 512}.items():
            with self.subTest(algorithm=name):
                self.assertIn(f"{name} ({bits} bits): {hashes.EXPECTED[name]}", output.getvalue())
        self.assertIn("3/3 identical runs", output.getvalue())

    def test_sha256_known_vector(self):
        expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        self.assertEqual([hashes.sha256(b"abc") for _ in range(3)], [expected] * 3)

    def test_avalanche_distances(self):
        cases = [
            (hashes.DOCUMENT, hashes.DOCUMENT.replace(b".", b"@"), 126),
            (b"hello\n", b"Hello\n", 122),
            (b"hello\n", b"hello \n", 138),
        ]
        for before, after, expected in cases:
            with self.subTest(edited=after), redirect_stdout(io.StringIO()):
                digest = hashlib.sha256(after).hexdigest()
                self.assertEqual(hashes.compare("edit", before, after, digest), expected)

    def test_wrong_reference_fails(self):
        with patch.dict(hashes.EXPECTED, md5="0" * 32):
            with self.assertRaisesRegex(SystemExit, "md5 differs"):
                hashes.main()

    def test_unchanged_input_is_not_an_edit(self):
        with self.assertRaisesRegex(SystemExit, "Unexpected digest"):
            hashes.compare("edit", b"same", b"same", hashes.sha256(b"same"))
