# Two operations with BA withheld from practice

**All 24 readers in the first comparison failed to acquire the
familiar programs.** No complete group appeared on either split
at any of seven readings. [The completed comparison](#first-24-runs)
includes the failed controls for learning and all six paired contrasts.
The later objectives and other omissions remain separate.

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

## Through six rotations

**Eighteen of 24 endpoints are now verified. All 18 still have
zero complete groups on familiar practice.** Each of the six
[additional readers](BA-rotation6.jsonl) produced a constant answer
on BA. Every one scored 48/576 originals, zero both-correct
relevant pairs out of 1,728, and 96/1,152 both-correct nuisance
pairs. There were no flips. These failures prevent interpreting
a difference in transfer to BA.

| Seed | Objective | Model | Fit | Familiar | BA answer | First | Second | Joint |
|---:|---|---|---:|---:|---:|---:|---:|---:|
|7612|Both|Packet|192|144|48|29|53|6|
|7612|Both|Sequence|192|144|48|0|54|0|
|7613|Shift|Packet|192|144|48|1|11|0|
|7613|Shift|Sequence|192|144|48|19|23|0|
|7614|Answer|Packet|192|144|48|27|23|0|
|7614|Answer|Sequence|192|144|48|26|22|0|

Both 7612 readers located the first record on **all** 2,304
familiar practice queries and 1,728 familiar validation queries.
Second locations on practice were 213 and 200, and on validation
158 and 150, packet then sequence. On BA, even the six requests
where the packet reader located both rows gave zero correct
answers. The near-perfect first location seen earlier on 7614
with this objective did not recur on BA here. A first-operation
diagnostic on familiar prompts cannot establish general access
to that operation. The single-operation comparison also failed
its packet learning threshold on this seed.

| Seed | Model | Training | Elapsed | Save | Transport and verification |
|---:|---|---:|---:|---:|---:|
|7612|Packet|270.23|1,163.29|2.91|35|
|7612|Sequence|210.23|1,116.80|2.98|34|
|7613|Packet|269.62|1,163.57|3.08|36|
|7613|Sequence|213.04|1,120.11|3.01|33|
|7614|Packet|290.44|1,185.28|3.19|35|
|7614|Sequence|216.44|1,125.45|3.26|35|

All six passed the software controls, and every archive checksum
matched. These times are seconds. The original 12 records matched
the prefix of the new audit byte for byte.

```sh
D=docs/residual/reader-transfer/paired
cat "$D/BA2.jsonl" "$D/BA-rotation4.jsonl" "$D/BA-rotation6.jsonl" > "$OUT/BA6.jsonl"
python -BS -m tools.residual.reader_ordered "$OUT/BA6.jsonl" --fold BA --rounds 6
python -BS -m unittest sss_tests.test_reader_ordered
python -B -m unittest sss_integration.test_reader_ordered
```

## First 24 runs

The [last six endpoints](BA-rotation8.jsonl) complete Answer, Trace,
Both and Shift on all three seeds and both architectures. The first
18 measurements matched their frozen files byte for byte. Every
endpoint passed software checks and archive verification.

**Zero retained BA groups out of 576 on every run.** Both minus
Shift, Both minus Trace and Both minus Answer each gave zero on
each seed in both architectures. All six crossed bootstrap intervals
were [0, 0]. These intervals reflect observations at the floor.
They cannot establish equivalence. No group was gained, lost or
retained between 1,728 and 2,304 updates. Time and positions per
retained group are undefined. Training used 1,843,200 positions
per run.

No checkpoint answered all six views of even one familiar practice
group correctly. This includes the 7613 and 7614 packet readers
whose corresponding one-operation positives passed. Other
architecture and seed combinations also lacked the required
one-operation positive. The failure to acquire familiar programs
prevents isolating a generalization cost for changing program order.

| Seed | Objective | Model | Fit | Familiar | BA answer | First | Second | Joint |
|---:|---|---|---:|---:|---:|---:|---:|---:|
|7612|Shift|Packet|192|144|48|9|34|0|
|7612|Shift|Sequence|192|144|48|20|49|2|
|7613|Answer|Packet|192|144|48|19|29|0|
|7613|Answer|Sequence|192|144|48|11|27|0|
|7614|Trace|Packet|236|161|40|41|42|7|
|7614|Trace|Sequence|192|144|48|40|6|0|

Twenty of 24 readers emitted a single symbol across all 3,456
validation BA calls at the endpoint. All 24 stopped on every
original. The constant reader got 48/576 originals. The scan
got all 576 groups. Identity, first, last, fixed and reversed
controls got 41, 52, 53, 51 and 51 originals. Only reversed
completed any groups among those five (three). Blind and
shifted-table controls completed none.

In these last six runs only the 7614 Trace packet reader used
more than one symbol on BA. It used four. Its final helper located
the first row on 565/576 originals and the second on zero.
On the seven originals where both native locations were correct
it answered one correctly. It flipped on 664/1,728 relevant pairs
with three both correct. It flipped on 626/1,152 nuisance pairs
with 38 both correct. Each of the other five flipped on zero
pairs with zero and 96 both correct respectively. Variation alone
did not improve causal accuracy reliably.

Shift preserved the relation between the two hints within each
example. Of 18,432 training examples, the shifted first location
accidentally matched 773, 749 and 800 times in seed order. The
second matched 782, 767 and 776 times. Both matched 32, 28 and
32 times. The aggregate includes every interval and all stage
masses, margins, stops and paired edits.

| Seed | Model | Training | Elapsed | Save | Transport and verification |
|---:|---|---:|---:|---:|---:|
|7612|Packet|273.23|1,166.85|3.02|34|
|7612|Sequence|207.42|1,112.78|3.12|39|
|7613|Packet|278.34|1,172.14|2.75|34|
|7613|Sequence|212.04|1,118.75|3.07|36|
|7614|Packet|287.19|1,180.53|2.86|33|
|7614|Sequence|222.04|1,128.61|2.84|41|

Times in seconds. Concatenate in rotation order. The complete
file has SHA-256
`313fb34d05f15bacf1400d35884e3fb719ef6f58148ca1f7f80c86291300407e`.

```sh
D=docs/residual/reader-transfer/paired
cat "$D/BA2.jsonl" "$D/BA-rotation4.jsonl" "$D/BA-rotation6.jsonl" "$D/BA-rotation8.jsonl" > "$OUT/BA8.jsonl"
python -BS -m tools.residual.reader_ordered "$OUT/BA8.jsonl" --fold BA --rounds 8
python -BS -m unittest sss_tests.test_reader_ordered
python -B -m unittest sss_integration.test_reader_ordered
```
