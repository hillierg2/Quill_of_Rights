# MerkleHash

MerkleHash (Note: Merkle trees and SHA-256 hashes are unfamiliar to most people, so the name will likely change)

MerkleHash is free, open-source technology from Fair Share Innovation, a small company in Peace River, Alberta, Canada. In the founder's words, it is "my gift to the world." And: "my goal is not to make money. My goal is to give the world seatbelts."

## What it does, in plain English

Every time a person and an AI trade messages, MerkleHash gives each message a digital fingerprint: a 64-character code made with SHA-256. Change one period, one number or one space, and the fingerprint changes completely. Anyone can check a fingerprint with any free SHA-256 calculator.

For each exchange it makes three fingerprints:

1. the person's words (input)
2. the AI's answer (output)
3. the two together (full)

At the end of the day, all the exchanges are joined into one Merkle tree, which boils the whole day down to a single fingerprint, the day's root. That one root can be stamped on a public blockchain (Bitcoin through OpenTimestamps, and also Stellar and Ethereum), which shows the day's record existed by that time and has not changed since.

Later, anyone holding one exchange and its short proof can check it belongs to that day, on their own computer, without seeing any of the other messages.

## Why it matters

Parents, small business owners, reporters and courts all run into the same problem: "he said, she said" about what was said online or what an AI said. A screenshot can be faked and a log can be edited. A fingerprint stamped on a blockchain can't be changed after the fact.

The founder has kept a nightly MerkleHash record of his own AI conversations since December 11, 2026. The record for December 21, 2026 was stamped through OpenTimestamps and confirmed in Bitcoin block 981179.

## Try it

You need Python 3.8 or newer. Nothing else to install.

Fingerprint a piece of text:

    PYTHONPATH=src python3 -m merklehash hash "Hello"

Build a day's record from a file with one exchange per line (see examples/sample_day.jsonl):

    PYTHONPATH=src python3 -m merklehash day examples/sample_day.jsonl 2026-12-22 out

That writes the day's root (out/root.txt), every leaf (out/leaves.txt) and a proof for each exchange (out/proofs/).

Check one exchange against the day's root:

    PYTHONPATH=src python3 -m merklehash verify out/proofs/turn_000002.json

Stamp the day's root on Bitcoin (needs the free OpenTimestamps client, pip install opentimestamps-client):

    ots stamp out/root.txt

Run the tests:

    python3 -m unittest discover -s tests -v

## The exact rules (so anyone can rebuild it)

Before any text is hashed, it goes through the same steps, in this order:

1. Unicode NFC (an accent typed two different ways becomes the same)
2. A byte order mark at the start is removed
3. Windows line endings (CRLF) become plain LF
4. A lone carriage return is refused
5. The text is encoded as UTF-8

Fingerprints:

- in = SHA-256(input bytes)
- out = SHA-256(output bytes)
- full = SHA-256(input bytes + LF + output bytes)

Each exchange becomes one line, called a leaf:

    ver=MH1.1|date=2026-12-22|seq=000001|alg=sha256|in=<64 hex>|out=<64 hex>|full=<64 hex>

The tree: each leaf line (UTF-8) is hashed with SHA-256. Pairs of raw 32-byte hashes are joined left then right and hashed again, level by level, until one root remains. When a level has an odd number, the last hash is paired with itself, the same rule Bitcoin uses.

Known answers for checking:

- SHA-256 of nothing at all: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
- SHA-256 of "Hello": 185f8db32271fe25f561a6fc938b2e264306ec304eda518007d1764826381969

## What's next

- More AIs and an experienced engineer pressure-testing it
- Plain-language guides
- Small business owners and reporters testing it
- Publishing what is learned

## Licence

MIT. Free for anyone to use, copy, change and share.
