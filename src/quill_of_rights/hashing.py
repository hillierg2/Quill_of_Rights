"""Byte policy and the three fingerprints for one exchange.

Byte policy (applied before every hash, in this order):
  1. Unicode NFC normalization (so "e" + accent and "é" hash the same)
  2. Remove a leading byte order mark (BOM) if present
  3. Turn Windows line endings (CRLF) into plain LF
  4. Refuse a lone CR, since it means the text was damaged
  5. Encode as UTF-8
"""

import hashlib
import unicodedata

LEAF_VERSION = "MH1.1"


def normalize_text(text: str) -> bytes:
    """Return the exact bytes The Quill of Rights hashes for a piece of text."""
    text = unicodedata.normalize("NFC", text)
    if text.startswith("\ufeff"):
        text = text[1:]
    text = text.replace("\r\n", "\n")
    if "\r" in text:
        raise ValueError("text contains a lone carriage return (\\r)")
    return text.encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hash_text(text: str) -> str:
    """SHA-256 fingerprint of text after the byte policy."""
    return sha256_hex(normalize_text(text))


def fingerprint_exchange(input_text: str, output_text: str) -> dict:
    """Three fingerprints for one exchange: the person's words (input),
    the AI's answer (output), and the pair together (full).

    full = SHA-256( input_bytes + LF + output_bytes )
    """
    in_bytes = normalize_text(input_text)
    out_bytes = normalize_text(output_text)
    return {
        "in": sha256_hex(in_bytes),
        "out": sha256_hex(out_bytes),
        "full": sha256_hex(in_bytes + b"\n" + out_bytes),
    }


def leaf_string(date: str, seq: int, fp: dict) -> str:
    """The one-line record for an exchange that goes into the day's tree.

    Example:
      ver=MH1.1|date=2026-12-22|seq=000001|alg=sha256|in=...|out=...|full=...
    """
    return (
        f"ver={LEAF_VERSION}|date={date}|seq={seq:06d}|alg=sha256|"
        f"in={fp['in']}|out={fp['out']}|full={fp['full']}"
    )
