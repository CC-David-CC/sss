# Did the same questions need both changes?

**At least 90 of 576 fresh B→A groups passed with the two changes together and failed all five alternatives** on the changing-layout reader for seed 7613 at 196,608 updates. On validation the corresponding lower bound was 62. For the same reader at 245,760 updates, more groups passed with both changes. The available overlaps then left the lower bound at zero after excluding wrong controls.

This is a retrospective calculation on the [frozen exchange](../../SUBSTEPS-ROUTE-EXCHANGE.md). It uses the same starts at each saved state. These are paired comparisons of different executions at one state. They do not track particular successes across training.

![Fresh original and complete-group results with bounds for all histories](combined-fresh.svg)

[Validation chart](combined-validation.svg) · [All 288 comparisons](combined-reads.csv) · [Earlier replay instructions](../../SUBSTEPS-ROUTE-REPLAY.md)

## What changed?

* **Base** asks for B followed by A in one request. Training included AA, AB and BB.
* **Read** borrows just the prompt attention weights from BB at the first read. BA keeps its own values. The same frozen reader supplies the weights without an answer key.
* **Key** restricts the second read to the two records indexed by the correct intermediate key. That key comes from the evaluator. The reader still has to choose the operation and emit a stopped answer.
* **Both** combines Read and Key. The two negative controls shift the donor's starting key with Key still supplied, or swap the supplied key while keeping Read.

A complete group requires a correct symbol and stop on the original question and all five edits. The strict calculations ask which starts passed as a group. Failing a group can mean that only an edit failed. The original answers have separate counts.

## How much did each change contribute?

For the varying reader with seed 7613 at 245,760 updates, the original fresh results were as follows.

| Condition | First row right | Second row right | Both rows right | Answer right | Answer right with both rows | Complete group |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | 0 | 10 | 0 | 16 | 0 | 0 |
| Read | 576 | 487 | 487 | 402 | 394 | 255 |
| Shifted donor | 0 | 20 | 0 | 20 | 0 | 0 |
| Key | 0 | 382 | 0 | 300 | 0 | 136 |
| Both | 576 | 574 | 574 | 489 | 489 | 400 |
| Shifted donor with Key | 0 | 399 | 0 | 311 | 0 | 76 |
| Read with swapped key | 576 | 0 | 0 | 37 | 0 | 0 |

Read gained 387 correct originals and lost one relative to Base. With both changes **85** originals still failed despite both rows ranking first. The familiar AB group count was 549 for Base, Read and Both. Across the 18 reader and update combinations, only five met the registered criterion for Read with a free second read. All five came from seed 7613. Putting all of the first read on the true first record cleared the same five comparisons against its own controls. Equal decisions need not imply equal responses.

With Both at 245,760, the changing-layout readers ranked the second record correctly on all 1,728 familiar originals per reader on each panel. On BA they ranked it correctly on **1, 574 and 0** of 576 originals, respectively, on both panels. This separates access to a key from choosing between the two operations at that key. The counts do not identify what the weights encode.

## What can we establish from paired counts?

Consider the 284 complete groups with Both at 196,608 on the fresh panel for the varying 7613 reader. Of those successes, 79 also passed Read, and 69 also passed Key. Two starts passed Base. One of those already passed Read. Even if the remaining start passed Both and neither single change, at least 284 − 79 − 69 − 1 = **135** passed Both while failing Base and each change alone. At most 45 of those can have passed the shifted donor with the correct key. None can have passed Read with the swapped key. That leaves at least 90.

| Layout, 7613 | Updates | Panel | Passed Both | Passed only Both among four | Also failed both wrong controls |
| --- | ---: | --- | ---: | ---: | ---: |
| Fixed | 196,608 | Fresh | 83 | 36–47 | 21–47 |
| Fixed | 196,608 | Validation | 86 | 39–55 | 31–55 |
| Varying | 196,608 | Fresh | 284 | 135–205 | 90–205 |
| Varying | 196,608 | Validation | 280 | 101–185 | 62–185 |
| Fixed | 245,760 | Fresh | 112 | 0–30 | 0–30 |
| Fixed | 245,760 | Validation | 105 | 0–32 | 0–32 |
| Varying | 245,760 | Fresh | 400 | 17–147 | 0–147 |
| Varying | 245,760 | Validation | 442 | 0–149 | 0–149 |

On the later fresh panel, 253 of 400 passed Read too, 130 passed Key too, and 70 passed the shifted donor with Key. The paired counts do not reveal how those sets overlap. A lower bound of zero leaves room for a real effect. It cannot establish that one has disappeared.

The [calculation](../../../../../tools/residual/reader_route_combined.py) keeps all integers consistent with the four measured overlaps between Base or Both and each single change. For every possible number passing both single changes, split that overlap by Base success and independently by Both success. Within the starts that pass neither single change, intersect Base failures with Both successes. Vary the matchings to get the tight range given those four pairs. The [tests](../../../../../sss_tests/test_reader_route_combined.py) check both endpoints against all 15,504 five-start multisets of the four binary outcomes.

To exclude wrong controls, subtract both measured overlaps with Both from the lower bound, floored at zero. Cap the upper bound by the number of Both successes outside each wrong control. These last bounds are conservative. The ranges reflect missing joint information. They are not confidence intervals. No independence assumption enters the calculation. The CSV also includes AB, original-only answers and the variant replacing the borrowed read with a supplied first record and its matched wrong record.

## Reproduce locally

Run from the repository root using the 18 archived aggregate reports.

```sh
D=docs/residual/reader-transfer/paired/substeps
python -BS -m unittest sss_tests.test_reader_route_combined sss_tests.test_reader_route_combined_plot
python -BS -m tools.residual.reader_route_combined "$D/route-exchange" 245760 | cmp - "$D/combined-reads.csv"
for panel in fresh validation
do
  python -BS -m tools.residual.reader_route_combined_plot "$D/combined-reads.csv" "$panel" | cmp - "$D/combined-$panel.svg"
done
```
