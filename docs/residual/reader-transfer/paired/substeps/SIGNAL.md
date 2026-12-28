# The new answer lesson alone was enough to disrupt two separate calls

Every reader began at **96/96** complete B→A paths on each
development panel. In the answer-only condition we gave the
reader combined AA, AB and BB questions, with no help about
intermediate steps or which rows to use. After just eight such
updates the three readers completed **47, 74 and 90** of 96 fresh
paths. After 128 they completed **zero** on both panels.

Correct routing labels did preserve a strikingly specific ability.
At +128 every reader trained with the correct routes still ranked
the right B record first on **96/96** starts. Across these conditions
only one reader completed even one fresh path. **Finding the record
and returning its key were separable.**

![Five lessons after eight updates on fresh tables](signal-fresh.svg)

## What changed

Three 30,451,712-parameter packet readers each branched five ways
from 49,152 updates. Every branch restored its own seed’s weights,
optimizer history, random state and practice order. It then saw
the same 128 composition batches for that seed. The first eight
updates used 64 examples. All five branches trained the final
answer and stop.

* **Answer** used only that lesson.
* **Trace** also taught the intermediate predictions.
* **Routes** also taught where to look, without traces. The files
  call this arm *native*.
* **Both** combined the trace and correct route labels.
* **Shifted** kept correct traces but took each pair of route labels
  from the previous example in its batch, wrapping at the start.

The [plan](../../SUBSTEPS-SIGNAL.md) and [scoring rules](../../SUBSTEPS-SIGNAL-CONTRASTS.md)
set the comparisons before these new scores. The [earlier replay](SWITCH-EARLY.md)
informed the choice of +8. We checked all five saved model digests
and external scores from that replay per seed for Both. The same
starting measurements matched across the five branches.

An external caller asks B to return a key. If B gives a key and
stops, the caller asks A to read that key. A path succeeds only
if both answers and stops are correct. The strict score also
requires success after each of five edits. Each panel contains
eight tables with twelve starts each. Neither panel is blind.
The two panels for a seed share the same training history.

## The main comparison went in different directions

What happens to B when we add trace supervision to correct routes?
Kept, lost and gained refer to the same starts from Routes to Both.
The last two columns compare Both with Shifted and Trace respectively.
All entries count correct stopped B keys out of 96 or changes in that
count, eight updates after the switch.

|Reader|Panel|Routes|Both|Kept|Lost|Gained|Net|Both − Shifted|Both − Trace|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|Fresh|62|71|61|1|10|+9|+6|+3|
|7613|Fresh|95|94|93|2|1|−1|+1|−1|
|7614|Fresh|86|85|85|1|0|−1|0|+1|
|7612|Validation|67|69|64|3|5|+2|+4|+1|
|7613|Validation|93|94|92|1|2|+1|+1|−2|
|7614|Validation|87|83|83|4|0|−4|+4|+8|

The first reader gained on both panels, the second changed direction
and the third lost on both. Both beat Shifted in five readings and
tied it in one. It also fell below Trace twice. This misses the
planned rule for a common benefit from correct routing on B keys.

For reader 7613 on validation, adding traces increased the number
of correct keys from 93 to 94 while **complete paths fell from 80
to 77**. The second call matters even when the first improves.

## Was the caller just getting stuck?

At +8 every reader in every condition stopped on all 96 B requests
and all 96 separate A requests given the correct key. Between 94 and
96 first calls produced an accepted key. Every accepted key got a
final stop. The mistakes were already visible in the answers.

With the answer-only lesson, the following counts separate reading
the row, emitting a usable key and answering at the correct key.
Each entry is out of 96. Accepted includes wrong keys.

|Reader|Panel|B row|Accepted|Correct B|A at true key|Path|All views|
|---|---|---:|---:|---:|---:|---:|---:|
|7612|Fresh|96|95|74|57|47|5|
|7613|Fresh|96|96|91|78|74|33|
|7614|Fresh|96|96|92|94|90|77|
|7612|Validation|96|96|74|55|41|3|
|7613|Validation|96|95|93|79|77|35|
|7614|Validation|96|96|92|95|91|80|

By +32, **all five conditions** scored zero strict paths for every
reader on both panels. Some still answered individual originals.

![Five lessons after eight updates on validation tables](signal-validation.svg)

## What survived after 128 updates

Each triple follows seed order **7612 / 7613 / 7614**, out of 96
per reader. B row counts the top-ranked record on the direct B
question. The path uses the unrestricted output vocabulary.

