# Can a reader keep both skills after reminders end?

**Protocol set before any SUSTAIN training.** After [brief practice](paired/substeps/PREVENTION.md)
all three readers lost every continuously correct two-call path
within 128 updates. Even [supplying the intermediate key](paired/substeps/PREVENTION-PAIRS.md)
often left the second call wrong. Here we keep both lessons active
for 3,072 updates and follow each reader for another 3,072 without
reminders. We ask two separate questions.

* Can a caller still use a stopped B key to ask A for a stopped value?
* Can the same reader answer a combined BA request with no caller,
  prompt for an intermediate, supplied route or teacher?

Each has a different success criterion. Their intersection measures
whether both work on the same requests. Neither score identifies
the algorithm the reader learned.

## Nine histories

Use each of the three 30,451,712-parameter packet readers at
[49,152](paired/substeps/P4-49152.md) for each of three arms.
Restore the same sealed model, optimizer including moments and
clock, RNG and cursor. Follow the [original composition draws](../../../sss/suites/ascii_school/reader_substeps_field_switch.py)
for 6,144 updates, batch eight. Only AA, AB and BB enter updates,
always answer and stop loss. Use deterministic FP32, PyTorch
2.7.1+cu118, the original optimizer settings and the
[same combination before one clip](SUBSTEPS-PREVENTION.md).

|Arm|Extra field batches computed through +3,072|Gradient used|
|---|---|---|
|sham|B key and A value|Discard|
|target|B key and A value|Add with weight one|
|swap|B value and A key|Add with weight one|

Do no field work after +3,072. Do not reset at withdrawal. Count
49,152 composition and 24,576 field examples per arm, 7,372,800
input positions including the discarded work. Report separate
training and probe costs. Run the same device per seed. Rotate
sham, target and swap across seeds 7612 through 7614 by adding
the zero-based wave number to the seed index modulo three. Finish
all nine regardless of scores, training fit or apparent collapse.
Preserve and label interruptions. A failed identity check excludes
interpretation of that attempt. Keep the sealed inputs intact.
No checkpoint writes or changes to the earlier comparisons.

## Which reminders?

The [practice generator](../../../sss/suites/ascii_school/reader_sustain.py)
uses the same disjoint sets of 32 practice tables per operation
as PREVENTION. In each of 32 cycles use all twelve starting keys
exactly once per assigned table. A and B examples in each pair
have the same underlying payload, found by inverse lookup on
different tables. Four pairs give eight examples per step. The
swap changes prompts on the same requests. Check equal answer and
stop histograms on every batch. Each cycle has 96 batches, with
each of 24 answer symbols appearing 32 times.

Use both row orders for 16 cycles each. The first 16 batches and
last 16 batches reproduce the original 128 extra examples in order.
Complete those two cycles without repeating an example within a
cycle. Shuffle the remaining draws deterministically. This guarantees
coverage of 768 distinct base requests across 64 practice tables.
It supplies no chained examples, evaluation tables or BA lessons.
Check the [tests](../../../sss_tests/test_reader_sustain.py) against
the rows directly, independently of the inverse lookup.

## What to measure

Read at **+0, 8, 16, 128, 512, 1,536, 2,944 and 3,072**.
Measure again **1, 8, 16, 32, 128, 512, 1,536 and 3,072** steps
after +3,072. At each reading keep the first eight table pairs in
generator order on each of the same validation and fresh development
panels as [the early replay](SUBSTEPS-SWITCH-EARLY.md). All twelve
starts per table give 96 originals per program and panel. The blind
bank remains closed. The same tables and readers recur. Do not pool
them as independent trials.

* For combined prompts record correct symbol, stop generated from
  that symbol, exact, first and second top rows, their intersection,
  both trace predictions, and correctness under edits. Use AA, AB,
  BA and BB separately. Record familiar practice fit on the first
  eight practice tables, original order, all keys, no BA. Compare
  with fixed, identity, first-only, last-only, reversed and
  [solver controls](../../../sss/suites/ascii_school/reader_compose.py).
* Reuse the [external caller](../../../sss_integration/reader_switch_probe.py)
  and its controls. Retain B row, accepted and correct stopped keys,
  vocabulary restriction, toggled prediction, translated value,
  correct and wrong supplied keys, correct final and full path.
  The correct-key control checks A independently. Keep aided outputs
  separate. Run each test without updating weights, moments or RNG.
* Compare each original with a different starting key and each
  instruction changed separately, requiring an answer change. Require
  invariance to row order and an alternative path to the same
  intermediate. Count correct pairs and flips separately. Strict
  requires all six views correct. For the free caller require both
  stopped answers on every view, including the actual handoff.

For each of the twelve metrics keep aggregate success histories on
the same starts. The metrics are stopped B, A given the true key,
free BA path, strict free BA path and exact and strict native answers
for each program. Compare arms on the same starts at the same exposure.
For each arm also intersect free path with native BA, then strict
path with strict native BA. Count continuous successes, returns
after observed misses, newly correct starts, losses and never-correct
starts. Recount relative to +3,072 as the beginning of withdrawal.
A late pass does not establish uninterrupted retention. Nothing is
inferred between readings.

## Decision rules

Compare target separately against sham and swap. For each interface
a common lead requires strictly higher original **and** strict BA
counts on all six reader and panel combinations against both controls.
Test at +3,072, +3,200 and +6,144 separately. A sustained lead requires
all three and the same strict advantages for original and strict
starts correct at all nine withdrawal readings. Always show ties,
reversals and any AA, AB or BB losses. Check immediate withdrawal
against +3,072 on the same starts, including the first 128 steps.
These observations compare times since the last reminder at equal
composition exposure across arms. They cannot separate extra
composition learning from time since withdrawal within one arm.

For each arm and interface, flag a **late rise** only when, on
every reader and panel, the number of strict BA starts correct at
both +4,608 and +6,144 beats the largest earlier strict count
through +3,200. Require each of those two individual counts to
beat that high as well. Report practice fit alongside this criterion.
A rise alone does not establish delayed generalization after fit.
For evidence of transfer require the solver to pass all groups and
the learned reader to beat every fixed shortcut on strict groups.
Report any failed positive controls, including lost single reads
and missing familiar acquisition. No horizon defines a ceiling.

## Identity and cost

Match the [timing study](SUBSTEPS-PREVENTION-REPLAY.md) from
`d6d8a9c` on sham, early and swap early respectively. Verify the
two-step split and the first 16 model digests and update records
per arm, including the field loss. At +0, +8 and +16 match model,
RNG, original native fields and external readings. The +8 comparison
omits interval changes because +1 is absent here. Match the full
+8 to +16 interval. At +128 also match sham observations excluding
the interval. Check the first and final 128-example practice anchors,
all draws and both row orders. Pin the order of starts for every
paired comparison. Only aggregate results leave the evaluator.

Allow about 1,400 seconds per reader in each concurrent wave within
a 1,800-second cap. Charge preflight, startup, restart proof, training,
probes, verification, waiting, incomplete attempts and total elapsed
time. Separate 6,144 optimizer steps from 9,216 backward passes
plus checks. This budget tests persistence well beyond the earlier
128 updates. It does not ensure that practice will fit.
