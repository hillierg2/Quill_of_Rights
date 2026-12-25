import hashlib
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from quill_of_rights import (  # noqa: E402
    normalize_text, fingerprint_exchange, leaf_string,
    merkle_root, merkle_proof, verify_proof,
)
from quill_of_rights.hashing import hash_text  # noqa: E402
from quill_of_rights.cli import main  # noqa: E402


class GoldenVectors(unittest.TestCase):
    """Anyone can check these with any SHA-256 calculator."""

    def test_empty(self):
        self.assertEqual(hash_text(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")

    def test_hello(self):
        self.assertEqual(hash_text("Hello"), "185f8db32271fe25f561a6fc938b2e264306ec304eda518007d1764826381969")

    def test_one_period_changes_everything(self):
        self.assertNotEqual(hash_text("Hello"), hash_text("Hello."))

    def test_accent_typed_two_ways_is_the_same(self):
        self.assertEqual(hash_text("Cafe\u0301"), hash_text("Caf\u00e9"))

    def test_windows_and_mac_line_endings_match(self):
        self.assertEqual(hash_text("line1\r\nline2"), hash_text("line1\nline2"))

    def test_bom_removed(self):
        self.assertEqual(hash_text("\ufeffHello"), hash_text("Hello"))

    def test_lone_cr_refused(self):
        with self.assertRaises(ValueError):
            normalize_text("a\rb")


class Exchange(unittest.TestCase):
    def test_three_fingerprints(self):
        fp = fingerprint_exchange("Hi", "Hello")
        self.assertEqual(fp["in"], hashlib.sha256(b"Hi").hexdigest())
        self.assertEqual(fp["out"], hashlib.sha256(b"Hello").hexdigest())
        self.assertEqual(fp["full"], hashlib.sha256(b"Hi\nHello").hexdigest())

    def test_leaf_format(self):
        fp = fingerprint_exchange("Hi", "Hello")
        leaf = leaf_string("2026-12-22", 1, fp)
        self.assertTrue(leaf.startswith("ver=MH1.1|date=2026-12-22|seq=000001|alg=sha256|in="))


class Tree(unittest.TestCase):
    def leaves(self, n):
        return [leaf_string("2026-12-22", i + 1, fingerprint_exchange(f"q{i}", f"a{i}")) for i in range(n)]

    def test_single_leaf_root_is_its_hash(self):
        lv = self.leaves(1)
        self.assertEqual(merkle_root(lv), hashlib.sha256(lv[0].encode()).hexdigest())

    def test_two_leaves(self):
        lv = self.leaves(2)
        a = hashlib.sha256(lv[0].encode()).digest()
        b = hashlib.sha256(lv[1].encode()).digest()
        self.assertEqual(merkle_root(lv), hashlib.sha256(a + b).hexdigest())

    def test_every_proof_verifies_for_many_sizes(self):
        for n in range(1, 18):
            lv = self.leaves(n)
            root = merkle_root(lv)
            for i in range(n):
                self.assertTrue(verify_proof(lv[i], merkle_proof(lv, i), root), (n, i))

    def test_changed_leaf_fails(self):
        lv = self.leaves(5)
        root = merkle_root(lv)
        proof = merkle_proof(lv, 2)
        self.assertFalse(verify_proof(lv[2].replace("seq=000003", "seq=000004"), proof, root))

    def test_order_matters(self):
        lv = self.leaves(4)
        self.assertNotEqual(merkle_root(lv), merkle_root(list(reversed(lv))))


class CommandLine(unittest.TestCase):
    def test_day_then_verify(self):
        here = os.path.dirname(__file__)
        sample = os.path.join(here, "..", "examples", "sample-day.jsonl")
        with tempfile.TemporaryDirectory() as out:
            self.assertEqual(main(["day", sample, "2026-12-22", out]), 0)
            proof = os.path.join(out, "proofs", "turn_000002.json")
            self.assertEqual(main(["verify", proof]), 0)
            with open(proof) as f:
                p = json.load(f)
            p["leaf"] = p["leaf"].replace("seq=000002", "seq=000009")
            bad = os.path.join(out, "bad.json")
            with open(bad, "w") as f:
                json.dump(p, f)
            self.assertEqual(main(["verify", bad]), 2)


if __name__ == "__main__":
    unittest.main()
