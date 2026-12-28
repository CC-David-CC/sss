# How much can move without a new learning signal?

After the [answer-only lesson](paired/substeps/SIGNAL.md), three readers
lost paths despite receiving no supervision on intermediate steps.
That comparison still changed the answer objective and carried
optimizer history from single reads. The [optimizer experiment](SUBSTEPS-COAST.md)
separates several possible explanations.

## Read the comparisons in this direction

Each contrast counts correct starts in the **first** condition minus
the **second**, for the same reader, table panel and number of batches.
A gain is a start that failed in the second condition and passed in the
first. A loss goes the other way. Net equals gains minus losses.
The code reverses the gained and lost counts when the source pair is
stored in the opposite direction. The number of starts kept and the
number failing both do not change.

|Contrast|What changes|
|---|---|
|Coast − Decay|Allow old moments to act with explicitly zero current gradients|
|Decay − Frozen|Apply weight decay and advance the optimizer with zero moments and zero current gradients|
|Coast − Frozen|Carry old moments and apply decay with zero current gradients|
|Answer − Coast|Use the current answer gradients with the inherited state|
|Clear first − Answer|Clear the first moment at the start and retain the second moment and clock|
|Reset − Answer|Reset both moments and the optimizer clock before learning answers|
|Reset − Clear first|Also clear the second moment and reset the clock|

The primary comparison is **Coast − Decay at +8**, separately for a
correct stopped B key and a complete B→A path. Also examine A with
the correct key supplied, strict success on the original and five
edits, and single-prompt AA, AB and BB answers. These have 96 starts
on eight tables for each panel per reader. The study never prompts
the reader to do BA in one call.

A strict common direction requires the same nonzero sign for all
three readers on both development panels at one reading and measure.
A tie blocks that conclusion. Both panels share the same training
run for their seed. Large changes in opposite directions can cancel
in a total. Check the paired starts as well as the signed differences.

## Interpreting the clocks

The six branches see the same batches. The clock for exposure counts
batches since the parent. The optimizer clock may differ. At +8,
Frozen still has step 49,152. Reset has step 8. The others have step
49,160. All six have computed eight backward passes. Only Answer,
Clear first and Reset have applied the corresponding answer gradients.

The movement table measures the Euclidean distance from each branch
to its parent. Relative movement divides this by the parent’s
Euclidean norm. One row describes all tasks and both panels at that
point. The chart displays this fraction as a percentage. A large
distance does not imply a large change in task accuracy.

With explicit zeros, AdamW still uses its accumulated state and
performs weight decay. Frozen skips the optimizer step. Decay keeps
the inherited clock but clears both moments. The comparison with
Coast therefore holds decay and the clock fixed. After the first
update, different weights can produce different gradients on the
same inputs. These are comparisons of complete training paths.
Reset changes bias correction as well as the second moment relative
to Clear first.

## Local checks

The [verifier](../../../tools/residual/reader_coast.py) checks the
earlier answer branch, all three source identities, step clocks,
activity, weight displacement and matched scores before the
[reducer](../../../tools/residual/reader_coast_contrasts.py) reads
the results. Source pairs use the [registered order](../../../sss/suites/ascii_school/reader_coast.py).
The [charts](../../../tools/residual/reader_coast_figure.py) group
the three branches that discard or zero current gradients first.

|File suffix|Data rows|Contents|
|---|---:|---|
|series|180|Scores and separate stop controls for the two calls|
|native|540|Combined prompts, row ranks, answers, stops and edits|
|pairs|3,150|Every pair of conditions in recorded order|
|effects|1,470|Seven signed comparisons with retained, lost and gained starts|
|signs|245|Range, ties and direction across the six reader-panel readings|
|motion|90|Exposure and optimizer clocks, step counts and weight movement|

The [contrast tests](../../../sss_tests/test_reader_coast_contrasts.py)
and [chart tests](../../../sss_tests/test_reader_coast_figure.py)
use synthetic measurements.

~~~sh
python3 -B -m unittest sss_tests.test_reader_coast_contrasts sss_tests.test_reader_coast_figure
~~~

With all three reports in place, the following commands verify the
tables and render a chart. Use --write to create the tables once
in a fresh directory containing the required inputs. The chart
also accepts validation and offsets 0, 1, 32 and 128.

~~~sh
d=docs/residual/reader-transfer/paired/substeps
python3 -B -m tools.residual.reader_coast_contrasts
python3 -B -m tools.residual.reader_coast_figure "$d" fresh --offset 8
~~~
