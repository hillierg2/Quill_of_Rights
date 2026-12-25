# The Quill of Rights

The Quill of Rights is free, open-source technology from Fair Share Innovation, a small company in Peace River, Alberta, Canada. In the founder's words, it is "my gift to the world." And: "my goal is not to make money. My goal is to give the world seatbelts."

## What it does, in plain English

Every time a person and an AI trade messages, The Quill of Rights gives each message a digital fingerprint: a 64-character code made with SHA-256. Change one period, one number or one space, and the fingerprint changes completely. Anyone can check a fingerprint with any free SHA-256 calculator.

Each exchange gets three fingerprints: one for the person's words (INPUT), one for the AI's answer (OUTPUT), and one for the answer, the words and the time together (MAIN).

At the end of the day, the MAIN fingerprints are joined in a Merkle tree, which boils the whole day down to one fingerprint, the day's root. That one root can be stamped on Bitcoin through OpenTimestamps, which shows the day's record existed by that time and has not changed since.

Later, anyone holding one exchange, its short proof and the stamped root can check that the exchange belongs to that day, on their own computer, without seeing any of the other messages. A made-up exchange fails that check.

See examples/WORKED_EXAMPLES.md for sample inputs and outputs with every fingerprint worked out.

## Why it matters

Parents, small business owners, reporters and courts all run into the same problem: "he said, she said" about what was said online or what an AI said. A screenshot can be faked and a log can be edited. A fingerprint stamped on a blockchain can't be changed after the fact.

## Two methods, said plainly

This code builds the tree method above, following the project's Technical Specification.

The founder's own nightly records, kept since December 11, 2026, use a simpler method today: each exchange gets a COMPLETE RECORD fingerprint, and the whole day gets one DAY HASH, a single SHA-256 of the day's full record text, with no tree. The DAY HASHES for December 21, 22 and 23, 2026 were stamped through OpenTimestamps and are confirmed in Bitcoin blocks 981179, 981283 and 981402. The day-hash command, and the functions complete_record_hash and day_hash in src/quill_of_rights/hashing.py, rebuild those two fingerprints, so the nightly method can be checked too. The two methods give different results.

## Try it

You need Python 3.8 or newer. Nothing else to install.

Open a terminal window in this folder, and type one line first so Python can find the code:

- Mac or Linux: `export PYTHONPATH=src`
- Windows PowerShell: `$env:PYTHONPATH = "src"`
- Windows Command Prompt: `set PYTHONPATH=src`

After that, the commands below work as written. On Windows, type `py` where they say `python3`.

Fingerprint a piece of text:

    python3 -m quill_of_rights hash "Hello"

Build a day from a file with one exchange per line (see examples/sample_turns.jsonl):

    python3 -m quill_of_rights day examples/sample_turns.jsonl 2026-12-01 out

That writes the day's root (out/root.txt) and a proof for each exchange (out/proofs/). These are the three made-up exchanges in Sample 3 of the Codex, so the root should be 2569ef0c806f7c10f80911597be2d53477aee61c9f4f6a56d1ea691b16b419b5.

Stamp the root on Bitcoin (needs the free OpenTimestamps client, pip install opentimestamps-client):

    ots stamp out/root.txt

Keep root.txt exactly as it was made, because the stamp is on the file. The file ends with an invisible line break, so the file's own fingerprint is not the same as the root written inside it.

Check one exchange. You must give the stamped root yourself; the root written inside the proof file is never trusted:

    python3 -m quill_of_rights verify out/proofs/turn_000002.json --root out/root.txt

To also rebuild the exchange's fingerprint from the words themselves, add --input-file, --output-file and --timestamp.

Make the nightly-record DAY HASH of a saved day record (one plain SHA-256 of the file, exactly as saved):

    python3 -m quill_of_rights day-hash day-record.txt

Run the tests:

    python3 -m unittest discover -s tests -v

## What changed in version 1.1

Version 1.0, published here on December 23, 2026, had a real fault: its check trusted the root written inside the proof file, so a made-up record could pass. Version 1.1 fixes that. You give the check the stamped root yourself, and a made-up record fails.

Version 1.1 also builds the fingerprints and the tree by the rules below, so fingerprints made with version 1.0 will not match it. Version 1.0 is still in this page's history.

## The exact rules (so anyone can rebuild it)

Before any text is hashed, it goes through these steps, in this order:

1. Unicode NFC (an accent typed two different ways becomes the same)
2. A byte order mark at the start is removed
3. Windows (CRLF) and old Mac (CR) line endings become plain LF
4. All other spaces are kept exactly as they are
5. The text is encoded as UTF-8

Fingerprints for one exchange:

- INPUT = SHA-256(input)
- OUTPUT = SHA-256(output)
- MAIN = SHA-256 of this exact block, with a blank line between the parts and no newline after the time:

      Output:
      {the answer}

      Input:
      {the question}

      Timestamp:
      {the time in UTC, like 2025-09-30T17:36:00Z}

The tree:

- Each leaf is SHA-256(0x00 + MAIN)
- Each join is SHA-256(0x01 + left + right)
- When a level has an odd number, the last one moves up unchanged. It is never doubled, because doubling lets two different days share one root (the problem known as CVE-2012-2459).
- A day with one exchange has root SHA-256(0x00 + MAIN) and an empty proof.

The seven test values in tests/data/golden_vectors.json must all match. Two of them:

- SHA-256 of nothing at all: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
- SHA-256 of "Hello": 185f8db32271fe25f561a6fc938b2e264306ec304eda518007d1764826381969

## The Codex: the project's history

The folder public-codex holds the public edition of The Quill of Rights Codex, the project's own history with its fingerprint and its OpenTimestamps proof. The newest edition is version 3.4. HOW-TO-CHECK.txt in that folder says how to check it. The edition before it is in the folder version-2.2.

## What's next

- More AIs and an experienced engineer pressure-testing it
- Plain-language guides
- Small business owners and reporters testing it
- Publishing what is learned

## Who makes this, and how to reach us

The Quill of Rights was started by Greg Hillier, founder of [Fair Share Innovation](https://fairshareinnovation.com). The first entry in this page's history is signed Golden Goose, which is the name on Greg's GitHub account.

Found a mistake, or a way to fool the check? Please open an issue: https://github.com/hillierg2/Quill_of_Rights/issues

## Licence

MIT. Free for anyone to use, copy, change and share.
