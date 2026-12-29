# The readers kept finding the row and lost the handoff

**All three targeted readers still found the right first row on
96 of 96 fresh starts. Yet they completed just 5, 14 and 14
two-call answers at the last reading**, down from 96, 90 and 96
at the last reminder. During the intervening 3,072 updates they
kept practicing familiar combinations. At the end they answered
288, 288 and 268 of those 288 questions correctly.

One example separates the skills. Reader 7612 passed all 96
questions in all six versions when a caller asked for one step
at a time, 128 updates after reminders ended. At that very same
reading, when given the two steps in **one prompt**, it answered
**zero of 96 originals** correctly. The one-prompt format already
worked on all 288 familiar originals on the fresh panel.

## What each reader had practiced

These 30,451,712-parameter packet readers learned two lookup
operations, A and B. Imagine B sends key 3 to key 8. A then needs
key 8 to find the answer. A caller can ask B for the key, pass
the generated key to A and ask A for a value. We require both
replies and both generated stops. With one prompt the reader
has to do the linking itself and produce a stopped answer.

The [training plan](../../SUBSTEPS-REHEARSE.md) started three copies
of each field reader at 49,152 updates, with the same optimizer
history and random states. All nine practiced AA, AB and BB,
including losses for locating both rows. **None practiced BA as
a combination.** They all did the same amount of additional work
on single steps through update 73,728.

* **Target** practiced the B key and the A value.
* **Swap** practiced the B value and the A key on the same rows.
* **Discard** computed the Target lesson and discarded its gradient.
  This is `sham` in the files.

For the last 3,072 updates, through 76,800, all readers practiced
only the combinations. We kept all three seeds and all 24 readings.
Every triple below follows seed order **7612 / 7613 / 7614**.

Each development panel has eight table pairs and twelve starting
keys per pair. A **strict** group needs a correct original and
all five edits. Three edits change the required answer. Reordering
rows and using another path to the same intermediate preserve it.
Each panel reuses the same 96 starts per program. These are paired
descriptions of three training seeds. Blind assessment stayed closed.

At the start of this study, all three readers already solved all
96 fresh strict groups when the caller linked the steps. In one
prompt, they answered **8 / 9 / 9** originals and passed **zero**
strict groups. This lets us ask two questions separately. Can a
reader retain a skill it already has with a caller? Can it learn
to do the linking itself when it sees other combinations?

## What changed after the last reminder?

Zero marks the last reminder, immediately after update 73,728.
The rows follow the very same readers and fresh starts.

|More updates|Target originals|Target strict|Swap originals|Swap strict|
|---:|---:|---:|---:|---:|
|0|96 / 90 / 96|95 / 47 / 45|61 / 54 / 91|28 / 15 / 78|
|128|96 / 96 / 90|96 / 89 / 15|80 / 49 / 83|58 / 12 / 59|
|1,536|14 / 33 / 50|0 / 0 / 2|22 / 73 / 27|1 / 44 / 3|
|3,072|5 / 14 / 14|0 / 0 / 0|33 / 3 / 15|3 / 0 / 0|

Discard scored zero two-call originals on the fresh panel at all four readings.
On validation, Target went from **96 / 92 / 96** to **7 / 17 / 14**
originals. Its strict counts went from **96 / 52 / 49** to
**0 / 0 / 1**. At withdrawal, Target beat Swap on originals on
both panels in every seed. Swap beat Target on strict groups in
7614 on both panels. Choosing the right reminder does not win
every comparison.

![Two correct calls on fresh starts at each check and at all checks so far](rehearse-withdrawal-path-fresh.svg)

[Validation checks](rehearse-withdrawal-path-validation.svg) ·
[Same questions over time](rehearse-history.csv) ·
[Paired gains and losses](rehearse-effects.csv) ·
[Differences across readers](rehearse-signs.csv)

## Which step broke?

At the last reading, we also supplied A with the correct key
regardless of B's reply. That separates the two failures on each
original start. The table counts errors in B and in the separate check of A.
It uses Target on the fresh panel.

|Reader|B failed alone|A failed alone|Both failed|Both passed|
|---|---:|---:|---:|---:|
|7612|11|26|54|5|
|7613|64|1|17|14|
|7614|12|35|35|14|

In 7613, A still worked on 78 of 96 starts with the right key.
B produced an in-range key on just 17, including 15 correct
stopped keys. For 7612 and 7614, even a perfect first step would
have left A at 16 and 26 of 96.

