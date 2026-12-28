# What changed when reader 7614 lost 458 pairs?

**The reader was already failing on the original question in most of the additional errors.** With the facts shuffled each pass, reader 7614 went from 1,722 to 1,264 correct pairs out of 1,728 on fresh tables with familiar instructions. That decline of 458 consisted of 433 more errors on the original and 25 more correct originals followed by a wrong answer after rearranging the facts.

The first row still ranked correctly on every original. Errors increased at two later points. The reader often missed the second row. Even when both rows ranked first at their respective steps, it increasingly gave a wrong answer or failed to stop correctly.

This is a secondary breakdown after observing the reversal in the [matched comparison](ROW-196608.md). The registered result still counts both final readings and every seed. The fresh panel uses new tables relative to training. We have examined it repeatedly.

## Count each question once

Each pair has the same facts and instruction in two layouts. First check the free answer and stop on the original. If that fails, classify the error using the two attention rankings on the original. The second miss column requires a correct first ranking. If the original passes, check the reordered version. These five columns sum to 1,728 on each line.

| Reader 7614, varying | First missed, wrong | Second missed, wrong | Both found, wrong | Only reorder failed | Both passed |
|---:|---:|---:|---:|---:|---:|
| 159,744 | 0 | 0 | 1 | 11 | 1,716 |
| 172,032 | 0 | 2 | 2 | 9 | 1,715 |
| 184,320 | 0 | 1 | 5 | 0 | 1,722 |
| 196,608 | 0 | 257 | 182 | 25 | 1,264 |

Between the last two readings, errors with only the first row ranked correctly increased by 256. Errors with both rows ranked correctly rose by 177. These are net changes in counts. The number of individual questions that switched categories is unknown. The measurements cannot tell whether the model used a highly ranked record.

The validation tables show a similar split. Of 494 fewer correct pairs, 474 came from additional original errors and 20 from additional failures after an original success. On practice tables the corresponding losses were 558 and 43. All three comparisons use familiar instructions.

## What the training windows tell us

The trainer saved component means every 3,072 updates. It ran the full two-step assessment every 12,288 updates. The arrows compare means for updates 190,465–193,536 and 193,537–196,608. The answer loss covers the value and stop. The two row costs are negative log attention weights on the target records, measured at blocks four and six. The final column is the mean gradient norm before clipping.

| Seed | Order | Answer loss | First row cost | Second row cost | Gradient norm |
|---:|---|---:|---:|---:|---:|
| 7612 | Original | 0.01021 → 0.01163 | 0.00115 → 0.00020 | 0.01333 → 0.02039 | 1.33953 → 1.33823 |
| 7612 | Fixed | 0.01229 → 0.01036 | 0.00026 → 0.00031 | 0.00705 → 0.01194 | 1.68810 → 1.77240 |
| 7612 | Varying | 0.00968 → 0.00672 | 0.00342 → 0.00020 | 0.01357 → 0.00704 | 2.34331 → 1.70150 |
| 7613 | Original | 0.00751 → 0.00924 | 0.00018 → 0.00030 | 0.01232 → 0.01740 | 0.67917 → 0.79165 |
| 7613 | Fixed | 0.01613 → 0.02078 | 0.00322 → 0.01330 | 0.01271 → 0.02088 | 1.39946 → 2.17627 |
| 7613 | Varying | 0.00329 → 0.00728 | 0.00003 → 0.00001 | 0.00188 → 0.00276 | 1.08667 → 1.22919 |
| 7614 | Original | 0.01460 → 0.01151 | 0.00025 → 0.00033 | 0.00609 → 0.00643 | 3.15010 → 2.85158 |
| 7614 | Fixed | 0.01598 → 0.01323 | 0.00041 → 0.00032 | 0.01994 → 0.00523 | 3.18745 → 2.79606 |
| 7614 | Varying | 0.01674 → 0.19500 | 0.00026 → 0.00836 | 0.01227 → 1.47481 | 3.08355 → 8.62575 |

There are 16 windows for each of nine histories. Among the 135 adjacent changes within a history, the last change on 7614 varying was the largest increase in both answer loss and second-row cost. The first-row cost also increased, even though its ranking stayed correct. The cost measures confidence in the target, so it can change while the top row stays the same.

A larger gradient norm alone did not identify this outcome. In the fixed layout on 7614 it reached 19.57 in the window ending at 190,464 and fell to 2.80 by the final window. That reader finished with 1,674 correct pairs. Reader 7613 with varying layouts had the largest absolute answer loss in its first window after the fork, 1.078, and finished with 1,699 pairs.

We do not know the exact update when the score changed or whether the decline would persist. The intermediate observations of training loss are averages. No full score was recorded at 193,536. These comparisons give no basis for a rule that stops training at a loss increase.

## Reproduce the breakdown

[144 training windows](row-loss-periods.csv) · [216 score partitions](row-loss-results.csv) · [Reducer](../../../../../tools/residual/reader_row_loss.py) · [Tests](../../../../../sss_tests/test_reader_row_loss.py)

Run from the repository root with Python 3.11 or later. The reducer checks the original, fixed and changing schedules using the existing row-order audit. It reads the published aggregate files. It requires no weights or model execution.

```sh
dir=docs/residual/reader-transfer/paired/substeps
python3 -BS -m unittest sss_tests.test_reader_row_loss
for table in periods results
do
  python3 -BS -m tools.residual.reader_row_loss "$table" | cmp - "$dir/row-loss-$table.csv"
done
```

The [trainer](../../../../../sss_integration/reader_ordered.py) combines answer loss, one quarter of the helper loss and one eighth of each target row cost. We reconstruct the objective from those recorded means. Each score table keeps the three panels and the withheld B→A instructions separate. One scoring pass counts a pair as correct only when both answers and both stops match. The [direct training study](../BA36864-8.md) compares four teaching schedules per architecture and seed separately.
