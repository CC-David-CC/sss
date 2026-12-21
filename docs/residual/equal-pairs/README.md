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

## Matched training screen

Question. Does teaching four related examples together improve transfer to new comparisons? P presents one quartet per update. S spreads each quartet across four updates by cyclically shifting the source group by column. Both arms receive identical questions every four updates, identical label order and mask lengths each step, and the same 20 lookup examples per batch. The other four examples are equality problems with one shared internal space. Ordinary SSS equality strings exclude spaces, keeping practice separate even from unseen bank examples. The diagnostic uses ordinary strings of lengths 4–11 and a single substituted character. It tests transfer across that format difference.

Fork the three [sealed parents](../dense512/sources.json) separately with inherited AdamW, rate 0.0001375, full weights and 48 updates per arm. Each arm consumes 1,152 examples including 192 equality examples, 130,208 input tokens per seed. Use the same allocation for each pair. Run P then S for 4201, reverse for 4202 and repeat P then S for 4203. Stop the first P at trial 1 and resume to test restart. Six continuations total 288 updates and 12 trial checkpoints, about 4.4 GB in tensor payload before overhead. Run only on a separately available GPU with storage reserves intact.

Primary outcome is complete new groups out of 48 at update 48, paired within seed. Also compare change from the on-device baseline per 1,000 measured trial seconds, whole answers, NLL, fresh and frozen equality and remaining 20 skills. Trial time covers training and assessment through the equality score, excluding checkpoint serialization. Keep full elapsed time separate. Advance only if P improves complete groups in all three pairs and average remaining-skill fresh accuracy does not decrease versus S. This is exploratory. Never promote from this probe.

Use `python -B -m sss_integration.ascii_head_screen --bank BANK --parents ARCHIVE --out NEW --seed 4201 --arms P --until 1 --revision SHA --reserved-until UNIX_SECONDS`, then the same command with --until 2 and --arms PS. Use the corresponding order and seed for the remaining pairs. Use one isolated CUDA device and a fresh private output directory for the study. Training pending.

### CPU preflight

SSS whole-answer scoring on read-only copies with FP32 evaluation. Each parent passed manifest, checkpoint and sidecar checks. Diagnostic ID digest is `9b2044c4da5584f04354b6e3f495d7828911abf1cf3433411cd0771a28f0eab4`. These numbers are separate from the earlier first-character screen.

| Seed | Exact /192 | All four /48 | NLL |
|---|---:|---:|---:|
| 4201 | 102 | 0 | 0.32659 |
| 4202 | 104 | 1 | 0.38652 |
| 4203 | 91 | 0 | 0.23528 |
| Total | 297/576 | 1/144 | |
