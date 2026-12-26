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
