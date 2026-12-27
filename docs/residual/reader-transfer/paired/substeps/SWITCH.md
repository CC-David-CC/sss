# What changes when both readers start composing?

**The reader ahead on field selection can fall behind on
composition.** For 7614, the packet reader had passed 945
fresh field conflicts and the sequence reader zero at 24,576.
After another 12,288 updates on familiar two-operation requests,
they answered 144 and 1,422 fresh originals respectively. The
direction reversed for 7612, with 1,727 packet versus 1,573
sequence answers. Neither 7613 reader exceeded 166. No reader
retained a strict group in the omitted BA order.

Continue [the six field checkpoints](SELECTION.md) from 24,576
through 36,864 total updates. Each 30,451,712-parameter reader
practiced AA, AB and BB for the first time, 12,288 batches of
eight with the same table order, Both objective, AdamW state
carried forward and FP32 stack. Within each pair, initialization
and all three example streams match. The packet measurements
are the [previous readings](COMPOSITION.md). Sequence runs
complete this comparison. The two development panels are
outside practice and repeatedly probed. No blind data enter it.

## Acquisition and omitted BA

Practice, Replay and Fresh count correct original answers
including stop. Familiar means AA, AB, BB with 2,304 practice
originals and 1,728 per validation panel. Omitted means BA
with 768 on practice tables and 576 per validation panel.
Training never used BA. Replay uses the original validation
tables. All remaining columns refer to fresh tables.

Strict requires all six views. Kept counts those also strict
at 24,576, before two-operation practice. Edits can turn
[familiar programs into BA](../BA-VIEWS.md). Row 1 and Row 2
use the top row at blocks four and six. Both counts the
intersection and Exact there counts correct stopped outputs
within that intersection. Trace uses the auxiliary head.

|Seed|Reader|Programs|Practice|Replay|Fresh|Strict|Kept|Row 1|Row 2|Both|Exact there|Trace 1|Trace 2|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|2302|1725|1727|594|0|1728|1727|1727|1727|1728|199|
|7612|packet|omitted|23|18|23|1|0|576|22|22|16|571|2|
|7612|sequence|familiar|2129|1572|1573|378|0|1727|1675|1675|1559|1726|1005|
|7612|sequence|omitted|18|24|32|0|0|554|7|7|4|550|24|
|7613|packet|familiar|285|152|164|0|0|1728|109|109|12|1728|133|
|7613|packet|omitted|68|48|48|0|0|480|0|0|0|574|0|
|7613|sequence|familiar|317|162|166|0|0|1728|155|155|16|1728|146|
|7613|sequence|omitted|67|38|47|0|0|389|1|1|0|496|0|
|7614|packet|familiar|222|148|144|0|0|1726|143|143|13|1728|143|
|7614|packet|omitted|63|42|44|0|0|0|0|0|0|57|0|
|7614|sequence|familiar|1901|1447|1422|217|0|1728|1599|1599|1416|1728|998|
|7614|sequence|omitted|10|9|12|0|0|564|0|0|0|563|0|

At 7614, the sequence reader located both rows on 1,599
familiar originals and answered 1,416 of those correctly.
On BA it located the first row on 564 originals and the
second on none. For 7613, both readers located the first
row on every familiar original, but the second on only
109 and 155. Practice scores of 285 and 317 out of 2,304
point to weak acquisition even before testing transfer.

### Matched edits

Each pair column counts two correct stopped responses. The
next counts any response change. Key, Op 1 and Op 2 should
change the answer. Order and Alt should preserve it. Keep
repeated edges and all original denominators.

|Seed|Reader|Programs|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|1726|1727|1173|1687|1173|1202|1722|6|1173|555|
|7612|packet|omitted|1|574|23|535|23|50|16|42|23|553|
|7612|sequence|familiar|1431|1704|998|1665|1005|1268|1478|200|1009|705|
|7612|sequence|omitted|2|564|28|533|19|132|10|162|27|543|
|7613|packet|familiar|16|1237|8|1113|5|1192|127|428|44|1209|
|7613|packet|omitted|3|500|4|379|1|338|33|184|14|453|
|7613|sequence|familiar|15|1467|11|1104|6|1069|75|1047|24|1440|
|7613|sequence|omitted|4|483|3|222|2|285|17|360|10|482|
|7614|packet|familiar|5|904|4|860|6|776|90|669|45|1004|
|7614|packet|omitted|4|247|0|246|4|300|26|214|17|306|
|7614|sequence|familiar|1168|1693|745|1649|776|1148|1290|306|834|810|
|7614|sequence|omitted|1|557|7|537|0|28|8|126|10|560|

