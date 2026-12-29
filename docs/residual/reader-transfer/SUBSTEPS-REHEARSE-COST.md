# Counting retained answers and elapsed time in REHEARSE

The [training schedule](SUBSTEPS-REHEARSE.md) gives every reader
27,648 composition batches and 24,576 reminder batches. Each batch
has eight examples, each with 100 training positions. Discard
computes a reminder gradient and throws it away. Charge all 417,792
examples to that arm as well. The three arms of a wave run together.

## What survived withdrawal?

Use the fresh development panel and the [fixed decision rules](SUBSTEPS-REHEARSE-GATES.md).
A strict success requires the whole answer and stop on the original
and every edit of a start. For each program, count successes on
**the same starts at all nine readings** from the last reminder
through the end. Each arm and program has 96 starts per seed.

* `initial` and `final` are the two ends of the full trajectory.
* `continuous` requires strict success at the boundary and every later reading.
* `new` counts continuous successes that failed at the initial reading.
  This says nothing about which update caused the gain.
* `initial_outside` counts initial successes outside the continuous set.
  This includes readers that recovered. Subtract this count from
  `new` to get the change from the initial count to the continuous count.
* `returned` counts starts right at the boundary and end with at least
  one observed failure in between. Unmeasured excursions remain unknown.

The BA rate uses the native two-operation response. AA, AB and BB
have separate columns to expose familiar regressions. The caller
columns measure the ordinary two-call path. The assisted operation
rewrite has just two readings and cannot establish continuous retention.
See the [timeline definitions](SUBSTEPS-REHEARSE-TIMELINE.md) for
delayed acquisition and intervention comparisons.

## Which clock?

The [cost reducer](../../../tools/residual/reader_rehearse_cost.py)
takes verified per-seed aggregates and a separate public receipt
ledger. It checks the rotation, complete saved-state schedule,
corresponding digests and temporal ordering. The ledger supplies
observed external times. Internal clocks alone cannot reconstruct
queueing or transfer time.

The arm table uses seconds. `train` includes reminder work.
`probes` includes the assisted readings. Setup, load, restart check,
checkpoint saving and verification are separate, with any remaining
internal time in `other`. `dispatch` runs from invocation through
observed exit and includes the full internal elapsed time.
`until_audit` starts at exit and ends when independent checks begin.
The per-arm training rate divides newly retained BA starts by training
seconds. This excludes the cost of the shared starting checkpoint.

The wall ledger records integer microseconds relative to one origin.
Each successful run has start, observed end, audit start and checked
times. Each archive receipt spans the source checks, write and verified
restore for one saved state. Failed attempts carry a stage and interval.
Only verified work enters the throughput numerator.

The wave table counts the union of concurrent dispatch intervals once.
It charges serial audits and archive checks separately. Failed attempts
add only the time outside these intervals. Remaining time within the
span appears as `uncovered_s`, including waits and handoffs. The
pooled wall denominator runs from the first attempt through the last
verified restore and includes gaps between waves. Setup before first
dispatch, prior field training and later analysis lie outside this
clock. Pooled starts count repeated measurements under three treatments.
They are neither independent replications nor a new test population.

The [synthetic checks](../../../sss_tests/test_reader_rehearse_cost.py)
exercise returned successes, shared intervals, incomplete saves and
misordered audits. With all three verified reports and the ledger
available, run the reducer with `--write` once to create the two CSV
files. Omit that flag to check both files byte for byte.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_rehearse_cost
python3 -BS -m tools.residual.reader_rehearse_cost
~~~
