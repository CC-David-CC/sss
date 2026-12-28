# Which familiar questions fail only when the instruction changes to BA?

**An A→B group can pass all six views without a B→A answer. An A→A or B→B group cannot.** In the last two readings, reader 7612 with changing record order kept **530** of 1,728 fresh familiar groups. Between **526 and 530** of those 530 came from A→B alone. The same reader kept **zero** of 576 B→A groups. It practiced AA, AB and BB. BA was withheld.

A and B each look up a value. The second lookup needs the result of the first as its key. In AB the answer to A supplies B’s key. In BA the roles reverse. A complete group requires the right answer and stop on the original and five edits covering the start key, record order, first instruction, second instruction and alternative path.

At most four of the 530 retained groups could come from AA and BB combined. At the final reading the reader answered only two BA originals correctly. Each can support at most one AA and one BB group with the same starting key. Both need that BA answer as an edit.

This is a supplementary analysis of the [registered layout comparison](../../SUBSTEPS-ROW-RECOVERY.md). The original six-view score and retention test stand. We used saved counts and checked which generated requests are identical. No new model calls entered the analysis.

![All six views and bounds after excluding BA on both panels](familiar-edits.svg)

## How many starts kept working?

Each comparison follows the same tables and starting keys at **233,472 and 245,760** updates. “All six” includes every edit of the 1,728 familiar starts. “Familiar views” keeps all 1,728 starts but checks only their requests for AA, AB and BB. “Only BA failed twice” counts starts that passed every familiar view at both readings and missed at least one BA view at **each** reading. The last two columns count complete groups retained at both readings by their original instruction, each out of 576. Intervals reflect missing overlap information in the saved counts. They carry no claim about sampling uncertainty.

### Fresh tables

| Seed | Layout | All six | Familiar views | Only BA failed twice | AB kept | BA kept |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 7612 | Original | 463 | 1,302–1,592 | 819–1,088 | 427–463 | 0 |
| 7612 | Fixed | 519 | 1,496–1,676 | 926–1,101 | 465–519 | 0 |
| 7612 | Varying | 530 | 1,576–1,686 | 1,039–1,130 | 526–530 | 0 |
| 7613 | Original | 0 | 0–14 | 0–14 | 0 | 0 |
| 7613 | Fixed | 156 | 156–1,072 | 0–787 | 0–156 | 4 |
| 7613 | Varying | 535 | 1,593–1,690 | 1,041–1,126 | 511–535 | 0 |
| 7614 | Original | 443 | 1,238–1,567 | 788–1,080 | 423–443 | 0 |
| 7614 | Fixed | 491 | 1,464–1,658 | 970–1,124 | 485–491 | 0 |
| 7614 | Varying | 554 | 1,661–1,710 | 1,085–1,130 | 538–554 | 0 |

### Validation tables

| Seed | Layout | All six | Familiar views | Only BA failed twice | AB kept | BA kept |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 7612 | Original | 477 | 1,331–1,598 | 820–1,089 | 433–477 | 0 |
| 7612 | Fixed | 538 | 1,576–1,694 | 983–1,097 | 464–538 | 0 |
| 7612 | Varying | 536 | 1,601–1,685 | 1,045–1,123 | 530–536 | 0 |
| 7613 | Original | 0 | 0–14 | 0–14 | 0 | 0 |
| 7613 | Fixed | 150 | 150–1,047 | 0–775 | 0–150 | 1 |
| 7613 | Varying | 534 | 1,584–1,690 | 1,032–1,125 | 518–534 | 0 |
| 7614 | Original | 472 | 1,366–1,612 | 888–1,105 | 462–472 | 0 |
| 7614 | Fixed | 484 | 1,431–1,632 | 943–1,110 | 476–484 | 0 |
| 7614 | Varying | 535 | 1,587–1,694 | 1,032–1,128 | 511–535 | 0 |

With changing record order, **at least 511 of 576 A→B groups kept working** for each of the three readers on each development panel. **Each reader kept zero B→A groups on both panels.** In each of these six comparisons, at least 1,032 of 1,728 familiar starts passed every familiar view twice and failed only on B→A edits twice. Different readers can pass different starts.

