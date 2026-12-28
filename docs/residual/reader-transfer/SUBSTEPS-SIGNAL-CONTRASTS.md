# Comparing five lessons on identical batches

The [five-fork plan](SUBSTEPS-SIGNAL.md) asks what happens to the
first call when we start training a two-step response. All five
lessons use the same answer labels. The extra instruction varies.
Trace labels teach intermediate predictions. Route labels teach
the model where to look. The shifted control keeps correct traces
and trains against the preceding example’s routes in the same batch.

The [earlier replay](paired/substeps/SWITCH-EARLY.md) motivated
the choice of update eight. The alternatives start from the same
three saved readers. Two panels per reader give two views of a
training history. Each of the 96 starts per panel shares a table
with eleven others. Keep each reader and panel visible.

## What counts as success

An external caller asks B for a key. Only a key from 0 to 11
followed by a stop can reach A. A legal response can still be
wrong. Score A separately at the **true** key as well as at the
key B hands back. Count the following for every reader at +0, +1,
+8, +32 and +128.

|Measure|Unit out of 96|
|---|---|
|b_returned|B gave the correct key and stopped|
|true_a|A gave the correct value at the supplied true key and stopped|
|path|Both calls succeeded on the same original start|
|strict|The path worked on the original and all five edits|
|AA, AB, BB|The practiced two-step request got the correct answer and stop on one prompt|

The first four scores describe two separate calls. The last three
measure the native task. We never issue BA as one prompt here.
A row of 96 correct B keys and 50 true-key A successes must give
50 paths. If B and A each score 50, anywhere from four to 50 paths
can succeed. We use the observed intersections throughout.

The series table also counts B stops over all 96 requests,
accepted keys with a stop, A stops at the true key over all 96,
and final stops after accepted keys. Use **b_accepted** as the
denominator when computing a conditional final stop rate. If it
is zero the rate is undefined. The unconditional final count
includes cases where the right answer followed a wrong first key.
Only the path count requires a correct handoff.

## How to read the differences

Each difference uses counts on the same starts. Positive means
more successes with the first term. The primary comparison is
**both minus native** at +8 on correct stopped B keys. Here
“native” names the arm with correct route supervision and no trace
labels. All arms receive the native answer loss.

|Difference|Question|
|---|---|
|both − native|What changes when traces accompany correct routes?|
|both − shift|What changes when route labels align with the right examples?|
|both − trace|What changes when correct routes accompany traces?|
|trace − answer|What do traces change without route labels?|
|native − answer|What do correct routes change without trace labels?|
|interaction|How much does the trace effect change when correct routes are present?|
|answer − initial|How far does the reader move with only the answer lesson?|

Interaction is (both − native) − (trace − answer). A shifted
route can itself do harm. To claim a common positive route benefit
with trace present, both − shift **and** both − trace must each
be positive for every reader on both panels at that reading and
measure. A tie prevents a shared direction. The signs table uses
1 for all positive, −1 for all negative and 0 otherwise.

The pairs table follows the recorded order answer, trace, native,
both, shift. In each row, net = end − start = gained − lost.
For **both − shift** read the both-to-shift row backwards. Exchange
lost and gained and negate net. Kept and neither stay the same.
Equal totals can hide entirely different sets of successes.

The measured differences include the optimizer history and
gradient clipping. These short forks cannot resolve later recovery.
The [verifier](../../../tools/residual/reader_signal.py) checks
the practice prefix, original replay, accidental matches and
paired counts before the [reducer](../../../tools/residual/reader_signal_contrasts.py)
combines any results.

## Reproduction

|Table|Data rows|Contents|
|---|---:|---|
|series|150|Free and restricted keys, calls, stops, paths and familiar answers|
|native|450|Practiced answers, both locations, trace ranks, flips and joint edits|
|pairs|2,100|All ten pairs of lessons on the seven measures|
|effects|210|Starting score, all five arm counts and signed contrasts|
|signs|245|Agreement, ties and range across three readers and two panels|
|batches|60|Cumulative examples, coincidences, clipping and norms by arm|

Run the [contrast tests](../../../sss_tests/test_reader_signal_contrasts.py)
and [chart tests](../../../sss_tests/test_reader_signal_figure.py)
locally. Their inputs are fictional. They check contrast directions,
complete turnover, ties, shared starts and every chart value across
the ten panel and update choices.

~~~sh
python3 -B -m unittest sss_tests.test_reader_signal_contrasts sss_tests.test_reader_signal_figure
~~~

Once all three verified reports exist, the default command checks
all six CSV files byte for byte. Use the --write flag only to create
a new set. The [chart generator](../../../tools/residual/reader_signal_figure.py)
displays the +8 comparison by default. Select any registered reading
with --offset and either fresh or validation.

~~~sh
d=docs/residual/reader-transfer/paired/substeps
python3 -B -m tools.residual.reader_signal_contrasts
python3 -B -m tools.residual.reader_signal_figure "$d/signal-series.csv" fresh --offset 8
~~~