The failures had already diverged halfway through withdrawal.
After 1,536 updates, reader 7612 returned 93 correct stopped
keys but A used a supplied correct key successfully just 14 times.
For 7613 the counts were 40 and 81. In 7614 they were 80 and 59.
Testing B alone would miss the difficulty on A.

The B row measurement is a location probe. A high
score cannot establish which information caused a generated token.

### Would an answer format help?

Let B choose its first symbol from the twelve legal keys instead
of all 32 symbols. B must still generate a stop and A still sees
the key B chose. We also changed the chosen key by flipping its
low bit before A saw it. We kept B's stop unchanged. A changed
key can occasionally repair a wrong choice.

The first two columns count correct B replies including the stop.
The last three require a correct handoff and final reply. All
entries are out of 96 after 3,072 updates without reminders.

|Target reader|B free|B restricted|Free path|Restricted path|Restricted then flipped|
|---|---:|---:|---:|---:|---:|
|7612 fresh|31|86|5|14|0|
|7612 validation|55|93|7|10|0|
|7613 fresh|15|65|14|56|2|
|7613 validation|21|70|17|54|4|
|7614 fresh|49|67|14|20|0|
|7614 validation|43|65|14|20|0|

A useful part of B's ranking survived in every reader. The
restriction recovered 55 fresh keys in 7612 but only nine extra
paths. In 7613 it recovered 50 keys and 42 paths. In 7614 the
gains were 18 keys and six paths. This was a decoding intervention
on the saved measurements. We did not retrain to enforce this
format. Flipping a choice tests the supplied link in two calls.
It cannot tell us how the reader answers a single prompt.

There is a catch. Changing a correct key necessarily breaks the
path score because the score itself requires that key. We also
checked **the final reply alone**, still including the stop. It
can be correct even if the handoff was wrong. Here are the counts
before and after flipping the restricted key.

|Target reader|Fresh final|Validation final|
|---|---:|---:|
|7612|16 → 13|10 → 9|
|7613|56 → 4|56 → 9|
|7614|22 → 3|23 → 6|

In 7613, changing the key cost 52 correct final replies on net
on fresh tables. In 7612 it cost just three. That reader already
had low final accuracy before the change. The small difference
leaves little evidence either way about how often it used the key.
These totals come from the `exact` field in the BA caller records
for `self_keys` and `toggled`. They do not give individual flips.

![B answers, independent A answers and completed paths on fresh starts](rehearse-calls-fresh.svg)

[Validation calls](rehearse-calls-validation.svg) ·
[First call controls and failure counts](rehearse-series.csv)

## Can the reader learn familiar combinations and still fail BA?

Yes. Target met the [familiar acquisition rule](../../SUBSTEPS-REHEARSE-GATES.md)
for every seed. Swap met it for 7612 and 7614. Discard met it
for none. The rule requires at least 274 of 288 practice originals
and 260 of 288 fresh originals at **both** 12,288 and 24,576
composition updates. The other four histories were unresolved by
that rule. All nine were above both cutoffs at the last reading.

On the regular grid every reader already scored at least 260 on
fresh originals at its first qualifying practice reading. There
was no observed low-to-high delay after fit on these familiar
questions. We cannot resolve transitions between measurements.

![Familiar original questions on practice and two development panels](rehearse-familiar.svg)

[Scores by program](rehearse-practice.csv) ·
[Time to fit and transfer](rehearse-fit.csv)

The omitted order behaved differently. Across all nine runs, both
panels and all readings, the largest one-prompt BA score was
**14 of 96** originals. The highest strict count was **3 of 96**.
The test requires the same 87 starts to pass all six views at
both milestones in every seed and panel. No arm came close.
Two calls also fell short of the shared threshold. In 7613,
Target passed just 59 fresh strict groups at the first milestone
and 47 at the second. Only **31** passed at both. Between those
checks it lost 28 groups and gained 16. The corresponding shared
counts were 95 for 7612 and 36 for 7614.

No reminder choice met the common late-rise test on
either interface. We observed no jump meeting that rule across every
seed and panel. The measurements leave open what longer practice or
a different lesson might accomplish.

![BA with one prompt or two calls on the fresh panel](rehearse-transfer-fresh.svg)