Reader 7613 shows why we should keep both tests. Varying the record order raised the lower bound on retained A→B groups to 511 on fresh tables, above the fixed reader’s upper bound of 156. But the fixed reader kept four B→A groups there and one on validation. A practice schedule can help one direction while leaving the other unresolved. The next question is whether B supplies a key that A can use. The [frozen intervention](../../SUBSTEPS-ROUTE-EXCHANGE.md) tests that transmission more directly.

The fresh and validation tables here were used for development. The comparison covers these seeds, layouts and update counts. It cannot tell us whether a longer run or another way of teaching the two calls would solve B→A.

### One example, request by request

For seed 7614 on fresh tables with the layout changing during practice, **1,157** of 1,728 familiar groups missed at least one of six views at 233,472 updates.

* It answered 1,719 originals correctly. Of those, nine missed the changed key and three missed the reordered table. At least 1,707 passed all three views.
* A familiar original that failed can appear at most once in each of three instruction edits. Subtracting at most 3 × 9 more leaves at least 1,680 groups passing every familiar view.
* The reverse edits below improve that lower bound to **1,688**. Only **571** passed every view. Therefore at least **1,117** and at most **1,139** of the 1,157 failed groups passed every familiar request and failed only on BA requests.

A single wrong answer can affect several groups. The denominators count groups. A group can have a correct original and still miss a familiar edit. That case falls outside the count of failures confined to BA.

## How to reproduce the bounds

The [view census](../BA-VIEWS.md) maps the 12 starting keys of each program onto their edited requests. Each request is [scored once](../../../../../sss_integration/reader_compose_eval.py) per table order. Flipping the first operation, flipping the second, and taking the alternative path each reverse themselves when repeated. The [scorer](../../../../../tools/residual/reader_row_familiar.py) checks this on all 160 table pairs, including practice, before using the identities below.

For each of those edits, take the number of pairs correct in both views among familiar starts, subtract the corresponding BA count, and divide by two. Subtraction removes the reverse of every correct BA pair. The remaining successful pairs appear in both directions. Call the results U (AB with BB under a first-operation change), V (AB with BB under an alternative path) and W (AA with AB under a second-operation change).

For M starts per program, the following counts require the original and every familiar instruction edit. We apply the changed-key and row-order requirements next.

| Origin | Lower bound | Upper bound |
| --- | ---: | ---: |
| AA | W | W |
| AB | max(0, U + V + W − 2M) | min(U, V, W) |
| BB | max(0, U + V − M) | min(U, V) |

Subtract the two within-program miss counts among correct originals from the sum of the lower bounds. Also use the simpler three-edits bound in the example and keep the largest valid lower bound, including the observed all-six count. Cap the upper bound by the key and order pair counts. Only AA and BB can fail exclusively on BA. Each wrong BA original can spoil at most three groups through those edits. Subtract the all-six count to isolate failures confined to BA.

For the example, M = 576, U = V = 572 and W = 570. The lower bounds sum to 570 + 562 + 568 = 1,700 before subtracting 9 and 3.

For two readings, intersect the familiar-view ranges over 3M starts. The intersection of the two BA-only failure sets is confined to 2M starts. Also exclude starts that passed all six views at either time, using the observed kept, lost and gained counts. Strict successes kept twice and failures confined to BA twice are disjoint. Their sum is a lower bound on starts passing every familiar view twice. We never add separate upper bounds as if they described the same starts.

[All 108 comparisons](familiar-edits.csv) cover four pairs of readings, three seeds, three practice layouts and three panels. The [tests](../../../../../sss_tests/test_reader_row_familiar.py) enumerate 32,768 tiny response patterns and 65,536 transitions. They include a reader correct on every familiar request and wrong on every BA request. It passes one third of familiar groups on the six-view score. The retained AB counts bound robust performance on this task. They do not tell us which internal procedure produced it.

Run locally from the repository root.

```sh
D=docs/residual/reader-transfer/paired/substeps
python -BS -m unittest sss_tests.test_reader_row_familiar sss_tests.test_reader_row_familiar_plot
python -BS -m tools.residual.reader_row_familiar 245760 | cmp - "$D/familiar-edits.csv"
python -BS -m tools.residual.reader_row_familiar_plot "$D/familiar-edits.csv" 245760 | cmp - "$D/familiar-edits.svg"
```
