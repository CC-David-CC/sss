# Does a linked answer survive without a reminder?

This is the analysis for the [sustained practice experiment](SUBSTEPS-SUSTAIN.md).
Each of three 30M readers takes the same sequence of 6,144 composition
updates three times, starting from its own 49,152-update parent.
The extra single-read lesson runs through +3,072. Target and Swap
apply different lessons. Discard computes the target lesson and
discards its gradient. All three continue on composition alone.

## Two ways to pass

The external caller must get the correct stopped B key, pass it to
A and get the correct stopped value. The combined BA question asks
the model for the final answer in one prompt. A pass on the latter
does not show which intermediate the model used. We compare the
same 96 starts on each development panel. The strict versions also
require five edits to work.

For example, both interfaces might pass 40 starts. If 15 successes
are shared, there are 25 external-only successes, 25 combined-only
successes and 31 misses on both. The overlap identifies questions
that work either way. It cannot establish a shared algorithm.

The evaluator intersects the success flags on each start **before**
counting histories. This matters when the same number pass both
tests at two readings. It might be the same group twice or an
entirely different group. Only aggregate counts enter the tables.

## Two clocks

The [reducer](../../../tools/residual/reader_sustain_timeline.py)
uses all 16 readings from the start of composition. It then starts
a second clock at +3,072, the last update with an extra batch. This
reading belongs to both clocks. The second covers nine observations
through +6,144. The first recorded loss can occur just one step
after withdrawal. A later return still counts as an interruption.

In the history table, choose one seed, panel, arm, metric and anchor.
Each entry describes only what was visible by that reading.
An acquired answer can have failed earlier on the first clock and
still count as protected on the second.

|Column|Which starts count|
|---|---|
|protected|Passed at every reading from this anchor|
|returned|Passed at the anchor, missed at least once, pass now|
|acquired|Missed at the anchor and pass now|
|missing|Passed at least once on this clock and miss now|
|never|Missed every observed reading on this clock|
|shared|Passed at the anchor and now, including returns|
|dropped|Passed at the anchor and miss now|
|kept, lost, gained|Compare only with the preceding reading|
|first_loss, first_pass|First observed loss of an initial success or first success after an initial miss|

The first five categories partition 96. Correct equals protected
plus returned plus acquired. The interval counts are blank at the
anchor. These checks cannot detect unobserved changes between readings.

## How to read the seven tables

|Name after the sustain prefix|Rows|Use|
|---|---:|---|
|series|288|Follow B, A with a supplied key, both calls, the four combined prompts and the numbers of examples computed and applied|
|joint|576|Split answers into both, external only, combined only and neither|
|history|6,300|Reconstruct the two clocks for twelve separate scores and both intersections|
|effects|3,456|Compare Target minus Discard, Swap minus Discard and Target minus Swap on matched starts|
|signs|576|Count wins, losses and ties over three readers and two panels for each difference|
|gates|8|Check the registered advantage at three times and throughout withdrawal|
|late|36|Check for a late rise on strict questions for each arm and interface|

A gain in effects is a start where only the first named arm passed.
A loss has the opposite meaning. A zero difference can conceal
many changes. Check AA, AB and BB for costs of learning BA.

Each gates row gives the **smallest** Target lead across all six
reader-panel comparisons against each control on original and
strict starts. A lead must be positive in all four columns. Compare
+3,072, +3,200 and +6,144. The last row for each interface measures
starts correct at every check from withdrawal through +6,144. All
four rows must pass for a sustained lead. Even one tie matters.

The late comparison takes a separate high for each arm, reader,
panel and interface over strict readings through +3,200. The
strict counts at +4,608 and +6,144 and the count passing at
**both** must each beat that high. The intermediate +3,584 reading
remains visible but is outside this registered comparison. All six
must pass within the same arm and interface. Practice fit, shortcut
and solver checks remain separate. A late rise alone cannot establish
grokking. The same readers and tables recur across comparisons.

## Rebuild locally

The [table tests](../../../sss_tests/test_reader_sustain_timeline.py)
and [chart tests](../../../sss_tests/test_reader_sustain_figure.py)
use fictional memberships and require no training. Run from the
repository root.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_sustain_timeline sss_tests.test_reader_sustain_figure
~~~

After all three aggregate files are present, the following checks
the CSV bytes and emits two example [charts](../../../tools/residual/reader_sustain_figure.py)
to standard output. Run the commands separately to view each SVG.
To create the seven CSVs once in a fresh copy with no tables, add
--write to the first command. The chart columns are observations
spaced equally for readability, with the actual offsets labeled.

~~~sh
python3 -BS -m tools.residual.reader_sustain_timeline
d=docs/residual/reader-transfer/paired/substeps
python3 -BS -m tools.residual.reader_sustain_figure "$d/sustain-history.csv" fresh
python3 -BS -m tools.residual.reader_sustain_figure "$d/sustain-history.csv" validation --metric both_strict --anchor 3072
~~~
