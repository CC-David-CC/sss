# Brief reminders brought back some two-step answers

**All three 30M readers began with 96 of 96 two-step answers correct.**
After 32 updates on a new lesson, readers given late reminders
completed 17, 11 and 42 fresh paths. Every success for the first
two readers had failed at least one earlier check. For the third,
36 of the 42 paths had stayed correct.

By update 128, **no path stayed correct at every check** under
any schedule. The few remaining successes all came back after a
miss. Swapping the roles in the reminders sometimes worked just
as well. The evidence supports a temporary effect of rehearsal.
It leaves open which parts of the reminders mattered.

## Which lesson did the readers get?

We returned to the same three packet readers used in
[the optimizer comparison](COAST.md). Each had 30,451,712 parameters
and 49,152 updates of single-read practice. We restored all weights,
AdamW state and practice order for each of five branches per reader.
The new lesson used 128 updates of eight combined AA, AB or BB
requests, with supervision on the answer and stop symbol.

A separate caller tests the link between steps. It asks B for a key
and hands that key to A for a value. A complete path needs the
correct key, correct value and both stops on the same question.
We also score A with the true key supplied. The strict check requires
a complete path on the original and five edits. No B→A examples
entered training. A combined B→A prompt would be a different test.

Each branch also computed a batch of eight single reads on updates
1–32. Discard (sham) threw away those extra gradients. Early used
them at 1–16 and Late at 17–32. Both practiced B for a key and A
for a value. Swap instead practiced B for a value and A for a key,
with the same starts and the same answer and stop counts in every
batch. The single-read A and B tables were disjoint. All applied
gradients shared one clip and one optimizer step. At +33 the extra
practice stopped for everyone.

## Same practice budget, different answers

Entries count correct starts out of 96 in seed order 7612, 7613 and
7614. The last row gives the signed difference. At the
[registered comparison](../../SUBSTEPS-PREVENTION.md), both schedules
had applied 128 reminders. Early had gone 16 steps without them and
Late had just finished.

|At +32|Fresh B|Fresh A with key|Fresh path|Validation B|Validation A with key|Validation path|
|---|---|---|---|---|---|---|
|Discard|1 / 0 / 7|36 / 37 / 37|1 / 0 / 3|1 / 0 / 10|34 / 39 / 34|0 / 0 / 3|
|Early|52 / 21 / 9|56 / 41 / 32|28 / 13 / 1|56 / 35 / 9|50 / 41 / 24|30 / 12 / 1|
|Late|36 / 39 / 74|45 / 42 / 58|17 / 11 / 42|40 / 43 / 73|45 / 43 / 54|18 / 16 / 44|
|Swap early|68 / 7 / 14|42 / 40 / 35|28 / 4 / 5|71 / 14 / 13|42 / 40 / 31|36 / 2 / 5|
|Swap late|53 / 51 / 61|58 / 38 / 63|33 / 18 / 38|54 / 53 / 55|57 / 44 / 54|34 / 25 / 33|
|Early minus late|+16 / -18 / -65|+11 / -1 / -26|+11 / +2 / -41|+16 / -8 / -64|+5 / -2 / -30|+12 / -4 / -43|

The timing choice reversed across readers. Even the small two-path
lead for Early on 7613 fresh reversed on validation. Late beat
Discard on both primary measures for every reader and panel here,
but Swap late gave **33 and 18** fresh paths on the first two readers,
ahead of Late by 16 and 7. Neither timing choice beat both controls
on all six comparisons. The best strict score at +32 was 2 of 96.

## What actually survived?

![Fresh two-call answers across eight checks, separating uninterrupted success and recovery](prevention-fresh.svg)

![The same comparisons on validation tables](prevention-validation.svg)

Kept throughout means correct at +0, +1, +8, +16 and +32. Returned
means correct at the start and at +32 with a miss in between.

|Path at +32|Fresh kept throughout|Fresh returned|Validation kept throughout|Validation returned|
|---|---|---|---|---|
|Discard|0 / 0 / 3|1 / 0 / 0|0 / 0 / 2|0 / 0 / 1|
|Early|23 / 5 / 1|5 / 8 / 0|24 / 8 / 1|6 / 4 / 0|
|Late|0 / 0 / 36|17 / 11 / 6|1 / 0 / 38|17 / 16 / 6|
|Swap early|15 / 2 / 5|13 / 2 / 0|21 / 2 / 5|15 / 0 / 0|
|Swap late|2 / 0 / 34|31 / 18 / 4|4 / 4 / 25|30 / 21 / 8|

