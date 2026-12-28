# Does second-row credit change the optimizer step?

**Yes, on one practice batch.** Linking the second-row prediction
to the first read and then cutting just that gradient path gave
identical forward losses but different AdamW steps. Their distance
was 18.9% of the length of the linked step. The wrong example's
prompt also produced a large change relative to the original reader.
A change in update direction alone cannot establish useful learning.

## What was held fixed?

This is a software check on a randomly initialized 30,451,712-parameter
packet reader. All comparisons reset to the same weights and empty
AdamW state. No continuation or development result enters the check.
Each case takes one actual optimizer step and discards the weights.

We used model seed 7716 and the first eight two-operation practice
requests of the [staged stream](../../../sss/suites/ascii_school/reader_substeps.py)
for seed 7612, starting at zero-based batch index 24,576. Only the
choice of examples came from that stage. The reader had no earlier
practice. The [generator and oracle](../../../sss/suites/ascii_school/reader_compose.py)
exclude BA from the practice stream.

The [adapter](../../../sss_integration/reader_trace_credit.py) applies
the [second-row scorer](TRACE-LINK.md) at blocks six and eight during
one training call. The [original update](../../../sss_integration/reader_ordered.py)
still trains every weight on the answer and stop, the auxiliary loss
with coefficient 0.25, and the two native locations with coefficient
0.125 each. Gradient norm clipping at one precedes AdamW with learning
rate 0.0003, betas 0.9 and 0.95, and weight decay 0.01. We removed the
scorer after each call. The adapter adds no parameters and leaves the
ordinary evaluation path unchanged.

## Matched comparisons

For each row the first mode supplies the reference vector. Relative
distance is the L2 norm of the difference divided by the norm of
that reference. We compare the gradients **after clipping** and the
signed parameter changes **after AdamW**, including decay. The two
vectors in each comparison include every trainable parameter.

| Reference | Comparison | Gradient cosine | Relative gradient distance | Step cosine | Relative step distance |
|---|---|---:|---:|---:|---:|
| Local | Zero | 1 | 0 | 1 | 0 |
| Local | Offset | ≈1 | 1.28e−7 | ≈1 | 4.34e−6 |
| Local | Shift | 0.997153 | 0.075462 | 0.931059 | 0.371335 |
| Local | Linked | 0.997079 | 0.076427 | 0.930329 | 0.373298 |
| Linked | Detached | 0.998733 | 0.050339 | 0.982166 | 0.188862 |

Adding a zero term reproduced the ordinary gradient and update
exactly. Adding a common offset to all candidate scores left a small
numerical discrepancy in FP32. The largest component difference
between those steps was 0.00000216. A constant shift cancels in
softmax in exact arithmetic.

All six modes had answer loss 3.476270. The auxiliary loss was
4.018517 for local, zero and offset, 3.950424 for shift and 3.926250
for linked and detached. Only the last comparison keeps the
prompt-dependent scores identical while cutting the gradient to the
prompt through that term. Its gradient norm before clipping changed
from 77.024612 to 77.020676. Other paths to the same weights remain.

AdamW starts with empty moments here. The relative change in a
first step need not predict the size or direction of changes after
training. The [proposed matched comparison](TRACE-LINK.md#what-a-training-comparison-would-have-to-show)
still needs learned parents, equal exposure and retained unaided
answers on both meaningful and nuisance edits.

## Reproduce

Use [the checks](../../../sss_integration/test_reader_trace_credit.py)
with the original reader at `737f5b2` and the two new integration files
in this report's commit. Python 3.12.3 and PyTorch 2.7.1+cu118 ran on
one CPU thread with CUDA hidden. The full-width command took 30.12
seconds with peak resident memory 1,598,396 KiB, including imports,
reinitialization and measurement. This time is unsuitable for training
throughput comparisons.

```sh
export CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B -m unittest sss_integration.test_reader_trace_link sss_integration.test_reader_trace_credit
python3 -B -m sss_integration.test_reader_trace_credit
```

The eight smaller checks include a split restart for each of six
modes with inherited moments. The split probe compares model,
optimizer and RNG states, then clears its temporary optimizer.
The first test harness checked the step counter after this cleanup
and failed all six subcases. Checking each counter inside the update
before cleanup fixed the harness. All eight checks then passed.
The full-width command prints the two loss and norm triples followed
by gradient and update comparisons. The third element of each
comparison is the largest absolute component difference.
