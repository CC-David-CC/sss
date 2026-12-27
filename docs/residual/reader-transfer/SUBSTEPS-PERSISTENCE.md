# Does a late gain in two reads persist?

**Registered after [73,728 updates](paired/substeps/EXT-73728.md).
No follow-up results yet.** The fresh familiar count rose from
161 to 1,670 of 1,728 for seed 7614. Its prior strict count was
zero. Seed 7613 improved on practice while fresh accuracy fell.
Seed 7612 recovered familiar answers but had already lost all
78 earlier strict BA successes. This follow-up keeps all three
histories and asks whether the same requests stay correct.

## Two fixed readings

Finish the original [matched controls](SUBSTEPS.md) first. Before
the [practice-order intervention](SUBSTEPS-ORDER.md), continue
all three 30,451,712-parameter staged packet readers to **86,016**
and **98,304** total updates. Complete each cohort before the next.
Each reader sees 61,440 then 73,728 composition batches in total.
These readings have no direct or interleaved equal-budget counterpart.
Keep the original benchmark and both earlier extensions intact.

Use the [same continuation procedure](SUBSTEPS-STALLS.md#reproduce-the-separate-extensions),
including split restart, parent replay, two verified frame reads,
a separate sink and archive readback. Set END to 86016 or 98304
and use the immediately preceding archive for that seed. The
[generator and pins](../../../sss/suites/ascii_school/reader_substeps_persistence.py)
bind the first new block to the 73,728 checkpoint and the second
to its child. Rebuild the seeded shuffled epochs from the beginning
and verify every earlier composition batch. Finish the 96 remaining
batches in the partial epoch before drawing another permutation.
The original BA and staged schedules keep their own limits.

Resume weights, AdamW moments and clock, RNG and order. Preserve
the Both loss, FP32, recomputation, eight examples per update and
AA, AB and BB practice only. No edits to panels, tasks or hints.
Each block costs 9,830,400 input positions. Keep the 30-minute
and 400 MB limits per launch, report failed attempts separately
and mark unfinished cells pending. No stopping on scores or loss.
Report retained groups and gains and losses per second with training
time and end-to-end wall time through verified archival separately.

## Decide before reading the new checkpoints

* Apply the [acquisition and stall rules](SUBSTEPS-STALLS.md#when-to-investigate)
  to 73,728 plus 86,016, then 86,016 plus 98,304. Require acquisition
  in both pairs for sustained familiar accuracy across all three
  readings. A pass only on the second pair is later acquisition.
  Track practice and fresh exact answers including stop separately.
  A jump before known fit cannot establish generalization after fit.
* At both boundaries use the original 90% retained strict criterion
  separately by seed, panel and operation family. Report familiar and
  omitted BA even if neither passes. For each seed count all eight
  strict histories over the three readings, including losses, returns
  and first successes. Show how many of the 529 strict fresh familiar
  groups of 7614 survive each boundary and both together. Use the same
  denominators and breakdown for 7612 and 7613. A zero starting count
  has an undefined survival fraction. Keep the absolute counts.
* Separate first location, second location, both, exact there and
  elsewhere, symbol and stop. Report correct key contrasts, correct
  invariance to order, alternative paths, output collapse, and the
  existing solver, supplied call and negative controls. Measure V every
  3,072 updates and repeat all panels at the boundaries. Track forgotten
  single reads independently. Keep missing intermediate keys unknown.
* These are repeated development tables. Fresh means excluded from
  practice. The panels have been observed before. No new protected
  evaluation, selection of favorable seeds or independent-replication
  claim from repeated views. Keep each seed visible.

Use the [same runner](../../../sss_integration/reader_substeps_compare.py)
and [audit](../../../tools/residual/reader_substeps_compare.py) with
the explicit extension flag. Verify the new order and uninterrupted
optimizer equivalence on the small CPU fixture before launch.

```sh
python -BS -m unittest sss_tests.test_reader_substep_persistence sss_tests.test_reader_substep_extension
python -B -m unittest sss_integration.test_reader_substeps_compare
```

## Checking persistence after the final reading

The [recovery audit](../../../tools/residual/reader_substeps_recovery.py)
uses the three strict membership vectors in chronological order.
For example, 101 counts a loss followed by recovery and 111 counts
uninterrupted success at the measured boundaries. Both contribute
to the overlap of 73,728 with 98,304. Only 111 contributes to
survival across all three. Divide by the successes at 73,728,
displaying a dash when there were none. Check all three totals
and both adjacent intersections against the public receipts.
Those summaries alone cannot reconstruct nonadjacent overlap.

Use the nine original run directories in seed order, then step
order within each seed. Keep the masks private. For the
[clock audit](../../../tools/residual/reader_substeps_extension_cost.py),
use six successful serial logs in step order, then seed order
within each step. The clocks cover training alone and the full
launch through archive readback. Transfer can overlap the run.
Account for failed attempts and gaps separately. Report fresh
strict groups kept, gained and lost relative to the preceding
boundary per second of each clock. The two-block balance counts
011 minus 100 over the sum of both verified launch durations.

After collecting all required inputs, run from the repository root.
Omit the input arrays and their flags to replay saved aggregates.
The original reports still default to the window ending at 73,728.

```sh
out=docs/residual/reader-transfer/paired/substeps
python -BS -m tools.residual.reader_substeps_recovery "$out/recovery-98304.json" --end 98304 --sources "${runs[@]}"
python -BS -m tools.residual.reader_substeps_extension_cost --end 98304 --logs "${logs[@]}"
python -BS -m unittest sss_tests.test_reader_substep_recovery sss_tests.test_reader_substep_extension_cost
```

## What the earlier checkpoints tell us

**The clearest loss on omitted BA was in the answer symbol.**
At 49,152 updates seed 7612 answered 246 of 576 fresh BA requests
correctly and stopped correctly on 575. At 73,728 it stopped
correctly on all 576 and got just one symbol right. Seed 7614's
familiar improvement also survived a check for stop errors.
Between 61,440 and 73,728 its correct symbol count rose from
161 to at least 1,670 of 1,728.

These are the previously measured [49,152](paired/substeps/STAGED.md),
[61,440](paired/substeps/EXT-61440.md) and [73,728](paired/substeps/EXT-73728.md)
readings. The [audit](../../../tools/residual/reader_substeps_persistence.py)
uses the existing [diagnostic rules](SUBSTEPS-STALLS.md#when-to-investigate).
Each interval ends at the listed update and starts 12,288 earlier.
Practice and Fresh count familiar originals with a correct stop,
out of 2,304 and 1,728. Acquired requires high scores at both ends.
The two rightmost columns require 90% six-view retention on each
development panel. Success on familiar originals can coexist with
failure on [edits that change the program](paired/BA-VIEWS.md).

V counts strict single-value reads out of 1,152 fresh groups.
All three readers passed the original V retention gate. Each then
fell below half strict at both ends of every interval shown.
The change from one to zero in 7612's last interval concerns
strict groups. It does not count correct unedited reads.

|Seed|End|Prior practice|Prior fresh|Practice|Fresh|Stall|Acquired|Prior V|V|V loss|Familiar gate|BA gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|49152|2302|1727|2288|1693|False|True|0|0|True|False|False|
|7612|61440|2288|1693|2142|1588|False|False|0|1|True|False|False|
|7612|73728|2142|1588|2303|1725|False|False|1|0|True|False|False|
|7613|49152|285|164|410|170|True|False|0|0|True|False|False|
|7613|61440|410|170|697|190|True|False|0|0|True|False|False|
|7613|73728|697|190|1857|158|False|False|0|0|True|False|False|
|7614|49152|222|144|310|170|True|False|0|0|True|False|False|
|7614|61440|310|170|396|161|True|False|0|0|True|False|False|
|7614|73728|396|161|2265|1670|False|False|0|0|True|False|False|

### What can we tell about failures to stop?

These are fresh original requests. Both requires the correct symbol
and stop. Stop only counts wrong symbols followed by a correct stop.
Among missing stops, the original aggregates do not say which
symbols were right. The Symbol range credits none or all of these
unresolved cases. These are logical bounds.

|Seed|End|Family|N|Symbol|Stop|Both|Stop only|Missing stop|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|49152|familiar|1728|1693–1708|1713|1693|20|15|
|7612|49152|omitted|576|246–247|575|246|329|1|
|7612|61440|familiar|1728|1588|1728|1588|140|0|
|7612|61440|omitted|576|6|576|6|570|0|
|7612|73728|familiar|1728|1725|1728|1725|3|0|
|7612|73728|omitted|576|1|576|1|575|0|
|7613|49152|familiar|1728|170|1728|170|1558|0|
|7613|49152|omitted|576|47|576|47|529|0|
|7613|61440|familiar|1728|190|1728|190|1538|0|
|7613|61440|omitted|576|42|576|42|534|0|
|7613|73728|familiar|1728|158|1728|158|1570|0|
|7613|73728|omitted|576|48|576|48|528|0|
|7614|49152|familiar|1728|170|1728|170|1558|0|
|7614|49152|omitted|576|52|576|52|524|0|
|7614|61440|familiar|1728|161|1728|161|1567|0|
|7614|61440|omitted|576|44|576|44|532|0|
|7614|73728|familiar|1728|1670–1671|1727|1670|57|1|
|7614|73728|omitted|576|52|576|52|524|0|

For the new readings, run the same audit with 86016 or 98304.
Only the latter produces a three-reading decision. Sustained means
both intervals passed acquisition, later means only the second
passed, and earlier only means the first passed alone. Neither
passing leaves acquisition unresolved for this window. These
labels describe familiar originals. Assess BA and strict retention
separately.

```sh
python -BS -m tools.residual.reader_substeps_persistence 73728
python -BS -m unittest sss_tests.test_reader_substep_persistence_audit
```
