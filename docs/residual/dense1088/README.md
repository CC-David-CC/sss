# Round 1088 · 30.48M dense

![Dense training history](curves.svg)

Fresh answers rose from 127.28 to 127.92 per 168 across seeds. The equal-seed mean gain was **0.00309 answers per elapsed second**. Counting contributed 71 of the 122 net additional hits across 32,256 rotating fresh questions. Revision lost 26. The second seed improved on fresh questions even as path checking lost 22 hits. The third seed improved despite validation loss increasing from 0.2550 to 0.2641.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 134.75 | 540.25 | 207 | −0.00038 | +13 |
| 4202 | 132.42 | 523.14 | 202 | +0.00302 | +7 |
| 4203 | 116.58 | 457.59 | 207 | +0.00664 | −11 |

Compare rounds 1025–1088 with 961–1024. The endpoint change compares two checkpoints. The means describe the whole window. Across 64 frozen transitions, 5,977 gains and 5,968 losses left nine additional correct answers at the endpoint. Among 2,025 seed-question pairs, 579 stayed correct, 170 stayed wrong and 1,276 changed at least once. Lookup missed 1,461 of 1,536 fresh attempts.

The correlations between correct equal and unequal counts across checkpoints were −0.426, −0.516 and −0.762 in seed order. This repeats the [previous pattern](../dense1024/README.md#equality-by-expected-label) on the same frozen items. These are dependent observations. The interim check preserves the round-1024 plateau decisions. The next scheduled check is at 2048.

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

## Does changing one character change the answer?

[Balanced equality probe](quartets.csv) · [Generator and greedy scorer](../../../tools/residual/equality_probe.py)

For each string A, change one character to make B. Ask AA, AB, BA and BB in separate contexts. Both operands have identical marginal frequencies across the two labels. Always giving one valid answer solves half the prompts and zero complete sets. A complete set requires yes, no, no, yes with the correct turn ending. A correct pair means AA and AB both correct, or BB and BA both correct.

| Length | Exact /576 | Constant valid answer /144 sets | Complete /144 sets | Correct pairs /288 | Reversed pairs /288 |
|---|---:|---:|---:|---:|---:|
| 3 | 344 | 76 | 13 | 66 | 8 |
| 7 | 314 | 100 | 2 | 38 | 11 |
| 11 | 291 | 113 | 0 | 18 | 15 |
| All | 949/1728 | 289/432 | 15/432 | 122/864 | 34/864 |

At length 11 the models beat a constant answer by only three prompts. Across lengths, first, middle and final edits yielded 2, 5 and 8 complete sets respectively. These exploratory counts reuse the same 144 groups across three seeds. Compare new runs on the same groups. Test whether varying mismatch locations during practice improves complete sets while preserving other skills.

| Seed | Exact /576 | Complete /144 | Yes | No | Other |
|---|---:|---:|---:|---:|---:|
| 4201 | 330 | 7 | 228 | 348 | 0 |
| 4202 | 326 | 8 | 306 | 265 | 5 |
| 4203 | 293 | 0 | 384 | 190 | 2 |

CPU FP32 greedy decoding from prompt only. Each length and edit position uses 16 newly generated sets checked against the practice and validation prompt IDs. This development panel is separate from the frozen scores. Blind tasks remain sealed. Reproduce with `python -B -m tools.residual.equality_probe "$BANK" "$ARCHIVE" 1088`.

### CPU batching check

On monitor-middle, the original and four-set batches matched all 1,728 per-prompt classifications (yes, no or other). Each timing covers panel decoding and fixture verification with a single CPU thread, excluding checkpoint loading. Batch order was reversed for seed 4202. This was a single comparison with concurrent fleet activity. The original default remains in place.

| Seed | One set, seconds | Four sets, seconds |
|---|---:|---:|
| 4201 | 93.60 | 94.12 |
| 4202 | 81.47 | 91.57 |
| 4203 | 87.60 | 80.59 |
| Total | 262.67 | 266.28 |

Append `4` to the probe command for batched decoding. Group boundaries keep all prompt lengths equal.
