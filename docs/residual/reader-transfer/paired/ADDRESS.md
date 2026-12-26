# Can a learned address reliably drive a read?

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
