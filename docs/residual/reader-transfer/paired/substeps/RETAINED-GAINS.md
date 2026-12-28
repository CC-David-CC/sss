# How many improvements lasted for two readings?

[See the final two readings and the effect of leaving out each reader.](RETAINED-GAINS-196608.md)

**Changing the order of the facts each pass produced more lasting gains on familiar instructions in this interim comparison.** The clearest case was reader 7613. At the common starting point it passed zero complete groups on fresh tables. After 12,288 and 24,576 more updates it passed the same 485 groups at both readings with changing order, six with a fixed new order and zero with the original order. All three used the same 1,728 groups.

This is a secondary analysis of the [row-order comparison](ROW-172032.md) after seeing the interim results. The primary test still compares correct original and reordered answers at 184,320 and 196,608. Here a pass requires correct answers and stops on all six versions. The starting checkpoint is 147,456. A **gain** here means the group failed at that checkpoint and passed at both subsequent readings. It may have passed earlier in training.

## What can we learn without private group identities?

Each cell shows how many fresh familiar groups passed at both 159,744 and 172,032. The last column excludes anything already correct at 147,456. Each row uses the same test groups. Readers start from their own checkpoints.

| Reader | Training order | Correct at start | Passed both later | Gains kept |
|---:|---|---:|---:|---:|
| 7612 | Original | 498 | 378 | 0–119 |
| 7612 | Fixed | 498 | 505 | 58–140 |
| 7612 | Varying | 498 | 542 | 97–145 |
| 7613 | Original | 0 | 0 | 0 |
| 7613 | Fixed | 0 | 6 | 6 |
| 7613 | Varying | 0 | 485 | 485 |
| 7614 | Original | 534 | 491 | 0–52 |
| 7614 | Fixed | 534 | 481 | 0–43 |
| 7614 | Varying | 534 | 563 | 40–52 |

The intervals for varying and fixed overlap on 7612 and 7614. We cannot tell which schedule kept more gains for either of those readers. Across all three, counting each reader and group combination separately, varying kept 622–682 gains and fixed kept 64–189. On validation the corresponding totals were 592–649 and 68–177. The same questions recur across readers, so these are descriptive totals.

On the withheld B→A instruction, only one fresh gain persisted. It was on reader 7613 with varying order. No validation gain persisted. The [reversal check](REVERSE-ORDER-CONTROL.md) explains why even a six-view B→A success can be ambiguous.

## Why the bounds tighten

For reader 7612 with varying order, 590 groups passed at 159,744. Of those, 445 also passed at the start, leaving 145 newly correct. At 172,032, 542 of the 590 still passed. The 48 losses could remove anywhere from zero to 48 of the 145 gains. That leaves **97 to 145**. The initial score and final retained count alone would allow 44 to 542.

For a longer run, track how many initially missed groups could be correct at each save. A transition takes some groups from the old successes and adds others from the old failures. For each possible split of the initial misses between those two sets, the smallest overlap fills each selection with other groups first. The largest fills it with initial misses first. The sets are disjoint, so these choices are simultaneously attainable. As the split changes by one, each endpoint moves by at most one. All integer counts between the extremes are feasible. At the final transition count only the retained successes.

These are exact limits given the strict totals and adjacent intersections alone. They are not confidence intervals. The calculation does not assume independence or continuous success between saves.

## Reproduce with public counts

[Input readings](rows-172032/readings.csv) · [All 54 rows](retained-gains-172032.csv) · [Reducer](../../../../../tools/residual/reader_retained_gains.py) · [Tests](../../../../../sss_tests/test_reader_retained_gains.py)

Run at the repository root with Python 3.11 or later.

```sh
dir=docs/residual/reader-transfer/paired/substeps
python3 -BS -m unittest sss_tests.test_reader_retained_gains
python3 -BS -m tools.residual.reader_retained_gains "$dir/rows-172032/readings.csv" | cmp - "$dir/retained-gains-172032.csv"
```

The reducer also accepts the complete four-reading table. It checks matching schedules, population sizes, the common starting counts and the accounting of every retained, lost and gained group. It assumes the source reports verified the identities and order of the underlying groups.
