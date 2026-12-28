# Does fresh accuracy catch up after practice fit?

**Proposed test on the same three staged packet readers.** At
86,016 updates, seed 7613 answered 2,223 of 2,304 familiar
practice requests and 151 of 1,728 familiar fresh requests.
Seed 7612 answered 2,287 and 1,708 respectively. These two
readings motivated the design. The third seed had not reached
86,016 when we wrote it. We keep all three, including any
that lose accuracy. This is a follow-up on known development
tables, with no independent confirmation claim.

## Commitments before continuing

Finish the [persistence study](SUBSTEPS-PERSISTENCE.md) through
98,304 first. Preserve the [49,152 benchmark](SUBSTEPS.md),
the [practice-order comparison](SUBSTEPS-ORDER.md) and the
[frozen reader studies](../learned-composition/PLAN.md).
Give those studies their agreed slots. This separate follow-up
has four blocks per seed. Complete each three-seed cohort
in order 7612, 7613, 7614 before the next. A failed attempt
keeps its own receipt. Leave missing cells pending.

|Total updates|Composition updates|New positions since 98,304|Role|
|---:|---:|---:|---|
|110,592|86,016|9,830,400|Intermediate|
|122,880|98,304|19,660,800|First milestone|
|135,168|110,592|29,491,200|Intermediate|
|147,456|122,880|39,321,600|Final milestone|

Continue each 30,451,712-parameter reader from its own
verified predecessor. Keep its weights, AdamW clock and
moments, random states, minibatch order and partial epochs.
Bind the 98,304 parents by digest before launching. Rebuild
the uninterrupted order and test split restart on the original
stack. Keep the Both objective, FP32, recomputation, eight
requests per update and 100 input positions per request.
Train only on AA, AB and BB. No extra hints, replay, schedule
changes or early stopping for fit, loss or any reading.

Keep the same 30-minute and 400 MB limits per block, service
and storage checks, exclusive allocation and verified archive.
Measure single reads every 3,072 updates, all panels every
12,288. Preserve the full original probes, exact stopped
answers, controls, boundary replay and checkpoint readback.
Report training, evaluation, restart, save and transfer times
and wall time through archive verification. Show fresh strict
groups retained, gained and lost per training and wall second.
Never count unobserved intervals as failures or infer a ceiling.

## Primary lag test

