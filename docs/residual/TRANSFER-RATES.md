# Learning rate at a precision transition

Does reducing the step size help a trained Q1 model switch formats? The [first comparison](switch-258/README.md) changed the rate once, after round 256, even on the Q1 control. Every path then used 0.0001375. That isolates training paths at one rate. The paired study below measures the effect of the rate change.

## Direct Q1 to Q4 at 128 updates

[Graph and paired differences](rate-jump-258/README.md) · [Retention and signed scores](rate-jump-258/matrix.csv) · [Aggregate receipts](fixture-v1/rate-jump-v1.json)

![Original and quarter rates after switching from Q1 to Q4](rate-jump-258/scores.svg)

All six runs started from the same three Q1 models. Q4 conversion gave both groups 963 correct answers. **The first optimizer step opened a gap of 590 answers.** The original rate produced 305 correct and the quarter rate produced 895. By step 128, the gap had narrowed to 306.

The lower rate preserved 394 originally correct answers, lost 566 and gained 92. The original rate preserved 104, lost 856 and gained 76. On fresh questions the lower rate gained 18, 27 and 22 answers across the three seed pairs, a mean advantage of **13.29 percentage points**. Both rates remained well below the Q1 quarter-rate control after two rounds. The comparison here is specific to direct Q4 with stochastic rounding and maximum-based scales.

The training source is [086b134](https://github.com/CC-David-CC/sss/tree/086b1348e9e90eec35cf591a1b4681e242479d8c). Audit sealed copies under transfer-v2-258/SEED-jump-RATE-q4 beside the earlier control archive. The last command only uses the published aggregate.

```sh
python -m tools.residual.path_receipt "$ARCHIVE" rate-jump-v1.json --rates --rate-path jump
python -BS -m tools.residual.rate_chart docs/residual/fixture-v1/rate-jump-v1.json jump new-report
```

## Study protocol

Use all three sealed parent seeds, with no selection on score. Fork each parent separately at its original rate of 0.00055 and the quarter rate of 0.0001375. Repeat for the direct jump to Q4, staying at Q1, and Q2 with nearest rounding and a refitted scale. The last treatment is exploratory, chosen after inspecting initial scale results. Match lessons, token masks, steps, hardware, AdamW moments, Q4 gradient sums and the starting weights within each pair. No re-warmup. These are separate runs from the original scale study.

Measure full minus quarter rate on fresh whole answers after 128 updates, separately by seed. Report the equal-weight average and compare this effect for Q4 to the same rate effect at Q1. Also check frozen answers, retained and lost items, scale movement and numerical failures. Verify the quarter-rate controls reproduce the earlier results on that host. Treat repeated controls as replications of the implementation only. Any missing pair remains unscored. This pilot does not establish which rate is best in the long run.

Use the [existing driver](../../sss_integration/ascii_precision_path.py) with [the original inputs](PRECISION-LADDER.md#reproducibility) and add `--transfer --rate full --sums Q4` or `--transfer --rate quarter --sums Q4`. Use `--arm jump`, `--arm stay` or `--arm ladder --q2-rule nearest-refit`. Each combination gets its own directory. First stop for comparison at `--until 258`. All 18 continuations require 2,304 updates and 73,728 lesson presentations. Allow about 12–15 GPU minutes at the observed 38–50 seconds per two-round run, plus verification. Two checkpoints each at about 130–142 MB need roughly 5 GB, and another 5 GB for sealed copies.

## Further tests

A sixteenth rate of 0.000034375 is available as a separate diagnostic. Gradient storage can be varied between Q4, Q8, BF16 and FP32 with fixed BF16 moments. The choice applies between microbatches. AdamW arithmetic stays FP32. Vary one factor at a time. A Q2-specific rule applies only while the staged model uses Q2. It cannot change Q3 or Q4 rounding. Keep the original [stage comparison](PRECISION-LADDER.md#matched-trial-plan) separate from results with this revised rule. Never resume a run under a changed treatment.
