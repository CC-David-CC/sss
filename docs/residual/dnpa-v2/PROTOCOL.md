# V2 fixed-route regularization protocol

[Evidence index](../DNPA-EVIDENCE.md) · [V1 comparison](../dnpa-v1/README.md)

## Which graphs and which targets?

Use the [second panel generator](../../../sss/suites/ascii_school/dnpa_generalization.py)
with the [regular graph generator](../../../sss/suites/ascii_school/dnpa_pairs.py)
and [independent execution oracle](../../../sss/suites/ascii_school/dnpa_lookup.py).
Start each stream at index 12,000, reserving practice indices 13,536–13,727
for tuning. Reject isomorphic tables under renaming and row permutations,
including the edited graphs in both studies. Relation labels retain meaning.
For edited panels **reject queries whose final edge already occurs in the
prefix**. Otherwise changing that edge can also change the earlier reads.
Reject unswappable graphs. The oracle must confirm each requested contrast.
Repeated edges remain possible in practice. The first attempt to build this
panel failed the intervention check before training. The prefix rule was
added before any scoring.

Keep 1,536 practice tables, 192 calibration tables, 192 validation tables
and 192 held-out tables. Each table has two independently scored queries,
one to three hops, and 24 rows. A group contains the first query plus the
seven edits described in the index. Report held-out counts over both queries
and all-correct groups. The route selector executes the oracle on structured
facts. The decoder predicts five tokens per answer autoregressively with a
one-token history. The test measures copying. It cannot establish route learning.

## Treatments and checks

The [trainer](../../../sss_integration/dnpa_regularization.py) uses seeds
6201–6203 and rotates nine treatments within each seed. Match initial weights,
batch order and objective. Process eight permutations of the practice tables,
32 per step, 384 updates, 122,880 supervised tokens. Observe at 0, 24, 48, 96,
192 and 384. Fit uses the first 192 practice tables. The 3,065,152-parameter
student and 136,448 predictor parameters are paired across treatments.
Use separate AdamW optimizers and gradient norm caps of one for the producer,
decoder and predictors. Learning rate 0.001, weight decay 0.01. All arms fit
the same shadow predictors on detached practice observations.

* **bp, zero, dni** use the mean of both exact derivatives, a frozen producer,
  or an unconditioned MLP respectively. Only the producer is frozen in zero.
* **context** uses a [predictor](../../../sss_integration/dnpa_context.py)
  with the detached read vector, initial key bits, relation sequence and
  consumer identity. It predicts a read derivative and distributes it using
  the original row weights. **shifted** rolls those predictions one table
  within the batch while preserving the actual row weights. Neither receives
  an answer. The third consumer in the unseen fan-out probe uses a held-out
  identity slot.
* **early** applies the context producer update and synchronizes before the
  decoder forward pass. The decoder sees detached copies of the original
  packet. Calibration uses the corresponding downstream derivatives. Check
  every saved student and predictor identity against context. This releases
  one dependency on a single device. No parallel execution is measured.
* **dropout** uses exact BP and a rate selected from 0.10 and 0.30 at the
  producer and decoder dropout layers. With seed 6199 train 96 steps for
  each candidate. Maximize calibration groups, breaking ties by smaller NLL
  then lower rate. Compare the entire uninterrupted state with saving after
  48 steps, discarding the trainer, restoring in a new trainer in the same
  process and completing the same schedule. Check weights, moments, RNGs,
  cursor and configuration. Only the final study checkpoints carry complete
  restart state. Intermediate snapshots support independent evaluation.
* **scale** gives the exact derivative the current context estimate's norm.
  **noise** preserves the estimate's projection onto the exact derivative
  and randomizes the orthogonal residual at equal norm. Both [controls](../../../sss_integration/dnpa_train.py)
  use this student's instantaneous practice gradients before clipping.

Primary retention requires an initial error and correctness at 192 and 384.
Secondary checks use 48 and 96. Five points of retained group accuracy is
the declared practical threshold. [Aggregate](../../../sss/suites/ascii_school/dnpa_comparison.py)
paired seed differences and jointly resample graph families 2,000 times.
For equal time take the latest completed observation within the shortest
training-window duration per seed. For equal fit choose the closest pair of
nonzero checkpoints by practice NLL within 0.05 nats, preferring the later
common step on ties. Flag missing matches. Times include synchronization,
online prediction, training, validation and checkpointing. Add separate
snapshot replay for instrumented rates. Exclude shared panel construction,
three disposable warm-up updates, calibration, process launch, transfer and
post hoc trajectory reconstruction. Keep these times separate from v1.

## Run and verify

Use Python 3.12 and PyTorch 2.14.0+cu132 on an allocated CUDA device.
Set ROOT to a new private path and RESERVE to the free-space floor in bytes.
Keep the state files and per-table masks private.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_tests.test_dnpa_comparison sss_integration.test_dnpa_context
python -Bu -m sss_integration.dnpa_regularization "$ROOT" calibrate --device cuda --reserve "$RESERVE"
for seed in 6201 6202 6203; do
  python -Bu -m sss_integration.dnpa_regularization "$ROOT" train --device cuda --seed "$seed" --reserve "$RESERVE"
done
for seed in 6201 6202 6203; do
  python -Bu -m sss_integration.dnpa_context_probe "$ROOT" --device cuda --seed "$seed"
  python -Bu -m sss_integration.dnpa_drift "$ROOT" --device cuda --seed "$seed"
done
python -BS -m sss.suites.ascii_school.dnpa_comparison "$ROOT" "$REPORT"
```

The [independent probe](../../../sss_integration/dnpa_context_probe.py)
checks snapshot hashes, validation replay, initial states, order, derivative
targets and training counts. The [trajectory replay](../../../sss_integration/dnpa_drift.py)
recreates training using practice only. At the last update of each window,
copy weights and AdamW state, run a shadow exact update, restore the RNGs
and run the actual update. Record parameter and value changes, compare the
256 value encodings against initialization and the independently evolving
BP arm, and require matching checkpoint identities and full endpoint state.
See [optimizer tests](../../../sss_integration/test_dnpa_context.py) and
[panel and matching tests](../../../sss_tests/test_dnpa_comparison.py).
