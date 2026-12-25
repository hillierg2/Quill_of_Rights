"""Command line: python -m quill_of_rights <command>

  hash TEXT                    fingerprint one piece of text
  hash-file PATH               fingerprint a file's text
  day DAY.jsonl DATE OUTDIR    build the day's leaves, root and proofs
  verify LEAF_FILE PROOF ROOT  check one exchange against the day's root
"""

import json
import os
import sys

from .hashing import hash_text, fingerprint_exchange, leaf_string
from .merkle import merkle_root, merkle_proof, verify_proof


def _day(jsonl_path, date, outdir):
    with open(jsonl_path, encoding="utf-8") as f:
        turns = [json.loads(line) for line in f if line.strip()]
    leaves = []
    for seq, t in enumerate(turns, start=1):
        fp = fingerprint_exchange(t["input"], t["output"])
        leaves.append(leaf_string(date, seq, fp))
    root = merkle_root(leaves)
    os.makedirs(os.path.join(outdir, "proofs"), exist_ok=True)
    with open(os.path.join(outdir, "leaves.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(leaves) + "\n")
    with open(os.path.join(outdir, "root.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(root + "\n")
    for i, leaf in enumerate(leaves):
        with open(os.path.join(outdir, "proofs", f"turn_{i + 1:06d}.json"), "w", encoding="utf-8") as f:
            json.dump({"leaf": leaf, "proof": merkle_proof(leaves, i), "root": root}, f, indent=2)
    print(f"{len(leaves)} exchanges, day root: {root}")
    print(f"Next: stamp it on Bitcoin with OpenTimestamps:  ots stamp {os.path.join(outdir, 'root.txt')}")


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if not a:
        print(__doc__)
        return 1
    cmd = a[0]
    if cmd == "hash" and len(a) == 2:
        print(hash_text(a[1]))
    elif cmd == "hash-file" and len(a) == 2:
        with open(a[1], encoding="utf-8", newline="") as f:
            print(hash_text(f.read()))
    elif cmd == "day" and len(a) == 4:
        _day(a[1], a[2], a[3])
    elif cmd == "verify" and len(a) == 2:
        with open(a[1], encoding="utf-8") as f:
            p = json.load(f)
        ok = verify_proof(p["leaf"], p["proof"], p["root"])
        print("VERIFIED: this exchange is in the day's root" if ok else "FAILED: does not match the root")
        return 0 if ok else 2
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
