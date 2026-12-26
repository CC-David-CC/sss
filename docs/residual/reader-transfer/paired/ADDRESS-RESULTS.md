# Teaching a reader to locate evidence worked on two of three starts

The packet model with native row supervision retained **0, 1,088
and 1,102 of 1,152 complete development groups** on seeds 7612,
7613 and 7614. All three shifted controls, three packet baselines
and all 21 sequence runs retained zero. Two starts passed 90%.
The requirement was all three. The primary comparison failed and
these data do not support an architectural ranking.

![Validation location, practice answers, complete validation groups and retention versus time for every packet row seed](address.svg)

[Preregistered test](../ADDRESS.md) · [All 30 runs and archive costs](ADDRESS.md) ·
[Practice and panel generator](../../../../sss/suites/ascii_school/reader_address.py) ·
[Oracle](../../../../sss/suites/ascii_school/reader_compose.py) ·
[Training](../../../../sss_integration/reader_address.py) ·
[Replay and contrast tests](../../../../sss_tests/test_reader_address_report.py) ·
[Independent decoder checks](DECODING.md) ·
[Next test of practice order and initialization](../FACTORS.md)

## The failed reader found the requested row early

Each group requires the original, changed key, changed operation,
another row order and an alternative path, with a generated stop
on every view. At 288 updates the least accurate localizer scored
1,138/1,152. The reader that found **all** the rows at that reading
went on to learn the fewest answers. At 2,304 updates its true
answer margin was negative at all four stages. Its low practice fit
precludes attributing the failure solely to generalization.

| Update | 7612 fit / strict | 7613 fit / strict | 7614 fit / strict |
|---:|---:|---:|---:|
|0|0 / 0|0 / 0|0 / 0|
|96|128 / 0|128 / 0|130 / 0|
|288|125 / 0|128 / 0|133 / 0|
|576|128 / 0|1,004 / 237|357 / 4|
|1,152|128 / 0|1,273 / 522|1,376 / 774|
|1,728|201 / 0|1,534 / 1,126|1,529 / 1,135|
|2,304|258 / 1|1,525 / 1,113|1,532 / 1,119|

Fit counts original practice answers out of 1,536. Strict counts
complete validation groups out of 1,152. Seeds 7613 and 7614 first
exceeded 90% strict at 1,728 (591 and 620 seconds respectively)
and both regressed by the next reading.
Earlier turnover was substantial. Between 576 and 1,152, seed
7613 lost 117 of its 237 successes while gaining 402. The following
table compares 1,728 to 2,304. Edit
columns give both-correct / flips at the end, each out of 2,304.
Margins average the true symbol logit minus the strongest competitor
on originals after blocks two, four, six and eight.

| Seed | Retained | Lost | Gained | Key and operation | Order and alternate | Margins |
|---:|---:|---:|---:|---:|---:|---|
|7612|0|0|1|36 / 1,263|368 / 58|−0.28, −0.41, −0.42, −0.43|
|7613|1,088|38|25|2,272 / 2,303|2,273 / 28|−2.32, −0.36, 2.04, 8.79|
|7614|1,102|33|17|2,276 / 2,302|2,278 / 26|−2.45, 0.04, 2.85, 9.79|

## What the control grid rules out

The signed advantage in retention over shifted supervision was
2,190/3,456, with a descriptive paired 95% interval of [0, 3,333]
groups from 2,000 crossed draws of seeds and tables. Contrasts
against packet baseline and sequence row give the same counts.
Every other registered contrast is zero [0, 0]. All solver and
negative control gates passed. Three seeds cannot tightly estimate
the frequency of unsuccessful starts. Every arm used identical
tables and initialization within seed. Both the initialization and
order change between seeds.

Each cell below counts correct validation locations at block four
and correct free original answers at the final block, each out of
1,152. All arms had the auxiliary practice teacher. Baseline had
no native-attention hint. Shifted supervision rotated labels within
the practice batch. Sequence field targets supervise a single token
but location here still measures total attention on the row.

| Model and hint | 7612 location / answers | 7613 | 7614 |
|---|---:|---:|---:|
|Packet baseline|399 / 87|75 / 92|183 / 97|
|Packet row|1,148 / 190|1,152 / 1,144|1,152 / 1,145|
|Packet shifted row|575 / 93|2 / 95|121 / 91|
|Sequence baseline|65 / 96|9 / 96|38 / 96|
|Sequence row|309 / 96|994 / 99|1,152 / 93|
|Sequence shifted row|71 / 96|44 / 96|102 / 96|
|Sequence payload|839 / 95|220 / 96|723 / 94|
|Sequence shifted payload|7 / 84|45 / 96|1 / 96|
|Sequence relation|415 / 96|1,152 / 101|1,152 / 90|
|Sequence shifted relation|40 / 100|49 / 96|37 / 97|

The sequence reader with payload supervision improved row location
over shifted supervision on all three seeds. It learned at most
130/1,536 original practice answers. The three sequence baselines
all returned a single response throughout the final validation panel.
The distinction between learning a location and using it remains
important even among models with the same attention structure.
These changed seeds and new tables address the earlier
[7611 result](CREDIT.md) but the endpoints are development results.
The [omitted program test](../COMPOSITION-CREDIT.md) must evaluate
each learned prerequisite separately.

## Compute and reproducibility

Each of the 30 runs used 30,451,712 weights from scratch, FP32,
PyTorch 2.7.1+cu118, batch eight, 1,843,200 input positions and
full credit. Summing over arms gives 7,224.12 seconds of updates and
20,976.75 seconds including setup, probes and local serialization.
These sums count concurrent work separately. With that latter
denominator the second and third packet row arms retained 1.50 and
1.44 groups per second. The first retained zero. Time per retained
group is undefined at zero. External transfer and the separate
decoder fits are extra. For the schedule, exact settings, source
revision and receipts see the [rotations](ADDRESS.md).

Use the concatenated file in [rotation ten](ADDRESS.md#tenth-rotation).
The [chart renderer](../../../../tools/residual/reader_address_chart.py)
requires a complete audit and passing controls.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_address "$OUT/address10.jsonl" --rounds 10
python -BS -m tools.residual.reader_address_chart "$D/address.svg" "$OUT/address10.jsonl" --check
```
