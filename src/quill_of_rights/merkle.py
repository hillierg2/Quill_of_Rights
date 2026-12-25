"""Merkle tree over a day's leaves.

Each leaf string is hashed with SHA-256. Pairs are joined (raw 32-byte
hashes, left then right) and hashed again, level by level, until one root
remains. If a level has an odd count, its last hash is paired with itself
(the same rule Bitcoin uses).
"""

import hashlib
from typing import List, Dict


def _h(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()


def leaf_hash(leaf: str) -> bytes:
    return _h(leaf.encode("utf-8"))


def _levels(leaves: List[str]) -> List[List[bytes]]:
    if not leaves:
        raise ValueError("a Merkle tree needs at least one leaf")
    level = [leaf_hash(x) for x in leaves]
    levels = [level]
    while len(level) > 1:
        if len(level) % 2:
            level = level + [level[-1]]
            levels[-1] = level
        level = [_h(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
        levels.append(level)
    return levels


def merkle_root(leaves: List[str]) -> str:
    """The day's root fingerprint (64 hex characters)."""
    return _levels(leaves)[-1][0].hex()


def merkle_proof(leaves: List[str], index: int) -> List[Dict[str, str]]:
    """The short path that proves leaf number `index` is in the tree."""
    levels = _levels(leaves)
    if not 0 <= index < len(leaves):
        raise IndexError("leaf index out of range")
    path = []
    for level in levels[:-1]:
        sibling = index ^ 1
        side = "left" if sibling < index else "right"
        path.append({"side": side, "hash": level[sibling].hex()})
        index //= 2
    return path


def verify_proof(leaf: str, proof: List[Dict[str, str]], root_hex: str) -> bool:
    """True if `leaf` plus its `proof` rebuilds exactly `root_hex`."""
    h = leaf_hash(leaf)
    for step in proof:
        sib = bytes.fromhex(step["hash"])
        h = _h(sib + h) if step["side"] == "left" else _h(h + sib)
    return h.hex() == root_hex.lower()
