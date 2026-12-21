# Does the dense model compare both lines?

At round 2112 the answer scores responded to a match in 41 of 48 groups, yet the model solved just two groups completely. Even choosing the best possible single threshold independently for each seed could solve only six. Test training with balanced pairs before spending more runs tuning thresholds.

For each of 16 one-character mismatches A,B in SSS validation, present AA, AB, BA, BB. Both strings appear equally often in either position for either label. Expected initials are y,n,n,y. Run all three sealed 30M seeds on CPU FP32. Report greedy first characters across the vocabulary. Whole answers remain a separate metric. These correlated development probes reuse the same 16 groups at each checkpoint. No blind items or training changes.

| Round | Correct initials /192 | All four /48 | Positive contrast /48 | Separable /48 | Best shared threshold groups /48 | Best shared threshold initials /192 |
|---|---:|---:|---:|---:|---:|---:|
| [1024](1024.csv) | 107 | 0 | 34 | 10 | 3 | 115 |
| [1600](1600.csv) | 105 | 1 | 39 | 11 | 4 | 115 |
| [2112](2112.csv) | 106 | 2 | 41 | 11 | 6 | 116 |

Each margin is the y logit minus the n logit. Contrast is the mean margin on matches minus the mean on mismatches. This cancels additive effects of the two strings. A positive contrast can coexist with overlapping scores. Separation requires the smaller matching margin to exceed the larger mismatching margin. Shared threshold bounds choose y above a cutoff and n otherwise. The two maxima use separate exhaustive in-sample searches per seed, with labels visible. They are diagnostic upper bounds for that decision rule only.

Reproduce with `python -B -m tools.residual.equal_pairs BANK ARCHIVE ROUND` for each linked round. The runner verifies the bank and corresponding dense report checkpoint and candidate digests. Group CSV rows by seed and call `oracle` on the four margin columns in aa, ab, ba, bb order. Repeated inference matched all original group counts and contrasts exactly.

The later [384-round trend](../dense2304/skill-trends.csv) has negative fresh slopes for all seeds but mixed frozen slopes. The probes do not establish the cause of that change. A follow-up should generate separate training quartets, match exposure and update count, and measure unseen complete groups per elapsed second alongside all other skills.
