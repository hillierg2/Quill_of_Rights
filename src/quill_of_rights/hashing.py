"""Byte policy and fingerprints.

Two methods live here, and they are kept apart on purpose:

1. The Specification method (Technical Specification v1, sections 4 and 6),
   used for the Merkle tree: compute_turn_hashes().
2. The nightly-record method that Greg's hourly and nightly Quill of Rights
   records use today: complete_record_hash() and day_hash().

Byte policy (Specification section 4), applied in this order:
  1. Unicode NFC normalization
  2. Strip one leading byte order mark (U+FEFF)
  3. Convert CRLF and lone CR to LF
  4. Keep all other whitespace exactly as it is
  5. Encode as UTF-8
"""

import hashlib
import re
import unicodedata

_TS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def normalize_text(text: str) -> bytes:
    """Return the exact bytes the Specification hashes for a piece of text."""
    text = unicodedata.normalize("NFC", text)
    if text.startswith("\ufeff"):
        text = text[1:]
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text.encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hash_text(text: str) -> str:
    """SHA-256 of text after the byte policy."""
    return sha256_hex(normalize_text(text))


def main_block(input_text: str, output_text: str, timestamp_utc: str) -> bytes:
    """The Specification's main block (section 6), exactly:

        Output:
        {output}

        Input:
        {input}

        Timestamp:
        {timestamp_utc}

    with no newline after the timestamp. timestamp_utc is RFC 3339 UTC with
    a Z, for example 2025-09-30T17:36:00Z."""
    if not _TS.match(timestamp_utc):
        raise ValueError("timestamp_utc must look like 2025-09-30T17:36:00Z")
    out = normalize_text(output_text).decode("utf-8")
    inp = normalize_text(input_text).decode("utf-8")
    return f"Output:\n{out}\n\nInput:\n{inp}\n\nTimestamp:\n{timestamp_utc}".encode("utf-8")


def compute_turn_hashes(input_text: str, output_text: str, timestamp_utc: str) -> dict:
    """Specification section 6: three fingerprints for one exchange.
    main_hash is the leaf that goes into the day's Merkle tree."""
    return {
        "input_hash": hash_text(input_text),
        "output_hash": hash_text(output_text),
        "main_hash": sha256_hex(main_block(input_text, output_text, timestamp_utc)),
    }


def complete_record_hash(input_text: str, output_text: str) -> str:
    """The nightly-record method used in Greg's hourly Quill of Rights records:
    SHA-256 of the output text, then "\\n\\nOUTPUT: " + output hash,
    then "\\n\\nINPUT: " + the input text, then "\\n\\nINPUT: " + input hash.
    The texts are hashed exactly as written, with no byte policy."""
    oh = sha256_hex(output_text.encode("utf-8"))
    ih = sha256_hex(input_text.encode("utf-8"))
    record = output_text + "\n\nOUTPUT: " + oh + "\n\nINPUT: " + input_text + "\n\nINPUT: " + ih
    return sha256_hex(record.encode("utf-8"))


def day_hash(day_text: str) -> str:
    """The nightly DAY HASH: one SHA-256 of the whole day's record text,
    exactly as written, UTF-8, no trailing newline. No tree is used."""
    return sha256_hex(day_text.encode("utf-8"))
