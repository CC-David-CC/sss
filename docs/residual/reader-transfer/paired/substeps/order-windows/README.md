# Would early practice loss have picked the better run?

**For the unpracticed B-then-A order, choosing the lower early answer
loss picked the better later reader in just 1 of 10 comparisons.**
On practiced orders it worked in 7 of the same 10 comparisons.
Those comparisons share models and tables. This is a reason to measure
transfer directly before dropping a run. It gives little basis for
a general rule to seek higher loss either.

![Earlier signals and later original answers on fresh tables](fresh-original.svg)

## The choice the chart tests

Take the same 30M packet reader, optimizer and stream of practice
batches. Rotate the order of whole batches within a fixed window.
Compare no rotation (0) separately with one third (1) and two thirds
(2). Five combinations of initialization and practice stream give ten
main comparisons. The five additional rows compare 1 with 2 directly.

At 36,864 total updates we can ask which run has the lower average
answer and stop loss over the last 3,072 updates. We can also ask
about three other losses or the earlier evaluation score itself.
At 49,152 updates, check which run answered more questions correctly
with a stop. Both evaluations use the same development tables.
The question is about choosing between runs at one early reading.
The [loss change study](../LAG-LOSS-PLAN.md) asks a different question
about the direction of a change within one run.

In the chart, each colored number is the phase the early signal
would pick. Early and late gaps count the second phase minus the
first. The [plan](PLAN.md) was recorded before this analysis saw
the new 49,152 results. The unrotated endpoints and the earlier
readings were already known. We did not change the training runs.

### How often the early choice agreed

Each entry counts agreements / disagreements / ties out of ten.
A tie on either side stays in the denominator.

|Earlier signal|Fresh practiced|Fresh BA|Validation practiced|Validation BA|
|---|---:|---:|---:|---:|
|Answer and stop loss|7 / 3 / 0|1 / 9 / 0|6 / 3 / 1|2 / 7 / 1|
|Helper loss|8 / 2 / 0|2 / 8 / 0|7 / 2 / 1|3 / 6 / 1|
|First location loss|6 / 4 / 0|4 / 6 / 0|6 / 3 / 1|5 / 4 / 1|
|Second location loss|7 / 3 / 0|1 / 9 / 0|6 / 3 / 1|2 / 7 / 1|
|Earlier score|7 / 3 / 0|5 / 5 / 0|6 / 3 / 1|5 / 4 / 1|

The five extra comparisons give a useful check. On those pairs
lower answer loss chose the higher fresh BA score twice, with
three disagreements. The strong reversal in the main comparisons
depends on the comparison with phase 0. A difference can be small.
For instance, 7614 on its own stream got 52 and 49 fresh BA answers
in phases 0 and 1. The scores are out of 576.

### Two decisions worth inspecting

* On initialization 7612 and its own stream, phase 0 had the lower
  early answer loss (0.0893 versus 0.1265 for phase 2). It also
  had more early BA answers (23 versus 6). A further 12,288 updates
  took the two to 246 and 428 respectively. They passed all six
  views on 78 and 283 groups.
* On initialization 7614 and stream 7612, phase 2 looked better on
  both measures (loss 0.0655 versus 0.5538, BA 305 versus 53).
  It finished at 16 versus 39. Its 96 early strict successes all
  disappeared. A lead can reverse in either direction.

## Which successes survived?

For fresh BA groups passing all six views, the early answer loss
agreed twice, disagreed five times and saw three tied outcomes.
The [six-view chart](fresh-strict.svg) shows totals at each endpoint.
To ask whether the *same* groups succeeded, use the retained column
of [outcomes.csv](outcomes.csv). Across all 15 readers, **none of
the 115 earlier fresh BA successes survived** to the later reading.
All 389 later successes were gains. Each group here belongs to a
specific reader and table. Questions, readers and comparisons are
reused. There is no estimate of an independent sample size.

See the [validation answers](validation-original.svg),
[validation six-view results](validation-strict.svg),
[full endpoint study](../ORDER-49152.md) and
[longer retention plan](../../../SUBSTEPS-ORDER-RETENTION.md).
The reserved assessment remains untouched.

## Reproduce the comparison

The [training update](../../../../../../sss_integration/reader_ordered.py)
returns answer, helper, first-location and second-location losses
at indices 0, 1, 8 and 9. The [reader](../../../../../../tools/residual/reader_substeps_order_windows.py)
uses the fourth window, ending at 36,864, for all four signals.
[All eight windows](windows.csv) remain available. The
[600 comparisons](directions.csv) include both original and strict
outcomes on both panels. The [summary](summary.csv) separates
predictor ties, outcome ties and ties on both sides.
The [plotter](../../../../../../tools/residual/reader_substeps_order_forecast.py)
checks these tables before drawing the figures.

Run from the repository root. These commands check the [numerical
cases](../../../../../../sss_tests/test_reader_substep_order_windows.py),
[chart cases](../../../../../../sss_tests/test_reader_substep_order_forecast.py),
then all four tables and four figures against the original aggregates.

```sh
python3 -BS -m unittest sss_tests.test_reader_substep_order_windows sss_tests.test_reader_substep_order_forecast
python3 -BS -m tools.residual.reader_substeps_order_windows
python3 -BS -m tools.residual.reader_substeps_order_forecast
```
