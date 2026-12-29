# Changing the names rescued a missing two-step operation

**The first reader went from 0 to 555 of 576 complete B → A
groups on fresh tables without a single training update.** A caller
exchanged the names A and B in the question and all 24 table rows.
The reader saw A → B. The two required rows, their order and the
answer stayed exactly the same.

The result repeated across six frozen 30M readers. With the original
names they passed **0 to 3** complete B → A groups per panel.
Renaming just the BA requests gave **421 to 567**. All twelve
comparisons improved on the original answers and on complete groups.
Every comparison beat the strongest fixed shortcut.

The caller knows which spelling to use. We measured how much of the
task it can recover at one checkpoint. Autonomous transfer, a learned
choice of spelling and retention over further training remain open.

## The same question in two spellings

Suppose B takes key 3 to key 8 and A takes key 8 to answer 5.
The question says BA starting at 3. After exchanging the labels,
the same two rows say A takes 3 to 8 and B takes 8 to 5. The
question now says AB starting at 3. Both versions require 3 → 8 → 5.
The caller reads only the operation names. It never supplies 8, 5
or a row location. This example illustrates the rule.

These readers practiced AA, AB and BB combinations. They never
practiced BA as a combination. The [plan](../../SUBSTEPS-RELABEL.md)
fixed the comparisons after the [original evaluation](TOTAL-73728.md)
and before any renamed model scores. Every reader had 73,728 total
updates. The switch marks the start of composition practice. Earlier
switches give more composition practice and fewer initial field
lessons at the same total budget. Each seed contributes both schedules.

## When the caller renames only BA

Each entry is a count out of 576 starts on 48 tables. **Original**
requires the right answer and stop. **Complete** requires the
original plus all five edits, including changes to the two
instructions. The caller decides whether to rename each view
separately. Each arrow reads direct → with caller.

|Switch|Seed|Fresh original|Fresh complete|Validation original|Validation complete|
|---:|---:|---:|---:|---:|---:|
|24,576|7612|23 → 570|0 → 555|24 → 566|1 → 553|
|24,576|7613|26 → 540|0 → 519|26 → 570|1 → 532|
|24,576|7614|37 → 575|0 → 550|39 → 573|0 → 543|
|49,152|7612|34 → 528|0 → 432|39 → 533|1 → 431|
|49,152|7613|33 → 575|3 → 567|28 → 574|1 → 565|
|49,152|7614|36 → 527|0 → 421|36 → 525|0 → 422|

The earlier switch met the 90% target (519 or more complete groups)
in **6 of 6** comparisons. The later switch met it in **2 of 6**,
both on 7613. That seed also did better with the later switch on
both panels. The other two favored the earlier switch. With just
three seeds and repeated tables, these are paired observations.

No previously complete BA group was lost. The larger original-only
counts hide some tradeoffs. The rewrite gained 490 to 548 correct
originals and lost 0 to 5 per comparison. See the
[paired changes](relabel-changes.csv), [individual checks](relabel-checks.csv)
and [decisions by schedule](relabel-decisions.csv).

![Fresh complete groups with three naming policies](relabel-groups-fresh.svg)

[Validation groups](relabel-groups-validation.svg) ·
[All four policies](relabel-scores.csv)

## Why the rewrite has to be selective

Exchanging the names on **every** request increased BA originals
and decreased AB originals in all twelve comparisons. Direct AB
passed 410 to 571 complete groups. A blanket exchange left only
0 to 2. A fixed rename just moves the difficult order.

The selective caller kept every original AA, AB and BB outcome.
It also left every complete AB outcome intact. AA and BB improved
by **414 to 562** and **385 to 539** complete groups respectively.
An edit of AA or BB can become BA. Repairing that view can recover
the whole group even when the original answer was already correct.
Up to one previously complete group was lost per AA or BB comparison.

This is also why originals alone are a weak test. The software
rule “always run AB” gets 576 of 576 BA originals with this caller
and **zero** complete groups. The exact solver passes all 576.
The strongest fixed shortcut on complete BA groups gets 11 on
fresh tables and 3 on validation.

## The largest change was at the second lookup

The first row probe was already right on 491 to 576 BA originals.
The second was right on only **0 to 55**. With both names changed,
the first reached 576 in all twelve comparisons, the second **525
to 576**. Even perfect row probes left errors. For example, early
7613 located both rows on all 576 fresh requests but answered
540 correctly.

![BA location and answer counts on fresh tables](relabel-locations-fresh.svg)

[Validation locations](relabel-locations-validation.svg) ·
[One-sided changes](relabel-edits.csv)

Changing only the question or only the table asks a different
question. For 508 fresh and 525 validation starts the correct answer
also changes. On those starts, among previously wrong answers
recovered by renaming both sides, **97.0% to 100%** had both
locations right. Only **3.0% to 7.0%** also answered both one-sided
questions correctly against their own targets. Those two fractions
can overlap. The [control table](relabel-edits.csv) separates the
cases where the new answer happens to coincide with the old one.

The probes help localize the problem. They cannot establish that
a particular lookup caused a correct answer. A useful next test
is whether a reader can do this without an outside caller, while
keeping the familiar programs and its separate single-read skills.

## Scope and replay

Both panels are development data. They reuse the same 12 starting
keys per table across conditions. Strict groups can also share edits.
The blind bank stayed closed. The six verified model evaluations
took 585.9 seconds summed across readers, including each reader's
setup, restore and internal checks. This excludes archive access,
independent verification and time between launches. Each evaluation
ran both spellings in aligned batches, then selected the outputs
for each policy. These timings do not estimate the serving cost of
one rewrite.

### Cost of the six replays

Times are seconds. Reader links go to the complete aggregate for
that run. Staging includes restoring and checking a temporary input.
Evaluation is inside the timed reader. Verified includes evaluation,
process startup and the independent check after the process exited.
The evaluation column is already included in the verified column.

|Switch|Reader|Staging|Evaluation|Verified|
|---:|---:|---:|---:|---:|
|24,576|[7612](relabel-24576-7612.json)|41.11|97.46|115.62|
|49,152|[7612](relabel-49152-7612.json)|44.33|97.54|113.83|
|24,576|[7613](relabel-24576-7613.json)|30.82|98.11|112.40|
|49,152|[7613](relabel-49152-7613.json)|155.63|98.07|110.85|
|24,576|[7614](relabel-24576-7614.json)|25.98|97.10|109.57|
|49,152|[7614](relabel-49152-7614.json)|28.16|97.65|111.78|

From the first staging attempt to the final verified evaluation,
2,644.1 seconds elapsed including setup and gaps. A resource check
paused the later 7612 restore before it began. The later 7613
transfer reported a failure after copying. After pressure eased,
two full source reads and a check of the existing copy matched
before restore. The temporary copy for the first run needed a
separate check after its removal message failed. All six runs
passed the original replay checks. No reader was replaced.

### Repeat the comparisons

See the [scoring guide](../../SUBSTEPS-RELABEL-TABLES.md). From
the repository root, check the saved aggregates and regenerate a
figure locally. Replace fresh with validation or groups with
locations for the other three.

~~~sh
python3 -BS -m tools.residual.reader_relabel_tables
python3 -BS -m tools.residual.reader_relabel_figure \
  docs/residual/reader-transfer/paired/substeps/relabel-scores.csv fresh groups
~~~
