# What did AdamW actually change?

[Evidence index](../DNPA-EVIDENCE.md) · [Original v8 comparison](../dnpa-v8/README.md) · [Replay](../../../sss_integration/dnpa_memory_drift.py) · [Aggregates](drift.json) · [Checks](../../../sss_tests/test_dnpa_v8_drift.py)

**A step can point close to both the exact and zero-credit alternatives.**
At update 48, context DNI had AdamW step cosines of 0.966, 0.891 and
0.931 against exact. Against zero future credit they were 0.994, 0.992
and 0.990. Context DNI passed zero of 576 complete groups in the original
study. Its next step from those weights and moments tells us little about
the accumulated effects of the earlier updates.

This is a post hoc diagnosis of [dnpa.v8 at 911cd6f](../dnpa-v8/README.md).
It uses original practice and validation only. The 27 replays matched
the recorded checkpoints, predictor states, untimed training records,
endpoint optimizers and RNG. They add no fresh training or evaluation
replicates. There is no additional benchmark, held-out selection or
Level 0 assessment.

## Same-state changes and accumulated drift

At updates 8, 16, 24, 32 and 48, copy the current model and AdamW
moments before the step. Use the same practice batch on all three paths.
Compare the actual parameter change to a checkpointed exact step and
to a step with no future credit across four-step cuts. Both alternatives
keep the local losses. Include clipping, momentum and weight decay.
Only the original trajectory continues. Each self-comparison for exact
and detached chunks has zero distance.

Separately compare the delayed packet after the write and after 64
recurrent steps on the 192 original validation graphs. Accumulated drift
is the Euclidean distance between changes from the common initialization
and the corresponding changes on a separately trained anchor, over the
entire 192 × 128 matrix. Effective rank is the exponential of the entropy
of normalized squared singular values after column centering. Each entry
is a mean of three seed measurements on the same panel.

| Arm | Rank at 16 | Rank at 48 | Distance to exact at 48 | Distance to detached at 48 |
|---|---:|---:|---:|---:|
| Exact | 8.79 | 10.93 | 0 | 123.14 |
| Detached chunks | 27.38 | 25.03 | 123.14 | 0 |
| State DNI | 11.78 | 4.97 | 146.67 | 96.97 |
| Context DNI | 6.99 | 2.66 | 328.69 | 306.77 |
| Shifted context | 11.24 | 3.37 | 321.65 | 300.35 |
| Practice mean | 4.11 | 1.68 | 2783.97 | 2759.91 |
| Semantic | 6.52 | 14.80 | 120.96 | 153.61 |
| Shuffled use | 6.91 | 13.21 | 126.31 | 116.06 |
| Final suffix | 27.20 | 23.64 | 122.55 | 5.23 |

The table uses the state after 64 steps. The practice mean moved far
from both anchors and concentrated variation into very few directions.
Detached chunks retained high rank but solved no complete groups.
Shuffled use and semantic credit finished with similar ranks and sharply
different causal outcomes. Compare the [paired edits](../dnpa-v8/README.md#interventions-and-forced-continuation)
before interpreting any movement or rank. Neither diagnostic establishes
a cause. There are only three seeds and no uncertainty estimate over
other model families.

## Local reproduction

Use revision `0339586` with the original [v8 environment and inputs](../dnpa-v8/README.md#reproduce).
The replay needs the saved practice runs and frozen parents. Use a new
output file. Measurements include no independent latency trial.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -Bu -m sss_integration.dnpa_memory_drift "$V2" "$V3" "$ROOT/study" "$OUT" --device cuda
python -B -m unittest sss_integration.test_dnpa_memory_drift
python -BS -m unittest sss_tests.test_dnpa_v8_drift
```
