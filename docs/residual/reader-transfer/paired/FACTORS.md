# Same initial reader, different practice order

**Changing practice order changed learning on a fixed start.**
The 7612 packet reader with native location supervision retained
0, 422 and 519 of 1,152 complete validation groups under orders
7612, 7613 and 7614 respectively. None reached the 90% retention
requirement. Across all three, block four located at least 1,141
records by update 288. The original failure cannot be attributed
solely to an inability to learn the location from those weights.

[Registered design and commands](../FACTORS.md) ·
[Original 30 runs](ADDRESS.md#tenth-rotation) ·
[First six new runs](factors2.jsonl) ·
[Assignment](../../../../sss/suites/ascii_school/reader_factors.py) ·
[Tables](../../../../sss/suites/ascii_school/reader_address.py) ·
[Oracle](../../../../sss/suites/ascii_school/reader_compose.py) ·
[Training at 72ff916](../../../../sss_integration/reader_factors.py) ·
[Audit at 0b6cd51](../../../../tools/residual/reader_factors.py) ·
[Tests](../../../../sss_tests/test_reader_factors.py)

## First two rotations

The first six of 24 new cells complete all three orders for one
initialization per condition shown. Each uses the same device as
its original, the same parameters at step zero, identical initial
scores and the same 1,536 practice examples in each of 12 epochs.
Order changes minibatch partners and timing. Columns show complete
validation groups at each update and retention over the last two
readings. The three original cells are included for comparison.

| Initial | Condition | Order | 288 | 576 | 1,152 | 1,728 | 2,304 | Retained |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|7612|Packet row|7612|0|0|0|0|1|0|
|7612|Packet row|7613|0|18|810|552|684|422|
|7612|Packet row|7614|0|1|308|526|1,141|519|
|7613|Packet shifted|7612|0|0|0|39|340|9|
|7613|Packet shifted|7613|0|0|0|0|0|0|
|7613|Packet shifted|7614|0|0|0|0|0|0|
|7614|Sequence row|7612|0|0|0|0|0|0|
|7614|Sequence row|7613|0|0|0|0|0|0|
|7614|Sequence row|7614|0|0|0|0|0|0|

Under order 7613 the 7612 reader regressed from 810 to 552
groups before recovering to 684. It lost 130 and gained 262 in
the final interval. Order 7614 ended higher after losing seven
and gaining 622. Its 1,141 final successes include many first
observed at the last reading. The late rise occurred while practice
accuracy was also increasing from 1,265 to 1,532. This cannot
demonstrate delayed generalization after sustained fit.

The shifted control changes the native attention target while
keeping the correct auxiliary trace. On 7613 with order 7612 it
gained 331 families and lost 30. Block-four native top locations
fell from 861 to 26 as the original validation answer count rose
from 429 to 833. The final helper still found 1,136 locations.
Other ways of reaching the answer remain possible. The two new
sequence runs were constant on all five views of the validation
requests. All six runs passed the scan and negative controls.

## Paired comparisons at update 2,304

Fit counts practice originals out of 1,536. Each edit column gives
both correct / response flips out of 1,152 paired calls. Key and
relation must change the answer. Reordering and an alternative
path must preserve it. Margins are the original true-symbol logit
minus its strongest competitor after blocks two, four, six and eight.

| Initial / order | Fit | Key | Relation | Order | Alternative | Margins |
|---|---:|---:|---:|---:|---:|---|
|7612 / 7613|1,321|828/1,121|830/1,126|973/33|964/40|−0.14, 1.04, 2.50, 7.46|
|7612 / 7614|1,532|1,150/1,152|1,150/1,152|1,144/8|1,150/2|−1.88, 0.31, 2.21, 8.11|
|7613 / 7612|1,129|590/1,108|584/1,098|786/164|734/264|−1.46, −2.35, −0.03, 1.29|
|7613 / 7614|147|5/312|0/20|80/135|54/392|−0.38, −0.38, −0.43, −0.46|
|7614 / 7612|128|0/0|0/0|96/0|96/0|−0.25, −0.24, −0.24, −0.25|
|7614 / 7613|128|0/0|0/0|96/0|96/0|−0.25, −0.26, −0.26, −0.26|

## Elapsed costs

Seconds per retained group use elapsed time plus verified transport.
Elapsed includes training, probing, restart checks and serialization.
Transport is timed separately to the nearest second and excludes
queuing. All six checkpoint digests matched after transfer. Each
run processed 1,843,200 input positions. Dashes denote no retention.

| Initial / order | Training s | Elapsed s | Save s | Transport s | s/group | Positions/group |
|---|---:|---:|---:|---:|---:|---:|
|7612 / 7613|259.61|712.35|2.60|38|1.78|4,368|
|7612 / 7614|265.92|717.43|2.86|36|1.45|3,551|
|7613 / 7612|264.35|716.64|2.67|35|83.52|204,800|
|7613 / 7614|263.85|716.33|2.78|36|—|—|
|7614 / 7612|224.43|681.19|2.71|34|—|—|
|7614 / 7613|224.72|682.73|2.75|39|—|—|

Eighteen cells remain outside this report. The same initializations
have yet to complete their matched interventions. No variance
decomposition, ranking of factors, or architectural comparison is
available. These development tables have been reused.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_factors "$D/factors2.jsonl" --rounds 2 --reference "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl" "$D/rotation6.jsonl" "$D/rotation7.jsonl" "$D/rotation8.jsonl" "$D/rotation9.jsonl" "$D/rotation10.jsonl"
python -BS -m unittest sss_tests.test_reader_factors
```
