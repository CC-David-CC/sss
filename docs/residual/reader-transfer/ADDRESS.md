# Teaching an address and teaching a value read

This replication and intervention follow the [7611 screen](CREDIT.md).
We saw 1,143 of 1,152 strict groups retained on the packet model with
native location supervision. The matched sequence model retained none
even though it assigned 99.3% mean attention to the correct record at
block four at the end. Its [development replay](FIELD.md) concentrated
on relation tokens. Forcing payload access on a frozen sequence model
failed all 48 development groups. The first shifted packet endpoint
was interrupted during serialization after zero validation groups
at all seven readings. Its replay is pending. Treat the native
location gain and sequence failure as hypotheses.

## What will distinguish the explanations?

The packet reader uses one field to address a different field.
An ordinary causal reader uses the same token for key and value.
On a sequence reader, loss on a whole record can be satisfied without
attending directly to the value. Measure whether training with a
specific field target changes this. The sequence model remains an
ordinary causal learner with unrestricted prefix reads. No inference
time selector, value replacement or label is supplied.

Use new training and validation tables. Apply the [one-call generator
and solver](../../../sss/suites/ascii_school/reader_compose.py) to
64 practice and 48 validation tables with the same balanced census of
12 keys by two operations. Retain the same order, alternate input,
new key and relation contrasts, whole generated symbol and stop.
Use [graph_at](../../../sss/suites/ascii_school/structured_teaching.py)
starting at index 210000 for practice and 212016 for validation.
Use the original table and an independent reordering seeded by
`address-1/{split}/{index}`. Reject any repeated graph topology or
ordered duplicate, including against the earlier one-call screen.
Use the first admissible attempt up to 100. All endpoints occur
twice per table per view. No original protected data or noised
copies of evaluation cases enter training.

## Matched arms

Use seeds 7612, 7613, 7614. For each seed start every arm from the
same fresh 30,451,712 weights and the same 12 independent epoch
permutations from a persistent Python Random seeded by the model seed.
Interleave starts by rotating the list below left by one place for each
successive seed. One device per seed. Use ordinary exact backprop,
FP32, the same AdamW, clip, batch eight, measurements at 0, 96,
288, 576, 1,152, 1,728 and 2,304 updates. Complete all steps regardless
of fit. Each sees 1,843,200 input positions. Preserve restart checks,
models, optimizer counters, RNG, cursor and hashes. Measure elapsed,
training, probe and checkpoint time separately. Use at most 60 minutes
of training and measurement and 400 MB of checkpoint output per arm.

1. Packet native row
2. Sequence native row
3. Sequence payload
4. Packet shifted row
5. Sequence shifted row
6. Sequence shifted payload
7. Packet baseline
8. Sequence baseline
9. Sequence relation
10. Sequence shifted relation

Every model receives the same token and trace losses. The baseline
has no additional gradient. Each other intervention adds 0.25 times
the negative log mean probability across heads on the named target
at block four for the answer prompt. Use the original 1e-12 clamp.
Row sums all four tokens for sequence and uses the packet's own row
mass for packet. Field targets use just the relation or payload position
of that row. Never renormalize after excluding other tokens. Shift
by one within each practice batch to retain label counts. Measure
accidental matches. Compute losses and gradient norms on practice.
Verify the auxiliary probability agrees with the ordinary forward.
Keep the choice of field separate from the amount of supervision.
A field-specific hint supplies additional structure and is an intervention
within the sequence model. The matched architecture comparison is
row with row. Training order differs from the original 7611 screen.

## Gates and uncertainty

Use groups solving all five views at both final readings out of 1,152
as the endpoint. Show fit, diversity, losses and recoveries, time to
first and sustained success, original and edited behavior, aligned
attention and helper accuracy at all four stages. Keep the independent
oracle, blind, constant, identity and shifted-table controls. Confirm
the positive solver at 100% and each negative at most 5% strict in
every seed. Learned task success requires at least 90% retention
on each seed and all controls. Failing this blocks interpretation
as a reliable learned operation. Report failed conditions and missing
endpoints. Do not substitute a best checkpoint.

Primary contrast is packet native row minus packet shifted row.
Require at least five percentage points over both shift and baseline
on every seed, plus a positive lower limit of a descriptive paired
interval. The matched sequence row result and failure to reach 90%
on every seed are reported separately. For the value-read hypothesis
require at least 90% retention with payload and five points over
row, relation and shifted payload on every seed. Compare both shifted
field targets to their correct counterparts even if all fail. Give
per-seed values and 2,000 crossed resamples of seeds and 48 tables
with seed 7612 keeping keys, relations, views and comparisons paired.
Report time per retained group only with a positive denominator.
These are exploratory comparisons after search. Even a replicated
gain still needs tests of novel computational composition, withdrawal
and independent transfer. This branch does not change earlier protocols.

[New graph families and schedule](../../../sss/suites/ascii_school/reader_address.py) · [Balance, disjointness and replay](../../../sss_tests/test_reader_address.py)

```sh
python -BS -m unittest sss_tests.test_reader_address sss_tests.test_reader_compose
```

## Execution

[Practice adapter](../../../sss_integration/reader_address.py) · [Field and gradient tests](../../../sss_integration/test_reader_address.py) · [Shared optimizer loop and checkpoint](../../../sss_integration/reader_credit.py)

Use the [single-operation environment](CREDIT.md#local-execution).
Set a new output directory per seed and follow `rotation(seed)` above.
The sequence adapter recomputes block-four probabilities from the
same query and key projection, checks against the native mass and
removes the measurement hook before evaluation. For matched sequence
cost it builds all three gradient paths, weighting the inactive ones
by zero. Packet attention has only the record path. Report the extra
sequence cost separately from the free forward. An optional dedicated
`--checkpoint-fd` uses the [same verification](CREDIT.md#streamed-checkpoints).
Keep each endpoint and the seven readings for the audit.

```sh
python -BS -m unittest sss_tests.test_reader_address sss_tests.test_reader_credit sss_tests.test_reader_compose
python -B -m unittest sss_integration.test_reader_address sss_integration.test_reader_credit sss_integration.test_reader_compose
python -Bu -m sss_integration.reader_address "$ROOT/$seed/$cell" --seed "$seed" --cell "$cell" --device cuda
```

## Paired reduction

[Reducer](../../../tools/residual/reader_address.py) · [Rotation and resampling tests](../../../sss_tests/test_reader_address_report.py)

Supply complete rotations only. For example, `--rounds 3` includes the
first three scheduled cells of each seed. Show paired intervals only
when every contrasted cell exists on all three seeds. Keep incomplete
and interrupted cells separately. Each draw samples three seeds and
48 table indices independently with replacement and uses every crossing
once, including repeated draws. Report the three per-seed differences
in retained groups and the 50th and 1,950th sorted totals out of 3,456.
Control failures disqualify a gain even if its interval is positive.

```sh
python -BS -m unittest sss_tests.test_reader_address_report sss_tests.test_reader_credit
python -BS -m tools.residual.reader_address "$OUT/address.jsonl" --source "$ROOT" --rounds 10
python -BS -m tools.residual.reader_address "$OUT/address.jsonl" --rounds 10
```
