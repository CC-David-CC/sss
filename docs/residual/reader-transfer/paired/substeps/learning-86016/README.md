# When did the 30M packet readers learn the task?

The same three staged readers have reached 86,016 updates. They practiced single reads,
then choosing a field, then combinations in three orders (AA, AB and BB). A full solution uses
two lookups, the right output symbol and a stop. B followed by A (BA) stays out of practice.

![Practice, fresh examples, and transfer to the missing order by seed](accuracy.svg)

## First observed success and persistence

| Seed | Practice ≥95% | Fresh ≥90% | Both | First of a pair | Confirmed | Latest |
|---|---:|---:|---:|---:|---:|---|
| 7612 | 36,864 | 36,864 | 36,864 | 36,864 | 49,152 | Confirmed |
| 7613 | 86,016 | — | — | — | — | Below target |
| 7614 | 73,728 | 73,728 | 73,728 | 73,728 | 86,016 | Confirmed |

The [acquisition rule](../../../SUBSTEPS-STALLS.md) requires at least 2,189 of 2,304 practice
and 1,556 of 1,728 fresh familiar requests at each of two consecutive readings.
A dash marks an unobserved milestone. A recovery needs another passing reading for confirmation.
The history starts at 24,576 just before composition practice. Acquisition checks start
at 36,864 and repeat every 12,288 updates. Lines join observations. A first pass at a
given update leaves the timing within the preceding interval unknown.

## What changed over the last 12,288 updates?

| Seed | Practice / 2,304 | Fresh / 1,728 | Fresh change | BA / 576 | BA strict / 576 | BA retained / 576 |
|---|---:|---:|---:|---:|---:|---:|
| 7612 | 2,303 → 2,287 | 1,725 → 1,708 | -17 | 1 → 3 | 0 → 0 | 0 |
| 7613 | 1,857 → 2,223 | 158 → 151 | -7 | 48 → 48 | 0 → 0 | 0 |
| 7614 | 2,265 → 2,253 | 1,670 → 1,684 | +14 | 52 → 33 | 1 → 0 | 0 |

BA strict requires success on the original and five edited requests. Retained counts the
same strict groups at both ends of the interval. All table counts refer to original
requests unless labeled strict or retained. The fresh development tables recur across
readings. The blind evaluation remains separate.

## Which familiar requests still worked?

The fresh tables use the practiced instruction orders AA, AB and BB. The first four
columns after the seed use 1,728 original requests. Both rows counts the requests
where both read locations ranked first. Joint also requires the right answer and stop.
The last three columns track six-view groups between the two latest readings.

| Seed | First row | Second row | Both rows | Joint | Kept | Gained | Lost |
|---|---:|---:|---:|---:|---:|---:|---:|
| 7612 | 1,728 | 1,719 | 1,719 | 1,708 | 539 | 8 | 32 |
| 7613 | 1,728 | 173 | 173 | 18 | 0 | 0 | 0 |
| 7614 | 1,728 | 1,718 | 1,718 | 1,684 | 425 | 111 | 104 |

A correct answer can occur without both locations ranking first. These counts alone
cannot show that the model used a record. Six-view groups include edits that can
change the instruction order. They ask more than the original practiced question.

## How do accuracy and loss move together?

![Training and development losses by seed](losses.svg)

Training loss averages answer and stop over the preceding block. Fresh loss measures
only the answer symbol at the reading. Compare each series with its own history.

| Seed | Training loss (nats) | Fresh familiar loss (nats) |
|---|---:|---:|
| 7612 | 0.075 → 0.038 | 0.008 → 0.062 |
| 7613 | 0.777 → 0.165 | 7.141 → 11.564 |
| 7614 | 0.982 → 0.047 | 0.241 → 0.157 |

At 86,016, seed 7614 confirmed its earlier gain on familiar instructions. Its fresh
accuracy rose from 1,670 to 1,684. Yet it lost 104 strict groups while gaining 111.
Seed 7613 reached the practice threshold for the first time at that reading.
It ranked the first row correctly on all 1,728 fresh originals and the second on 173.
Only 18 combined both locations with a correct answer and stop. Track this gap
under the [longer follow-up](../../../SUBSTEPS-LAG.md).

Between 61,440 and 73,728, seed 7614 went from 161 to 1,670 fresh familiar successes.
Practice also crossed its threshold in that interval. Seed 7613 improved on practice
while losing 32 fresh successes. Its development loss on the familiar order rose
from 2.86 to 7.14 nats. Training loss fell for both seeds. Seed 7612 regained its
practice target while scoring only 1 of 576 on BA at 73,728.

A delayed jump in familiar accuracy can matter even when it falls short of showing
grokking. To see evidence of a lag, look for sustained practice success while fresh
success remains low, followed by a durable fresh gain. The same reading can hide
the sequence of events between measurements. Transfer to BA asks a separate question.

## Reproduce the readings

Run these commands from the repository root with Python 3.11 or later.

```sh
python3 -BS -m unittest sss_tests.test_reader_learning_windows
python3 -BS -m tools.residual.reader_learning_windows 86016 --check
```

The reducer uses the [registered histories](../../../SUBSTEPS-PERSISTENCE.md) and
[reader checks](../../../SUBSTEPS.md). All readers retain their original seed and schedule.

* [Readings](readings.csv) give cumulative and composition updates, the fresh development
  counts and changes from the preceding reading. Point rates are **percentage points per
  1,000 updates** averaged over that interval. Example rates count net additional successes
  per 1,000 updates. Omitted means BA. Practice and training
  columns repeat across orders. The two native row hits and their intersection are
  diagnostics. Their overlap with exact answers alone cannot establish causal use.
  The retained gate requires 90% of the same strict groups in each of validation and fresh.
* [Timing](timing.csv) lists first crossings and recoveries. A positive fresh minus practice
  value counts updates between first observed crossings. Blank fields indicate unavailable
  comparisons. Final pair refers only to the latest two readings.
* [Training](training.csv) breaks each composition interval into four 3,072-update means.
  Training loss uses the answer and stop terms and excludes helper penalties. Development
  loss uses the answer symbol alone. The scales differ. Subtracting them would mix objectives.
