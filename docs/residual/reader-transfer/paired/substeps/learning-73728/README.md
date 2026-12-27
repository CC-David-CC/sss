# When did the 30M packet readers learn the task?

The same three staged readers have reached 73,728 updates. They practiced single reads,
then choosing a field, then combinations in three orders (AA, AB and BB). A full solution uses
two lookups, the right output symbol and a stop. B followed by A (BA) stays out of practice.

![Practice, fresh examples, and transfer to the missing order by seed](accuracy.svg)

## First observed success and persistence

| Seed | Practice ≥95% | Fresh ≥90% | Both | First of a pair | Confirmed | Latest |
|---|---:|---:|---:|---:|---:|---|
| 7612 | 36,864 | 36,864 | 36,864 | 36,864 | 49,152 | Recovered |
| 7613 | — | — | — | — | — | Below target |
| 7614 | 73,728 | 73,728 | 73,728 | — | — | First pass |

The [acquisition rule](../../../SUBSTEPS-STALLS.md) requires at least 2,189 of 2,304 practice
and 1,556 of 1,728 fresh familiar requests at each of two consecutive readings.
A dash marks an unobserved milestone. A recovery needs another passing reading for confirmation.
The history starts at 24,576 just before composition practice. Acquisition checks start
at 36,864 and repeat every 12,288 updates. Lines join observations. A first pass at a
given update leaves the timing within the preceding interval unknown.

## What changed over the last 12,288 updates?

| Seed | Practice / 2,304 | Fresh / 1,728 | Fresh change | BA / 576 | BA strict / 576 | BA retained / 576 |
|---|---:|---:|---:|---:|---:|---:|
| 7612 | 2,142 → 2,303 | 1,588 → 1,725 | +137 | 6 → 1 | 0 → 0 | 0 |
| 7613 | 697 → 1,857 | 190 → 158 | -32 | 42 → 48 | 0 → 0 | 0 |
| 7614 | 396 → 2,265 | 161 → 1,670 | +1,509 | 44 → 52 | 0 → 1 | 0 |

BA strict requires success on the original and five edited requests. Retained counts the
same strict groups at both ends of the interval. All table counts refer to original
requests unless labeled strict or retained. The fresh development tables recur across
readings. The blind evaluation remains separate.

## How do accuracy and loss move together?

![Training and development losses by seed](losses.svg)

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
python3 -BS -m tools.residual.reader_learning_windows 73728 --check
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
