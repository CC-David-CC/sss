# Borrowing the first read helped one seed finish BA

**Five of 18 checkpoints passed the registered comparison. All five
belonged to seed 7613.** Its fixed and varying layouts passed at both
readings. The original layout passed only at 196,608. Neither other
seed passed on any layout. No layout met the all-seed rule.

The [training comparison](ROW-245760.md) found that changing layouts
helped familiar reads. It left a puzzle on unfamiliar BA instructions.
For varying 7613 at 245,760, the first row ranked correctly on every
fresh BB request and on zero BA requests. Could the reader finish BA
if its first read were the one it made on BB?

## What changed in the frozen reader?

On a BA request, **Repeat** borrows the attention weights that the
same reader produces on BB for the same table and starting key. It
applies those weights to BA's own record values at block four.
**Self** keeps the original read. **Shift** borrows BB's weights
from the next starting key. These conditions leave the second
read free. They use no answer labels. The recipient still has to
use the information and produce an answer with a stop. The
[standalone caller](ROW-LINK-245760.md) tests a different skill,
returning a symbol explicitly so another call can use it.

We replayed every frozen 30,451,712-parameter packet checkpoint
in the [registered order](../../SUBSTEPS-ROUTE-EXCHANGE.md). Each
history trained on AA, AB and BB only during composition practice.
Validation and fresh each contain 48 development tables with 12
starts each. Both panels have been examined repeatedly. These
comparisons cannot establish performance on untouched data.

## Does Repeat beat both controls?

Cells give **stopped originals / correct original and reorder pairs**,
each out of 576. A pass requires Repeat to beat both controls on
both counts in both panels. The final column applies that rule.

|Updates|Seed|Layout|Fresh Self|Repeat|Shift|Validation Self|Repeat|Shift|Pass|
|---:|---:|---|---:|---:|---:|---:|---:|---:|---|
|196608|7612|Original|68/17|70/17|36/14|66/21|72/23|38/18|No|
|196608|7612|Fixed|46/9|48/10|40/20|54/22|56/23|48/19|No|
|196608|7612|Varying|3/3|3/3|46/32|4/2|4/2|47/42|No|
|196608|7613|Original|47/5|58/14|48/9|39/6|40/11|39/7|Yes|
|196608|7613|Fixed|58/27|183/105|48/13|57/21|204/102|40/16|Yes|
|196608|7613|Varying|30/28|221/207|34/29|32/23|242/230|33/25|Yes|
|196608|7614|Original|6/0|3/1|36/26|8/1|5/1|53/39|No|
|196608|7614|Fixed|12/2|7/2|39/21|7/2|4/1|50/38|No|
|196608|7614|Varying|19/16|18/15|41/31|29/22|26/20|52/38|No|
|245760|7612|Original|18/3|18/3|34/18|22/3|23/2|55/27|No|
|245760|7612|Fixed|42/6|42/6|36/17|39/12|39/12|40/20|No|
|245760|7612|Varying|2/1|2/1|40/36|3/2|3/2|45/31|No|
|245760|7613|Original|65/8|69/16|53/11|43/9|42/7|41/6|No|
|245760|7613|Fixed|166/72|249/158|53/18|152/70|250/169|44/11|Yes|
|245760|7613|Varying|16/13|402/381|20/14|16/14|423/404|20/18|Yes|
|245760|7614|Original|13/0|9/0|41/25|13/3|11/1|52/37|No|
|245760|7614|Fixed|4/1|3/1|35/26|4/1|5/1|53/42|No|
|245760|7614|Varying|13/8|5/3|39/34|12/7|8/5|60/49|No|

Original 7613 at 245,760 improved on fresh but regressed on validation
from 43 to 42 stopped originals and from nine to seven reorder pairs.
For varying 7612 at 196,608, even the shifted donor beat Repeat
46 to three on fresh originals. The location control, forcing the
correct first row versus Self and a wrong first row, passed on the
same five checkpoints. See [all decisions](route-exchange/effects.csv).

**Cost on familiar AB.** Across 36 checkpoint and panel combinations,
Repeat tied Self on both AB counts in 33. It lost one fresh reorder
pair on original 7614 at 196,608. At 245,760 on validation it gained
one reorder pair on fixed 7613 and one original and one reorder pair
on fixed 7614. Equal counts can hide different starts. The
[paired changes](route-exchange/transitions.csv) record kept,
lost and gained stopped originals and strict groups within a
checkpoint. They do not measure persistence between checkpoints.

## Where did the second lookup fail?

