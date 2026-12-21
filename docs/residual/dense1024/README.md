# Round 1024 learning check · 30.48M dense

![Training, retention and fresh performance](curves.svg)

**The prespecified plateau test did not pass.** Comparing rounds 513–768 with 769–1024, fresh answers rose from 121.98 to 126.26 per 168 and frozen answers from 485.70 to 500.04 per 675. All three seeds improved on both measures. The most recent 64-round window was much slower, gaining just 19 fresh hits across 32,256 attempts.

| Scheduled comparison | Seed 4201 | Seed 4202 | Seed 4203 | Mean gain | One-sided upper bound |
|---|---:|---:|---:|---:|---:|
| Fresh, percentage points | +2.99 | +1.54 | +3.11 | +2.55 | +17.10 |
| Frozen, percentage points | +2.79 | +0.96 | +2.63 | +2.12 | +19.00 |

The [decision record](decisions.json) was reproduced from all 3,072 round summaries on a separate CPU host. The bounds are wide because there are three independent seeds and a conservative repeated-look adjustment. Both upper bounds must be below one percentage point at two consecutive scheduled checks to trigger investigation. The next scheduled comparison is at 2048. No blind assessment or promotion.

## Last 64 rounds versus preceding 64

| Seed | Fresh /168 | Frozen /675 | Mean lost per round | Elapsed seconds | Fresh gain per second |
|---|---:|---:|---:|---:|---:|
| 4201 | 134.83 | 540.81 | 29.67 | 203 | −0.00169 |
| 4202 | 131.81 | 520.86 | 26.63 | 200 | +0.00289 |
| 4203 | 115.20 | 452.52 | 39.63 | 206 | +0.00030 |

Fresh panels rotate. Lookup missed 1,460 of 1,536 questions, even as paired tool exercises gained 44 hits. The three final checkpoints reflect 354.92M, 350.46M and 364.42M training tokens respectively. Different adaptive lesson mixes mean equal rounds do not imply equal token counts.

[All rounds](rounds.csv) · [Per skill](skills.csv) · [Window changes](windows.csv) · [Retrieval](needle.csv) · [Training rates](speed.csv) · [Elapsed rates](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Verified checkpoints](sources.json) · [Timing definitions](../dense704/README.md) · [Prior check](../DENSE512.md)

## Which questions stay wrong?

[Per-skill transitions](turnover.csv) use the same 675 frozen questions for each of three seeds. The window includes round 960 as the starting observation, then 64 transitions through round 1024. Counts describe seed-question pairs. Losses and gains include repeated changes on the same question.

| Skill | Always correct | Never correct | Both outcomes | Losses | Gains |
|---|---:|---:|---:|---:|---:|
| Lookup | 0 | 69 | 27 | 176 | 177 |
| Path check | 0 | 38 | 58 | 430 | 429 |
| Needle | 2 | 34 | 69 | 406 | 416 |
| Count | 1 | 16 | 79 | 452 | 456 |
| Equality | 1 | 2 | 93 | 696 | 704 |
| Repeat | 93 | 0 | 3 | 16 | 16 |
| All 21 skills | 572 | 169 | 1284 | 6139 | 6136 |

Lookup, path check and needle account for 141 of the 169 persistent misses. Equality has the most losses even though almost every question was answered correctly at least once. An occasional correct answer can arise from guessing. Measure sensitivity to changing the requested key for lookup and consistency under label-balanced input changes for equality before attributing these failures to a mechanism.

Reproduce from the private frozen bank and sealed archives with
`python -BS -m tools.residual.dense_turnover "$BANK" "$ARCHIVE" docs/residual/dense1024 1024`.
The reducer verifies source digests, IDs and every round's gained, lost and retained counts before emitting aggregates.

## Equality by expected label

[All 192 checkpoints](equality.csv) cover rounds 961–1024. The same 16 equal and 16 unequal pairs recur at each round. The correlation is Pearson's r between the two exact counts over 64 checkpoints within a seed.

| Seed | Equal exact /1024 | Unequal exact /1024 | Correlation |
|---|---:|---:|---:|
| 4201 | 574 | 684 | −0.578 |
| 4202 | 545 | 548 | −0.613 |
| 4203 | 466 | 422 | −0.730 |

When equal pairs improved, unequal pairs tended to get worse. The direction of the average gap varied by seed. None of the 192 observations showed 16 correct on one side and zero on the other. Stored successes tell us which expected labels were matched. They cannot distinguish a wrong opposite label from malformed text. These dependent observations support a follow-up with paired one-character changes and raw output classification. Append `--equality` to the turnover command to reproduce the split.

## Which skills contributed to the gain?

![Fresh and familiar contribution to overall change by skill](transfer.svg)


Reading (+0.589 percentage points), math (+0.435) and needle retrieval (+0.369) accounted for about 55% of the overall +2.547 percentage-point fresh improvement. Path checking improved much more on familiar questions (+0.549 points of the overall familiar score) than on fresh questions (+0.029 points of the overall fresh score). Counting showed a similar gap (+0.191 versus −0.004). This is consistent with uneven transfer across skills. Different item difficulty could also contribute.

The [63 seed and skill records](attribution.csv) cover rounds 513–768 and 769–1024. Each gain column divides by the skill denominator. Each contribution column divides by the entire split denominator. Contributions sum to the published gain for each seed on both frozen and fresh measures. Familiar results are descriptive only. No change to the stopping rule.

Reproduce with `python -BS -m tools.residual.skill_attribution docs/residual/dense1024 new.csv`.
