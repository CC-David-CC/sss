# Learning an early packet write for a later reader

[Evidence index](../DNPA-EVIDENCE.md) · [Curves by depth](curves.jsonl) · [Calibration and effects](summary.json) · [Public audit](../../../tools/residual/audit_dnpa_v8.py)

**Exact credit retained 146 groups and semantic credit retained 27.**
The order changed at the final observation, with 561 versus 576 complete
groups. Running the same models for twice the trained horizon lost 72
exact groups and 17 semantic groups. Both methods already performed well
when read early. This task tests evidence retention through recurrent
computation. It provides no evidence that all 64 steps were necessary.

This Level 2 child of [dnpa.v7](../dnpa-v7/README.md) uses 192 fresh
held-out tables reused across three training seeds, hence 576 table and
seed pairs per condition. Level 0 is unmeasured for this specialist.
Practice replay checks reproducibility and adds no independent observations.

## Fresh learning and regressions

Score a delayed-reader group only if all 11 generated five-token answers
match. Keep a group if it fails at zero and passes at both 16 and 48.
Count a loss if it passes at 16 and fails at 48. No condition passed a
complete group at step zero or eight at the trained depth of 64.

| Credit | 16 | 24 | 32 | 48 | Kept | Lost | Original answers at 48 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Checkpointed exact | 150 | 518 | 542 | 561 | 146 | 4 | 574 |
| Learned semantic target | 27 | 432 | 558 | 576 | 27 | 0 | 576 |
| Shuffled use | 0 | 0 | 0 | 0 | 0 | 0 | 86 |
| Detached chunks | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| Final suffix | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| Practice mean | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| State DNI | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| Context DNI | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| Shifted context | 0 | 0 | 0 | 0 | 0 | 0 | 2 |

Exact retained 71, 31 and 44 groups in seed order 6201–6203. Semantic
retained 21, 4 and 2. Its deficit was 20.66 percentage points (95%
interval 17.19–24.31). Its lead over shuffled was 4.69 points
(2.95–6.42), below the five-point practical threshold by the point
estimate. The [paired procedure](../../../sss/suites/ascii_school/dnpa_comparison.py)
uses 2,000 joint resamples of graph families conditional on these seeds.
Zero differences among failed arms cannot establish equivalence.

Exact retained 434 original answers and semantic retained 287 with zero
losses for each. Shuffled retained 19 and lost 40. The separate ready
reader scored 576/576 at 48 except for suffix, which scored one. That
arm differentiates only the final chunk and misses the ready loss.

## Interventions and forced continuation

At 16, switching only the query changed 575 exact outputs. The margin
favored the right sequence on both inputs in 573 pairs and both freely
generated answers were correct in 329. For semantic credit these counts
were 569, 565 and 163. For shuffled use they were 207, 74 and four.
Switching query and tag together should preserve the answer. Exact passed
430 such pairs with 20 output changes, semantic 287 with five and shuffled
31 with 293. All counts are out of 576. At 48, state DNI flipped 278
outputs when the key changed and got zero pairs right. The curves include
correct invariance under reordering, renaming and irrelevant edits,
separation of the read vectors, gate changes and full-sequence log margins.

Each entry below scores the same frozen checkpoint at different numbers
of forward steps. The ready read stays at four. Losses compare depth 64
to depth 128 within each checkpoint.

| Credit | Training update | 4 | 16 | 64 | 128 |
|---|---:|---:|---:|---:|---:|
| Exact | 16 | 113 | 124 | 150 | 105 |
| Semantic | 16 | 29 | 32 | 27 | 3 |
| Exact | 48 | 563 | 567 | 561 | 489 |
| Semantic | 48 | 576 | 576 | 576 | 559 |

At update 48, going from 64 to 128 lost 38, 10 and 24 groups under
exact credit and 11, 0 and 6 under semantic credit. Neither gained any.
The final exact models had already lost four groups during training.
These are different comparisons. Forced continuation beyond the training
horizon tests stability, with no learned stopping policy.

## What the model could see

Code revision `2663ff9`. The [generator](../../../sss/suites/ascii_school/dnpa_binding.py)
uses recurrent mode, offset 84,000, 1,536 practice, 192 validation and 192
held-out graphs. Exclude earlier families through v7, including relevant
graph edits, and preserve the repeated-final-edge exclusion. Use the v7
balanced practice order with 32 rows per update and both readers scored
on all rows. Each query follows one to three relations through 24 facts.
The frozen v3 router picks a row. Its tag and the query jointly select
between conflicting payloads. The ready reader needs a separate field.
The router and copy decoder have substantial prior training.

The [writer](../../../sss_integration/dnpa_memory.py) has three digit
encoders and a trainable four-entry gate indexed by query and tag.
Write once before step one. Each update of each 128-component vector
adds 0.01 times the hyperbolic tangent of a shared affine transformation.
There is no further read of the input by the recurrent cell. Predict the
ready answer at four and the delayed answer at 64. Sum the two token
cross-entropies, each averaged over rows and five target positions.
Correct prefixes are used for training and margins. Score generated
answers greedily through the stop. The four-step chunk boundaries use
the [verified derivative procedure](../dnpa-chunks/README.md).

* Exact rematerializes each chunk. Detached chunks keep local losses
  and omit future credit. Suffix differentiates only the last four steps.
  Both cuts disconnect the late loss from the single write.
