# Clearing the old value restored the repeat reader

**The repeat reader solved 0/48 whole families after rewriting just
the current record and 48/48 after also clearing the previous one.**
A mean replacement and a fresh write at that same address each
gave 48/48. The result supports interference from a stale value
in this reader. The test found no additional benefit from supplying
the recomputed value there. Accuracy reached the measurement ceiling.

[Locked design and commands](../ERASURE.md) ·
[Generator c7dc883](../../../../sss/suites/ascii_school/reader_erasure.py) ·
[Oracle](../../../../sss/suites/ascii_school/reader_crossing.py) ·
[Runner aedb9b5](../../../../sss_integration/reader_erasure_run.py) ·
[Measurements](erasure1.json) ·
[Audit e6ef92b](../../../../tools/residual/reader_erasure.py) ·
[Tests](../../../../sss_tests/test_reader_erasure_audit.py)

## Which requests failed?

These are 48 new development families. Each has 16 calls spanning
changes of key or relation, request direction, value code and order.
The frozen 7311 Repeat reader's helper found both addresses on all
768 calls with no collisions. We used its choices throughout.
Each call requires the generated symbol and stop. Key and relation
each have 384 calls. The margin compares the true answer logit with
its strongest competitor. The final column counts families with
all calls right.

| Action | Key | Relation | Margin | Strict |
|---|---:|---:|---:|---:|
| Ordinary generation |384|384|19.11|48|
| Full recomputation |384|384|19.11|48|
| Stale donor |355|0|−4.63|0|
| Rewrite current only |384|131|7.00|0|
| Also erase previous |384|384|18.92|48|
| Also insert mean at previous |384|384|18.41|48|
| Also rewrite previous |384|384|18.65|48|
| Previous-header sham |384|131|7.00|0|
| Erase offset |384|133|7.11|0|
| Insert mean at offset |384|133|7.04|0|
| Rewrite offset |384|132|7.03|0|
| Offset sham |384|131|7.00|0|
| Erase current instead |35|0|−11.19|0|
| Erase previous in blocks 1–4 |384|192|8.64|4|
| Erase previous in blocks 5–8 |384|384|18.06|48|

Rewriting the current record alone got both sides of 192/192
key pairs but just 28/192 relation pairs, with 77 relation flips.
It solved 207/384 payload pairs despite 374 flips. Row permutation
caused 22 flips and both versions were right on 248/384 pairs.
Clearing the previous value solved all pairs, flipped every
answer-changing pair and made zero order flips. The most common
symbol fell from 86 to 82 of 768. Both of these conditions used 12 symbols.

The primary erasure comparison gained 48 families and lost none
against each of current-only, offset erasure and current erasure.
Every paired interval was [48, 48]. Rewriting versus erasure or
mean replacement retained all 48 with difference 0 [0, 0].
The descriptive late versus early contrast gained 44 [40, 47],
lost none and retained four. This identifies a sufficient intervention
over a range of blocks. It does not identify the exact block where
interference arose. The paired intervals condition on these readers
and this panel. No practice or weights changed.

## Controls and limits

| Reader | Free | Current only | Erase previous | Mean | Both writes | Offset write | Elapsed seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| 7311 Repeat |48|0|48|48|48|0|1,496.90|
| 7611 Row |48|42|46|44|46|42|1,497.32|
| 7611 Baseline |0|0|0|0|0|0|1,464.12|
| 7311 New |0|0|0|0|0|0|1,445.78|

All four passed the software controls, both shams reproduced
current-only outputs and full recomputation reproduced ordinary
generation with the corresponding codebook. Row gained only four
families from two writes over either current-only or offset writes.
It missed the required five. Baseline and New failed even without
intervention. Neither solved any whole family in any condition.
Both located both addresses on all 768 requests. New produced one
symbol throughout, while Baseline used five or six. These readers
cannot establish that the effect generalizes.

Each CPU run included preparation, address selection, controls and
all 15 readings. The repeat reader took 92.99 seconds for current
only, 93.52 for erasure and 93.11 for rewriting both. The matched
design computed both candidate writes even when discarding one.
These times give no estimate of savings from skipping a write.
The protocol links the fixed endpoint identities and exact
environment. To check the exported aggregate, run

```sh
python -BS -m tools.residual.reader_erasure docs/residual/reader-transfer/paired/erasure1.json
python -BS -m unittest sss_tests.test_reader_erasure_audit
python -B -m unittest sss_integration.test_reader_erasure
```
