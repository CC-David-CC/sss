# One reader recovered with one rewrite. The other needed two.

A frozen packet reader trained to locate a row solved **46/48**
complete families after rewriting just the record it selected.
The repeated-practice reader solved **0/48**, even when given the
correct location. Rewriting the record of the previous request too
restored **48/48**. An equally large rewrite using an unrelated
second record restored **0/48**.

[Design e04fd88](../REFRESH.md) · [Prior crossing](CROSSING.md) ·
[Generator and oracle](../../../../sss/suites/ascii_school/reader_crossing.py) ·
[Writer d61fd8a](../../../../sss_integration/reader_refresh.py) ·
[Measurements](refresh1.json) · [Audit e8854bd](../../../../tools/residual/reader_refresh.py) ·
[Tests](../../../../sss_tests/test_reader_refresh.py)

## What changed

Keep the current reader's addresses but give it records written for
a different request on a recoded copy of the same table. Score the
current request on that copy. Recompute selected record values with
the current header at all eight blocks. The predicted address comes
from block four on the original table, before intervening. A complete
family requires all 16 answers and stops across key, relation,
payload and order edits. These are the same 48 development families
as in the crossing study.

Each cell gives **complete families / individual answers**, out of
48 / 768. Row is seed 7611 with native row supervision. Repeat is
7311 with repeated practice. Baseline is 7611 without row hints
and New is 7311 with fresh practice. All four models are frozen.

| Values used | Row | Repeat | Baseline | New |
|---|---:|---:|---:|---:|
| Free | 47 / 766 | 48 / 768 | 0 / 65 | 0 / 60 |
| Same request | 47 / 766 | 48 / 768 | 0 / 65 | 0 / 60 |
| Stale | 0 / 458 | 0 / 363 | 0 / 55 | 0 / 60 |
| Predicted row | 46 / 765 | 0 / 509 | 0 / 62 | 0 / 60 |
| Shift prediction | 0 / 459 | 0 / 367 | 0 / 55 | 0 / 60 |
| Stale header | 0 / 458 | 0 / 363 | 0 / 55 | 0 / 60 |
| Old payload | 0 / 0 | 0 / 66 | 0 / 62 | 0 / 60 |
| True current row | 46 / 765 | 0 / 521 | 0 / 57 | 0 / 60 |
| Previous row | 0 / 453 | 0 / 407 | 0 / 51 | 0 / 60 |
| Third row | 0 / 459 | 0 / 363 | 0 / 56 | 0 / 60 |
| Current and previous | 47 / 766 | 48 / 768 | 0 / 48 | 0 / 60 |
| Current and third | 46 / 765 | 0 / 519 | 0 / 59 | 0 / 60 |

Row located 768/768. Its predicted rewrite gained 46 families
[43, 48] and lost none against each of the four one-row controls
including no rewrite. Rewriting the previous row too added only
one [0, 3] against either comparator, below the gate. Repeat
located 696/768, covering all calls in only 21 families. With the
true current row, it answered both sides of 192/192 key changes
but just 31/192 relation changes, 220/384 payload changes and
254/384 order pairs. It flipped 22 times on order alone.
The two relevant rewrites recovered all pairs with zero spurious
order flips. That gained 48 [48, 48] with no losses against each
of the true current row and the two-row placebo. Intervals use
2,000 paired family resamples. Neither Baseline nor New passed
the free and same-request prerequisites.

The specific previous row interfered in Repeat under this intervention.
The two-row repair used oracle addresses. Whether a reader can learn
to perform it on new tables is open. Training histories and seeds
differ between these readers. Neither this diagnostic nor the separate
selection pass establishes a speedup or identifies a training cause.

## Reproduce

Follow the [exact commands](../REFRESH.md#reproduction) on the four
packet endpoints listed in [crossing](CROSSING.md). On two CPU
threads each, elapsed seconds for Row, Repeat, Baseline and New
were 960.0, 978.5, 949.6 and 975.1, including 37.50, 36.11, 36.54
and 37.09 for selection. The aggregate includes identity, per-policy
timing, margins, edits, paired changes and control measurements.
Replay the archived aggregate alone with

```sh
python -BS -m unittest sss_tests.test_reader_refresh sss_tests.test_reader_crossing
python -BS -m tools.residual.reader_refresh docs/residual/reader-transfer/paired/refresh1.json
```
