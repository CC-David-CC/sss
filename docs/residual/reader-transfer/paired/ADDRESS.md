# Can a learned address reliably drive a read?

[All 30 runs, learning curves and paired comparisons](ADDRESS-RESULTS.md)

**The first three runs retained zero complete groups.** Seed 7612
learned to attend to the requested record on 1,148 of 1,152 original
validation requests at block four. Yet it answered only 190 originals
correctly. It solved one group at the final reading, up from zero.
The [earlier screen](CREDIT.md) retained 1,143 groups with this
objective on seed 7611 and earlier tables. Changing both the seed and
content leaves the cause open. The criterion requiring success on every
new seed has already failed for this intervention at this budget.

[Locked comparisons and execution](../ADDRESS.md) · [Generator](../../../../sss/suites/ascii_school/reader_address.py) · [Oracle](../../../../sss/suites/ascii_school/reader_compose.py) · [Practice](../../../../sss_integration/reader_address.py) · [Aggregate audit](../../../../tools/residual/reader_address.py) · [Tests](../../../../sss_tests/test_reader_address_report.py)

## First rotation

[Seven readings and receipts for each model](address1.jsonl).
All three used different seeds and interventions. No matched effect
estimate is available yet. All positive and negative checks passed.
Fit counts original practice answers out of 1,536. On validation,
location counts top native records at block four. Original answers
and strict groups require the generated stop. Each has denominator
1,152. Strict requires success on all five views. Retention requires
success at both 1,728 and 2,304. Diversity counts distinct responses
across 5,760 views.

| Seed | Model and target | Fit | Location | Original | Strict | Retained | Diversity |
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|Packet row|258|1,148|190|1|0|5|
|7613|Sequence row|131|994|99|0|0|3|
|7614|Sequence payload|130|723|94|0|0|2|

All three still underfit the practice answers. The most common response
accounted for 3,332, 5,126 and 5,687 validation views respectively.
When the key or the operation changed, the first model changed its
answer on 1,263/2,304 pairs but only got both right on 36. A low flip
rate on nuisance edits also occurs when outputs collapse.

| Seed | Relevant flips | Both correct | Nuisance flips | Both correct |
|---:|---:|---:|---:|---:|
|7612|1,263|36|58|368|
|7613|326|1|385|154|
|7614|36|0|53|185|

## Time and reproducibility

Training revision `c12c7c4`, FP32 on P4 with PyTorch 2.7.1+cu118,
30,451,712 weights, batch eight, 12 epochs over 64 new practice
tables per seed. Each arm used 1,843,200 input positions. Validation
uses 48 separate tables. See the protocol for seeds, rotations,
gradient targets and recovery. Elapsed includes probes and checkpoint
preparation. Independent archive verification was asynchronous and
excludes waiting for transport. Time per retained group is undefined.

