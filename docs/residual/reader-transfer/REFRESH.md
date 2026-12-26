# How much of another request's memory must be rewritten?

The first [crossing](CROSSING.md) run on the 7611 packet row
reader gave 47/48 complete families under same-request values and
zero with the other request's values. In the latter condition it
answered both members correctly on 162/192 key pairs and 8/192
relation pairs. This suggests two possibilities. The recipient
might need a new representation of the one requested payload, or
the previous request might leave interfering information in other
records too. Test the smallest addressable unit in this architecture.

## Recompute one record

Retain the entire crossing design on all **four** frozen packet
models. The two sequence controls do not have independent record
writes and remain in the preceding comparison. Use the same 48
development families, 768 calls per model, both directions and both
orders. The new intervention supplies external recomputation, with
no optimization or ground-truth answer in the ordinary forward.

For recipient A0 and donor B1 the target is A1. On the recipient
keep every native address computation. Supply record values from B1
in every prompt and stop read. To refresh a record, take **only**
that donor row with its original positional embedding. Recompute
its eight successive projections with header A. The writer sees
six tokens, two for the request and four for the record. It never
sees an answer prompt, generated answer or correct value label.
Replace only the corresponding projected values of B1 for the
recipient's reads. Prefix writes remain unchanged. Verify the
isolated operation against a full recomputation in separate tests.
Reversing the batch pairing must reverse its effects. This relies
on independent packet writes and identical row order in a crossing.

## Policies

Measure each policy on every joint family. Produce one top location
at block four from ordinary A0 without any patched reads. It uses
the original table and the same addresses, with a different payload
dictionary. Repeat for every recipient. Hold this prediction fixed
under the interventions. Include this pass in costs.

* Reproduce the unchanged free generations, all stale and all
  refreshed reference counts from the crossing study. Count these
  separately from partial refreshes.
* Refresh the predicted row. Compare to moving that prediction
  cyclically one record forward, to the same rewrite with the
  stale header B and to using the old A0 payload on the selected
  row. Match the size of the isolated writes exactly.
* Separately use the true recipient location, the old donor
  location and a third address. Choose the third by taking the
  lexicographically first source and relation pair outside both
  requests so the row moves correctly under order changes. These
  are oracle interventions. Recompute two records for the paired
  A+B and A+third comparisons. Never credit these to a free model.

## Decisions

Primary endpoint is complete families out of 48 as in crossing.
Show every arm, individual answers, locations, both-correct,
invariance, flips, margins and paired regressions and gains.
Give paired intervals on 2,000 family draws as in crossing.
Require previous free and same-request controls at 44 families,
solver 48, negative controls at most two and exact reproduction
of previous measurements before interpreting a change. Eligibility
also requires at least 44 families on the full refresh. A learned
single-row recovery must solve at least 44 and beat all stale,
shifted prediction, stale header and old payload by five percentage
points with positive lower paired limits. Test oracle A against B
and third using the same criteria. Compare A+B to A and to A+third.
Only an advantage over both of five points with positive lower
limits favors special interference from B. Report ceiling cases.
Preserve failed readers and control failures. These repeated families
and oracle diagnostics cannot establish independent generalization.

Use crossing CPU FP32 settings, deterministic PyTorch 2.7.1+cu118,
two threads per reader, batch eight, 45 minutes and 4 MB aggregate
per model. Time all phases. This estimates sufficiency under a
controlled replacement. No latency or training speed claim follows.

## Reproduction

Use `d61fd8a` with the four packet assignments from
[crossing](paired/CROSSING.md), the original sealed inputs and an
empty output directory. The reducer replays the checks on the
preceding aggregate and requires exact agreement with the free,
stale and same-request answers, source counts and edits. The stale
header must reproduce the stale predictions even after an isolated
rewrite. Timing covers the prediction pass once per model.
Per-policy seconds include writing and generation.

[Selective writer](../../../sss_integration/reader_refresh.py) ·
[All 24 slots and reversal tests](../../../sss_integration/test_reader_refresh.py) ·
[Audit](../../../tools/residual/reader_refresh.py) ·
[Comparison tests](../../../sss_tests/test_reader_refresh.py)

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_refresh sss_integration.test_reader_crossing
python -BS -m unittest sss_tests.test_reader_refresh sss_tests.test_reader_crossing
python -Bu -m sss_integration.reader_refresh "$ROOT" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
python -BS -m tools.residual.reader_refresh "$OUT/summary.json" --source "$OUT"
```