These fresh BA counts at 245,760 each use 576 starts. First and
Second count correct row rankings. Strict requires a stopped answer
on the original and all five edits. In the last four columns we
restrict the second read. Key permits both operations at the true
intermediate key. Swap toggles the low bit of that key. The first
three intervention columns count stopped answers to the original
question. Follow counts stopped answers matching the swapped
destination. These are diagnostics with externally supplied keys.

|Seed|Layout|Self first|Second|Strict|Repeat first|Second|Strict|Self + key|Repeat + key|Repeat + swap|Follow|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|Original|572|23|0|576|23|0|23|22|25|281|
|7612|Fixed|576|57|0|576|56|0|43|43|29|281|
|7612|Varying|576|1|0|576|1|0|2|2|37|184|
|7613|Original|361|80|0|576|109|0|106|114|67|75|
|7613|Fixed|408|263|14|576|434|53|323|337|38|148|
|7613|Varying|0|10|0|576|487|255|300|489|37|214|
|7614|Original|550|0|0|576|0|0|4|4|36|112|
|7614|Fixed|575|0|0|576|0|0|0|0|28|206|
|7614|Varying|557|0|0|576|0|0|0|0|32|152|

Repeat put the right first row on top for all nine readers. With
the second read free, varying 7612 ranked just one second row
correctly and varying 7614 ranked none. With Repeat and the true
key together, **all three varying readers ranked all 1,728 familiar
second rows correctly on each panel**. On BA the same test gave
**1, 574 and 0** correct second rows by seed on each panel. Only
two records at the correct key were eligible. For 7612 and 7614,
the reader almost always ranked the other operation higher. This
locates an error under the restriction. It cannot tell us how much
of the original failure came from operation choice.

## A closer look at varying 7613

On fresh BA at 245,760, Repeat kept 15 correct originals, lost one
and gained 387 relative to Self. It gained 387 over Shift as well.
Among the 402 Repeat successes, at least 387 + 387 − 402 = **372**
failed under both controls. At least 351 of those successes also
passed on reordering. At least 362 passed while keeping a correct
AB response on the same start. See the [intersection bounds](route-exchange/overlap.csv).

Both rows ranked correctly on 487 starts. Of these, 394 ended in
a correct answer and 93 still missed. The mean true-symbol margin
over the strongest competitor changed from −19.11 with Self to
+5.51 with Repeat. Changed-key pairs improved from one to 273.
Response flips alone barely changed, from 542 to 545.

Supplying the correct second key to Self produced 300 stopped
originals and 136 strict groups. With Repeat it produced 489
originals and 400 strict groups. Compared with Repeat alone the
combination kept 253 strict groups, lost two and gained 147. With
the swapped key it passed 37 originals and zero strict groups.
It followed the swapped destination on 214 originals. The
[program scores](route-exchange/programs.csv) include all edits,
margins, flips, routes and stops. These results show sensitivity to
the available route and key. They do not establish that the reader
can construct that route unaided, or that it can issue a usable key.

## Cost and verification

All 18 checkpoints matched native replay and the unchanged Self
control. No weights changed. The [timings](route-exchange/timing.csv)
sum to 1,537.90 seconds inside the runner, including 90.43 seconds
of restore, 401.61 of native replay and 1,043.73 of intervention
and scoring. The sum of process windows was 1,887.63 seconds,
including 349.73 outside the runner for transfer, setup and other
overhead. Summing through readback and audit gives 1,939.50
seconds, excluding gaps between jobs. The first output included
a timestamp header. The wrapper failed to parse it, and we verified
the original output without repeating inference. Its handoff time
includes that delay. These are offline census costs. Each condition
adds 4,608 requests per panel with two forward passes per request.
The training clocks remain unchanged.

Follow the [checkpoint and generator instructions](../../SUBSTEPS-ROW-REPLAY.md)
and the [exchange replay](../../SUBSTEPS-ROUTE-REPLAY.md). The
[adapter](../../../../../sss_integration/reader_route_exchange.py)
at `402055c` uses deterministic FP32 and batches of 32. The
[table checker](../../../../../tools/residual/reader_route_tables.py)
at `4c81162` verifies the 18 [aggregate reports](route-exchange/)
and five tables. Use `--write` only to generate new tables in a
directory with the aggregate inputs and no existing tables.

```sh
OUT=docs/residual/reader-transfer/paired/substeps/route-exchange
python -BS -m unittest sss_tests.test_reader_route_tables
python -BS -m tools.residual.reader_route_tables "$OUT" 245760
```
