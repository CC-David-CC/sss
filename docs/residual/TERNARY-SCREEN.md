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

## Results after 128 updates

[Graph and seed-by-seed matrix](ternary-258/README.md) · [Aggregate records](fixture-v1/ternary-audit-v1.json) · [Compare with Q1, Q3 and Q4](switch-258/README.md) · [Rate follow-up](TRANSFER-RATES.md)

![Three-seed Q2 scale and rounding control](ternary-258/scores.svg)

At the quarter rate, the nearest rounding rule with a fitted scale retained 874 of the 960 originally correct answers. It lost 86 and acquired 121, finishing with 995. Continuing at Q1 retained 876 and finished with 996. Those close totals do not establish equivalence. Across all three models the new Q2 treatment put just 135,679 of 91,422,720 matrix entries at zero, about 0.15%. It behaved much like a binary representation in this short window.

### Difference in fresh answers at round 258

Positive values favor the first choice named. Each seed has 168 fresh questions. One percentage point is one hundredth of the total possible correct answers.

| Change | Held fixed | 4201 | 4202 | 4203 | Total / 504 | Mean change in percentage points |
|---|---|---:|---:|---:|---:|---:|
| Refit minus max | Nearest | +88 | +76 | +78 | +242 | +48.02 |
| Refit minus max | Random | +5 | 0 | −5 | 0 | 0.00 |
| Random minus nearest | Max | +16 | +17 | +32 | +65 | +12.90 |
| Random minus nearest | Refit | −67 | −59 | −51 | −177 | −35.12 |

The results show why the scale and rounding choices need separate controls. With nearest rounding the mean of the median group ranges fell from 2.1382 times the starting magnitude under max to 0.9994 under refitting. With stochastic rounding, refitting changed that ratio from 1.6640 to 0.9157 while leaving the total fresh count unchanged. The latter runs also used millions of zeros. A stable scale alone does not establish useful learning.

The three nearest-max repeats matched the original packed state, optimizer, RNG, and all panel outcomes. Each pair within a seed used the same lesson order, input masks and evaluation IDs. These continuations used the [screen revision](https://github.com/CC-David-CC/sss/tree/0fef5f3ef601b3322107c5b46334a350ecdcad34) on an RTX 3070. A preflight stop for high disk activity delayed the eighth run. It started in an unused directory after the pressure subsided. All 12 runs completed. This result only applies to a Q1 start and two rounds at a fixed rate. A fresh Q2 model and the full ladder remain separate experiments.

### Rebuild

Use [the first-switch archive layout](PRECISION-LADDER.md#reproducibility) plus the 12 sealed directories under ternary-v1-258/SEED-RULE. Only the second command needs to run to reproduce the public chart and table.

```sh
python -m tools.residual.path_receipt "$ARCHIVE" ternary-audit-v1.json --screen
python -BS -m tools.residual.path_chart docs/residual/fixture-v1/ternary-audit-v1.json new-q2-report --screen
```
