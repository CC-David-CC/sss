# Same practice, different learning curves

Two executions of the 7311 taught packet reader both finished
at 48/48 complete development groups. The packed run solved 21
when the other still solved zero. It also reached its first sweep
one reading **later**. Both facts matter if the question is how
long to train.

| Execution | 1,536 | 3,072 | 6,144 | 9,216 | 12,288 |
|---|---:|---:|---:|---:|---:|
| [Packed repeat](delayed/wave.jsonl) | 0 | 21 | 47 | 46 | 48 |
| [Clean, GPU](corruption/lookup.csv) | 0 | 0 | 42 | 48 | 48 |

All earlier readings were zero. Each point requires all eight
versions of a 24-record question answered correctly through stop.
The table uses the 48 development groups only. The additional
96-family assessments in [delayed](delayed/CONFIRMATION.md) and
[corruption](corruption/PROTOCOL.md) have separate selection rules.
Equal denominators do not make those panels interchangeable.

## Input check

The [local comparison](../../../sss_integration/test_structured_execution_inputs.py)
reconstructs the clean training streams three ways on CPU. It uses
the [packed loader](../../../sss_integration/structured_horizon.py),
the [clean condition](../../../sss_integration/structured_corruption.py)
and the indexed bank used in [continued teaching](../../../sss_integration/structured_delayed.py).
For each of orders 7310 and 7311 it checked 12,288 batches of eight
over the same 768 practice questions, including repeats. The prompt,
answer and stop, support index and two per-row teaching signals agreed
element by element and in dtype for every batch. Both orders matched
their respective saved digests and differed from each other. The
validation fingerprint agreed. Regenerating each 30,451,712-weight
initialization matched the corresponding saved model identity.

These checks use the [7310 reference](full-tuning/runs.jsonl) at
`6dfa23c`, the 7311 repeat record at `4701560` and the clean GPU
counts at `2b639f4`. They do not independently authenticate a
different execution from a counts-only file. No new training or
assessment examples were used to compare the curves.

The packed loader takes a 99-token slice of a 100-entry row
including its stored answer. Only the 99-token prefix enters
the model. Its CPU input strides were (100, 1) compared with
(99, 1) for the clean loader. The packed observer scores batches
of eight and the clean scorer uses 32. Software, devices and
execution details can also differ. The checks cannot identify
which difference, if any, changed learning.

For a matched repeat, keep separate records for each GPU type,
PyTorch and CUDA build, precision settings, loader and evaluation
batch size. Compare the initial and post-restart model digests,
order and panel digests, then the first scheduled divergence in
model and answer behavior. Re-score a common frozen checkpoint
at both batch sizes to separate scoring effects from changes in
the weights. Compare initialization and order within each complete
grid before comparing across grids. A diagonal advantage on one
execution alone cannot establish a general rule about seed pairing.

Run the three checks from the repository root with PyTorch installed.

```sh
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -m unittest sss_integration.test_structured_execution_inputs
```

## Locked follow-up on numerical agreement

The [crossed GPU results](corruption/CROSS.md) already differ by
the second update in one matched cell. Separate two possible sources
of differences within one software build. These are reproducibility
diagnostics on practice and recurring development examples only.
No new validation selection or comparison of training quality.

* Starting from each of 7310 and 7311, use both orders for exactly
  two full taught packet updates, FP32, 30,451,712 parameters, eight
  examples each, the original AdamW and clipping. Run indexed,
  packed, clean and a second indexed replay independently. Match
  initial weights, training tensor values and dtypes. Compare whole
  model and AdamW moment hashes at each step, losses and gradient
  norm. Require the duplicate to agree exactly and require changing
  the order to change the model digest as a sensitivity check.
  Count discrepancies even if small. The test excludes the effect
  of later examples, training duration and checkpoint reload.
* Separately, take both existing 7311 taught packet endpoints
  (repeat and new) at 12,288. Evaluate the same 48 development
  families in view-major order with batch sizes 8, 32, 8. Count
  per-stage changes in top row, auxiliary location and answer
  symbol. Report maximum logit differences, true margins, final
  generated symbol and stop changes, gained and lost whole groups,
  relevant and nuisance edit scores. Require the repeat of eight
  to match bitwise and check frozen hashes. Require the scan and
  deterministic wrong controls, a working learned reader and the
  earlier failed reader as separate anchors. A discrepancy in logits
  alone is insufficient to attribute a behavioral difference.
* Use deterministic CPU execution with two threads first. Keep each
  execution stack separate. Run at most 20 minutes per invocation
  and export aggregate results only. A match here cannot rule out
  other hardware, software, kernel or longer trajectory effects.

[Runner](../../../sss_integration/structured_execution.py) ·
[Input disruption, symbol perturbation and replay tests](../../../sss_integration/test_structured_execution.py)

Use the two original 7311 packet run directories and a fresh output
directory. The packed training comparison uses only the first 768
practice records. One epoch fixes the first two minibatches.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_structured_execution
python -Bu -m sss_integration.structured_execution "$OUT/training.json" training
for mode in repeat new; do
  python -Bu -m sss_integration.structured_execution "$OUT/$mode.json" "$mode" --root "$ROOT/7311/packet_on-$mode-main"
done
```
