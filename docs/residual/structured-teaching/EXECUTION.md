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