[Validation curves](rehearse-transfer-validation.svg) ·
[Same starts under both formats](rehearse-joint.csv) ·
[Milestones](rehearse-milestones.csv) ·
[Target leads](rehearse-gates.csv) ·
[Late rises](rehearse-late.csv)

To follow the few complete one-prompt successes through withdrawal,
see the [fresh](rehearse-withdrawal-ba-strict-fresh.svg) and
[validation](rehearse-withdrawal-ba-strict-validation.svg) counts.

## What if the caller exchanges the names?

We tried the [same rule](RELABEL.md) as in an earlier comparison.
When the requested order is BA, the caller exchanges A and B in
the instructions and table labels. The intended rows and answer
are unchanged. The caller checks each view separately. At update
76,800 the strict scores were as follows, out of 96 per reader.

|Reminder|Fresh direct|Fresh renamed|Validation direct|Validation renamed|
|---|---:|---:|---:|---:|
|Target|0 / 0 / 0|96 / 96 / 69|0 / 0 / 1|95 / 95 / 62|
|Swap|0 / 0 / 0|92 / 83 / 95|0 / 0 / 0|84 / 75 / 96|
|Discard|0 / 0 / 0|73 / 92 / 76|0 / 0 / 0|79 / 93 / 72|

Renaming helped even when two separate calls were no longer
reliable. A caller that knows which spelling to change supplied
the policy. The reader still needed to compute the answer.
Every strict comparison at the last reading improved with the
caller. None of the three lessons reached the 87-group threshold
with help across **all** readers and both panels at this reading.
In particular, the two perfect fresh counts for Target sit beside
69 on the third reader. The two assisted snapshots provide no
evidence of uninterrupted retention between them.

[Exact solver and shortcuts](rehearse-shortcuts.csv) ·
[Transfer decisions](rehearse-transfer.csv) ·
[With and without assistance](rehearse-caller.csv) ·
[Changes on the same starts](rehearse-rewrites.csv) ·
[Individual edits](rehearse-edits.csv)

## What this leaves open

The [shorter study](SUSTAIN.md) also showed a loss of the handoff
but lacked strong practice fit. Here both the composition objective
and the length of rehearsal changed, so their individual effects
cannot be separated by comparing the two studies.

We observed what followed withdrawal in each run. To isolate its
effect, restore each reader at 73,728 and replay the **same** last
3,072 updates twice, with and without the reminder gradient.
Check exact replay of the original ending before comparing the
branches. In a separate frozen test, ask whether the reader can
choose a useful spelling without the caller identifying BA for it.

## Work and retained answers

Across the nine continuations, 248,832 updates consumed 3,760,128
examples, or 376,012,800 training positions. This includes the
Discard lessons and repeated examples. From first dispatch to the
last verified restore took **6 hours 14 minutes 49 seconds**, about
167 examples per wall second. Three runs overlapped within each
wave. The initial 49,152 updates, preparation before the first
launch and subsequent analysis are outside that time.

The wall clock includes checks, waits and four interrupted storage
attempts. One stopped on an initial check whose cause was unresolved.
One write stopped under I/O pressure. The incomplete attempt was
excluded and a fresh copy verified. Two more start checks stopped
before any write. No training run was dropped or replaced.

For every reader and lesson on the fresh panel, at least one
of the nine withdrawal readings had **zero strict one-prompt
BA successes**. Consequently zero such groups stayed correct
at every reading, and the rate of newly retained strict BA
answers was zero. This negative result is specific to that
criterion. It says nothing about the cost of learning other tasks.

[Work by reader](rehearse-cost.csv) ·
[Time and throughput](rehearse-throughput.csv) ·
[Relative clock](rehearse-wall.json)

## Reproduce the comparisons

The three public aggregates cover [7612](rehearse-7612.json),
[7613](rehearse-7613.json) and [7614](rehearse-7614.json).
See the [measurement definitions](../../SUBSTEPS-REHEARSE-TIMELINE.md),
[figure guide](../../SUBSTEPS-REHEARSE-FIGURES.md) and
[cost accounting](../../SUBSTEPS-REHEARSE-COST.md).
From the repository root, check the saved tables locally.

~~~sh
python3 -BS -m tools.residual.reader_rehearse_timeline
python3 -BS -m tools.residual.reader_rehearse_assistance
python3 -BS -m tools.residual.reader_rehearse_cost
~~~
