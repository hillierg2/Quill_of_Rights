"""The Quill of Rights: SHA-256 fingerprints and Merkle trees for proving that a
conversation existed, word for word, at a point in time."""

from .hashing import normalize_text, sha256_hex, fingerprint_exchange, leaf_string
from .merkle import merkle_root, merkle_proof, verify_proof

__all__ = [
    "normalize_text",
    "sha256_hex",
    "fingerprint_exchange",
    "leaf_string",
    "merkle_root",
    "merkle_proof",
    "verify_proof",
]
__version__ = "1.0.0"
