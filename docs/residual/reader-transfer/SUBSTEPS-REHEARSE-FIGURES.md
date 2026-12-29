# Following the same questions after the last reminder

Use these figures alongside the [scoring guide](SUBSTEPS-REHEARSE-TIMELINE.md)
and the [predeclared tests](SUBSTEPS-REHEARSE-GATES.md).
The examples here are commands for producing the figures after
the nine trajectories have passed verification.

## Reading the curves

The [regular curves](../../../tools/residual/reader_rehearse_curves.py)
draw every 3,072nd update starting with the original field reader.
The shaded region is the interval after the last reminder.
Each row shows a different use of the reminder gradient. Each
column shows a different reader. The numbers under each plot
are the final scores, using the same symbols as the legend.

* **Familiar** counts originals on AA, AB and BB. Compare practice
  with fresh and validation tables, each out of 288. Use the
  individual program scores in the CSVs to check what the total hides.
* **Transfer** compares BA on one prompt and on two calls over the
  same 96 starts. The one-prompt original tests the answer and stop.
  Both strict lines require success on all six views. The comparison
  uses the original operation names.
* **Calls** shows the key returned by B, the result A would give
  with the correct key supplied, and the number that work end to
  end with the generated key. A caller asking two questions
  supplies more structure than a single prompt does.

## Reading the bars

The [withdrawal chart](../../../tools/residual/reader_rehearse_recovery.py)
starts with the reading at +24,576. All later columns use the same
starts. Intervals vary from one update to more than a thousand.

The upper number in a cell counts all successes in that column.
The lower number counts only those right at **every** check since
the last reminder, including that reading. A question that misses
once and later recovers counts in the upper number but drops out
of the lower number. A reader can maintain its total while changing
which requests it can answer. This comparison cannot detect a
miss that fell between readings.

For example, these commands render the three regular plots and
two withdrawal plots from the repository root. Output goes to
standard output. Use `validation` for the other development panel.

~~~sh
dir=docs/residual/reader-transfer/paired/substeps
python3 -BS -m tools.residual.reader_rehearse_curves "$dir/rehearse-practice.csv" familiar
python3 -BS -m tools.residual.reader_rehearse_curves "$dir/rehearse-series.csv" transfer --panel fresh
python3 -BS -m tools.residual.reader_rehearse_curves "$dir/rehearse-series.csv" calls --panel fresh
python3 -BS -m tools.residual.reader_rehearse_recovery "$dir/rehearse-history.csv" fresh path
python3 -BS -m tools.residual.reader_rehearse_recovery "$dir/rehearse-history.csv" fresh BA_strict
~~~

For the other withdrawal plots select `b_returned`, `true_a`,
`strict` or `BA`. The [curve tests](../../../sss_tests/test_reader_rehearse_curves.py)
check each plotted point against synthetic measurements. The
[withdrawal tests](../../../sss_tests/test_reader_rehearse_recovery.py)
check every bar in both panels, including every displayed number.
