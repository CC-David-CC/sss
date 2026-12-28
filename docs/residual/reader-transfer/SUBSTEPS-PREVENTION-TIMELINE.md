# Does brief rehearsal protect a skill or bring it back?

The [timing experiment](SUBSTEPS-PREVENTION.md) compares 16 reminders
added early or late to the same composition updates. Every branch
starts at 49,152 updates. Each run has eight readings, at +0, +1, +8,
+16, +32, +48, +64 and +128. Look for protection in the identity of
the successful starts.

For example, suppose a reader passes on 48 starts at three checks.
It loses 24 and gains 24 in each interval. Even with those pair
counts the reader could have kept **zero or 24** starts correct at
every check. Tracking the whole history resolves that ambiguity.
The [tests](../../../sss_tests/test_reader_prevention_timeline.py)
include both cases.

## Read a history

Keep 256 counts per reader, arm, panel and metric. An individual
start contributes once to its eight-bit history, with the first
observation in the low bit. Only totals leave the evaluator.
For each offset the [reducer](../../../tools/residual/reader_prevention_timeline.py)
looks only as far as that observation. Exactly one of five cases
applies to each of the 96 starts on that reader and panel.

|Column|Meaning at this reading|
|---|---|
|protected|Correct at every reading so far|
|returned|Correct initially, failed at least once, correct again|
|acquired|Incorrect initially, correct now, including possible relapses|
|missing|Previously correct at least once, currently incorrect|
|never|Incorrect at every reading so far|

Correct equals protected plus returned plus acquired. A late pass
after a gap cannot raise the protected count. First loss counts
the first observed break in an initially correct run. First pass
counts the first success after an initial miss. Kept, lost and gained
refer to the adjacent observations. All five interval fields are
blank at the parent. A skill can still disappear and return between
checks.

## Compare at the same exposure and after the same break

Every **effect** reads first arm minus second on matched starts.
A gain means second failed and first passed. Net equals gains
minus losses. The eight planned comparisons are timing within each of the
target and swap conditions, target versus swap in each window, and
each of those four arms versus sham. Two additional rows per
reading show early versus swap late and late versus swap early
for completeness. They confound the role and timing. Sham computes the extra loss and discards
its gradient. Swap gives valid lessons about the alternate roles.

At **+32**, early minus late compares identical composition exposure
and reminder counts. Early ended 16 updates ago while late just
finished. Compare persistence at +64 and +128. The **lag** table
also compares the two arms right at the end of each window (+16
versus +32), 16 updates later (+32 versus +48) and 32 updates later
(+48 versus +64). Those pairs match time since the last reminder.
Late has taken 16 more composition steps in each lag comparison.
The two clocks answer different questions.

Keep stopped B and the complete B→A path separate. Also check A
with the true key, the stricter six-view path, and exact native AA,
AB and BB on combined prompts. Compare each metric separately per
seed and panel. The signs table requires all six differences to
be strictly positive or all six strictly negative for a common
direction. One tie defeats this check. Panel reuse and shared
tables preclude treating the six readings as independent trials.
These are development comparisons. No blind questions or BA
practice enter this test.

The gates table checks the [registered decisions](SUBSTEPS-PREVENTION.md)
for each metric. A timing advantage requires the same strict direction
on all six reader-panel comparisons. Specificity requires beating
both sham and the corresponding swap on all six. Each decision is
shown at +32, +64 and +128. The all row requires all three. The
stopped B key and the complete unrestricted path are the primary
outcomes. Other metrics show tradeoffs.

## Rebuild and inspect

The seven tables have 240 series, 1,680 history, 3,360 effects, 252
lag, 560 signs, 120 practice and 28 gate rows. Practice counts include all
field examples evaluated, applied and discarded. A reminder adds
loss to an existing update. It adds no optimizer step. The history
checks compare marginal counts with all readings and both path
metrics with the adjacent gain and loss counts. The
[figures](../../../tools/residual/reader_prevention_figure.py)
show the first three history categories on the same 96-start scale.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_prevention_timeline sss_tests.test_reader_prevention_figure
~~~

Once all three verified aggregates are available, run these from
the repository root. Use --write on the first command only to create
missing tables in a clean copy before publication. With no flag it
checks all seven files byte for byte.

~~~sh
d=docs/residual/reader-transfer/paired/substeps
python3 -BS -m tools.residual.reader_prevention_timeline
python3 -BS -m tools.residual.reader_prevention_figure "$d/prevention-history.csv" fresh
python3 -BS -m tools.residual.reader_prevention_figure "$d/prevention-history.csv" validation --metric b_returned
~~~
