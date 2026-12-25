"""Merkle tree (Specification section 7).

- Leaves are main_hash values, in sequence order.
- Leaf node     = SHA-256( 0x00 || leaf bytes )
- Internal node = SHA-256( 0x01 || left bytes || right bytes )
- Odd count at a level: the last node moves up unchanged. It is never
  doubled (doubling lets two different days share one root, the problem
  known as CVE-2012-2459).
- One leaf: the root is SHA-256( 0x00 || leaf ) and the path is empty.
- No leaves: refused.
"""

import hashlib
from typing import Dict, List


def _h(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()


def _leaf_node(leaf_hex: str) -> bytes:
    return _h(b"\x00" + bytes.fromhex(leaf_hex))


def _join(left: bytes, right: bytes) -> bytes:
    return _h(b"\x01" + left + right)


def build_merkle_root(leaf_hashes: List[str]) -> str:
    if not leaf_hashes:
        raise ValueError("Cannot build Merkle root from empty list")
    nodes = [_leaf_node(x) for x in leaf_hashes]
    while len(nodes) > 1:
        nxt = [_join(nodes[i], nodes[i + 1]) for i in range(0, len(nodes) - 1, 2)]
        if len(nodes) % 2 == 1:
            nxt.append(nodes[-1])
        nodes = nxt
    return nodes[0].hex()


def generate_merkle_proof(leaf_hashes: List[str], index: int) -> List[Dict[str, str]]:
    """Sibling hashes from the leaf up to the root, following the leaf's
    position as the levels shrink."""
    if not leaf_hashes:
        raise ValueError("Cannot build Merkle proof from empty list")
    if not 0 <= index < len(leaf_hashes):
        raise IndexError("leaf index out of range")
    nodes = [_leaf_node(x) for x in leaf_hashes]
    path = []
    while len(nodes) > 1:
        last_unpaired = len(nodes) % 2 == 1 and index == len(nodes) - 1
        if not last_unpaired:
            if index % 2 == 0:
                path.append({"position": "right", "hash": nodes[index + 1].hex()})
            else:
                path.append({"position": "left", "hash": nodes[index - 1].hex()})
        nxt = [_join(nodes[i], nodes[i + 1]) for i in range(0, len(nodes) - 1, 2)]
        if len(nodes) % 2 == 1:
            nxt.append(nodes[-1])
        index //= 2
        nodes = nxt
    return path


def verify_merkle_proof(leaf_hash: str, path: List[Dict[str, str]], root_hex: str) -> bool:
    """True only if leaf_hash plus path rebuilds root_hex. root_hex must come
    from a source the checker trusts, such as the stamped root.txt, never
    from the proof file itself."""
    node = _leaf_node(leaf_hash)
    for step in path:
        sib = bytes.fromhex(step["hash"])
        node = _join(sib, node) if step["position"] == "left" else _join(node, sib)
    return node.hex() == root_hex.strip().lower()
