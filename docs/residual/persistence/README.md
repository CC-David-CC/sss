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

## Does accuracy alone explain short streaks?

Lookup averaged only 6.29% correct across the sampled frozen observations. Other skills have substantially higher averages. To control for that difference, keep the number of correct rounds for **each individual question** fixed within each seed and 65-observation window. Compute the exact expected number of wrong-to-right transitions followed by uninterrupted correct answers under uniformly shuffled time order.

| Skill | Gains observed | Gains expected | Through +8 observed | Through +8 expected | Through +32 observed | Through +32 expected |
|---|---:|---:|---:|---:|---:|---:|
| Lookup | 1,797 | 2,395.3 | 59 | 29.1 | 2 | 1.0 |
| Path check | 4,314 | 5,785.2 | 216 | 141.9 | 16 | 11.5 |
| Counting | 4,777 | 6,568.1 | 351 | 225.9 | 49 | 29.1 |
| Needle | 4,964 | 6,696.7 | 475 | 407.9 | 79 | 58.0 |
| Math | 5,650 | 7,376.6 | 1,183 | 1,145.6 | 275 | 214.2 |
| Copy | 929 | 1,021.3 | 579 | 557.5 | 382 | 311.5 |
| Paired tools | 1,519 | 1,577.9 | 1,093 | 1,216.7 | 443 | 582.3 |

For k hits in 65 observations, the expectation through lag L is 32 × (65−k)/65 × C(k,L+1)/C(64,L+1). The first factor counts possible starts, then a miss precedes L+1 consecutive hits drawn without replacement. Lag zero counts all gains. Expectations include changes in the number of gains under shuffling.

Observed lookup gains are less frequent than expected and cluster into more eight-round streaks. The two long streaks provide little evidence about durable learning. Temporal clustering could reflect curriculum order, slow change or other dependencies. These counts give no causal attribution or significance test. Windows share one boundary observation and questions recur.

[All 1,323 seed-window-skill rows](order1792.csv) cover 21 windows ending at rounds 512 through 1792. Observed counts at all four lags matched every published persistence row. Run `python -BS -m tools.residual.order_control BANK ARCHIVE_ROOT docs/residual` with the sealed archives and frozen bank. [Estimator](../../../tools/residual/order_control.py) · [Exhaustive small-history test](../../../tools/residual/test_order_control.py)
