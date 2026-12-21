# Q1, Q2 and Q4 from scratch through round 256

[Per-seed results](summary.csv) · [Stability by skill](stability.csv) · [Audit](proofs.json) · [Checksums](manifest.json) · [First 16 rounds](../low16/README.md) · [Switching from Q1](../../residual/PRECISION-LADDER.md)

**Q4 finished with more correct answers, while Q1 answered more questions consistently.** Across three seeds, Q1 solved 421 frozen items in every one of the last 16 rounds. Direct Q4 did so on 358. Those numbers count seed and question pairs. Q4 had the higher fresh mean and the higher overall frozen endpoint.

| Method and training curve | Round 256 frozen / 675 | Round 256 fresh / 168 | Always correct in rounds 241–256 / 675 | Mean fresh / 168 | Mean lost per round |
|---|---|---|---|---:|---:|
| [BF16 compute, FP32 weights](../uniform256/curves.svg) | 434 / 431 / 411 | 110 / 105 / 95 | 225 / 233 / 206 | 105.60 | 52.98 |
| [Direct Q1](q1-sum4/curves.svg) | 336 / 295 / 331 | 86 / 79 / 79 | 132 / 139 / 150 | 80.92 | 50.52 |
| [Direct Q2](q2-sum4/curves.svg) | 4 / 4 / 1 | 1 / 1 / 0 | 0 / 0 / 0 | 0.75 | 1.29 |
| [Direct Q4](q4-sum4/curves.svg) | 321 / 342 / 342 | 82 / 84 / 88 | 112 / 127 / 119 | 86.58 | 63.83 |

Columns with three counts follow seeds 4201, 4202 and 4203. Means cover the last 16 rounds equally across seeds. Losing very few answers at Q2 reflects how few answers were ever right. Each seed had 87,515,360 training tokens. The [Q1](q1-sum4/skills.csv), [Q2](q2-sum4/skills.csv) and [Q4](q4-sum4/skills.csv) records include all 21 skills by round.

## What does one bit mean here?

Every 32 Q1 matrix entries share a learned FP32 magnitude. One sign bit per entry plus that scale costs two bits per matrix entry before other state. The 30,474,240 matrix entries use 3,809,280 bytes of signs and the same number of bytes for the 952,320 scales. A further 8,704 parameters remain dense. The committed signs and scales determine the next forward pass.

All three packed methods store Q4 gradient sums between microbatches, keep BF16 AdamW moments and use FP32 for the optimizer arithmetic. The rate warms up to 0.00055 over 64 steps. Initial dense parameters, balanced lessons and probe schedules match within seed. Each bit width projects that initialization differently. Q1 uses mean absolute magnitude, Q2 uses the largest magnitude with nearest rounding, and Q4 uses the largest magnitude divided by seven with stochastic updates. The [revised Q2 rule](../../residual/TERNARY-SCREEN.md) was tested separately on trained Q1 parents.

The [raw summary](summary.csv) reports measured training and evaluation memory and throughput. Other workloads, checkpoint recovery and timings varied. Treat these measurements as descriptive. None of these four histories met the registered plateau rule at 256. Poor Q2 performance warrants a controlled comparison of its update rule from initialization.

## Reproduce

Use the [original balanced full-weight recipe](../low16/README.md) with the same individual directories and extend the observation horizon to 256. For the private audit supply read-only independent copies containing reference/uniform256.json and MODE/SEED for each of the nine packed runs. The audit checks checkpoint integrity, reconstructed weights, AdamW state, transitions, and matched schedules before exporting.

```sh
python -m tools.residual.scratch_receipt "$ROOT" "$BANK" low "$NEW_OUTPUT"
python -m unittest sss_tests.test_scratch_windows
```

The public test checks the initial 16 rounds against the earlier publication and recomputes the final windows. The offline explorer includes a Q1 Q2 Q4 panel with individual seeds and per-skill detail.