On BA, sequence 7614 changed its response on 557 key
changes. Only one pair had both answers correct. For
familiar requests the same reader achieved 1,168 correct
key contrasts but changed 306 answers under reordering.

### Passes and controls

Row and Trace compare each block against both target
locations. Stop, Exact and Margin use that block's free
prediction on originals. Margin compares the correct symbol
logit to the strongest alternative. The distances are mean
Euclidean changes to the prompt state on a key change and
a reordering. Only the final output counts for acquisition.
Location and distance cannot establish use of a key.

|Seed|Reader|Programs|Block|Row 1|Row 2|Trace 1|Trace 2|Stop|Exact|Margin|Key distance|Order distance|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|2|96|143|1728|91|1728|144|-1.33|14.5|410.4|
|7612|packet|familiar|4|1728|91|1728|91|1728|92|-3.54|6278.7|451.3|
|7612|packet|familiar|6|91|1727|304|199|1728|1327|2.14|11107.9|700.5|
|7612|packet|familiar|8|16|106|315|188|1728|1727|10.51|15742.6|988.8|
|7612|packet|omitted|2|48|0|576|0|576|48|-1.24|21.9|407.7|
|7612|packet|omitted|4|576|0|571|0|576|28|-3.05|5161.8|456.1|
|7612|packet|omitted|6|36|22|171|2|576|32|-6.30|9519.0|882.3|
|7612|packet|omitted|8|45|0|176|6|576|23|-12.18|13405.4|1366.1|
|7612|sequence|familiar|2|65|82|1727|91|1728|0|-4.02|35.4|609.3|
|7612|sequence|familiar|4|1727|91|1726|91|1728|9|-3.93|2480.1|631.9|
|7612|sequence|familiar|6|90|1675|98|1005|1728|236|-2.00|3492.0|843.8|
|7612|sequence|familiar|8|140|785|93|1008|1728|1573|6.57|16927.8|4529.9|
|7612|sequence|omitted|2|22|22|566|2|576|0|-3.84|36.9|705.5|
|7612|sequence|omitted|4|554|3|550|3|576|3|-3.70|2474.6|900.9|
|7612|sequence|omitted|6|39|7|44|24|576|5|-4.64|3408.8|1271.3|
|7612|sequence|omitted|8|49|26|38|28|576|32|-9.12|15064.5|6049.9|
|7613|packet|familiar|2|9|45|1727|91|1728|144|-0.39|140.8|5800.4|
|7613|packet|familiar|4|1728|91|1728|91|1728|133|-0.26|839.7|5861.2|
|7613|packet|familiar|6|389|109|520|133|1728|148|-0.37|1735.4|5753.7|
|7613|packet|familiar|8|1236|98|537|124|1728|164|-0.58|3035.0|5780.1|
|7613|packet|omitted|2|26|9|576|0|576|48|-0.40|779.9|5752.9|
|7613|packet|omitted|4|480|6|574|0|576|47|-0.23|1246.1|5821.3|
|7613|packet|omitted|6|75|0|148|0|576|49|-0.33|2303.7|5678.6|
|7613|packet|omitted|8|522|3|285|0|576|48|-0.59|3657.7|5702.1|
|7613|sequence|familiar|2|959|87|1722|92|1728|137|-0.63|2833.7|3547.5|
|7613|sequence|familiar|4|1728|91|1728|91|1728|150|-0.50|3732.4|4336.3|
|7613|sequence|familiar|6|79|155|549|146|1728|141|-0.40|3959.7|4479.5|
|7613|sequence|familiar|8|58|59|254|164|1728|166|-0.49|6614.5|5275.6|
|7613|sequence|omitted|2|171|14|479|2|576|45|-0.56|2663.0|3462.4|
|7613|sequence|omitted|4|389|17|496|2|576|45|-0.46|3458.2|4132.5|
|7613|sequence|omitted|6|27|1|362|0|576|50|-0.43|3595.3|4272.6|
|7613|sequence|omitted|8|10|10|165|0|576|47|-0.56|6530.0|5160.1|
|7614|packet|familiar|2|0|130|1727|91|1728|144|-0.32|597.8|6542.1|
|7614|packet|familiar|4|1726|91|1728|91|1728|153|-0.30|811.3|6557.7|
|7614|packet|familiar|6|402|143|578|143|1728|147|-0.32|1191.5|6535.3|
|7614|packet|familiar|8|769|69|811|143|1728|144|-0.32|1212.0|6534.0|
|7614|packet|omitted|2|0|12|37|32|576|48|-0.31|368.7|6835.6|
|7614|packet|omitted|4|0|38|57|31|576|50|-0.29|465.3|6847.9|
|7614|packet|omitted|6|82|0|482|0|576|43|-0.27|619.0|6801.7|
|7614|packet|omitted|8|5|41|526|0|576|44|-0.27|633.2|6801.4|
|7614|sequence|familiar|2|998|99|1728|91|1728|0|-6.95|255.0|220.7|
|7614|sequence|familiar|4|1728|91|1728|91|1728|0|-5.68|5675.7|325.2|
|7614|sequence|familiar|6|98|1599|102|998|1725|235|-2.72|15151.4|2124.6|
|7614|sequence|familiar|8|170|377|96|999|1728|1422|2.86|59997.7|12257.5|
|7614|sequence|omitted|2|377|4|562|0|576|0|-6.95|270.3|230.8|
|7614|sequence|omitted|4|564|1|563|0|576|0|-5.78|5775.0|572.2|
|7614|sequence|omitted|6|42|0|48|0|575|27|-6.44|15217.4|2712.7|
|7614|sequence|omitted|8|80|7|43|0|576|12|-7.24|60313.9|15004.3|

