# Does an uninformative answer target help?

Exploratory follow-up to [the 7611 screen](CREDIT.md). The shifted
block-six answer objective moved from 4 complete validation groups
at 1,728 to 228 at 2,304, losing all four. The correct target at the
same block gave zero on both measurements. This was a late change
in fit, without demonstrated retention. Register the follow-up before
any of the new [address replication](ADDRESS.md) training starts.
No inference about regularization, synthetic gradients or improved
generalization follows from that one observation.

## Paired teaching

Use the independent address generator, practice orders and model
initializations 7612, 7613 and 7614, 30,451,712 parameters, both
architectures. Complete the original address rotation unchanged.
Train this branch separately from scratch. Keep answer and auxiliary
trace losses and the same optimizer, FP32, batch eight, 100 positions
per example. Each model gets **4,608** updates (24 epochs) regardless
of fit. Keep the first seven address readings and continue every 576
steps through 4,608. Each sees 3,686,400 positions. The 2,304 reading
is a locked checkpoint comparison, never a stopping condition.

Attach one term to first-symbol logits at block six with coefficient
0.25 for every auxiliary arm. Use the frozen vocabulary and the
following cycle, alternating packet then sequence within each signal
and rotating by two cells per seed. Compute all terms for every
arm, weighting inactive gradients by zero. Use the same readout and
no support input at evaluation.

1. Zero extra gradient.
2. Correct practice answer, cross entropy.
3. Previous answer in the batch with circular wrap. This keeps
   the answer histogram and the accidental matches.
4. Uniform over the 12 valid answer symbols, cross entropy. This
   supplies the output alphabet and uncertainty without a request.
5. Independent answer from those 12 symbols, sampled by a dedicated
   Python Random seeded by 10000 plus the training seed. Record
   exact agreement and counts at each interval.
6. Label smoothing on the correct answer, 90% target and 10% uniform
   over those 12 symbols.

Include the original paired packet and sequence row and shifted row
address curves as references **through 2,304 only**. Record training
seconds, step and inference overhead, practice losses, whole-answer
fit and gradients. Limit a run to an hour and one 400 MB endpoint.
Check exact split replay including all random choices. Use the same
positive solver, negative controls and strict complete groups across
five views. Report late rises and regressions separately on repeated
practice and validation, stage by stage native mass, location, answers,
margins, diversity and edits. Exclude protected data throughout.

## Discriminating outcomes

Primary comparison is shifted versus zero, retained at 4,032 and
4,608 on 1,152 validation groups. Give the same comparison at
1,728 and 2,304. Contrast shift with correct, uniform and independent
random, then smoothing versus correct. Report differences on each seed
and the same crossed 2,000 draws as address. Separate arm-specific
time, update count and training fit. At common times of 300, 600, 900
and 1,200 seconds use the last two completed readings by that time,
without extrapolation. At first practice original fit of at least 25%,
50%, 75% and 95%, compare the strict accuracy at the crossing and the
number still correct one reading later. Mark absent crossings and
last-reading crossings explicitly. Compare elapsed time to fit and
distance above each fit threshold.

Require the address control gates and at least five points more
retention over zero on every seed with positive lower interval
for a lead. Require the same sign in comparisons at a shared fit of
at least 75% before attributing a benefit beyond faster acquisition.
If shift and uniform or random both improve similarly, investigate
uncertainty and optimization effects independently of correct labels.
If only shift helps, test batch dependence on another panel. If none
replicate, keep the negative result and compare the timing of location
and answer fit. These comparisons cannot settle whether DNI is a useful
regularizer. They do not replace experiments on synthetic credit.

## Run

[Order and independent draws](../../../sss/suites/ascii_school/reader_depth.py) · [Practice adapter](../../../sss_integration/reader_depth.py) · [Target and replay tests](../../../sss_integration/test_reader_depth.py)

Use the address environment and one new directory per cell named by
`rotation(seed)`. The independent target is one Python `randrange(12)`
draw plus 14 per presentation in order. The snapshot binds the draw
sequence by digest. The interval records include the twelve draw
fractions and the exact agreement fractions with shifted and random
labels. Multiply by eight times updates in that interval to recover
counts, rounding to the nearest integer. Uniform and smooth keep the
entire output vocabulary in the softmax denominator. An optional
`--checkpoint-fd` uses the same verification as the earlier screen.

```sh
python -B -m unittest sss_integration.test_reader_depth sss_integration.test_reader_credit sss_integration.test_reader_address
python -Bu -m sss_integration.reader_depth "$ROOT/$seed/$cell" --seed "$seed" --cell "$cell" --device cuda
```

## Reduction

[Reducer](../../../tools/residual/reader_depth.py) · [Matched fit and time checks](../../../sss_tests/test_reader_depth.py)

Pass one parent directory containing all seed subdirectories.
The audit rebuilds the fixed practice order, all independent random
labels and their overlaps with the correct answers. It checks
the smoothing mixture and binds per-table retained counts to each
interval. It reports all available paired effects at 2,304 and 4,608
by seed and across the same seed and table draws. Retain control
failures in the data. A descriptive difference alone cannot qualify
an arm as a lead.

The time readings include setup and every completed assessment
through the specified time. If fewer than two readings have finished,
retention at that time is unavailable. At a practice crossing, excess
is measured in correct answers above the nominal fraction of 1,536.
The next-reading intersection counts complete validation groups.
An absent crossing and a crossing with no subsequent reading remain
distinct even if validation accuracy is zero.

```sh
python -BS -m unittest sss_tests.test_reader_depth sss_tests.test_reader_credit sss_tests.test_reader_address_report sss_tests.test_reader_decoding
python -BS -m tools.residual.reader_depth "$OUT/depth.jsonl" --source "$ROOT" --rounds 12
python -BS -m tools.residual.reader_depth "$OUT/depth.jsonl" --rounds 12
```
