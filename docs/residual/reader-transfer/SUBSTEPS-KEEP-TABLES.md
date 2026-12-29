# Follow both continuations of one reader

See the [comparison rules](SUBSTEPS-KEEP-GATES.md) and the
[original withdrawal](SUBSTEPS-REHEARSE-TIMELINE.md). The question
is what happens when we repeat the same field lesson and change
whether its gradient reaches the reader. Both branches still learn
from the same composition examples.

An **arm** identifies the history before step 73,728. A **branch**
identifies what happens next. The branches start from the same weights
within an arm and seed. Target and Swap have already received different
instruction at the fork.

| History | Off or Discard | On or Keep |
| --- | --- | --- |
| Target | Ignore the reminder gradient | Use B's key and A's value |
| Swap | Ignore the reminder gradient | Use B's value and A's key |
| Sham | Ignore the reminder gradient | Ignore the reminder gradient |

We count all 96 starts per program on each panel. Use the original
answer and five edits for a strict group. Time is measured from the
fork. The checks are at 0, 1, 8, 16, 32, 128, 512, 1,536 and 3,072.

## Did a skill persist, return or appear?

Suppose ten more questions are correct on Keep. The number could
hide twenty improvements and ten regressions. It could also combine
a gain of fifteen on questions that were originally wrong and a loss
of five on questions that were originally right.

The [paired counts](../../../tools/residual/reader_keep_effects.py)
split each measurement four ways. The rows overlap.

| Cohort | Population | What counts as a success |
| --- | --- | --- |
| current | All 96 starts | Correct now |
| passed | Correct at the fork | Correct now, allowing a temporary loss |
| missed | Wrong at the fork | Correct now |
| continuous | Correct at the fork | Correct at every check from the fork to now |

Within each cohort, `both`, `keep_only`, `discard_only` and `neither`
partition the indicated population. The difference `net` is Keep
minus Discard. Compute it separately on the three disjoint sources
of current successes.

1. **Continuous** answers stayed correct at every measurement.
2. **Returned** answers were correct at the fork, failed at least
   one later measurement and are right again.
3. **Added** answers were wrong at the fork and are right now.
   The reader could have solved them earlier in training.

These are outcomes relative to a shared starting point. Compare
the counts in each category across branches. An answer can be
continuous on one branch and returned on the other. A positive
continuous difference and a negative returned difference can cancel.

The two-call measures require a correct stopped key from B and a
correct stopped answer from A on that key. The single-prompt measures
ask for BA without that extra interaction. The two additional measures
`both` and `both_strict` are **metrics** for successes under both
interfaces on one branch. The **column** named `both` in the partition
table always refers to success under both branches for a given metric.

## Reproduce the six tables

From the repository root with all three verified REHEARSE and KEEP
aggregate files, run the [exporter](../../../tools/residual/reader_keep_summary.py).
The default action compares the saved CSVs byte for byte. To write
them for the first time to an empty set of output paths append
`--write`. An existing output or link blocks creation.

~~~sh
python3 -BS -m tools.residual.reader_keep_summary
python3 -BS -m unittest sss_tests.test_reader_keep_effects \
  sss_tests.test_reader_keep_tables sss_tests.test_reader_keep_summary
~~~

| File | Rows | What to inspect |
| --- | ---: | --- |
| keep-readings.csv | 324 | Practice, familiar programs, separate steps, direct answers and the two assisted readings per branch |
| keep-partition.csv | 9,072 | Four cohorts per measurement, including within-start gains and losses |
| keep-progress.csv | 2,268 | Decomposition into continuous, returned and added successes |
| keep-familiar.csv | 162 | Changes on familiar originals, separately for AA, AB and BB and over all 288 |
| keep-signs.csv | 1,512 | Directions and extreme differences across six seed and panel pairs |
| keep-gates.csv | 8 | Continuous retention and total performance for each interface and active lesson |

In the readings table, assisted counts are blank between the two
endpoints. A zero means the check ran. Giving A the true key lets us
separate cases where only B failed, only A failed or both failed.
Practice counts repeat across the two panel rows. The renaming
intervention and the two-call path are different kinds of help.

The [table builder](../../../tools/residual/reader_keep_tables.py)
uses histograms of complete histories. It checks the full nine-reading
Discard patterns against the earlier withdrawal, including how
successes overlap over time. Matching totals alone is insufficient.
The training verifier must also check the identities of the individual
starts before aggregation. These tables cannot recover those identities.