Distinct and Mode use all six views. Other columns count
strict successes for the solver, constant, masked input,
identity, shifted table, first or last operation only, fixed
AB and reversed order.

|Seed|Reader|Programs|Distinct|Mode|Solver|Constant|Blind|ID|Shift|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|12|886|1728|0|0|0|0|0|0|0|33|
|7612|packet|omitted|12|309|576|0|0|0|0|0|0|0|11|
|7612|sequence|familiar|12|928|1728|0|0|0|0|0|0|0|33|
|7612|sequence|omitted|12|324|576|0|0|0|0|0|0|0|11|
|7613|packet|familiar|9|4263|1728|0|0|0|0|0|0|0|33|
|7613|packet|omitted|8|836|576|0|0|0|0|0|0|0|11|
|7613|sequence|familiar|12|3564|1728|0|0|0|0|0|0|0|33|
|7613|sequence|omitted|12|1151|576|0|0|0|0|0|0|0|11|
|7614|packet|familiar|6|5584|1728|0|0|0|0|0|0|0|33|
|7614|packet|omitted|6|1731|576|0|0|0|0|0|0|0|11|
|7614|sequence|familiar|12|1025|1728|0|0|0|0|0|0|0|33|
|7614|sequence|omitted|12|349|576|0|0|0|0|0|0|0|11|

Reversing the required operations passed 11 strict BA
groups. The best native result was one. This blocks any
claim of transfer at this reading. Even the weakest
readers used multiple responses, with large differences
in how often the most common one appeared.

## Single reads after the switch

Loss is the mean composition answer and stop loss over each
3,072-update interval. Other columns use the 1,152 fresh
one-read originals. Row scores block four. Strict requires
all five views. Kept, Lost and New compare with the previous
probe, starting with 24,576.

|Seed|Reader|Step|Loss|Row|Symbol|Stop|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|27648|1.304|1152|103|1152|103|0|0|1081|0|
|7612|packet|30720|1.089|1075|64|1152|64|0|0|0|0|
|7612|packet|33792|0.389|1152|99|1151|99|0|0|0|0|
|7612|packet|36864|0.089|1151|91|1152|91|0|0|0|0|
|7612|sequence|27648|1.266|1036|144|1152|144|1|1|1100|0|
|7612|sequence|30720|0.937|1127|112|1151|112|0|0|1|0|
|7612|sequence|33792|0.374|1135|82|1152|82|0|0|0|0|
|7612|sequence|36864|0.210|1144|98|1152|98|0|0|0|0|
|7613|packet|27648|1.318|1152|88|1152|88|0|0|1140|0|
|7613|packet|30720|1.251|1149|94|1152|94|0|0|0|0|
|7613|packet|33792|1.243|1146|84|1152|84|0|0|0|0|
|7613|packet|36864|1.234|1120|92|1152|92|0|0|0|0|
|7613|sequence|27648|1.246|1142|96|1152|96|0|0|0|0|
|7613|sequence|30720|1.237|1142|92|1152|92|0|0|0|0|
|7613|sequence|33792|1.227|1064|102|1152|102|0|0|0|0|
|7613|sequence|36864|1.221|1149|93|1152|93|0|0|0|0|
|7614|packet|27648|1.333|571|96|1152|96|0|0|1142|0|
|7614|packet|30720|1.261|1151|105|1152|105|0|0|0|0|
|7614|packet|33792|1.254|1148|95|1152|95|0|0|0|0|
|7614|packet|36864|1.250|1149|92|1152|92|0|0|0|0|
|7614|sequence|27648|1.275|1126|80|1152|80|0|0|433|0|
|7614|sequence|30720|1.036|1138|71|1152|71|0|0|0|0|
|7614|sequence|33792|0.749|1128|72|1152|72|0|0|0|0|
|7614|sequence|36864|0.634|1152|92|1152|92|0|0|0|0|

