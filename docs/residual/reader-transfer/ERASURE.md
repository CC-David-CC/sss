# Does a second write remove interference or supply useful content?

In [two-address selection](paired/RETARGET.md), Repeat solved two
of 48 new families when the helper rewrote just the current address
and all 48 when it also rewrote the previous address. The other
request may leave a competing value, or the network may need
information in the updated value itself. Test both explanations
with identical addresses and frozen models. This is separate from
[deciding when to spend an extra write](WRITE-BUDGET.md).

## Frozen inputs and execution

Use every packet endpoint from the two-address study, including
both failed readers. Keep Repeat as the primary. Use independent
development indices 260016–260063 with the same first-legal
generation, exclusions and complete packed practice topology check
as the limited-write study. Additionally exclude both limited-write
panels including edited topologies. Use the crossed questions
at these new indices and freeze the panel and ordered input hashes
before running any model. Balance original payload, support and
relation. Each family supplies 16 calls covering both request
directions, two codebooks, order and changes to key or relation.
Do not expose target values, correctness, or oracle locations to
the intervention. No practice updates. Keep these inputs separate
from the protected bank.

Use the [frozen helper](../../../sss_integration/reader_retarget.py)
to choose the current and previous records. Keep its collision
resolution. Start with donor values on all 24 records and rewrite
the current one with the new request and donor record at all eight
blocks. At the previous address compare these five actions.

* Leave the old vector untouched.
* Zero the vector. Leave attention probabilities unchanged at
  this read. Subsequent query states can change.
* Insert the mean of the other 22 donor vectors excluding the
  current address and the address being acted on.
* Recompute the donor record with the new header.
* Recompute it with the previous header as a sham.

Apply each of the last four actions separately at the previous
address offset by one cyclically, skipping the current address.
Also zero the current address while leaving the previous one stale.
Include an intervention with zero at the previous address in blocks
one through four only, and another in five through eight only.
In both cases the remaining blocks retain the stale vector there.
Include ordinary free, stale crossing and full recomputation.
Use the same cached projected values on answer and stop calls.
Compute both isolated rewrites even where a vector is discarded.
Interpret differences at equal forward counts. Report actual costs.

## Predictions and controls

Count strict families with every answer and stop correct. Report
all comparisons with paired differences, gained, lost and retained,
and intervals from 2,000 paired draws of 48 families with replacement
from Random(7689), sorted indices 49 and 1,949. For all choices
give original answer counts over 768, both correct and flips for
each edited pair, order invariance, margins, location accuracy
and concentration. Split answers by changed header field. Report
partial erasures descriptively. Do not select a block after testing.

Require scan 48/48 and at most two strict for blind, own, shifted
and constant. Require full recomputation to reproduce both free
tokens in the corresponding codebook and the two previous-header
shams to reproduce the single-write tokens. Require free and
two correct-address writes each solve at least 44/48. Require
at least five extra families with two writes over both single
and offset writes, with positive lower bounds. Otherwise report
insufficient discrimination or failure of the respective control.

Primary test on Repeat asks whether **zeroing the previous value**
recovers at least 44/48 and adds at least five families over each
of leaving it, zeroing the offset and zeroing the current address,
with positive lower bounds. Report the paired loss relative to
two writes even at ceiling. Separately test whether recomputation
beats both zero and mean replacement at the previous address by
at least five with positive lower bounds. Report both flags and
all failures. A zero-vector failure alone could reflect abnormal
activation scale. Neither result identifies a unique stored code.
These exploratory intervals condition on the chosen reader and
omit uncertainty from searching interventions and seeds.

Use deterministic CPU FP32 PyTorch 2.7.1+cu118, two threads, batch
eight and the same verified archive and model checks before and
after inference. Allow 45 minutes and 4 MB of aggregate evidence
per reader. Preserve incomplete attempts separately.

## Frozen panel and checks

The [generator](../../../sss/suites/ascii_school/reader_erasure.py)
passed the complete [packed practice](WRITE-BUDGET.md#panel-check-before-any-30m-inference)
exclusion check. Family fingerprint
`c5c1fa0f00da95d8fa71b4a0a509af18049ac0683e493f98115cce8d0bbc2180`.
Ordered input digest
`97eb559fcaebb48c9318abeb428a1feff591d43b1fbfe59860c6b7fce073a6f1`.

[Oracle checks](../../../sss_tests/test_reader_erasure.py) ·
[Projected value interventions](../../../sss_integration/reader_erasure.py) ·
[Layer, address and replay tests](../../../sss_integration/test_reader_erasure.py)

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -BS -m unittest sss_tests.test_reader_erasure
python -B -m unittest sss_integration.test_reader_erasure
```

Use the [runner](../../../sss_integration/reader_erasure_run.py) once
per reader with the same stream and four checkpoint argument sets as
[limited writes](WRITE-BUDGET.md#local-reproduction). Use a new output
directory. Each intervention reruns both generated positions. A cached
value bank for each donor is shared across interventions. The first
entry of `by_request` counts key changes, the second relation changes.

```sh
python -Bu -m sss_integration.reader_erasure_run "$ROOT" "$PACKED" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
```

The [aggregate audit](../../../tools/residual/reader_erasure.py) checks
the four source identities, request and edit counts, concentration,
sham agreement, family turnover and both decision rules. The intervals
require paired replay to regenerate from scratch. Use the complete
output directory for the first invocation, then check the aggregate
independently. Keep failed controls in the report.

```sh
python -BS -m unittest sss_tests.test_reader_erasure_audit
python -BS -m tools.residual.reader_erasure "$OUT/erasure1.json" --source "$OUT"
python -BS -m tools.residual.reader_erasure "$OUT/erasure1.json"
```