* Mean supplies the running practice mean at the corresponding cut,
  initially zero. DNI predicts a vector from delayed state and depth.
  Context adds both frozen candidate encodings and the joint query/tag
  indicator. Shifted context rolls only that extra input by one row.
  The shared MLP has 128 hidden GELU units and a zero-initialized output.
  Fit squared error on 1,000 times the exact future derivative, undoing
  the scaling at use. Fit on completed practice only.
* Semantic credit uses the v7 Laplace-smoothed use frequencies from
  earlier practice. A frozen teacher compares the two candidates against
  the completed practice answer. It chose correctly on all 1,536 rows
  per seed. Interpolate the two observed encodings using the forecast
  probability. Supply the derivative of mean squared distance from the
  current state to that target at each of the 15 cuts. Shuffle rolls
  the forecast probability by one row while retaining the candidates.
  This is a privileged representation and a very easy four-state
  forecasting problem. Both candidates are available to the predictor.
  The current late answer is unavailable until all predictions are made.

Use 48 AdamW updates, weight decay 0.01 and global norm cap one. Rates
are 0.005 for writers, 0.2 for gate logits, 0.001 for cell and predictor.
Initialize from seed + 4,000. Rotate the nine arms by three places per
seed. The practice-only split restart of context DNI at eight reproduced
uninterrupted training through 16 including both optimizers, predictor,
model, cursor and RNG. Calibration used seed 6199 and parent 6201. At
the first of 16, 24 and 32 require exact to clear 48 validation groups
and beat detached chunks by at least 20, otherwise flag failure and use
24. Exact passed 70 at **16** against zero. The schedule was fixed before
training the main arms and probing held-out tables.

## Gradient checks, fit and cost

After each provisional backward, a full reference at the same parameter
version supplies exact future derivatives. Restore the provisional gradients,
apply one synchronous optimizer update, then update the predictors. The
reference is required for the mean and DNI targets. This design measures
learning under different credit assignments. It demonstrates no unlocked
updates or parallel speedup.

Over updates 33–48, average practice late-token losses were 0.00584 exact,
0.00025 semantic, 2.170 chunk, 3.460 state DNI and 11.148 context DNI.
The running mean reached 53.788. Corresponding final held-out losses for
state and context DNI were 4.262 and 8.482. Neither achieved good practice
fit. At the first cut, state and context DNI predictions had mean relative
L2 errors of 0.998 and 0.982 and cosines 0.131 and 0.186. The semantic
direction had relative error 3.649 and cosine 0.022 despite successful
learning. This local objective has a different scale. Each statistic
pools dot products and squared norms within the observation window, then
averages the three seed results. Zero norms have undefined cosine.
The curves include all 15 cuts and gradients before clipping. Optimizer
step direction and internal drift require a separate diagnostic.

| Arm | Main step ms | Reference and diagnostics ms | Predictor update ms | Kept groups/s by seed |
|---|---:|---:|---:|---|
| Exact | 14.86 | 8.05 | 0.05 | 30.63, 13.63, 19.54 |
| Semantic | 10.88 | 7.55 | 0.33 | 10.14, 1.92, 0.96 |
| Chunk | 9.67 | 7.69 | 0.05 | 0, 0, 0 |
| State DNI | 11.57 | 7.52 | 1.20 | 0, 0, 0 |
| Context DNI | 11.44 | 7.49 | 1.09 | 0, 0, 0 |

Main time includes inference by the credit predictor and the student step.
The last timing column includes common outcome extraction. Exact uses 128
cell calls including rematerialization and each other arm uses 64. Add
64 for the full diagnostic in every arm. Instrumented peak allocated
memory ranged from 95.2 to 98.5 MiB including the reference. This masks
potential savings from dropping it. Rates include measured training,
validation, endpoint save and all depth probes. They exclude setup, warmup,
parent training, pilot, independent practice reconstruction and archival.
Across the whole block, training and replay commands took about 60 and 83
seconds respectively including setup. Timing is specific to this execution.

## Reproduce

Use Python 3.12 and torch 2.14.0+cu132 with the frozen V2 and V3 experiment
parents from [v3](../dnpa-v3/README.md). Set ROOT to a new directory,
RESERVE to the required disk floor in bytes and allocate a single GPU.
The [runner](../../../sss_integration/dnpa_memory_train.py) separates training
and scoring. All 27 reconstructions checked practice events, models,
predictors, optimizers, RNG, validation and order. The [reducer](../../../sss/suites/ascii_school/dnpa_memory_report.py)
checks the private intersections. The public audit checks regenerated
inputs, parent identities, timing, group bounds and changes. It cannot
recreate private per-table intersections.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_dnpa_memory sss_integration.test_dnpa_chunks
mkdir "$ROOT"
for phase in pilot train probe; do
  python -Bu -m sss_integration.dnpa_memory_train "$phase" "$V2" "$V3" "$ROOT/study" --device cuda --reserve "$RESERVE"
done
python -BS -m sss.suites.ascii_school.dnpa_memory_report "$ROOT/study" "$ROOT/summary"
python -BS -m tools.residual.audit_dnpa_v8
python -BS -m unittest sss_tests.test_ascii_levels sss_tests.test_dnpa_v8_evidence
```
