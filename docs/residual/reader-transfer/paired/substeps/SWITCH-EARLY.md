# The handoff broke while the first answer still looked like a key

Eight composition updates were enough for all three readers to
lose some complete B→A paths on both panels. At +8 each reader
still returned a legal key and stopped on **96 of 96 starts** in
each panel. On fresh tables the two calls worked together on
only **39, 77 and 70** starts, down from 96 each.

By update 32 every reader ranked the correct B record first on
96 of 96 original requests on each panel. The readers completed
only **2, 0 and 4** paths on fresh and **1, 0 and 3** on validation.
No complete free group survived on either panel. At update 128 even
the original paths scored zero in every reader and panel. The
remaining samples through 3,072 were also zero.

**Practical consequence.** To test preservation, measure the first
updates and try maintaining the individual reads from the start of
composition. Waiting 3,072 updates to reintroduce those exercises
would test recovery after a measured loss. A fair test would give
both schedules equal practice and check both skills after withdrawing
the exercises. This replay did not try either intervention.

## What was measured

An external caller asks B for a key, passes the returned key to A
and asks for a value. A path requires two correct responses and
two stops. A group requires the path on the original and all five
edits. A correct final answer can follow an incorrect key. We
count those separately.

The [plan](../../SUBSTEPS-SWITCH-EARLY.md) fixed the first eight
table pairs from each of two development panels. Each table has
twelve related starts. All counts here use those same 96 starts
per reader, instruction pair and panel. The [full endpoint
comparison](KEY-RANK.md) used 576. For example, each reader at +3,072
completed two fresh paths when restricted to keys in the full panel.
Both successes fell outside these first 96 starts. The eight readings replay the three existing histories
with an external caller. They do not measure whether the model
chooses to run both calls on its own.

![Fresh tables at all eight offsets](switch-early-fresh.svg)

## First visible change

The primary reading is the correct key **and** stop when B may
emit any of 32 symbols. The offsets count updates after 49,152.
Each update presents eight examples. By the +8 reading the model
had practiced on 64 composition examples.

|Seed|Panel|+0|+1|+8|+32|+128|+512|+1,536|+3,072|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|fresh|96|95|71|5|0|0|0|0|
|7612|validation|96|94|69|11|0|0|0|0|
|7613|fresh|96|96|94|0|0|0|0|0|
|7613|validation|96|96|94|0|0|0|0|0|
|7614|fresh|96|96|85|12|1|0|0|0|
|7614|validation|96|96|83|11|0|0|0|0|

7612 first declined at +1. The others still had 96 at +1 and
first showed a decline at +8. No reader showed a later increase
in this count on either panel. These are observations at specific
times. For 7613 and 7614 we cannot date the first failure within
the seven intervening updates.

Here are the complete paths with that same free decoder.

|Seed|Panel|+0|+1|+8|+32|+128|+512|+1,536|+3,072|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|fresh|96|95|39|2|0|0|0|0|
|7612|validation|96|94|37|1|0|0|0|0|
|7613|fresh|96|96|77|0|0|0|0|0|
|7613|validation|96|96|77|0|0|0|0|0|
|7614|fresh|96|96|70|4|0|0|0|0|
|7614|validation|96|96|69|3|0|0|0|0|

The [signed changes](switch-early-deltas.csv) show a decline on
every seed and panel between +1 and +8, then again between +8 and
+32. The drops were 19–57 and 36–77 paths respectively. For the
[complete groups](switch-early-series.csv), fresh counts at +8
were 2, 43 and 25. Validation counts were 2, 41 and 27. All six
fell to zero by +32. See the [first changes and later rises](switch-early-drops.csv)
and [all directions including ties](switch-early-signs.csv).

## Both calls contributed to the early loss

At +8 the first record ranked correctly on 95 or 96 starts for
every reader and panel. Restricting the first answer to the twelve
legal keys recovered no additional original paths. B was already
choosing a legal symbol. Its identity could be wrong. Even when
given the **true** key, A made errors too.

For fresh starts at +8, the following four middle columns partition
all 96 requests. B is scored on the free response. A is scored
independently at the true key. When B succeeds, that is exactly the
key A receives. The last column counts correct final answers after
wrong handoffs in the actual free chain.

