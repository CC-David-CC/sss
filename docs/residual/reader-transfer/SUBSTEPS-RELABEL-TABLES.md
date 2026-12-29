# Reading a change in operation names

Suppose all 576 original answers get better. Could a fixed rule
have produced the same result? Yes. A caller can spell BA as AB
and hand it to a reader that only knows AB. That rule fails all
576 groups when we also require the answers to five edits.

The [protocol](SUBSTEPS-RELABEL.md) fixes the edits, controls,
two training schedules and success criteria. All counts use the
original names. BA means B first, then A, regardless of what the
reader saw. The reader stays frozen at 73,728 total updates.

## Follow a comparison

1. Pick a switch, seed and panel. Each panel has 48 tables and 12
   starting keys per table. The switch is the update when the reader
   began practicing composed questions. Both panels are development
   data. Keep the 12 starts on a table together when interpreting
   uncertainty.
2. In `relabel-scores.csv` (192 rows) start with BA, direct and
   to_ab. Exact requires the correct answer and stop. Strict requires
   all six variants including the original. Each edit column counts
   the original and that edit both correct. First and second count
   hits on the relevant row with each location probe. Both rows and
   rows with a correct answer are intersections. The two trace counts
   are separate auxiliary predictions. None of those probes enters
   the reader's answer.
3. In `relabel-changes.csv` (432 rows) look for the same program
   and policy. For exact, strict and both rows the four counts are
   kept, gained, lost and neither. Their sum is 576. Net is gained
   less lost. A tie can hide many changed answers. Check AA, AB and
   BB too. A policy can affect an edit even when it leaves the
   original alone.
4. In `relabel-edits.csv` (96 rows) compare direct with global.
   Separate cases where changing the question alone leads to a
   different true answer from those where the answers coincide.
   Query and rows score each one-sided change against its own target.
   The old columns count returns of the original target.
   `gain_with_controls` counts gains where both one-sided changes
   also succeed. `gain_with_rows` counts gains with both correct
   renamed row locations. These subsets can overlap.
5. In `relabel-checks.csv` (12 rows) inspect the two BA net gains
   for to_ab, the margin over the strongest fixed shortcut on strict
   groups, and the effect of global on AB. In `relabel-decisions.csv`
   (two rows) each schedule must pass in all three seeds on **both**
   panels. Assisted requires positive net exact and strict gains
   and strict above the shortcuts. Practical records a separate
   absolute bar of at least 519 strict groups out of 576 in each
   comparison. Ties never count as gains.

These comparisons measure performance with a caller. They cannot show
whether a reader could select that caller, whether a located row
caused its answer or how long a change would last after training.

## Reproduce locally

The [table builder](../../../tools/residual/reader_relabel_tables.py)
requires the six `relabel-{switch}-{seed}.json` aggregates in
`docs/residual/reader-transfer/paired/substeps/`. Before producing
any tables it runs the [replay verifier](../../../tools/residual/reader_relabel_verify.py)
against the original direct scores and source identities and rebuilds
the fixed software controls. The [tests](../../../sss_tests/test_reader_relabel_tables.py)
use fictional readers and can run before model results are available.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_relabel_tables
python3 -BS -m tools.residual.reader_relabel_tables
~~~

The second command checks all five tables byte for byte. To create
them in a clean copy with all six inputs and no prior tables, append
`--write`. Existing tables are never overwritten. No checkpoint or
model execution is needed to repeat the comparisons.
