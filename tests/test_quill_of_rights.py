import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from quill_of_rights.hashing import (  # noqa: E402
    hash_text, normalize_text, compute_turn_hashes, complete_record_hash, day_hash,
)
from quill_of_rights.merkle import (  # noqa: E402
    build_merkle_root, generate_merkle_proof, verify_merkle_proof,
)
from quill_of_rights.cli import main  # noqa: E402

SAMPLE = os.path.join(HERE, "..", "examples", "sample_turns.jsonl")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def leaves(n):
    return [compute_turn_hashes(f"q{i}", f"a{i}", "2026-12-22T08:00:00Z")["main_hash"] for i in range(n)]


class GoldenVectors(unittest.TestCase):
    def test_seven_specification_vectors(self):
        with open(os.path.join(HERE, "data", "golden_vectors.json"), encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(len(data["vectors"]), 7)
        for v in data["vectors"]:
            self.assertEqual(hash_text(v["input"]), v["expected"], v["id"])

    def test_byte_policy(self):
        self.assertEqual(hash_text("Cafe\u0301"), hash_text("Caf\u00e9"))
        self.assertEqual(hash_text("\ufeffHello"), hash_text("Hello"))
        self.assertEqual(normalize_text("a\r\nb\rc"), b"a\nb\nc")
        self.assertEqual(normalize_text("  two  spaces "), b"  two  spaces ")


class TurnHashes(unittest.TestCase):
    def test_main_hash_follows_the_main_block(self):
        t = compute_turn_hashes("Hi", "Hello", "2025-09-30T17:36:00Z")
        self.assertEqual(t["input_hash"], sha(b"Hi"))
        self.assertEqual(t["output_hash"], sha(b"Hello"))
        self.assertEqual(t["main_hash"], sha(b"Output:\nHello\n\nInput:\nHi\n\nTimestamp:\n2025-09-30T17:36:00Z"))

    def test_timestamp_changes_main_hash(self):
        a = compute_turn_hashes("Hi", "Hello", "2025-09-30T17:36:00Z")["main_hash"]
        b = compute_turn_hashes("Hi", "Hello", "2025-09-30T17:36:01Z")["main_hash"]
        self.assertNotEqual(a, b)

    def test_bad_timestamp_refused(self):
        with self.assertRaises(ValueError):
            compute_turn_hashes("Hi", "Hello", "Sept 30 2025")


class Problem1Tree(unittest.TestCase):
    def test_leaf_and_join_markers(self):
        lv = leaves(2)
        a = hashlib.sha256(b"\x00" + bytes.fromhex(lv[0])).digest()
        b = hashlib.sha256(b"\x00" + bytes.fromhex(lv[1])).digest()
        self.assertEqual(build_merkle_root(lv), sha(b"\x01" + a + b))

    def test_single_leaf(self):
        lv = leaves(1)
        self.assertEqual(build_merkle_root(lv), sha(b"\x00" + bytes.fromhex(lv[0])))
        self.assertEqual(generate_merkle_proof(lv, 0), [])

    def test_odd_last_moves_up_unchanged(self):
        lv = leaves(3)
        n = [hashlib.sha256(b"\x00" + bytes.fromhex(x)).digest() for x in lv]
        left = hashlib.sha256(b"\x01" + n[0] + n[1]).digest()
        self.assertEqual(build_merkle_root(lv), sha(b"\x01" + left + n[2]))

    def test_repeating_the_last_exchange_gives_a_different_root(self):
        lv = leaves(3)
        self.assertNotEqual(build_merkle_root(lv), build_merkle_root(lv + [lv[-1]]))

    def test_empty_refused(self):
        with self.assertRaises(ValueError):
            build_merkle_root([])

    def test_every_proof_verifies_for_many_sizes(self):
        for size in range(1, 20):
            lv = leaves(size)
            root = build_merkle_root(lv)
            for i in range(size):
                self.assertTrue(verify_merkle_proof(lv[i], generate_merkle_proof(lv, i), root), (size, i))

    def test_order_matters(self):
        lv = leaves(4)
        self.assertNotEqual(build_merkle_root(lv), build_merkle_root(list(reversed(lv))))


class Problem2NightlyMethod(unittest.TestCase):
    def test_complete_record_formula(self):
        out, inp = "Paris.", "What is the capital of France?"
        rec = out + "\n\nOUTPUT: " + sha(out.encode()) + "\n\nINPUT: " + inp + "\n\nINPUT: " + sha(inp.encode())
        self.assertEqual(complete_record_hash(inp, out), sha(rec.encode()))

    def test_nightly_and_tree_methods_differ(self):
        t = compute_turn_hashes("Hi", "Hello", "2025-09-30T17:36:00Z")
        self.assertNotEqual(complete_record_hash("Hi", "Hello"), t["main_hash"])

    def test_day_hash_is_plain_sha256(self):
        self.assertEqual(day_hash("one whole day"), sha("one whole day".encode()))


class Problem3Verify(unittest.TestCase):
    def _day(self, out):
        self.assertEqual(main(["day", SAMPLE, "2026-12-01", out]), 0)
        with open(os.path.join(out, "root.txt")) as f:
            return f.read().strip()

    def test_real_exchange_passes_with_stamped_root(self):
        with tempfile.TemporaryDirectory() as out:
            root = self._day(out)
            proof = os.path.join(out, "proofs", "turn_000002.json")
            self.assertEqual(main(["verify", proof, "--root", root]), 0)
            self.assertEqual(main(["verify", proof, "--root", os.path.join(out, "root.txt")]), 0)

    def test_made_up_exchange_fails(self):
        with tempfile.TemporaryDirectory() as out:
            root = self._day(out)
            fake_leaf = compute_turn_hashes("I never said this", "Nor this", "2025-09-30T19:00:00Z")["main_hash"]
            fake_root = build_merkle_root([fake_leaf])
            fake = os.path.join(out, "fake.json")
            with open(fake, "w") as f:
                json.dump({"sequence": 3, "leaf_hash": fake_leaf, "merkle_root": fake_root,
                           "merkle_path": []}, f)
            self.assertEqual(main(["verify", fake, "--root", root]), 1)

    def test_root_is_required(self):
        with tempfile.TemporaryDirectory() as out:
            self._day(out)
            proof = os.path.join(out, "proofs", "turn_000001.json")
            self.assertEqual(main(["verify", proof]), 2)

    def test_changed_words_fail(self):
        with tempfile.TemporaryDirectory() as out:
            root = self._day(out)
            proof = os.path.join(out, "proofs", "turn_000002.json")
            i, o = os.path.join(out, "in.txt"), os.path.join(out, "out.txt")
            with open(i, "w") as f:
                f.write("How many days are in a week?")
            with open(o, "w") as f:
                f.write("There are seven days in a week.")
            args = ["verify", proof, "--root", root, "--input-file", i, "--output-file", o,
                    "--timestamp", "2026-12-01T15:05:00Z"]
            self.assertEqual(main(args), 0)
            with open(o, "w") as f:
                f.write("There are eight days in a week.")
            self.assertEqual(main(args), 1)


CODEX_DAY = [
    ("2026-12-01T15:00:00Z", "What colour do you get when you mix blue and yellow paint?", "You get green.",
     "422d569e22a9b74e0b6bdb86705548c1e8b9dc2681571a2373328df834630fa1"),
    ("2026-12-01T15:05:00Z", "How many days are in a week?", "There are seven days in a week.",
     "d274f708e3173aafb96bd7ba7e6bb059143a6a10cfb31ca94d4c70daebe930cb"),
    ("2026-12-01T15:10:00Z", "What is the opposite of hot?", "The opposite of hot is cold.",
     "a49eb037ce73084d6a6a84d86c937c8e1040371fec10271de129f1ef2a6a5f71"),
]
CODEX_ROOT = "2569ef0c806f7c10f80911597be2d53477aee61c9f4f6a56d1ea691b16b419b5"


class CodexSamples(unittest.TestCase):
    """The four made-up samples in the public Quill of Rights Codex, version 3.4."""

    def test_sample_1_three_fingerprints(self):
        ts, inp, out, main_hash = CODEX_DAY[0]
        t = compute_turn_hashes(inp, out, ts)
        self.assertEqual(t["input_hash"], "5f8121ecbdccd6d4d26671b3c348be29d5c72234f51a5eeb5dde10a36979feb2")
        self.assertEqual(t["output_hash"], "661d54b4bb73cd673308d9881834874e41b0bccfa63a5eae44215a2173b9f49a")
        self.assertEqual(t["main_hash"], main_hash)

    def test_sample_2_one_full_stop(self):
        ts, inp, _, _ = CODEX_DAY[0]
        t = compute_turn_hashes(inp, "You get green", ts)
        self.assertEqual(t["output_hash"], "07dd770ace5bc737fb429c5f829ce0095f803fd7ad011c460143ddb52d29d80e")
        self.assertEqual(t["main_hash"], "52c994ca0cea18a4fee0466eb22970e84877815a5e02df3d55dc236181f3a371")

    def test_sample_3_day_through_the_day_command(self):
        with tempfile.TemporaryDirectory() as out:
            turns = os.path.join(out, "turns.jsonl")
            with open(turns, "w", encoding="utf-8") as f:
                for n, (ts, inp, o, _) in enumerate(CODEX_DAY, 1):
                    f.write(json.dumps({"sequence": n, "timestamp_utc": ts, "input_text": inp,
                                        "output_text": o}) + "\n")
            self.assertEqual(main(["day", turns, "2026-12-01", out]), 0)
            with open(os.path.join(out, "root.txt")) as f:
                self.assertEqual(f.read(), CODEX_ROOT + "\n")
            for n, (_, _, _, main_hash) in enumerate(CODEX_DAY, 1):
                with open(os.path.join(out, "proofs", f"turn_{n:06d}.json")) as f:
                    self.assertEqual(json.load(f)["leaf_hash"], main_hash)
                proof = os.path.join(out, "proofs", f"turn_{n:06d}.json")
                self.assertEqual(main(["verify", proof, "--root", CODEX_ROOT]), 0)

    def test_sample_3_steps(self):
        n = [hashlib.sha256(b"\x00" + bytes.fromhex(m)).hexdigest() for *_, m in CODEX_DAY]
        self.assertEqual(n, ["14702615916b76cafaf192603d6d43b39f6a6fa4f1b6bdc4a3bb9edcb4cea4d8",
                             "79d8f7df6101c5f0f71d493f7fc85cd4bf7a6386627edda1131022c16ab36425",
                             "6610542d7f7d258c60eaf08b5c78ab51aabe12464f93b8000af3ec9ef488f24e"])
        self.assertEqual(build_merkle_root([m for *_, m in CODEX_DAY]), CODEX_ROOT)

    def test_sample_4_pass_and_fail_through_verify(self):
        with tempfile.TemporaryDirectory() as out:
            turns = os.path.join(out, "turns.jsonl")
            with open(turns, "w", encoding="utf-8") as f:
                for n, (ts, inp, o, _) in enumerate(CODEX_DAY, 1):
                    f.write(json.dumps({"sequence": n, "timestamp_utc": ts, "input_text": inp,
                                        "output_text": o}) + "\n")
            main(["day", turns, "2026-12-01", out])
            proof = os.path.join(out, "proofs", "turn_000001.json")
            i, o = os.path.join(out, "in.txt"), os.path.join(out, "out.txt")
            with open(i, "w") as f:
                f.write(CODEX_DAY[0][1])
            with open(o, "w") as f:
                f.write("You get green.")
            args = ["verify", proof, "--root", CODEX_ROOT, "--input-file", i, "--output-file", o,
                    "--timestamp", CODEX_DAY[0][0]]
            self.assertEqual(main(args), 0)
            with open(o, "w") as f:
                f.write("You get blue.")
            self.assertEqual(main(args), 1)


class DayHashCommand(unittest.TestCase):
    def test_day_hash_command(self):
        with tempfile.TemporaryDirectory() as out:
            p = os.path.join(out, "day.txt")
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write("one whole day\r\nexactly as saved")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(main(["day-hash", p]), 0)
            self.assertEqual(buf.getvalue().strip(), sha(b"one whole day\r\nexactly as saved"))


if __name__ == "__main__":
    unittest.main()
