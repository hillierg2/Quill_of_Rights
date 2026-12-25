"""Command line: python -m quill_of_rights <command>

  hash TEXT
      Fingerprint one piece of text (byte policy applied).

  day TURNS.jsonl DATE OUTDIR
      Build a day: the root (root.txt) and one proof per exchange
      (proofs/turn_NNNNNN.json). Each line of TURNS.jsonl has
      sequence, timestamp_utc, input_text and output_text.

  day-hash FILE
      The nightly-record method: one plain SHA-256 of a whole day's record
      text, exactly as saved (UTF-8, no byte rules). Not the tree.

  verify PROOF.json --root ROOT [--input-file F --output-file F --timestamp T]
      Check one exchange against the day's root. ROOT is the stamped root
      (the 64 characters, or a path to root.txt). The root written inside
      the proof file is never trusted. With the text and timestamp given,
      the exchange's fingerprint is also rebuilt from the words themselves.
"""

import argparse
import json
import os
import sys

from .hashing import compute_turn_hashes, day_hash, hash_text
from .merkle import build_merkle_root, generate_merkle_proof, verify_merkle_proof


def _day(turns_path, date, outdir):
    with open(turns_path, encoding="utf-8") as f:
        turns = [json.loads(line) for line in f if line.strip()]
    if not turns:
        print("no exchanges in the file", file=sys.stderr)
        return 2
    seqs = [t["sequence"] for t in turns]
    if seqs != sorted(seqs) or len(set(seqs)) != len(seqs):
        print("sequence numbers must rise with no repeats", file=sys.stderr)
        return 2
    leaves = [compute_turn_hashes(t["input_text"], t["output_text"], t["timestamp_utc"])["main_hash"]
              for t in turns]
    root = build_merkle_root(leaves)
    os.makedirs(os.path.join(outdir, "proofs"), exist_ok=True)
    with open(os.path.join(outdir, "root.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(root + "\n")
    for i, (t, leaf) in enumerate(zip(turns, leaves)):
        proof = {"sequence": t["sequence"], "leaf_hash": leaf, "merkle_root": root,
                 "merkle_path": generate_merkle_proof(leaves, i)}
        name = f"turn_{t['sequence']:06d}.json"
        with open(os.path.join(outdir, "proofs", name), "w", encoding="utf-8", newline="\n") as f:
            json.dump(proof, f, indent=2, ensure_ascii=False)
            f.write("\n")
    print(f"{len(leaves)} exchanges for {date}, day root: {root}")
    print(f"Next, stamp it with OpenTimestamps:  ots stamp {os.path.join(outdir, 'root.txt')}")
    print("Keep root.txt exactly as it was made, because the stamp is on the file.")
    return 0


def _read_root(value):
    if os.path.isfile(value):
        with open(value, encoding="utf-8") as f:
            value = f.read()
    return value.strip().lower()


def _verify(a):
    with open(a.proof, encoding="utf-8") as f:
        p = json.load(f)
    root = _read_root(a.root)
    leaf = p["leaf_hash"]
    if a.input_file or a.output_file or a.timestamp:
        if not (a.input_file and a.output_file and a.timestamp):
            print("give --input-file, --output-file and --timestamp together", file=sys.stderr)
            return 2
        with open(a.input_file, encoding="utf-8", newline="") as f:
            inp = f.read()
        with open(a.output_file, encoding="utf-8", newline="") as f:
            out = f.read()
        rebuilt = compute_turn_hashes(inp, out, a.timestamp)["main_hash"]
        if rebuilt != leaf:
            print("FAILED: the words do not match this exchange's fingerprint")
            return 1
    if verify_merkle_proof(leaf, p["merkle_path"], root):
        print("VERIFIED: this exchange is in the day with that stamped root")
        return 0
    print("FAILED: this exchange does not lead to that stamped root")
    return 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="quill-of-rights", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    h = sub.add_parser("hash", help="fingerprint one piece of text")
    h.add_argument("text")
    d = sub.add_parser("day", help="build a day's root and one proof per exchange")
    d.add_argument("turns")
    d.add_argument("date")
    d.add_argument("outdir")
    dh = sub.add_parser("day-hash", help="one plain SHA-256 of a saved day record")
    dh.add_argument("file")
    v = sub.add_parser("verify", help="check one exchange against the stamped root")
    v.add_argument("proof", help="one proof file, such as out/proofs/turn_000002.json")
    v.add_argument("--root", required=True, help="the stamped root: 64 characters, or the path to root.txt")
    v.add_argument("--input-file")
    v.add_argument("--output-file")
    v.add_argument("--timestamp")
    try:
        a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    except SystemExit as e:
        return 2 if e.code else 0
    if a.cmd == "hash":
        print(hash_text(a.text))
        return 0
    if a.cmd == "day-hash":
        with open(a.file, encoding="utf-8", newline="") as f:
            print(day_hash(f.read()))
        return 0
    if a.cmd == "day":
        return _day(a.turns, a.date, a.outdir)
    if a.cmd == "verify":
        return _verify(a)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