|Lesson|Panel|B row|Correct B|A at true key|Path|
|---|---|---:|---:|---:|---:|
|Answer|Fresh|27 / 69 / 23|0 / 0 / 0|15 / 9 / 9|0 / 0 / 0|
|Trace|Fresh|49 / 37 / 96|0 / 0 / 0|18 / 6 / 19|0 / 0 / 0|
|Routes|Fresh|96 / 96 / 96|0 / 0 / 3|18 / 10 / 16|0 / 0 / 1|
|Both|Fresh|96 / 96 / 96|0 / 0 / 1|16 / 9 / 12|0 / 0 / 0|
|Shifted|Fresh|38 / 7 / 0|0 / 0 / 0|8 / 9 / 14|0 / 0 / 0|
|Answer|Validation|24 / 70 / 26|0 / 0 / 0|16 / 8 / 6|0 / 0 / 0|
|Trace|Validation|47 / 39 / 96|0 / 0 / 0|17 / 4 / 19|0 / 0 / 0|
|Routes|Validation|96 / 96 / 96|0 / 0 / 2|18 / 14 / 15|0 / 0 / 0|
|Both|Validation|96 / 96 / 96|0 / 0 / 0|17 / 11 / 12|0 / 0 / 0|
|Shifted|Validation|50 / 4 / 0|0 / 0 / 0|8 / 8 / 12|0 / 0 / 0|

In a secondary comparison, Routes scored above Answer and Both on
A at the true key in every reader and panel at +128. The scores
were still only 10 to 18 out of 96. Ranking the B row correctly
does little for a caller that cannot get a correct stopped key.

**What did the readers gain on practiced instructions?** The
purple columns in the figures check answers to AA, AB and BB in
one prompt. At +8 there was no shared direction for any registered
contrast on those three measures. At +128 they ranged from 5 to
13, 4 to 11 and 3 to 15 correct out of 96 respectively across the
15 branches and both panels. We did not issue a combined BA prompt.

## What the comparison leaves open

The trace and route losses are unnecessary for this early drop.
The answer-only branches still inherited AdamW history and used
weight decay. All 1,920 measured updates across the fifteen branches
triggered gradient clipping. That fact alone cannot identify the
cause. One useful control would keep the optimizer clock moving
while setting current gradients to zero. Another would keep new
answer gradients but reset optimizer history.

This is a short test of what changed after a lesson switch. It
cannot tell whether further training will restore either call.
Continuation and retention require separate measurements.

## Evidence and marginal cost

The [replay commands](../../SUBSTEPS-SIGNAL-REPLAY.md) cover original
inputs, batch matches and the two-step restart. All three attempts
completed, one per seed. Times are seconds. Restore sums the five
parent restores. Train covers 640 updates per seed. Probes cover all
25 readings. Other includes time between measured sections. Total
is the adapter clock. Launch includes startup through process exit.
After exit includes waiting and the outside verification.

|Seed|Setup|Load|Split|Restore|Train|Probes|Verify|Other|Total|Launch|After exit|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|[7612](signal-7612.json)|4.189|2.299|4.118|5.946|71.220|377.299|1.273|0.502|466.847|475.952|10.012|
|[7613](signal-7613.json)|3.994|2.316|4.424|6.268|73.165|379.147|1.324|0.519|471.155|478.050|12.551|
|[7614](signal-7614.json)|3.865|2.227|3.803|5.720|74.948|376.798|1.204|0.502|469.065|475.889|18.865|

The three runs overlapped. Elapsed time from the first launch to
the last exit was **478.050 seconds** and to the last outside check
**494.754 seconds**. Peak allocated device memory was 859,279,360
bytes per run. Most of the elapsed time went to measurement.

The [series](signal-series.csv), [familiar probes](signal-native.csv),
[matched changes](signal-pairs.csv), [contrasts](signal-effects.csv),
[sign checks](signal-signs.csv) and [batch summaries](signal-batches.csv)
contain 3,215 data rows. Counts and differences can be verified
locally without model weights. Reproducing the original neural
responses requires the sealed checkpoints.

~~~sh
d=docs/residual/reader-transfer/paired/substeps
python3 -B -m unittest sss_tests.test_reader_signal_contrasts sss_tests.test_reader_signal_figure
python3 -B -m tools.residual.reader_signal_contrasts
for panel in fresh validation
do
    python3 -B -m tools.residual.reader_signal_figure "$d/signal-series.csv" "$panel" | cmp - "$d/signal-$panel.svg"
done
~~~
