# Can another read replace a removed contribution?

On the 7611 packet row reader, [removing block four's prompt
read](paired/INTERVENTIONS.md) lost every complete family. The
7311 repeated-practice packet reader lost none. Both used evidence
across [several blocks](paired/WINDOWS.md). Separate joint dependence
from the ability to adapt when the original read stays unavailable.
This is a short, destructive intervention **on temporary clones only**.
It cannot promote an earlier failed branch.

## Matched readers and evidence

Start separately from the two 30,451,712-weight readers above and
two failures from the same 7611 screen, packet baseline and sequence
row. Verify the archived identities, reproduce free behavior and
single removals on all 48 original development families. Keep each
source intact. Freeze one common practice stream and a separate
fresh 48-family development panel before measuring responses.
Use the [structured generator](../../../sss/suites/ascii_school/structured_teaching.py)
with practice indices 245016–245783 and validation indices
247008–247055, all seven usual edits on validation. Reject overlap
by topology with both sources' practice and development families,
including changed edges, and between all new graphs. Use the first
permitted generation attempt within 100 per index. Preserve balanced
endpoints, placements and relations, record count and degree. No
protected evaluation. Use Python Random(7661) to permute all 768
practice items once. No new item appears twice in practice.

## Intervention and time

Modify only the projected attention contribution at the answer
prompt, before residual addition, on every forward including stop.
Each policy runs all the normal blocks, using the same inputs and
batch sizes. The answer and stop objectives receive ordinary exact
gradients. The policies remain active during practice and validation.

| Policy | Block 4 | Block 6 |
|---|---|---|
| Sham | Own | Own |
| Four | Zero | Own |
| Six | Own | Zero |
| Both | Zero | Zero |
| Substitute | Reuse block 3 prompt contribution | Own |
| Permuted | Same as substitute, rotate features by half the width | Own |

Use the already computed block-three vector including its output
projection. Keep gradients through this path. Never use a later
activation to change an earlier computation. Keep block four's
residual stream, feed-forward network and writes to memory. A zero
here removes one prompt contribution, not the entire block.
Check the original free prediction, sham and each single removal
against [the earlier results](paired/read-interventions.json).

Each policy gets a fresh AdamW, learning rate 0.0003, betas 0.9
and 0.95, weight decay 0.01, clip one, batch eight, FP32. No hints.
Complete 96 updates, 76,800 positions and 1,536 target positions
per clone. Measure before optimization, at 24 and at 96. Keep loss
on practice, sample retention on the first 48 practice inputs,
model identities, validation behavior and timings. After 96 also
restore ordinary wiring without changing the updated weights and
measure both panels again. No early stop on performance. Include
one exact two-step split replay with optimizer and RNG per policy.
These are disposable probes of sealed endpoints. Keep aggregate
measurements and digests. Recompute a probe from its original parent
for reproduction. The clones are never continuation checkpoints.

## Comparisons

Use exact generated payload and stop. Report both-correct and flips
on all edits, strict groups, retained, lost, gained and recovered,
margins and top row at block four. Native location can still be
measured even when its projected read is removed. Require solver
48 and constant, blind, dynamic wrong and permuted controls at most
two strict families per panel. Require 44 free families per panel
to interpret recovery. Negative learners test acquisition and
collapse only. A failed replay bars interpretation for that reader.

Primary on the fresh panel is the **immediate** loss versus sham
for four, six and both, plus both versus each single. Compare
substitute to four and permuted at zero and after 96. Require at
least 44 successes and a five-point advantage with positive lower
limit over both for a substitution lead. Count sustained recoveries
only among sham-correct groups broken at zero, correct at both 24
and 96 under intervention. A recovery lead needs 44 strict at both
later readings, at least five points of sustained recoveries and a
positive lower limit for improvement over the damaged start at both
readings. Compare to continued sham, and report any cost of restoring
the original wiring. Show the same results on the old panel separately.
Use the same paired family draws as [exchange](EXCHANGE.md). These
intervals are descriptive over 48 families, conditional on one
checkpoint per policy. No anatomical or architectural ranking.

Use deterministic CPU PyTorch 2.7.1+cu118, two threads, at most 45
minutes and 4 MB aggregate per policy and reader. Separate evaluation,
training and replay time. If a diagnostic fails preserve the failure
and continue the independent cells.

## Reproduction

Use `990d450` for [data](../../../sss/suites/ascii_school/reader_recovery.py)
and `24fc825` for [interventions and training](../../../sss_integration/reader_recovery.py).
Use the same CPU environment and hashes as [exchange](EXCHANGE.md).
The practice order digest is
`178e75af83d567eeb2f63dd13890c795d8a5c985cfccd695388e3ee49b74e9cf`
and the fresh panel digest is
`50a4bad3b73b1cdece46eb404901132bc245f513e85f3dc0182e0ea8fd99105e`.
Each arm starts in a separate process. The diagnostic hint loss
is logged with coefficient zero. There is no gradient from hints.
Use the four names in READERS and the six names in ARMS. Keep the
individual probe outputs private. The [reducer](../../../tools/residual/reader_recovery.py)
requires all six policies for a reader, removes individual outcomes
and verifies against the earlier assessments. A contrast named
left minus right counts gains from right to left. Elapsed through a
reading includes cloning and restart. Selection of inputs, original
archive checks and the final restored-wiring probe are extra.

[Tests of masks, substitutions, gradients and restart](../../../sss_integration/test_reader_recovery.py) ·
[Panel and paired scoring tests](../../../sss_tests/test_reader_recovery.py)

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_recovery sss_integration.test_reader_exchange
python -BS -m unittest sss_tests.test_reader_recovery sss_tests.test_reader_exchange
python -Bu -m sss_integration.reader_recovery "$ROOT" "$OUT/$reader-$arm.json" "$reader" "$arm" "$SHA256"
python -BS -m tools.residual.reader_recovery "$OUT/recover-$reader.json" "$reader" --source "$OUT"
```

The original runner times the empty step-zero loop and gradient
clearing. The first audit expected a literal zero in that timer and
rejected the sham receipt. Keep the original measured seconds.
Check zero updates by the step, exact model identity, restored empty
optimizer and absent interval losses. Bound the empty-loop time by
elapsed time excluding setup and the initial probe. No outcomes,
policy budgets or decision rules change.