Sequence 7612 retained just one fresh strict group at
27,648 and lost it by 30,720. At 36,864 all six scored
zero. Block-four location stayed high at that boundary,
but the loss extended to destination and next-key prompts.
Neither supplied path success nor field selection survived.

For the same originals, Value, Destination and Next key require
the requested symbol and stop. Conflicts requires strict success
on both prompts on the 1,072 conflicts. The remaining columns
use the 576 BA requests with **external sequencing**. First
counts correct stopped next keys. Both adds a correct stopped
value on the second call. Strict requires both across six views.
Shift perturbs the generated key. Start uses the original key.
Both controls count final stopped answers.

|Seed|Reader|Step|Value|Destination|Next key|Conflicts|First|Both|Strict|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|24576|1137|590|1129|121|567|556|490|2|41|
|7612|packet|36864|91|0|0|0|0|0|0|0|0|
|7612|sequence|24576|1141|106|1142|1|567|566|542|3|38|
|7612|sequence|36864|98|0|0|0|0|0|0|0|47|
|7613|packet|24576|1150|1150|1151|1055|575|574|568|0|38|
|7613|packet|36864|92|0|0|0|0|0|0|0|52|
|7613|sequence|24576|100|107|95|0|46|3|0|44|38|
|7613|sequence|36864|93|0|0|0|0|0|0|0|41|
|7614|packet|24576|1149|1122|1145|945|574|572|556|0|38|
|7614|packet|36864|92|0|0|0|0|0|0|0|44|
|7614|sequence|24576|933|97|939|0|470|379|96|20|41|
|7614|sequence|36864|92|0|0|0|0|0|0|0|54|

## Timing and replication

All times are seconds. Training excludes probes and all restart
and archive work. Cumulative sums elapsed and archive across
three blocks. Reported intervals exclude waits for capacity
and CPU checks outside the runner. All runs add 9,830,400
positions in this block.

|Seed|Reader|Setup|Restore|Replay|Split|Train|Probes|Save|Elapsed|Archive|Cumulative|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|2.15|3.83|50.15|7.91|232.66|61.64|10.19|368.62|15.23|1248.89|
|7612|sequence|2.16|4.26|50.43|5.54|162.15|58.63|10.40|293.65|16.32|949.00|
|7613|packet|2.15|3.88|49.84|8.02|231.55|61.52|10.03|367.12|16.43|1232.21|
|7613|sequence|2.14|3.87|50.31|5.56|161.88|58.45|10.08|292.37|15.42|936.25|
|7614|packet|2.17|3.84|50.12|8.26|230.85|61.62|5.51|362.44|10.42|1138.50|
|7614|sequence|2.18|3.87|50.39|5.54|163.27|58.59|4.30|288.23|10.22|940.01|

Sequence training took 161.88–163.27 seconds per reader
and packet training 230.85–232.66. No previously retained
BA gains can be credited to either architecture. The first
7614 sequence preflight for this block ended before model
execution because available memory was below the startup
reserve. It is excluded from the clocks. The next attempt
passed the same guards. Earlier field interruptions are
included in the [field report](SELECTION.md).

This is an intermediate reading. Neither the 49,152 comparison
nor the direct and interleaved controls can be inferred here.
The [diagnostic triggers](../../SUBSTEPS-STALLS.md) need two
composition readings. No stopping decisions depend on this one.

Follow the [registered schedule](../../SUBSTEPS.md), the
[generator](../../../../../sss/suites/ascii_school/reader_substeps.py)
and [independent oracle](../../../../../sss/suites/ascii_school/reader_compose.py).
The [runner](../../../../../sss_integration/reader_substeps_compare.py)
and [aggregate verifier](../../../../../tools/residual/reader_substeps_compare.py)
use revisions `9b093bd` and `44b28aa` respectively. The [paired report](../../../../../tools/residual/reader_substeps_switch.py)
checks predecessor digests and paired order before tabulation.

Sequence aggregates for [7612](compare-7612-sequence-staged-36864.json),
[7613](compare-7613-sequence-staged-36864.json) and
[7614](compare-7614-sequence-staged-36864.json).

```sh
python -BS -m tools.residual.reader_substeps_switch
python -BS -m unittest sss_tests.test_reader_substep_switch
```
