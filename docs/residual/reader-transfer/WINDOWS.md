# Which reads have to move together?

[Exchanging a projected read at block four](paired/INTERVENTIONS.md)
rarely transferred answers even when removing it destroyed almost
all performance. [Moving weights or values](paired/BINDING.md) gave
a similar result. A read can be necessary but require cooperation
from other reads. Test this on the same six frozen 30M endpoints
and all 48 development families, preserving the earlier failures.

## Intervention

Use four consecutive windows of two blocks each, 1–2, 3–4, 5–6
and 7–8. Test all 16 subsets. Pair each original with each of
the seven edits. Let the answer positions in each member of the
pair see the other member's complete prefix during exactly the
selected windows. Prefix means both request tokens and all 96
record tokens. Exchange their hidden states in both directions
before a window if and only if the selected side changes. These
causal prefix states cannot depend on the prompt or answer. Each
travels through the normal blocks under its own request and rows.
The answer prompt always continues in its original stream with
the history of reads it actually received. Reapply the schedule
on the second forward with each stream's own generated first symbol.
Never move prompt states, predictions, labels or readout weights.

The empty subset must reproduce the recipient and all windows must
reproduce the donor, **including stops and errors**. Reproduce
the original [free results](paired/BINDING.md) and verify model,
optimizer, checkpoint and validation identities. Apply the same
solver, dynamic wrong, fixed and permuted controls. Score key,
relation and needed fact separately and include order, IDs,
irrelevant change and alternative path as invariance tests.
Keep all current negative readers. Label an endpoint ineligible
for a sufficiency claim unless it solved at least 44/48 free groups
and 44/48 pairs on every causal edit. No selection by hybrid scores.

## Criteria

Report both directions correct for donor and for recipient, flips,
donor margin, directional counts and transfers conditional on the
free pair being correct. Require both directions on **all seven edits**
for the joint family count. Preserve every subset, including those
that recover an answer lost with more reads. Record losses and gains
from adding one window to each of eight subsets without it. Summarize
its mean incremental effect by averaging first within predecessor
size then across the four sizes. The four contributions must sum
to the full minus empty success count. These are contributions
under a specific intervention and need not be nonnegative.

Primary comparisons are windows 2+3 versus 2 alone and versus 3
alone, separately for each eligible reader. Require five points
and a positive lower paired limit for both differences and at least
44 joint families for evidence these two windows suffice together.
Compare early (1+2) versus late (3+4) separately. Use the same
2,000 family draws and seed as [exchange](EXCHANGE.md). Give the
smallest subsets with at least 44 joint families as exploratory
descriptions only. Full exchange is a wiring control. Report an
empty list if no proper subset qualifies. This study cannot isolate
a specific record or estimate independence across training seeds.

Reuse the 7611 and 7311 [binding assignments](BINDING.md), CPU FP32,
batch eight, two threads, deterministic, no optimization. Cap at
45 minutes per checkpoint and 4 MB aggregate per reader. Preserve
the counts and time for failures and do not run protected evaluation.

## Reproduction

[Intervention](../../../sss_integration/reader_windows.py) ·
[Independent prefix replay test](../../../sss_integration/test_reader_windows.py) ·
[Audit](../../../tools/residual/reader_windows.py) ·
[Increment tests](../../../sss_tests/test_reader_windows.py)

Use `2953525` and the original [six endpoint assignments](paired/BINDING.md).
Run once per model with CPU PyTorch 2.7.1+cu118 in FP32. In the output
integer mask, bits with values 1, 2, 4 and 8 denote windows 1–4 in
depth order. For example 6 exchanges windows 2 and 3.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=2
python -B -m unittest sss_integration.test_reader_windows sss_integration.test_reader_exchange
python -Bu -m sss_integration.reader_windows "$ROOT" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
python -BS -m unittest sss_tests.test_reader_windows sss_tests.test_reader_binding sss_tests.test_reader_exchange
python -BS -m tools.residual.reader_windows "$OUT/summary.json" --source "$OUT"
```
