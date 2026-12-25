# The Quill of Rights, worked examples

These are made-up examples, the same four samples as the public Quill of Rights Codex, version 3.4. Every value was made by this code, and the tests check every one.

## Sample 1. One question and its answer

- Question: "What colour do you get when you mix blue and yellow paint?"
- INPUT: 5f8121ecbdccd6d4d26671b3c348be29d5c72234f51a5eeb5dde10a36979feb2
- Answer: "You get green."
- OUTPUT: 661d54b4bb73cd673308d9881834874e41b0bccfa63a5eae44215a2173b9f49a

MAIN is the fingerprint of this exact block, with no line break after the time:

    Output:
    You get green.

    Input:
    What colour do you get when you mix blue and yellow paint?

    Timestamp:
    2026-12-01T15:00:00Z

MAIN: 422d569e22a9b74e0b6bdb86705548c1e8b9dc2681571a2373328df834630fa1

## Sample 2. Change one full stop

With the full stop taken off, "You get green" gives OUTPUT 07dd770ace5bc737fb429c5f829ce0095f803fd7ad011c460143ddb52d29d80e and MAIN 52c994ca0cea18a4fee0466eb22970e84877815a5e02df3d55dc236181f3a371. The INPUT does not change, because the question did not change.

## Sample 3. A small day becomes one day fingerprint

- Exchange 1, "What colour do you get when you mix blue and yellow paint?" / "You get green." at 2026-12-01T15:00:00Z: MAIN 422d569e22a9b74e0b6bdb86705548c1e8b9dc2681571a2373328df834630fa1
- Exchange 2, "How many days are in a week?" / "There are seven days in a week." at 2026-12-01T15:05:00Z: MAIN d274f708e3173aafb96bd7ba7e6bb059143a6a10cfb31ca94d4c70daebe930cb
- Exchange 3, "What is the opposite of hot?" / "The opposite of hot is cold." at 2026-12-01T15:10:00Z: MAIN a49eb037ce73084d6a6a84d86c937c8e1040371fec10271de129f1ef2a6a5f71

The tree:

1. Exchange 1 with 00 in front: 14702615916b76cafaf192603d6d43b39f6a6fa4f1b6bdc4a3bb9edcb4cea4d8
1. Exchange 2 with 00 in front: 79d8f7df6101c5f0f71d493f7fc85cd4bf7a6386627edda1131022c16ab36425
1. Exchange 3 with 00 in front: 6610542d7f7d258c60eaf08b5c78ab51aabe12464f93b8000af3ec9ef488f24e
2. 01, then exchange 1, then exchange 2: 81c494459dc11d62db02583f12fb09be8da9bea6da8d0302f0e5e7c88b7a6903. Exchange 3 has no partner, so it moves up unchanged.
3. 01, then that, then exchange 3: 2569ef0c806f7c10f80911597be2d53477aee61c9f4f6a56d1ea691b16b419b5

Day fingerprint: 2569ef0c806f7c10f80911597be2d53477aee61c9f4f6a56d1ea691b16b419b5

Run it yourself: examples/sample_turns.jsonl holds these three exchanges. The day command in the README gives this same day fingerprint.

## Sample 4. A check that passes, beside a check that fails

The proof for exchange 1:

- right: 79d8f7df6101c5f0f71d493f7fc85cd4bf7a6386627edda1131022c16ab36425
- right: 6610542d7f7d258c60eaf08b5c78ab51aabe12464f93b8000af3ec9ef488f24e

With the real answer, "You get green.", the check against the stamped day fingerprint passes: True.

With the answer changed to "You get blue.", MAIN becomes 720139c43a8eb9a36e79a69b2c9d6bb2c0997813f4107a40c68d343802e657f2, and the same check fails: False.

## The nightly-record method, for comparison

The founder's hourly records give each exchange a COMPLETE RECORD fingerprint, and each night one DAY HASH of the whole day's text, with no tree. For Sample 1 the COMPLETE RECORD would be:

- f3e44cb711dc13beef625743599f9d8d3beb1ff1c356c8df9d0197e4746183a5

It differs from MAIN because it is made a different way: the answer, its fingerprint, the question and its fingerprint, with no time.
