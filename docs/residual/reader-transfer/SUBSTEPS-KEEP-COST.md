# Counting the cost of keeping reminders

Use the [paired protocol](SUBSTEPS-KEEP.md) and the
[original REHEARSE clock](SUBSTEPS-REHEARSE-COST.md) separately.
KEEP starts with verified saved models. Charge their retrieval
to this comparison. The original cost of producing them belongs
to REHEARSE.

## Which clock answers which question?

* The **branch** clock includes 3,072 updates. Each computes two
  gradients for batches of eight, including the discarded gradients.
  Charge all 49,152 examples to each branch. Show the split test,
  restoring the parent, training, scoring, final verification and
  other elapsed seconds separately. Off runs before On every time.
  Time differences can reflect order or competing load.
* The **pair** clock includes both branches and the common setup.
  Measure dispatch externally from invocation to exit. Report
  the subsequent audit separately.
* The **wave** clock starts at the first attempt to retrieve its
  inputs and ends with the last successful audit. Count simultaneous
  dispatch intervals just once. Archive reads and audits must be
  serial. Add time for failed attempts only where no successful
  interval covers it. Report all remaining time as gaps, including
  waiting for resources and handoffs.
* The **combined** clock also covers time between waves.
  `full_s` includes any intervening measurements for other studies.
  `keep_s` excludes only their recorded occupied intervals.
  Report those seconds by study. Waiting that cannot be allocated
  stays in KEEP. Work after the last KEEP audit is outside the clock.

The relative ledger records integer microseconds with one origin.
Match all 18 successful archive reads by size, digest, reader and
step. Match the nine runs to their rotation and audit intervals.
Only successful runs supply the numerator. Keep failed attempts
and private receipts for independent checking.

## What counted as retained?

Use the same fresh starts as the [paired tables](SUBSTEPS-KEEP-TABLES.md).
Require the original and every edit to pass at all nine readings
including the fork. Count native BA and the external two-call path
separately. Report familiar AA, AB and BB retention for each branch.
For each interface, subtract continuous successes under Off from
those under On. A negative result counts against continuing reminders.
Divide that signed difference by the common `keep_s` for the comparison.
This is an incremental rate under this experiment's controls. It does
not estimate the cost of deploying a trained reader or learning a
new operation from scratch.

## Can a missed answer appear later?

On fresh tables, the six active Target and Swap parents had zero
strict native BA successes at the fork. Their continuous counts
must therefore remain zero. The following additional description
was specified after REHEARSE and before any KEEP outcomes. It
does not change the original decisions.

For each seed and lesson, take the starts that failed at the
fork. Follow the same start through both branches. Count it as
gained and held if it passes at **both +1,536 and +3,072** in
that branch. There are no measurements between these two checks.
A success could have been lost and recovered. Report BA originals,
strict BA, two-call originals and strict two-call answers separately.

The acquisition table counts eligible starts and the two branches'
overlap, including gains unique to each branch. A row with
`opportunity=0` has no eligible starts. Its zero difference is
forced. Keep the three lessons separate even when signs differ.
For each reader and each lesson total, divide Keep minus Off by
the same combined KEEP wall seconds. These are contributions to
the common measured budget, not standalone estimates of how fast
one branch would learn. Each lesson uses the same readers and
starts. Row counts across lessons are dependent.

Use the [reducer](../../../tools/residual/reader_keep_cost.py) on the
three verified KEEP reports, prior aggregates and `keep-wall.json`.
Use `--write` only to create absent files. Without that flag it checks
all four CSV files byte for byte. The [tests](../../../sss_tests/test_reader_keep_cost.py)
cover simultaneous runs, a partial overlap with a failed attempt,
time spent on other studies, both directions of change and bad receipts.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_keep_cost
python3 -BS -m tools.residual.reader_keep_cost
~~~
