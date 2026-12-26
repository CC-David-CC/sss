# Two operations with BA withheld from practice

**None of the first six readers fit the familiar programs.**
They finished with zero complete groups even on practice inputs.
The failures cannot isolate transfer to the missing program.
These two rotations cover six of 24 runs in
the first eight-arm comparison.

[Locked design](../COMPOSITION-CREDIT.md) ·
[Program order](../../../../sss/suites/ascii_school/reader_ordered.py) ·
[Tables](../../../../sss/suites/ascii_school/reader_address.py) ·
[Oracle](../../../../sss/suites/ascii_school/reader_compose.py) ·
[Training c51c032](../../../../sss_integration/reader_ordered.py) ·
[Measurements](BA2.jsonl) ·
[Audit d86bf18](../../../../tools/residual/reader_ordered.py) ·
[Tests](../../../../sss_tests/test_reader_ordered.py)

## First two rotations

Each seed pairs two architectures from identical initial weights.
Answer trains generation only. Trace adds auxiliary supervision.
Both adds native location targets for both operations as well.
Only one objective has run per seed in these rotations. Comparisons
across training objectives are pending. In the [single-operation
controls](ADDRESS-RESULTS.md), only the 7613 and 7614 packet
readers taught to locate rows met the learning threshold.

Fit counts original practice answers on 2,304 familiar requests.
Familiar counts original answers on the same three programs over
1,728 validation requests. The remaining columns refer to the 576
original BA requests on validation. First and second give correct
top record at blocks four and six, respectively. Joint requires
both locations on the same request. These are diagnostic locations.

| Seed | Objective | Model | Fit | Familiar | BA answer | First | Second | Joint |
|---:|---|---|---:|---:|---:|---:|---:|---:|
|7612|Answer|Packet|192|144|48|21|27|0|
|7612|Answer|Sequence|192|144|48|16|40|1|
|7613|Trace|Packet|192|144|48|51|44|3|
|7613|Trace|Sequence|190|142|46|0|35|0|
|7614|Both|Packet|203|142|48|568|0|0|
|7614|Both|Sequence|192|144|48|2|53|0|

The 7614 packet reader got the first location on all 2,304
original practice requests and 1,728 familiar validation requests.
On BA, none of its 568 first-location successes led to the correct
second top row. All 48 correct answers occurred in those cases.
This is compatible with shortcuts or guessing. It does not show
that the model used the first read correctly.

All six generated every stop on BA but solved zero of 1,728
relevant pairs with both answers correct. Four gave a single
response across the panel. The 7614 packet and 7613 sequence
readers gave two. They flipped 253 and 49 times on relevant edits,
205 and 114 times on 1,152 nuisance pairs, and got both sides
right on 82 and 90 nuisance pairs. Each constant reader got 96
nuisance pairs right while never flipping.

All six passed the solver and negative controls. Every checkpoint
passed independent archive verification. Costs in seconds include
the seven readings, checked split restart and serialization in
elapsed. Archive transport is additional.

| Seed | Model | Training | Elapsed | Save | Transport and verification |
|---:|---|---:|---:|---:|---:|
|7612|Packet|266.68|1,162.24|4.78|35|
|7612|Sequence|211.36|1,120.28|5.25|35|
|7613|Packet|272.73|1,169.72|5.36|35|
|7613|Sequence|212.76|1,123.21|4.57|35|
|7614|Packet|290.40|1,187.27|3.25|36|
|7614|Sequence|215.35|1,123.16|3.45|34|

Use the [protocol commands](../COMPOSITION-CREDIT.md#execution)
with schedule(2) and fold BA. Run the aggregate check with

```sh
python -BS -m unittest sss_tests.test_reader_ordered sss_tests.test_reader_address_report sss_tests.test_reader_compose
python -BS -m tools.residual.reader_ordered docs/residual/reader-transfer/paired/BA2.jsonl --fold BA --rounds 2
```

## Through four rotations

**All twelve readers still failed to fit the familiar programs.**
The six [additional measurements](BA-rotation4.jsonl) bring the
first BA comparison to 12 of 24 scheduled runs. The single-operation
positive control succeeded for the packet reader on both 7613 and
7614. In both seeds teaching the two locations together gave zero
complete BA groups and zero correct second locations at the end.
The remaining matched controls are needed for the complete comparison.

| Seed | Objective | Model | Fit | Familiar | BA answer | First | Second | Joint |
|---:|---|---|---:|---:|---:|---:|---:|---:|
|7612|Trace|Packet|192|144|48|375|0|0|
|7612|Trace|Sequence|192|144|48|28|30|1|
|7613|Both|Packet|192|144|48|477|0|0|
|7613|Both|Sequence|192|144|48|48|25|0|
|7614|Shift|Packet|202|149|46|0|50|0|
|7614|Shift|Sequence|192|144|48|48|0|0|

The 7613 packet reader with both location targets briefly reached
**576/576 first locations** on BA. It still got only 51 answers right.
Native first location then fell by 99 while the first auxiliary
location fell by 528. Its final answer was constant across 3,456
views. In the same final reading, first location reached 2,287/2,304
on familiar practice queries and 1,720/1,728 on familiar validation
queries. Even there, the second location scored just 216 and 155.
This is evidence of an unstable first read and poor acquisition of
the next operation. It cannot establish a difficulty specific to
unseen order.

| Update | Native first | Native second | BA answers | Distinct outputs across views |
|---:|---:|---:|---:|---:|
|0|32|16|0|4|
|96|46|0|49|3|
|288|377|49|48|1|
|576|504|21|48|1|
|1,152|280|0|48|1|
|1,728|576|0|51|3|
|2,304|477|0|48|1|

Five of the six additional endpoints produced a constant answer on
BA. Each scored 96/1,152 nuisance pairs and zero relevant pairs
with both answers correct. The shifted packet reader flipped on
404/1,728 relevant pairs but got both correct only four times.
It flipped on 227 nuisance pairs with 76 both correct. All six
passed the software controls and produced every stop on the 576 BA
originals. Every final strict and retained count was zero.

| Seed | Model | Training | Elapsed | Save | Transport and verification |
|---:|---|---:|---:|---:|---:|
|7612|Packet|271.21|1,167.01|4.44|36|
|7612|Sequence|207.30|1,112.34|2.91|34|
|7613|Packet|274.84|1,169.79|3.01|34|
|7613|Sequence|207.45|1,113.88|2.98|34|
|7614|Packet|298.42|1,193.56|3.10|35|
|7614|Sequence|214.22|1,121.64|3.06|34|

All six additional checkpoint checksums matched after transfer.
Costs are seconds using the same convention as above. Keep the
original measurements separate and concatenate in schedule order
for the cumulative audit. Use an empty output path.

```sh
D=docs/residual/reader-transfer/paired
cat "$D/BA2.jsonl" "$D/BA-rotation4.jsonl" > "$OUT/BA4.jsonl"
python -BS -m tools.residual.reader_ordered "$OUT/BA4.jsonl" --fold BA --rounds 4
```