| Seed | Updates (s) | Elapsed (s) | Save (s) | Transfer and verification (s) |
|---:|---:|---:|---:|---:|
|7612|257.55|709.63|2.72|34|
|7613|232.88|691.29|2.79|38|
|7614|224.06|681.38|3.01|33|

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_address "$D/address1.jsonl" --rounds 1
python -BS -m unittest sss_tests.test_reader_address_report sss_tests.test_reader_address sss_tests.test_reader_credit
```

## Second rotation

[Three additional curves and receipts](rotation2.jsonl) · [Two new frozen probes](DECODING.md#second-rotation)

Six completed runs and zero retained groups. The same locked settings
apply. Both new sequence readers always gave one response across
5,760 validation views. They flipped on zero relevant edits and
solved zero relevant pairs. Each got 192/2,304 nuisance pairs right
just by repeating its answer. The packet shifted row reader flipped
on 794 relevant pairs and solved six. It flipped on 710 nuisance
pairs and solved 121. All software and negative checks passed.

| Seed | Intervention | Fit | Location | Helper | Original | Strict | Distinct |
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|Sequence row|128|309|319|96|0|1|
|7613|Sequence payload|128|220|221|96|0|1|
|7614|Packet shifted row|134|121|1,152|91|0|2|

Location is native block four and helper is the final auxiliary
prediction on the original request. The shifted row condition still
has a correctly supervised helper. Its 1,152 successful locations
coexist with underfit answers. Comparing the same start only, the
7612 packet row beat sequence row by 94 originals and one complete
group but zero retained groups. On 7613, moving the sequence target
from row to payload lost three originals with no change in strict
or retained groups. Neither contrast has all three seeds yet.

| Seed | Updates (s) | Elapsed (s) | Save (s) | Transfer and verification (s) |
|---:|---:|---:|---:|---:|
|7612|223.11|684.49|5.43|39|
|7613|228.78|688.97|2.70|34|
|7614|302.84|757.51|3.04|33|

```sh
D=docs/residual/reader-transfer/paired
cat "$D/address1.jsonl" "$D/rotation2.jsonl" > "$OUT/address2.jsonl"
python -BS -m tools.residual.reader_address "$OUT/address2.jsonl" --rounds 2
```

## Third rotation

[New readings](rotation3.jsonl) · [Frozen readout](DECODING.md#third-rotation)

All three seeds have now received sequence payload supervision.
The block-four native row was correct on 839, 220 and 723 of
1,152 originals respectively, yet all three got zero complete groups
at all seven readings. The 7612 target change from row to payload
added 530 correct locations while losing one original answer.
On 7613 it lost 774 correct locations and three originals. This is
a failed three-seed retention test. The complete set of paired
controls remains in progress.

| Seed | Intervention | Fit | Location | Helper | Original | Strict | Distinct |
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|Sequence payload|127|839|867|95|0|2|
|7613|Packet shifted row|129|2|1,152|95|0|2|
|7614|Sequence shifted row|128|102|104|96|0|1|

Settings and denominators are unchanged. All checks passed. On
2,304 relevant pairs the three runs flipped 316, 88 and zero times,
getting both right on two, zero and zero pairs. On 2,304 nuisance
pairs they flipped 277, 72 and zero times and got both right on
167, 183 and 192. Nine runs have zero retained groups.

| Seed | Updates (s) | Elapsed (s) | Save (s) | Transfer and verification (s) |
|---:|---:|---:|---:|---:|
|7612|218.70|678.57|4.87|36|
|7613|267.04|721.88|4.90|38|
|7614|226.99|688.49|3.49|33|

```sh
D=docs/residual/reader-transfer/paired
cat "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" > "$OUT/address3.jsonl"
python -BS -m tools.residual.reader_address "$OUT/address3.jsonl" --rounds 3
```

## Fourth rotation

[Three shifted controls](rotation4.jsonl) bring the total to twelve
verified endpoints, all with zero retention. In the first matched
packet comparison, 7612 learned the requested location 1,148 times
with aligned row supervision and 575 with shifted supervision.
Original answers improved by 97, but only one group was ever complete
at the last reading and it was new. Neither arm fit practice. In the
sequence comparison for 7613, the same alignment gained 950 locations
but only three originals. These are individual paired observations.

| Seed | Intervention | Fit | Location | Helper | Original | Strict | Distinct |
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|Packet shifted row|138|575|1,152|93|0|2|
|7613|Sequence shifted row|128|44|96|96|0|1|
|7614|Sequence shifted payload|128|1|342|96|0|2|

All controls passed. Relevant changes caused 564, zero and zero
flips out of 2,304, with seven, zero and zero both correct. Nuisance
edits caused 474, zero and one flip, with 139, 192 and 192 both
correct. The shifted sequence row gives the same response throughout.

| Seed | Updates (s) | Elapsed (s) | Save (s) | Transfer and verification (s) |
|---:|---:|---:|---:|---:|
|7612|257.72|710.11|2.56|34|
|7613|224.89|684.78|2.64|38|
|7614|220.91|679.01|2.64|34|

```sh
D=docs/residual/reader-transfer/paired
cat "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" > "$OUT/address4.jsonl"
python -BS -m tools.residual.reader_address "$OUT/address4.jsonl" --rounds 4
```

## Fifth rotation

The [three new runs](rotation5.jsonl) bring the verified total to 15 of 30.
All 15 retained zero groups. Both sequence models in the fifth
rotation converged to a single response. The packet baseline had
perfect helper location on originals and still answered only 97
correctly. There is substantial underfitting on practice in all three.

| Seed | Intervention | Fit | Location | Helper | Original | Strict | Distinct |
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|Sequence shifted row|128|71|93|96|0|1|
|7613|Sequence shifted payload|128|45|57|96|0|1|
|7614|Packet baseline|145|183|1,152|97|0|3|

Neither sequence model changed its response on any of 2,304 relevant
or 2,304 nuisance pairs. Both answered zero relevant and 192 nuisance
pairs correctly. The packet model changed 936 and 771, getting 12
and 122 pairs right respectively. All checks passed.

| Seed | Updates (s) | Elapsed (s) | Save (s) | Transfer and verification (s) |
|---:|---:|---:|---:|---:|
|7612|222.04|683.99|6.59|32|
|7613|228.97|688.20|2.82|38|
|7614|285.46|738.82|3.09|40|

```sh
D=docs/residual/reader-transfer/paired
cat "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl" > "$OUT/address5.jsonl"
python -BS -m tools.residual.reader_address "$OUT/address5.jsonl" --rounds 5
```

## Sixth rotation

[Three more verified models](rotation6.jsonl) complete the three
paired comparisons of payload supervision with shifted targets.
Correct supervision increased block-four location on all three
seeds (839 versus 7, 220 versus 45 and 723 versus 1). **All six
models retained zero complete groups.** The paired estimate and
both resampling limits are zero because no seed or table contributed
a retained group. This does not show equivalent learning in general.
All six underfit the original practice answers.

| Seed | Intervention | Fit | Location | Helper | Original | Strict | Distinct |
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|Sequence shifted payload|130|7|265|84|0|2|
|7613|Packet baseline|130|75|1,150|92|0|3|
|7614|Sequence baseline|128|38|91|96|0|1|

The three new models flipped 624, 1,030 and zero of 2,304 relevant
pairs with three, 13 and zero both correct. They flipped 787, 853 and
zero of 2,304 nuisance pairs with 100, 114 and 192 both correct.
Every control passed. Eighteen runs have zero retention.

| Seed | Updates (s) | Elapsed (s) | Save (s) | Transfer and verification (s) |
|---:|---:|---:|---:|---:|
|7612|219.45|678.50|2.64|35|
|7613|264.20|716.95|2.66|35|
|7614|234.98|696.62|3.15|35|

```sh
D=docs/residual/reader-transfer/paired
cat "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl" "$D/rotation6.jsonl" > "$OUT/address6.jsonl"
python -BS -m tools.residual.reader_address "$OUT/address6.jsonl" --rounds 6
```

## Seventh rotation

[Two baselines and one relation target](rotation7.jsonl) passed
verification. All 21 completed models retained zero strict groups.
On 7614, training the sequence model to attend to the requested
relation put the correct row first on every original, but it
got six fewer answers than its own [baseline](rotation6.jsonl).
Both underfit practice. The shifted relation comparison and other
seeds are separate tests.

| Seed | Intervention | Fit | Location | Helper | Original | Strict | Distinct |
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|Packet baseline|147|399|1,151|87|0|4|
|7613|Sequence baseline|128|9|94|96|0|1|
|7614|Sequence relation|130|1,152|1,151|90|0|2|

For the three readers in order, 693, zero and 358 of 2,304 relevant
pairs flipped. Both responses were correct on two, zero and four.
Nuisance pairs flipped 807, zero and 509 times. Both were correct
on 110, 192 and 141. Controls passed.

| Seed | Updates (s) | Elapsed (s) | Save (s) | Transfer and verification (s) |
|---:|---:|---:|---:|---:|
|7612|262.89|713.14|2.60|34|
|7613|224.70|682.87|2.62|33|
|7614|229.66|690.43|2.88|34|

```sh
D=docs/residual/reader-transfer/paired
cat "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl" "$D/rotation6.jsonl" "$D/rotation7.jsonl" > "$OUT/address7.jsonl"
python -BS -m tools.residual.reader_address "$OUT/address7.jsonl" --rounds 7
```

## Eighth rotation

[Three sequence runs](rotation8.jsonl) complete the six baselines
and the first paired relation comparison. For 7614 the aligned
[relation hint](rotation7.jsonl) located 1,115 more rows than
shifted supervision but answered seven fewer originals correctly.
The 7613 reader also located every row with the aligned hint.
None of these readers fit practice. The 24 runs through this
rotation retained zero groups. Later rotations include the other
two packet row arms.

| Seed | Intervention | Fit | Location | Helper | Original | Strict | Distinct |
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|Sequence baseline|128|65|654|96|0|1|
|7613|Sequence relation|138|1,152|1,152|101|0|3|
|7614|Sequence shifted relation|130|37|1,074|97|0|3|

Relevant edits changed zero, 1,073 and 295 of 2,304 responses,
with zero, 13 and zero both correct. Nuisance edits changed
zero, 1,212 and 526, with 192, 102 and 153 both correct.
All controls passed.

| Seed | Updates (s) | Elapsed (s) | Save (s) | Transfer and verification (s) |
|---:|---:|---:|---:|---:|
|7612|225.14|685.28|4.37|35|
|7613|229.03|690.47|4.40|35|
|7614|226.40|688.04|3.40|35|

```sh
D=docs/residual/reader-transfer/paired
cat "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl" "$D/rotation6.jsonl" "$D/rotation7.jsonl" "$D/rotation8.jsonl" > "$OUT/address8.jsonl"
python -BS -m tools.residual.reader_address "$OUT/address8.jsonl" --rounds 8
```

## Ninth rotation

[Measurements](rotation9.jsonl) include the first successful packet
row replication. At 1,728 updates it solved 1,135 complete groups.
It retained 1,102, lost 33 and gained 17 by 2,304. Both sequence
arms produced a single answer and retained zero. All controls passed.

| Seed | Intervention | Fit | Location | Helper | Original | Strict | Distinct |
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|Sequence relation|128|415|536|96|0|1|
|7613|Sequence shifted relation|128|49|95|96|0|1|
|7614|Packet row|1,532|1,152|1,152|1,145|1,119|12|

For each sequence run, zero relevant pairs and 192 nuisance
pairs were both correct. Packet row changed 2,302 answers on
relevant edits, with 2,276 both correct. It changed 26 on nuisance
edits, with 2,278 both correct. Denominators are 2,304.

| Seed | Updates (s) | Elapsed (s) | Save (s) | Transfer and verification (s) |
|---:|---:|---:|---:|---:|
|7612|227.84|690.97|4.62|33|
|7613|228.92|693.30|4.86|37|
|7614|309.44|764.94|3.66|33|

```sh
D=docs/residual/reader-transfer/paired
cat "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl" "$D/rotation6.jsonl" "$D/rotation7.jsonl" "$D/rotation8.jsonl" "$D/rotation9.jsonl" > "$OUT/address9.jsonl"
python -BS -m tools.residual.reader_address "$OUT/address9.jsonl" --rounds 9
```

## Tenth rotation

[Final three runs](rotation10.jsonl). Seed 7613 retained 1,088
packet row groups, lost 38 and gained 25. The sequence row reader
found every record on originals, answered just 93 and solved no
complete group. All software and input controls passed.

| Seed | Intervention | Fit | Location | Helper | Original | Strict | Distinct |
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|Sequence shifted relation|132|40|651|100|0|4|
|7613|Packet row|1,525|1,152|1,151|1,144|1,113|12|
|7614|Sequence row|128|1,152|1,152|93|0|2|

| Seed | Relevant flips | Both correct | Nuisance flips | Both correct |
|---:|---:|---:|---:|---:|
|7612|175|1|398|156|
|7613|2,303|2,272|28|2,273|
|7614|192|1|197|173|

| Seed | Updates (s) | Elapsed (s) | Save (s) | Transfer and verification (s) |
|---:|---:|---:|---:|---:|
|7612|223.18|685.66|4.02|35|
|7613|268.59|723.15|3.07|33|
|7614|227.76|689.31|3.09|34|

The cumulative file has SHA-256
`febb7e026e8e7dcc2a0587297a17792822d08aa359f1ec3978be9e3d4137fbc3`.
All 30 endpoints passed independent archive verification.

```sh
D=docs/residual/reader-transfer/paired
cat "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl" "$D/rotation6.jsonl" "$D/rotation7.jsonl" "$D/rotation8.jsonl" "$D/rotation9.jsonl" "$D/rotation10.jsonl" > "$OUT/address10.jsonl"
python -BS -m tools.residual.reader_address "$OUT/address10.jsonl" --rounds 10
```
