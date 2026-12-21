# How long does a correct answer last?

Across three 30.48M dense seeds and 15 windows ending at rounds 512 through 1408, **62.8% of newly correct answers were correct 32 rounds later. Only 8.8% stayed correct every round in between.** Individual questions can contribute repeatedly. These are descriptive event rates, with frequently changing questions overrepresented.

![Blue shows correct at 32 and green shows continuously correct through 32](survival1408.svg)

| Skill | Wrong to right | Right at +32 | Right throughout | Right to wrong | Wrong throughout |
|---|---:|---:|---:|---:|---:|
| Lookup | 1,150 | 312 | 1 | 1,155 | 125 |
| Path check | 3,285 | 1,245 | 9 | 3,285 | 115 |
| Counting | 3,525 | 1,373 | 35 | 3,523 | 174 |
| Needle | 3,327 | 1,567 | 47 | 3,303 | 107 |
| Math | 4,541 | 2,817 | 158 | 4,567 | 37 |
| Copy | 723 | 642 | 288 | 720 | 1 |
| Paired tools | 1,040 | 943 | 284 | 1,096 | 0 |
| All 21 skills | 48,114 | 30,218 | 4,217 | 48,138 | 694 |

## Measurement

For each end round E spaced 64 rounds apart, use E−64 as the baseline. Record gains and losses by frozen question ID during E−63 through E−32. Follow each event for exactly 32 additional rounds. A gain means wrong at the preceding round and right now. The corresponding loss uses the reverse transition. The at columns count outcomes at a single lag. The through columns require the same outcome every intervening round including the endpoint. A repeatedly missed or consistently correct item produces no transition. See [full-window coverage](../dense1408/turnover.csv) alongside this measure.

The lookup result motivates measuring sustained retrieval separately from temporary hits. In the last two windows no frozen lookup item stayed correct at all 65 observations in any seed. These measurements cannot identify the mechanism of forgetting or establish mastery on fresh questions.

## Reproduce

Use read-only archives and the pinned validation bank. For each E from 512 through 1408 in increments of 64 run the first command and collect outputs in an empty directory. Preserve the original turnover reports.

```sh
python -BS -m tools.residual.dense_turnover "$BANK" "$ARCHIVE" "docs/residual/dense$E" "$E" --persistence > "$OUT/$E.csv"
python -BS -m tools.residual.persistence_chart "$OUT" 1408 > "$OUT/chart.svg"
```