Use the [original acquisition thresholds](SUBSTEPS-STALLS.md#when-to-investigate).
For each seed start at the first **composition** reading at
36,864 and use every 12,288th update thereafter. Count familiar
originals with the correct symbol and stop. Record the first
practice fit of at least 95% (2,189 of 2,304). At that reading
classify fresh accuracy as low below 25% (0–431 of 1,728),
intermediate at 432–1,555, or high at 1,556 or more (90%).
Record any earlier high fresh reading. Never move the anchor
to a later trough.

The primary outcome is **sustained late acquisition after a
low fresh reading at first fit**. Require no earlier high fresh
reading, practice fit at every observed boundary from first fit
through 147,456, and fresh accuracy of at least 90% at both
135,168 and 147,456, strictly after first fit. Report the
first pair of consecutive post-fit readings meeting both
thresholds and the lag in updates. A first crossing at the
last reading lacks a second observation. Show the same
provisional counts at 122,880, without using them to select
runs. Keep these distinctions explicit.

* High fresh accuracy by first fit gives no observed lag
  under this definition. A low reading following earlier
  high accuracy can be a loss and return.
* If practice fit breaks, report the interruption and any
  later reacquisition. Report a later drop after a qualifying
  pair even if the last pair passes.
* Absence of fit, an intermediate starting point and a
  short follow-up give different limits on interpretation.
  No claim about behavior between readings or after the
  horizon follows from a finite trace.

## Evidence beyond the threshold

Report each seed and the range across seeds. Keep practice,
original validation and fresh development tables separate.
Check the same groups across each adjacent interval and
from first fit through both final readings. Include losses
and returns. A high original score can hide dependence on
row order. Pair changed keys and operations that require a
different answer with reordering and equivalent paths that
preserve it. Show both-correct counts, response flips and
true-answer margins. Use bounds for unrecorded overlap.

Apply the independent 90% retained [six-view](paired/BA-VIEWS.md)
criterion on **both** development panels for familiar programs
and separately for omitted BA. Keep the original groups that
cross into BA under an edit. Report correct first and second
locations, answer at both, stop, auxiliary traces, single-read
loss and the externally sequenced two-call test. Keep the
solver, learned read, blind, constant, shifted, identity and
reversed controls. A familiar increase alone cannot establish
transfer to BA or locate the computation responsible. No blind
items or protected results enter this study.

The [classifier](../../../tools/residual/reader_substeps_lag.py)
uses complete integer count histories. Check boundary cases
and interrupted fits before adding the continuation runner.

```sh
python -BS -m unittest sss_tests.test_reader_substep_lag
```

## Running the follow-up

Use the [separate runner](../../../sss_integration/reader_substeps_lag.py).
The [three starting digests and stream](../../../sss/suites/ascii_school/reader_substeps_lag.py)
are fixed. The [previous runner](../../../sss_integration/reader_substeps_compare.py)
continues to reject these endpoints. Both call the same update,
restart and probe code. The small CPU test compares the full
sequence of short blocks to uninterrupted updates, including
optimizer buffers and the next random state. It cannot establish
that a particular full-size run will resume correctly.

For each seed in each cohort supply the immediately preceding
private run directory, digest, receipt and two consecutive copies
of its checkpoint on descriptor 8. Use a new output directory.
Descriptor 7 streams the new checkpoint to a separate verified
sink. Write a three-column receipt with SHA-256 digest, byte
count and archive seconds. The [review tool](../../../tools/residual/reader_substeps_lag_check.py)
checks the private predecessor during reduction and the preceding
aggregate during replay. Start with the corresponding
[98,304 aggregate](paired/substeps/EXT-98304.md) and check each
successive link in order. Keep all four incoming digests in the
final block's design. The aggregate alone cannot prove that an
uninspected checkpoint contains the advertised tensors.

```sh
python -BS -m unittest sss_tests.test_reader_substep_lag_plan sss_tests.test_reader_substep_lag
python -B -m unittest sss_integration.test_reader_substeps_compare.Comparison.test_lag_chain_against_uninterrupted_updates
python -Bu -m sss_integration.reader_substeps_lag "$NEW" "$SEED" "$END" \
  --source-fd 8 --parent "$PREV" --receipt "$OLD_RECEIPT" --pin "$PIN" --checkpoint-fd 7
python -BS -m tools.residual.reader_substeps_lag_check "$REPORT" "$PREV_REPORT" \
  --source "$NEW" --earlier "$PREV" --receipt "$NEW_RECEIPT"
python -BS -m tools.residual.reader_substeps_lag_check "$REPORT" "$PREV_REPORT"
```

## Which groups survived from first fit?

At each milestone the [group audit](../../../tools/residual/reader_substeps_lag_groups.py)
uses the first practice crossing above for all panels and both
families. It counts groups that passed all six views at both
final readings. Of those, how many passed at every observed
boundary since first fit, passed at fit and returned after a loss,
or failed at fit? The last category can include groups that had
passed before fit. A fourth count gives the groups that passed at
fit but missed at least one of the last two readings. Without two
later readings the counts remain unknown.

Use the existing public aggregates through 98,304 and name the
new aggregates `lag-SEED-STEP.json` in the same directory. Check
the complete three-seed cohort first. For each seed, supply its
24,576 field parent to verify the first recorded gain and loss.
This parent does not enter the practice-fit series. Supply one
private directory per composition boundary from 36,864 through
the milestone in chronological order. Keep the masks private.
The summary binds the ordered checkpoints. Public replay checks
the counts against adjacent gains and losses. The
[fixtures](../../../sss_tests/test_reader_substep_lag_groups.py)
show why those checks alone cannot distinguish a return from
a different group passing for the first time.

```sh
python -BS -m unittest sss_tests.test_reader_substep_lag_groups
python -BS -m tools.residual.reader_substeps_lag_groups "$END" "$SEED" "$SUMMARY" --field "$FIELD" --sources "${BLOCKS[@]}"
python -BS -m tools.residual.reader_substeps_lag_groups "$END" "$SEED" "$SUMMARY"
```

## Charging each continuation

Give the [clock audit](../../../tools/residual/reader_substeps_lag_cost.py)
six successful logs through 122,880 or twelve through 147,456,
in step order and then seed order. Each log brackets one launch
and its verified archive readback with two UTC timestamps at
nanosecond precision. The verification line records the run name
(`lag-SEED-STEP` with an optional retry suffix), checkpoint digest,
bytes, relay seconds, run seconds, training seconds and peak bytes.
Record any failed attempts and preflight costs separately.

Use each block's total training time and its full wall interval
as separate denominators. Saving and transfer overlap. The
[clock tests](../../../sss_tests/test_reader_substep_lag_cost.py)
check this case. Each fresh rate counts a transition from the
preceding boundary to this one. A gain can be a recovery. A group
kept across several intervals contributes once to each interval,
so adding the rows would overcount distinct groups.

```sh
python -BS -m unittest sss_tests.test_reader_substep_lag_cost
python -BS -m tools.residual.reader_substeps_lag_cost "$END" "$CLOCKS" --logs "${LOGS[@]}"
python -BS -m tools.residual.reader_substeps_lag_cost "$END" "$CLOCKS"
```

## Did the same requests survive key changes and shuffling?

At both registered milestones, keep a descriptive check separate
from the acquisition and six-view criteria. A request passes the
three views if it answers the original, the changed key and the
row shuffle correctly, including each stop. This keeps the requested
operations fixed. A response change alone earns no credit.

We saved the number correct on each pair. Which requests passed
both pairs is generally unknown. Use the [existing intersection
bounds](../../../tools/residual/reader_substeps_program.py) within
each family. An additional upper bound counts all six-view passes
plus the misses among correct originals on each remaining edit.
Every three-view pass outside the strict set must miss at least one
of those edits.

For continuity from first practice fit, include the fit reading
and every observed boundary through the milestone. Require at least
two subsequent readings. Count continuous six-view passes as a
lower bound. Also subtract the sum of the maximum possible misses
at all readings from the panel size. Use the larger lower bound.
For the upper bound, use the smallest adjacent upper bound and
the following additional constraint. Any continuous three-view
pass outside the continuous strict set needed a three-view pass
without a strict success at some reading. Add the maximum possible
number of those passes at each reading to the continuous strict
count. Use the smaller upper bound. These are containment bounds
on observed panels, without assumptions of independence or of
performance between readings.

Save each verified group summary above as
`lag-groups-SEED-END.json` beside its block reports. The
[panel audit](../../../tools/residual/reader_substeps_lag_panels.py)
rechecks each summary and includes gains, losses, edits, native
and trace locations, controls and earlier skills. The
[tests](../../../sss_tests/test_reader_substep_lag_panels.py)
enumerate small possible histories and reuse an earlier low-fit
score to check the table layout. They add no training evidence.

```sh
python -BS -m unittest sss_tests.test_reader_substep_lag_panels
python -BS -m tools.residual.reader_substeps_lag_panels "$END"
```
