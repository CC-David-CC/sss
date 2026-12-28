# Which newly correct answers lasted through both final checks?

**One reader accounts for the clearest advantage of shuffling.** Reader 7613 started with no complete fresh groups on familiar instructions. It passed the same 519 groups at both final checks when the facts moved each practice pass, 45 with one fixed rearrangement and zero with the original layout. For the other two readers we cannot tell which schedule kept more *new* successes.

On the withheld B→A instruction, no schedule kept a single complete fresh group over those two checks. The one [earlier gain](RETAINED-GAINS.md) failed to persist.

## What we counted

Start each reader at 147,456 updates, before the schedules diverged. A gain here must fail at that starting point and pass at **both 184,320 and 196,608**. It could have passed before the fork or failed between checks. Passing a group takes six correct answers and stops, including edits to the question.

This secondary analysis uses the same development tables throughout. The [registered comparison](ROW-196608.md) tests correct original and rearranged pairs at each late reading, a different criterion. For 7614 with varying order, the [late decline](ROW-LOSS.md) also appears on the stricter measure. Complete fresh familiar groups fell from 585 to 217. The reader lost 379 groups, kept 206 and gained 11.

## Fresh tables with familiar instructions

Every row covers 1,728 groups. The fourth column includes groups correct at the fork if they also passed both late checks. The last column excludes every group correct at the fork.

| Reader | Training order | Correct at start | Passed both late checks | Gains kept |
|---:|---|---:|---:|---:|
| 7612 | Original | 498 | 438 | 0–318 |
| 7612 | Fixed | 498 | 462 | 0–235 |
| 7612 | Varying | 498 | 519 | 24–195 |
| 7613 | Original | 0 | 0 | 0 |
| 7613 | Fixed | 0 | 45 | 45 |
| 7613 | Varying | 0 | 519 | 519 |
| 7614 | Original | 534 | 498 | 0–150 |
| 7614 | Fixed | 534 | 476 | 0–129 |
| 7614 | Varying | 534 | 206 | 0–91 |

For example, 7614 kept 270 fewer groups under varying order than fixed order. Its starting reader already solved 534 groups, so all 206 varying and all 476 fixed successes could have come from those. We cannot attribute the net difference to lost old answers or fewer new ones from these totals alone.

Each [range](RETAINED-GAINS.md#why-the-bounds-tighten) uses the strict counts and the intersections between consecutive readings, including the two intermediate checks. We verified all 54 ranges independently with a minimum cut through the four transitions. The bounds reflect missing group identities. They carry no sampling uncertainty estimate.

## How much depends on 7613?

Count each reader and group combination separately. The same tables occur for every reader. Subtract the largest possible fixed count from the smallest varying count for the low end of the difference, and reverse the choices for the high end.

| Fresh familiar readers included | Fixed | Varying | Varying minus fixed |
|---|---:|---:|---:|
| All three | 45–409 | 543–805 | +134 to +760 |
| Omit 7612 | 45–174 | 519–610 | +345 to +565 |
| Omit 7613 | 0–364 | 24–286 | −340 to +286 |
| Omit 7614 | 45–280 | 543–714 | +263 to +669 |

Only leaving out 7613 removes the guaranteed positive sign in this calculation. Validation gives the same pattern. Its all-reader difference is +126 to +731 and becomes −334 to +271 without 7613. These three histories cannot tell us how often a new reader will benefit.

## Training cost

Both new schedules took 49,152 more updates per reader. Each clock includes the accepted blocks through verified archive readback. The combined clock also includes gaps and retry time. We exclude the earlier original-layout runs. Gains per second divide the final column of the first table, summed within each schedule, by the unrounded elapsed seconds.

| Schedule | Seconds | Gains kept on fresh familiar instructions | Gains per second |
|---|---:|---:|---:|
| Fixed | 4,696.92 | 45–409 | 0.00958–0.08708 |
| Varying | 4,752.96 | 543–805 | 0.11424–0.16937 |
| Combined with gaps | 12,241.26 | 588–1,214 | 0.04803–0.09917 |

The [main rates](rows-196608/rates.csv) count retained transitions. A group can contribute up to four times to those rates. Here each group counts at most once per reader and schedule. Both schedules yielded zero retained fresh B→A gains per second.

## Reproduction

[All 54 rows](retained-gains-196608.csv) · [Source counts](rows-196608/readings.csv) · [Recorded times](rows-196608/timing.csv) · [Calculation](../../../../../tools/residual/reader_retained_gains.py)

Run from the repository root with Python 3.11 or later.

```sh
dir=docs/residual/reader-transfer/paired/substeps
python3 -BS -m unittest sss_tests.test_reader_retained_gains
python3 -BS -m tools.residual.reader_retained_gains "$dir/rows-196608/readings.csv" | cmp - "$dir/retained-gains-196608.csv"
```
