# Which changes deserve another training run?

## Skill structure

[Principal axes and three seed panels](fixture-v1/skill-axes.json) cover 11 uniform methods trained from scratch through round 256. Each coordinate averages fresh exact accuracy for one skill over rounds 225–256 (256 presentations per seed). The PCA uses one row per method averaged over seeds, centered in percentage points without variance scaling. All 21 skills are present. Repeated probes are dependent. This descriptive analysis excludes runtime, memory and blind results.

The first axis accounts for 94.36% of variation across methods. Brackets, paired tool calls and copying have the largest absolute coefficients. Removing the weak direct Q2 and Q3 methods in a sensitivity check leaves 65.08% on the first axis and 25.99% on the second. The largest first-axis coefficients then shift to prefix/suffix, story and list tasks. Omitting one seed at a time leaves first-axis absolute cosine at least 0.92 in that subset. This is exploratory and does not identify causes.

Four skills merit immediate attention. Even the best method mean for each skill reached only 7.16% on lookup, 11.85% on needle retrieval, 14.84% on arithmetic and 23.83% on path checks. This selection uses absolute performance because consistently poor skills can have little variance. Keep all 21 in the regression panel. Start with [key and value swaps](ROW-SWAPS.md) to isolate selection from copying, then vary retrieval distance with the same content. Check the [attention control](ATTENTION.md) before spending further runs on head supervision.

## Q1 execution cost

[CPU step samples](fixture-v1/binary-step.json) compare the original codec first and the experimental resident codec second. Both use the 30,482,944 parameter SSS model, synthetic ASCII tokens, FP32 CPU compute, Q4 gradient sums and BF16 AdamW moments. Each step predicts 128 next tokens. One warmup and six alternating timed pairs use a single CPU thread. The runner checks exact logits, parameters, optimizer state and final packed codes and scales. Checkpoint I/O is excluded.

| Median milliseconds | Original | Resident |
|---|---:|---:|
| Forward | 105 | 105 |
| Backward and sums | 351 | 356 |
| Optimizer | 397 | 414 |
| Q1 projection | 204 | 92 |
| Whole step | 1057 | 970 |

The resident codec keeps the decoded group magnitude and signs available between updates and packs only for checkpointing. The full step took about 8% less time in this pilot. Backward and optimizer work dominate. These measurements do not establish a GPU speedup or a benefit over BF16. The production training path is unchanged. Next compare matched GPU steps with identical initial state and lessons before considering a longer run.

Run from the repository root with the optional CPU research dependencies installed.

```sh
python -m tools.residual.skill_axes new-axes.json
python -m unittest sss_integration.test_ascii_resident_binary
python -m tools.residual.binary_step > new-timing.json
```

## Useful learning per second

[All 99 seed and target observations](fixture-v1/time-target.csv) use the same 256-round uniform study. A hit requires two consecutive, nonoverlapping 16-round windows at or above the target, each covering 2,688 fresh presentations. Search at every possible end round. A slip means a later rolling 16-round window fell below the threshold. Times are median cumulative update seconds at first confirmation. Report medians only for three hits. Unreached targets are censored at round 256.

| Method | 40% fresh | 50% fresh | 60% fresh |
|---|---:|---:|---:|
| BF16 compute, FP32 weights | 150 s | 223 s | 2/3 |
| Q4 with FP32 master | 471 s | 727 s | 1,166 s |
| Direct Q4 | 747 s | 1/3 | 0/3 |
| Q4 with Q4 sums | 832 s | 2/3 | 0/3 |
| Q1 with Q4 sums | 900 s | 1/3 | 0/3 |
| Streamed Q4 | 982 s | 1,427 s | 0/3 |
| Q2 with Q4 sums and each of four Q3 methods | 0/3 | 0/3 | 0/3 |

One Q4 master seed slipped below 60% after reaching it. No other confirmed crossing slipped during its observed follow-up. Late crossings have less follow-up. Times exclude assessment and checkpoint overhead. Device sharing differed, so the fastest observed method is a candidate for a controlled replay. Use BF16 as the speed reference and retain Q4 master as a higher-target comparator. Q1 still needs a demonstrated time advantage before scaling it.

Reproduce with `python -BS -m tools.residual.time_target new-times.csv`. The thresholds are retrospective screens. Keep plateau decisions separate.

[Matched one-row retrieval tests](NEEDLE-POSITION.md) examine the effect of target location across the three round-512 checkpoints.

[Eight-round rate screen](rate-grid-225/README.md) compares early acquisition and forgetting across Q1 through Q8 on a smaller model.
