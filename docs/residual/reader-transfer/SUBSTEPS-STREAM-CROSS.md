# When did changing the practice stream matter?

**Prospective comparison.** On fresh examples of practiced orders,
changing the stream from the start raised both readers from about
10% correct to at least 94%. On B then A, the order missing from
practice, one reader answered more examples and the other answered
fewer. The results below motivated this test. No crossed
continuation was used in designing it.

The [practice-order experiment](SUBSTEPS-ORDER.md) changed minibatch
partners and the order of examples from the first update. The
[single reads](paired/substeps/ORDER-12288.md) and
[field practice](paired/substeps/ORDER-24576.md) show when earlier
skills differed. A difference at those checkpoints cannot tell us
which stage accounted for the eventual composition scores.

## What was already known

These are unrotated packet readers at 49,152 updates. Familiar orders
are AA, AB and BB. An original needs the correct answer and stop.
A strict group must pass all six views. Both panels are development
data. The untouched evaluation bank stays closed.

|Initial weights|Practice stream|Panel|Familiar original / 1,728|BA original / 576|BA strict / 576|
|---:|---:|---|---:|---:|---:|
|7613|7613|fresh|170|47|0|
|7613|7613|validation|177|42|0|
|7613|7612|fresh|1,636|155|20|
|7613|7612|validation|1,655|133|16|
|7614|7614|fresh|170|52|0|
|7614|7614|validation|150|41|0|
|7614|7612|fresh|1,712|39|2|
|7614|7612|validation|1,721|38|2|

The endpoint records are linked below.

- 7613 on 7613 at [36,864](paired/substeps/compare-7613-packet-staged-36864.json) and [49,152](paired/substeps/compare-7613-packet-staged-49152.json)
- 7613 on 7612 at [36,864](paired/substeps/order-7613-7612-0-36864.json) and [49,152](paired/substeps/order-7613-7612-0-49152.json)
- 7614 on 7614 at [36,864](paired/substeps/compare-7614-packet-staged-36864.json) and [49,152](paired/substeps/compare-7614-packet-staged-49152.json)
- 7614 on 7612 at [36,864](paired/substeps/order-7614-7612-0-36864.json) and [49,152](paired/substeps/order-7614-7612-0-49152.json)

## Keep the starting weights fixed within each comparison

Here own means the stream matching the initial weights. Common means
stream 7612. Analyze 7613 and 7614 separately. Use both verified unrotated field parents
at 24,576 per initialization. One comes from single-read and field
practice on its own stream. The other followed the same curriculum on
7612's stream. Within each parent fork only the minibatch stream during
the composition stage. Preserve every weight, AdamW moment, clock, PRNG
state and initial composition cursor. Keep original batches, objective,
precision, architecture, token budget, no BA practice, development
panels and evaluation. Match the training device and software and check
determinism against the existing runs. Verify initial model,
continuation identity and matching generated order against the intended
stream before updates.

|Single and field practice|Composition practice|Required runs per initialization|
|---|---|---|
|Own|Own|Existing baseline|
|Own|Common|New|
|Common|Own|New|
|Common|Common|Existing shared stream|

Use [phase zero](../../../sss/suites/ascii_school/reader_substeps_order.py) only,
fixed in advance. Verify the multiset of examples and minibatch
membership at every reading and across whole epochs. Endpoints can fall
partway through an epoch. If membership or exposure differs, report that
and describe the intervention as a stream change. Comparing the two
phases of experience cannot separate single and field practice from one
another. Each saved parent includes optimizer history.

## What to compare

Use all four combinations for each of the two initializations. Read at
36,864 and 49,152 updates. Do not extend only one arm or stop at a loss
threshold. Fixed cost for the four new continuations is eight blocks of
12,288 updates. Confirm the diagonal readings match the published
aggregates from the identical apparatus. Any failure of the identity
check leaves the comparison incomplete.

Use the same groups for the four cells. Primary outcomes at 49,152 are
exact familiar originals of 1,728 and strict omitted BA groups of 576,
reported separately on the fresh and validation panels. At a fixed
prefix compare common minus own composition. At a fixed composition
order compare the two prefixes. Show both conditional differences and
their difference within each initialization. Pair counts by group and
show both gains and losses. For uncertainty resample whole tables in
matched quadruples with 2,000 draws. Use the 2.5th and 97.5th percentiles
with the [same random seed](../../../sss/suites/ascii_school/learned/statistics.py)
for identical table orderings. These intervals describe the tables
within a training history. Check whether the same successes persist across
readings. Keep BA originals, first and second locations, joint exact and
the corresponding interventions as diagnostics. Keep strict familiar,
practice and validation curves. Never pool the two initializations or
select the highest reading. A gain on familiar orders does not establish
transfer to the missing order.

If the outcome follows composition on both parents, later practice can
account for the measured difference. If it follows the prefix on both
streams, the saved state has lasting influence. Opposite directions
indicate interaction. Do not force a binary answer or call small
differences equivalent.
