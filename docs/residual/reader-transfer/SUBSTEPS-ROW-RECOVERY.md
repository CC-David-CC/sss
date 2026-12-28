# Does the late loss on shuffled records persist?

Freeze a separate follow-up after the [196,608 comparison](paired/substeps/ROW-196608.md).
That comparison failed its three-reader consistency test. Reader
7614 lost 458 correct fresh reorder pairs between 184,320 and
196,608. Of those net losses, [433 appeared on the original](paired/substeps/ROW-LOSS.md)
before testing the rearrangement. Reader 7613 had a large advantage
on familiar instructions but [lost the first lookup](paired/substeps/ROW-FIRST.md)
when only the second operation changed. All original-layout controls
through [245,760](paired/substeps/LONGER-245760.md) are already known.
Neither changed-layout arm has been extended at registration.

## Continue every branch

Keep the [three training layouts](SUBSTEPS-ROW-ORDER.md). Use the
30,451,712-parameter staged packet histories for 7612, 7613 and
7614. Reuse the original control only after verifying the common
147,456 fork, order and full endpoint chain. Start each fixed and
varying branch from **its own** sealed 196,608 checkpoint. Bind its
model identity, optimizer, RNG, absolute cursor, layout history and
batch order. Recheck the boundary and split restart. Preserve all
losses, clipping, supervision, precision and probe schedules.

|Parent|First probe|Last probe|Role|
|---:|---:|---:|---|
|196,608|199,680|208,896|Interim|
|208,896|211,968|221,184|Interim|
|221,184|224,256|233,472|First comparison|
|233,472|236,544|245,760|Second comparison|

Take four probes per block spaced 3,072 updates apart. Run all
six changed histories in each block before advancing. Use ascending
seeds and alternate fixed first and varying first by the
[original schedule](../../../tools/residual/reader_substeps_row_check.py)
with block indices 4 through 7. Each arm adds 49,152 updates at
eight examples and 800 positions per update. The six arms add
235,929,600 positions across 24 bounded blocks. No result changes
the order, duration or inclusion of a run. Preserve failures,
report pending cells and require verified storage before advancing.

Continue the deterministic table permutations with the original
namespace and **absolute** composition pass. At 196,608 there have
been 172,032 composition updates, or 597 full passes and 96 batches
of the next. Keep the same varying layout for the next 192 batches.
The next layout starts at update 196,801. Fixed keeps its original
fork layout. Reject any new varying layout that duplicates an
earlier layout of that table, the original or the reserved reorder.
Check the remaining batches against the original control.
Location targets follow the rows. Answers, instructions and batch
partners do not change. Practice still excludes BA, validation and
fresh tables. No hints enter free evaluation. Blind data stay sealed.

## Decisions fixed before continuation

* At **both 233,472 and 245,760**, compare varying minus fixed
  on familiar questions correct with stop in both record orders.
  Give the count and signed difference for each seed out of 1,728
  fresh groups. Require a positive difference on every seed at both
  readings for consistency in this extension. Report ties and all
  losses. Repeat separately on validation. Keep the original failed
  test unchanged.
* For 7614 distinguish recovery in absolute performance from a
  change in the control. Call the fresh count recovered to its
  pre-drop level only if varying reaches at least 1,722/1,728 at
  both readings. Separately report whether it beats fixed at both,
  and its distance from 1,264 at 196,608. For every seed show the
  first return to its own 184,320 count, later regressions and both
  contrasts with original. A return observed once is transient
  unless it persists at the remaining scheduled readings.
* Partition failed order pairs into original errors and correct
  originals that fail on the reorder. For originals report first,
  second and joint native and trace ranks, exact with both ranks
  correct, answer and stop, margins and the two row losses. Compare
  changed-key and changed-instruction pairs with reorders and
  alternative paths. Report flips alongside both-correct counts.
  Flag fewer correct originals or key pairs as a trade-off. Never
  impute a joint event from marginals.
* For practice, validation and fresh tables separate familiar and
  BA outcomes. Keep the [positive and negative controls](SUBSTEPS-LAG.md)
  and the six-view criterion. Report gains, losses and retained
  groups at every block boundary. Apply the existing 90% threshold
  to the fraction of all groups correct at both 233,472 and 245,760
  on each development panel.
  Compare retained groups per training position and per elapsed
  second, including restore, checks, probes, archive, gaps and retry
  costs separately. Do not charge a reused original as a new run.

These are three paired histories on repeatedly inspected tables.
Even a sustained recovery here needs independent confirmation.
Neither a late gain nor a persistent stall identifies its cause.
