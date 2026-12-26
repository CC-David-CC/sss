# One million examples with compact commands

This is the first 30,482,944-parameter compact pair, continued from the [100,000-example readings](TRANSFER.md) to 125,000 updates. Follow the same [training protocol](README.md) with compact commands and checked parents. The two architectures saw the same examples in the same order, with the same initial weights and matched label, token and position counts. Model seed 7701 and world seed 1701. The [full curves](compact1m.csv) include all earlier readings and regressions. This is one seed, on the original development panels. The other command formats at one million examples, matched replay and additional seeds remain open.

## What survived without help?

Both readers still completed all 128 fresh-history paths after another 900,000 examples. Neither generated a complete path on any of the 32 new combinations at either milestone. The sequential reader gave one correct final answer without completing the required path at one million examples. The four intents were following a parent to its actor, finding a grandparent ID, reading the grandparent text by a join, and retrieving an actor with a fallback. All four scored 0 of 8 exact on each model.

The first three scores use 128 requests each. New combinations and combined changes use 32 each. These columns count complete paths including stop under free generation. The last column counts jointly correct predictions on the original, relevant edit and distractor edit of a current-setting query on reference prefixes.

| Reader | Examples | Fresh | Reworded | Schema aliases | New combinations | Combined | Edited trios / 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Packet | 100,000 | 128 | 0 | 29 | 0 | 0 | 8 |
| Sequential | 100,000 | 128 | 0 | 36 | 0 | 0 | 8 |
| Packet | 1,000,000 | 128 | 11 | 32 | 0 | 0 | 8 |
| Sequential | 1,000,000 | 128 | 8 | 25 | 0 | 0 | 8 |

## Can they use the result if the reads are supplied?

These 32 requests all require at least one call. The first three scores use reference prefixes. The last four summarize actual interactions. An episode can include both an invalid command and an early answer. The supplied prefix includes the verified commands and observations, so copying is possible.

| Reader | Examples | First call | All calls | Answer and stop given results | Free answer | Invalid | Early | Total calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Packet | 100,000 | 8 | 0 | 9 | 0 | 8 | 10 | 51 |
| Sequential | 100,000 | 14 | 0 | 27 | 0 | 4 | 8 | 52 |
| Packet | 1,000,000 | 8 | 0 | 20 | 0 | 0 | 8 | 53 |
| Sequential | 1,000,000 | 16 | 0 | 25 | 1 | 1 | 5 | 56 |

The packet reader improved from 9 to 20 correct answers when given the verified commands and observations. Its exact first-call count held at 8. The sequential reader began 16 requests correctly at one million examples and answered 25 with the same help. Neither reader completed even one required call sequence. The first-call and supplied-answer scores can cover different requests.

## Across the continuation

The scores for reworded questions and for answers after supplied reads both fluctuate. Each entry uses the same development panels. Here P is packet attention and S is sequential attention. Intermediate scores are on reference prefixes.

| Update | Reworded P / 128 | Reworded S / 128 | Given results P / 32 | Given results S / 32 |
|---:|---:|---:|---:|---:|
| 12500 | 0 | 0 | 9 | 27 |
| 16384 | 4 | 0 | 5 | 25 |
| 24576 | 3 | 0 | 7 | 23 |
| 32768 | 0 | 2 | 9 | 24 |
| 49152 | 9 | 2 | 18 | 26 |
| 65536 | 4 | 0 | 9 | 25 |
| 81920 | 3 | 2 | 13 | 27 |
| 98304 | 15 | 0 | 19 | 19 |
| 114688 | 9 | 0 | 20 | 22 |
| 125000 | 11 | 8 | 20 | 25 |

Each run processed 32,674,617 unpadded tokens, 10,259,230 supervised labels and 41,600,088 padded positions. All six compact checkpoints across the three milestones passed archive readback. The [column definitions](TRANSFER.md#audit-and-reproduction) also apply here. Run the [question check](../../../tools/residual/memory_coverage.py) with `--examples 1000000` to reproduce the unchanged overlap counts.

## Next comparison

In [all 93,781 two-read practice lessons](ROLES.md) the second operation looked up text. All 29 two-read tests of new combinations require a different second operation. This mismatch supplies a testable explanation for the failures. It does not identify the commands a model actually chose or explain the three single-read misses. Keep this baseline and measure the effect of varying second operations in a separate matched curriculum. Transfer to reserved operation pairs remains the test.
