# Does Q2 fail because of how it sets the scale?

This diagnostic follows the two-round drop observed after switching from Q1. It leaves the original precision paths intact. CC-David-CC proposed training through the bit widths. The first mechanism tested here is a shared magnitude that can change even when almost all weight signs stay fixed.

Each of the three Q1 parents contributes four matched continuations. Score fresh whole answers at round 258 as the primary diagnostic. Report all seeds, within-seed effects of each factor at both levels of the other, frozen retention and median group scale relative to the original. Include all four cells even if a result collapses. No quality threshold, winner or promotion based on these two rounds. This cannot substitute for the three-stage test through round 304.

| Command option | Code assignment | Shared scale |
|---|---|---|
| nearest-max | Nearest, ties to even | Largest absolute updated weight |
| nearest-refit | Same assignment rule | Mean magnitude over selected nonzeros |
| random-max | Stochastic | Largest absolute updated weight |
| random-refit | Stochastic | Mean magnitude over selected nonzeros |

All start with identical deterministic Q1 to Q2 conversion. Within each group of 32 updated weights let M be the largest absolute value with floor 1e-20. Nearest rounds x/M to −1, 0 or +1. Stochastic chooses the sign with probability |x|/M and zero otherwise. The two stochastic treatments start with the same private generator. Refitting changes the scale *after* choosing the codes. With fixed codes the mean selected magnitude minimizes squared reconstruction error. An empty group retains M and decodes to zero. A refit can bias a stochastic update. Track how many weights become zero and how many return.

Use the [continuation driver](../../sss_integration/ascii_precision_path.py) with `--arm ladder --until 258 --q2-rule RULE` on a new path for each seed and rule. Keep the same parent, rate 0.0001375, Q4 gradient sums, BF16 moments, lesson order, evaluation panels and hardware. Check the repeated nearest-max matches the original Q2 run. Measure the scale effect with rounding held fixed before changing gradient sums or rate. Do not use blind material for selection.
