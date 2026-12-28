# Can a lost answer return when the starting score is perfect?

A reader starts with 96 correct answers in 96 tries, loses all of
them and eventually gets all 96 right again. Does it beat its best
earlier score? It cannot. Has it recovered? That question is testable.

This descriptive analysis was specified during the first training
wave, before examining any SUSTAIN scores. Keep the [original
decisions](SUBSTEPS-SUSTAIN.md) unchanged. The [earlier
readings](paired/substeps/prevention-series.csv) already put strict
two-call performance at 96, 96 and 96 on fresh and 92, 96 and 96 on
validation, in seed order. The same starting readers must match these
observations. For every training condition, beating the early high
in all six comparisons is impossible for this interface. A failure
of that rule cannot decide whether a lost skill came back.

## Count the same starts

Use the [two clocks](SUBSTEPS-SUSTAIN-TIMELINE.md) and their original
16 readings. Analyze two calls and combined BA separately. A strict
success requires the original question and all five edits. There are
96 starts in each row. Keep the readers, panels and lessons separate.

* At +3,200, 128 updates after reminders end, each start either passes,
  has passed earlier and now misses, or has never passed. The columns
  are at_3200, seen_then_missing and never_by_3200.
* The late pair counts starts passing **both** +4,608 and +6,144.
  The column last_only counts starts passing the last check after
  missing the previous one. Together these reproduce the final count.
* The column room_to_beat_high gives 96 less the largest strict count
  through +3,200. Zero flags the ceiling. A zero in a recovery
  denominator means there was no opportunity to observe that return.

Split the late pair into five disjoint groups.

|Group|What was observed|
|---|---|
|continuous|Passed at every reading from +0|
|steady_since_3200|Passed from +3,200 onward after an earlier miss|
|gap_3584|Passed +3,200 and missed +3,584|
|recovered|Passed earlier, missed +3,200 and passed the late pair|
|new|Never passed through +3,200 and passed the late pair|

For the most direct withdrawal comparison, start with lost_from_3072,
the subset that passed +3,072 and missed +3,200. Count how many of
those exact starts pass the late pair in recovered_from_3072. This
subset overlaps recovered. Do not add it as a sixth group. Two late
passes leave behavior between readings unknown. These counts describe
observed recovery or acquisition. They do not test a new winning
criterion or identify what caused a change.

## Reproduce

The [reducer](../../../tools/residual/reader_sustain_recovery.py)
checks both interfaces against the original late rule. The
[tests](../../../sss_tests/test_reader_sustain_recovery.py) use
fictional starts and run without the measured results.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_sustain_recovery
~~~

With all three joined aggregates, run the following to check the
published table. Add --write once in a copy without the table to
rebuild sustain-recovery.csv.

~~~sh
python3 -BS -m tools.residual.reader_sustain_recovery
~~~
