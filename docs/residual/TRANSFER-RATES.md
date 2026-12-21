# Learning rate at a precision transition

Does reducing the step size help a trained Q1 model switch formats? The [first comparison](switch-258/README.md) changed the rate once, after round 256, even on the Q1 control. Every path then used 0.0001375. That isolates training paths at one rate. The paired study below measures the effect of the rate change.

## How much did the rate change matter?

The quarter rate took effect on the first optimizer update after round 256. The choice of weight format never changed it automatically. Three paired seeds were evaluated after 64 and 128 updates using the [same SSS driver](../../sss_integration/ascii_precision_path.py). Each table link includes signed outcomes and all three seed pairs.

| Path | Frozen full / 2,025 | Frozen quarter | Fresh full / 504 | Fresh quarter | Quarter advantage on fresh |
|---|---:|---:|---:|---:|---:|
| [Stay at Q1](rate-stay-258/README.md) | 937 | 996 | 244 | 251 | +1.39 pp |
| [Switch to Q4](rate-jump-258/README.md) | 180 | 486 | 49 | 116 | +13.29 pp |
| [Switch to refitted Q2](rate-ladder-258/README.md) | 925 | 995 | 245 | 248 | +0.60 pp |

The quarter rate helped the direct Q4 switch more than it helped Q1. At 128 updates the extra benefit was 18, 25 and 17 fresh answers per seed, or 60 of 504 combined (11.90 percentage points). The same Q1 parent, ordered lessons, token masks, probe IDs and optimizer steps were verified within seed. These are three paired replicates. Shared questions and repetitions do not create extra independent seeds.

Use the quarter rate as a working comparison setting. Neither this result nor the original Q1 scores establish the best possible rate. A change in effective weight movement can also come from changing the scale or rounding code. The lower rate alone did not repair the original Q2 rule.

The host prints its initialization rate of 0.00055 when constructing the optimizer, before restoring the saved state. The [continuation driver](../../sss_integration/ascii_precision_path.py) sets a constant schedule. The [training loop](../../sss_integration/ascii_school_cuda.py) applies it before each update. The [audit](../../tools/residual/path_receipt.py) checked the saved optimizer rate at both round boundaries for every run.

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

## Continuing past the two-round diagnostic

Keep all three seeds of each quarter-rate path. Resume from the original verified round-258 run, saving an independent copy of the two-round results first. Complete 14 more rounds per run through round 272 and measure retention, fresh counts, and loss over the entire 16-round first stage. This takes 126 additional rounds and 8,064 updates. At about 13–15 seconds per round the initial estimate is 27–32 minutes plus checks. Alternate the treatment order across seeds. Keep two rotating checkpoints per run and archive each stage separately. Enforce disk, GPU, host memory, contention and allocation limits.

[The first 16 rounds](transfer-272/README.md) are complete. The switch at round 273 takes the revised Q2 model to Q3. At 289 it moves to Q4. For the paired controls, Q1 stays at Q1 and direct Q4 stays at Q4. This follow-up uses the refitted Q2 representation, selected after inspecting the first diagnostic. Report it independently of the originally specified maximum-scale path. The later switches and the mean fresh comparison at rounds 289–304 are pending.

For each completed rate path, replace `jump` in the audit and report commands above with `stay` or `ladder` and change the input and output names accordingly. Authenticate every replay against its own reference. The quarter-rate Q2 reference comes from the [refitted screen](TERNARY-SCREEN.md).

### Verify a completed stage

After the last checkpoint commits, make a separate sealed copy of the completed run under `transfer-v2-END/SEED-ARM-quarter-q4` in the archive. Preserve the two-round archive at `transfer-v2-258`. The following CPU check uses the published two-round receipt, decoded candidate, AdamW state and all intervening round records. It emits only aggregate measurements and digests. Choose 272, 288 or 304 for END. Use a fresh output path.

```sh
python -m tools.residual.stage_receipt "$ARCHIVE" 4201 ladder 272 stage-4201-ladder-272.json
```

For each seed, compare the matched_inputs digests at each round before pairing paths. The stable count is the intersection of frozen hits across the last 16 rounds. A single receipt cannot establish a treatment effect.

### Compare sealed stages

Run `python -BS -m tools.residual.stage_pairs 272 new.csv stage-*-272.json` from the checkout with the verified receipts available. Use a new output path for each snapshot. The comparison checks the published configurations, parent, implementation, round inputs and token counts within seed. Each difference subtracts the control (stay at Q1 or jump directly to Q4) from the staged path. Stable counts items correct throughout the stage. Other differences use 16-round averages. Missing pairs have empty measurement cells and the mean requires all three pairs.