Reader 7613 illustrates why net gains can mislead. With Late, just
one fresh path passed at +16. That path failed at +32. All 11 now
correct came from the other 95. With Early, five fresh paths had
passed every check through +32. We cannot see what happened between
checks.

## How quickly did the effect fade?

|Path|Fresh +16|Fresh +64|Fresh +128|Validation +16|Validation +64|Validation +128|
|---|---|---|---|---|---|---|
|Discard|10 / 1 / 68|0 / 0 / 0|0 / 0 / 0|11 / 7 / 64|0 / 0 / 0|0 / 0 / 0|
|Early|67 / 35 / 62|0 / 0 / 0|0 / 0 / 0|71 / 35 / 64|0 / 0 / 0|0 / 0 / 0|
|Late|10 / 1 / 68|1 / 7 / 4|0 / 0 / 1|11 / 7 / 64|1 / 6 / 5|0 / 0 / 1|
|Swap early|64 / 20 / 67|0 / 0 / 0|0 / 0 / 0|64 / 24 / 69|0 / 0 / 0|0 / 0 / 0|
|Swap late|10 / 1 / 68|1 / 5 / 13|0 / 0 / 1|11 / 7 / 64|2 / 5 / 9|1 / 0 / 0|

Right at the end of each reminder window, Early beat Late on paths
by 50, 24 and 20 fresh starts and 53, 19 and 20 validation starts.
This matches time since the last reminder but gives Late 16 more
composition updates. Sixteen steps after withdrawal the fresh
differences were +24, +8 and −9. Neither comparison isolates recency.

At +64, Late beat Early on the stopped B key and full path on both
panels for every reader. The late swap also beat Early on paths
throughout that reading. By +128 each branch had at most one path
per reader and panel, and none passed the strict check. The
[decision table](prevention-gates.csv) shows no sustained timing
advantage or consistent benefit specific to the requested roles.

At +128, reader 7614 with Early still ranked the correct B row
first on all 96 fresh starts but emitted **zero legal keys**.
With Late it again ranked 96 rows correctly and emitted 57 legal
keys, nine correct with a stop. Giving A the true key yielded 13
answers. Only one free path succeeded. Neither the row score nor
the format check alone tells us whether two reads will work together.

At that point native AA, AB and BB scores were 5–10, 5–12 and 3–14
of 96 across the branches, seeds and panels. A short intervention
does little to establish mastery of the new lesson. The next test
should keep both skills in practice for longer, then track what
happens after withdrawal. A long run could still change the outcome.

## Reproduce the comparison

The [timeline method](../../SUBSTEPS-PREVENTION-TIMELINE.md)
defines the counts and shows how to regenerate both charts. The
aggregates for [7612](prevention-7612.json),
[7613](prevention-7613.json) and [7614](prevention-7614.json) feed
the [readings](prevention-series.csv), [histories](prevention-history.csv),
[matched differences](prevention-effects.csv),
[equal-lag comparisons](prevention-lag.csv),
[directions](prevention-signs.csv), [dose records](prevention-practice.csv)
and decision table. These are development panels. Each uses 12
starts on each of eight tables. The same reader contributes to both
panels. Five branches on one parent share a training history.

All three split checks and 15 branches finished on the first attempt.
Discard reproduced all 128 [answer-only updates](SIGNAL.md) per
reader and the five original observations. Both delayed conditions
matched Discard through +16. We checked 6,240 table rows and
7,650 bounds on joint success histories separately. Each reader
ran 640 composition steps, 160 extra gradient calculations and
7,680 probe batches, plus its restart check. Each branch processed
128,000 training positions, including discarded work.

Times below are seconds. The first checks started 39 seconds before
dispatch, with a repeat just before launch. Total uses the training
adapter clock. Launch to exit includes startup and outside guards.
After exit includes waiting and independent readback. All three ran
concurrently, taking 756.912 seconds to last exit and 781.110 to
last readback. Aggregate checks took another 29 seconds. Peak
allocation was 975,267,840 bytes per reader. Costs exclude training
the shared parents. There was no retry downtime.

|Seed|Setup|Load|Split|Restore|Train|Probes|Verify|Other|Total|Launch to exit|After exit|
|---|---|---|---|---|---|---|---|---|---|---|---|
|7612|6.353|2.263|3.930|5.835|120.361|605.705|1.348|0.590|746.385|754.222|13.359|
|7613|5.878|2.297|4.085|6.179|118.474|606.950|1.423|0.574|745.859|754.388|19.699|
|7614|6.224|2.205|3.998|5.674|123.910|603.746|1.256|0.507|747.520|756.912|24.198|
