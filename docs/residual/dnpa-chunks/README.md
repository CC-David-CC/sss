# Checking recurrent credit through 64 steps

[Evidence index](../DNPA-EVIDENCE.md) · [Backward methods](../../../sss_integration/dnpa_chunks.py) · [Fixture](../../../sss_integration/test_dnpa_chunks.py) · [Aggregate measurements](metrics.jsonl)

**The four-step checkpointed reference matched full backpropagation.**
Injecting the exact future derivative at each cut recovered the full
parameter gradient to within 1.11 × 10⁻⁷ relative L2 error. This is an
arithmetic check. No student was trained. There is no benchmark panel,
transfer measurement or Level 0 score.

## What enters each derivative

Keep one version of a shared 128-wide nonlinear transition. Use seed
6204, 32 rows of random inputs, and two independent 32-class linear
readers with random labels. Read both at the end of every four steps.
Average each cross-entropy over the batch, sum the two losses and divide
by the number of chunks. Use the same draws and parameters for all methods
within a horizon. Measure error against the concatenated gradient of all
shared transition and reader parameters. Require relative error at most
0.00001 for checkpointing and reinjection.

For the oracle signal, branch **after** the two local reads. Retain the
derivative on a separate identity that only the next chunk consumes.
Run each chunk again with detached input, backpropagating its own two
losses and the derivative of later losses once. Never supply a future
signal to the last chunk. Accumulate parameter gradients without changing
the weights. The oracle needs a full backward pass before replay. A real
predictor would have to supply the missing signal without that access.

| Method at 64 | Transition calls | Relative L2 error | Cosine | Extra peak bytes | Wall ms |
|---|---:|---:|---:|---:|---:|
| Full graph | 64 | 0 | 1 | 2,418,688 | 9.13 |
| Checkpointed | 128 | 0 | 1 | 698,368 | 15.84 |
| Local losses per detached chunk | 64 | 0.15567 | 0.98790 | 396,800 | 10.70 |
| Final four steps alone | 64 | 0.96332 | 0.27000 | 330,752 | 3.30 |
| Inject stored exact derivatives | 64 | 0.0000001102 | 1 | 396,800 | 11.46 |

At eight steps the corresponding errors were 0, 0, 0.04198, 0.64629
and 0.0000000086. The suffix arm computes all forward losses but only
differentiates the final chunk. Chunk truncation keeps each local loss
and discards all derivatives crossing boundaries. High cosine can still
accompany substantial error.

The last row covers only replay. Add 64 transition calls to make the
targets, which occupy 245,760 bytes at 64 and 16,384 bytes at eight.
No predictor is allocated. Extra peak is PyTorch allocated memory above
each starting value, including gradients and temporaries. It excludes
resident model, inputs, target bank and existing reference tensors.
One synchronized GPU observation per method after eight-step warmup
cannot establish speed or memory scaling on a trained packet model.

## Reproduce

Code `6fc2018`. CPU tests used double precision, including a tighter
injection check, malformed derivative checks and a terminal-only case.
The measurements use CUDA FP32 with PyTorch 2.14.0+cu132. Run the
fixture on one allocated GPU. Compare numerical errors and call counts.
Times and allocator measurements can vary.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
CUDA_VISIBLE_DEVICES="" python -B -m unittest sss_integration.test_dnpa_chunks
CUDA_VISIBLE_DEVICES="$CARD" python -Bu -m sss_integration.test_dnpa_chunks --device cuda
```