|Seed|Both|B only|A only|Neither|Correct final after wrong B|
|---:|---:|---:|---:|---:|---:|
|7612|39|32|13|12|2|
|7613|77|17|2|0|0|
|7614|70|15|9|2|0|

For example, 7613 gave the correct key on 94 starts. Of those,
A gave the wrong response on 17. Supplying the true key on every
start brought the total up to 79. Improving the first selection
alone could recover at most the two paths where A alone succeeded
with that fixed second reader.

## When the format began to matter

At +32 the readers differed even on the type of response. 7613
freely returned a legal key on just four fresh starts. 7614 still
returned a legal key on all 96 but got only twelve right. The
second panel showed the same contrast, with zero and 96 legal
keys respectively.

|Seed|Panel|B legal|B correct and stopped|Best key and stop|A given true key|Both free|Both with keys only|
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|fresh|23|5|20|21|2|6|
|7612|validation|27|11|25|14|1|1|
|7613|fresh|4|0|21|42|0|10|
|7613|validation|0|0|20|42|0|8|
|7614|fresh|96|12|12|13|4|4|
|7614|validation|96|11|11|19|3|3|

No restricted path survived all six views at +32. All three
readers still beat the fixed key (8/96) and the shifted target
on the **first** restricted key on both panels. The number of
reader and panel combinations beating both controls at the eight
readings was 6, 6, 6, 6, 5, 2, 0 and 2. At +3,072 only 7613 beat
both on both panels. The [decoding table](switch-early-decoding.csv)
includes the counts with and without stops, logit margins, value
reads and conflicts. No free B response was a legal key from
+512 through the last sampled reading.

The same caller also struggled on the familiar operation orders.
At +32 the original free paths for AA, AB and BB ranged from zero
to four successes out of 96, with no complete group on any seed
or panel. The [path table](switch-early-paths.csv) gives all four
orders and six callers, including translated values, swapped keys,
and retained, lost and gained paths between adjacent samples.

![Validation tables at all eight offsets](switch-early-validation.svg)

## Reproduction and cost

Each 30,451,712-parameter parent had received 12,288 value and
36,864 field updates. Replay the same 3,072 AA, AB and BB updates
with the original optimizer and random state as specified in the
[protocol](../../SUBSTEPS-SWITCH-EARLY.md). BA stayed outside the
updates. Verify the aggregate records for
[7612](switch-early-7612.json), [7613](switch-early-7613.json) and
[7614](switch-early-7614.json). Regenerate the tables and plots with the
[timeline tools](../../SUBSTEPS-SWITCH-TIMELINE.md).

All three reproduced the start, the two-update restart check, the
training interval and the final model, optimizer, random state and
assessment. The extra probes left the measured state unchanged.
The original and strict endpoint counts also matched all 576
comparisons against the corresponding ordered subsets of the six
frozen replays. Repeating the membership check requires those
private flags. Public checks use the aggregate records.

The first attempt on each reader ended after 465.16, 464.17 and
465.25 seconds without a score. Host memory was rising near the
restart check. The logs did not identify the precise cause. The
[revised restart](../../../../../sss_integration/reader_switch_early.py)
checked optimizer tensors in smaller batches, reloaded the original
parent and retained the full state comparison. The same 3 GiB
per-process limit and 1,800-second cap per attempt remained in force.

The table shows seconds for each successful replay. The probe column covers
all eight additional readings across both panels. The initial and
final columns include full assessments. The Verify column times the final
state check inside the replay. Totals include small unlisted intervals.

|Seed|Setup|Restore|Initial|Split|Updates|Probes|Final|Verify|Total|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|6.51|2.29|445.29|3.94|351.00|78.36|444.97|2.09|1334.46|
|7613|6.98|2.31|446.03|3.96|356.02|78.88|445.46|2.06|1341.70|
|7614|6.26|2.20|445.33|4.37|373.16|78.62|445.02|2.05|1357.02|

Peak allocated device memory was 861,761,024 bytes per reader.
Dispatch through return took 1,345.98, 1,351.90 and 1,366.88
seconds. Verification after return, including waiting for the
other readers, took another 27.92, 25.83 and 15.11 seconds.
The three readers ran concurrently. These are replay costs.
The [original training clocks](SWITCH-49152-52224.md) are unchanged.

A later recovery beyond the measured interval remains possible.
The evidence identifies an early loss of performance under this
call interface. It does not establish that the information was erased.
