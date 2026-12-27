# What did prior practice buy in the first 12,288 composition updates?

**The large familiar gain came from one of three packet readers.**
After the same 12,288 two-read updates, prior single-read and field
practice changed fresh familiar correct answers by **+1,583, +1 and
−7** out of 1,728. For the omitted BA order the changes were
**−25, −2 and −2** out of 576. Only 7612 showed a large gain on
familiar requests. Its direct baseline had collapsed to a constant.

This is an interim comparison of existing measurements. The
[original protocol](../../SUBSTEPS.md) keeps all readers through
49,152. The final equal-budget comparisons with direct and
interleaved practice remain pending. No schedule or stopping
decision depends on this table.

## Same number of total updates

Both schedules start from the same 30,451,712 weights within seed.
At 12,288 updates the staged reader has practiced only single
reads. The direct reader has practiced only two-operation
requests. Each has processed 9,830,400 input positions. Neither
schedule passed any strict native two-read group on either
development panel. An initial advantage on one isolated skill
does not guarantee subsequent transfer.

Differences below subtract direct from staged. Validation reuses
the original development tables. Fresh has a separate set of 48
tables, also probed repeatedly. Familiar pools AA, AB and BB.
Omitted uses BA, which was excluded from all practice. Exact
counts stopped originals. Strict requires all six views.
Dashes mean no comparable retention measurement.

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|18|0|—|
|7612|validation|omitted|3|0|—|
|7612|fresh|familiar|-19|0|—|
|7612|fresh|omitted|5|0|—|
|7613|validation|familiar|-25|0|—|
|7613|validation|omitted|11|0|—|
|7613|fresh|familiar|-34|0|—|
|7613|fresh|omitted|3|0|—|
|7614|validation|familiar|13|0|—|
|7614|validation|omitted|0|0|—|
|7614|fresh|familiar|-22|0|—|
|7614|fresh|omitted|7|0|—|

Value, Destination and Next key count strict groups on 1,152
fresh requests, each with five views. Conflict requires both field
answers across all views on 1,072 conflicting requests. Supplied
BA requires a stopped intermediate key from prompt 30 and a
correct second answer across all views. Shift and Start count
final answers on 576 originals after perturbing the emitted
key or substituting the starting key. No reader had practiced
prompt 30 at this point.

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|1108|0|0|0|0|0|36|
|7612|direct|0|0|0|0|0|0|48|
|7613|staged|1152|0|0|0|0|0|38|
|7613|direct|0|0|0|0|0|0|52|
|7614|staged|1152|0|0|0|0|0|38|
|7614|direct|0|0|0|0|0|0|45|

## Same number of two-operation updates

Match the exact sequence of 12,288 C minibatches including
the partial epoch and order within each batch. Staged readers
first practiced 12,288 single-read (V) and 12,288 field (F)
updates. This gives them three times as many total positions.
Prior training changes the weights, optimizer history and cost.
The comparison cannot isolate practice order.

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|1581|589|—|
|7612|validation|omitted|-30|1|—|
|7612|fresh|familiar|1583|594|—|
|7612|fresh|omitted|-25|1|—|
|7613|validation|familiar|-30|0|—|
|7613|validation|omitted|7|0|—|
|7613|fresh|familiar|1|0|—|
|7613|fresh|omitted|-2|0|—|
|7614|validation|familiar|3|0|—|
|7614|validation|omitted|-10|0|—|
|7614|fresh|familiar|-7|0|—|
|7614|fresh|omitted|-2|0|—|

Practice, Replay and Fresh count correct original answers including
stop. The practice tables supply 2,304 familiar and 768 omitted
requests. All remaining columns use fresh tables. Kept, Lost and
Gained compare strict groups with the preceding full assessment
within a schedule. The direct readers have no earlier native
assessment. Row 1 and Row 2 use the top locations at blocks
four and six. Exact there counts correct answers with both
locations correct. Margin measures the true symbol logit against
the strongest alternative.

|Seed|Schedule|Family|Practice|Replay|Fresh|Strict|Kept|Lost|Gained|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|2302|1725|1727|594|0|0|594|1728|1727|1727|1727|1728|10.51|
|7612|staged|omitted|23|18|23|1|0|0|1|576|22|22|16|576|-12.18|
|7612|direct|familiar|192|144|144|0|—|—|—|1728|122|122|12|1728|-0.09|
|7612|direct|omitted|64|48|48|0|—|—|—|460|47|36|4|576|-0.09|
|7613|staged|familiar|285|152|164|0|0|0|0|1728|109|109|12|1728|-0.58|
|7613|staged|omitted|68|48|48|0|0|0|0|480|0|0|0|576|-0.59|
|7613|direct|familiar|299|182|163|0|—|—|—|1726|133|132|9|1728|-0.44|
|7613|direct|omitted|70|41|50|0|—|—|—|146|0|0|0|576|-0.84|
|7614|staged|familiar|222|148|144|0|0|0|0|1726|143|143|13|1728|-0.32|
|7614|staged|omitted|63|42|44|0|0|0|0|0|0|0|0|576|-0.27|
|7614|direct|familiar|213|145|151|0|—|—|—|1728|138|138|16|1728|-0.15|
|7614|direct|omitted|65|52|46|0|—|—|—|540|0|0|0|576|-0.14|

## Did the reader use the changed evidence?

The first staged reader got both answers right on 1,726 familiar
key edits but only one omitted key edit. On BA its symbol or
stop changed 574 times. The large change count together with
one correct pair shows why a flip alone is insufficient. Its
direct counterpart gave one response across all 10,368 familiar
views. Reordering never changed that answer.

Key and operation edits require a different answer. Order and
alternative paths preserve it. Each edit column requires two
correct stopped answers. Flips count any response change.
Distinct and Mode count different responses and the most
frequent response across all six views. The [edit census](../BA-VIEWS.md)
explains why some familiar groups contain omitted edits.

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|1726|1727|1173|1687|1173|1202|1722|6|1173|555|12|886|
|7612|staged|omitted|1|574|23|535|23|50|16|42|23|553|12|309|
|7612|direct|familiar|0|0|0|0|0|0|144|0|144|0|1|10368|
|7612|direct|omitted|0|0|0|0|0|0|48|0|48|0|1|3456|
|7613|staged|familiar|16|1237|8|1113|5|1192|127|428|44|1209|9|4263|
|7613|staged|omitted|3|500|4|379|1|338|33|184|14|453|8|836|
|7613|direct|familiar|9|1395|11|1425|14|1406|102|683|24|1502|11|2903|
|7613|direct|omitted|1|358|3|389|2|382|34|153|12|494|11|1227|
|7614|staged|familiar|5|904|4|860|6|776|90|669|45|1004|6|5584|
|7614|staged|omitted|4|247|0|246|4|300|26|214|17|306|6|1731|
|7614|direct|familiar|8|682|12|822|4|933|133|190|73|955|4|7052|
|7614|direct|omitted|0|278|2|184|2|323|42|82|23|317|4|2040|

## Compute and limits

Train sums measured update time. Run includes setup, restarts,
updates, probes and saving. Relay includes archive transfer and
readback and can overlap the save. Do not add those columns.
Two direct readers ran concurrently, so use the [wave timings](DIRECT-TIMING.md)
for verified examples per wall second. This snapshot cannot
establish a sustained rise, an efficiency gain or an advantage
for either architecture.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|36864|12288|12288|12288|29491200|684.82|1156.42|92.48|
|7612|direct|12288|0|0|12288|9830400|239.50|392.40|16.63|
|7613|staged|36864|12288|12288|12288|29491200|682.13|1145.34|86.87|
|7613|direct|12288|0|0|12288|9830400|259.18|531.18|17.12|
|7614|staged|36864|12288|12288|12288|29491200|685.20|1100.23|38.27|
|7614|direct|12288|0|0|12288|9830400|260.19|547.74|32.26|

## Reproduce

The [single-read results](PAIR.md), [field results](SELECTION.md),
[first composition results](SWITCH.md) and [direct results](DIRECT-TIMING.md)
link the original aggregate histories, controls and commands.
Use the [generator](../../../../../sss/suites/ascii_school/reader_substeps.py)
and [oracle](../../../../../sss/suites/ascii_school/reader_compose.py)
from the [registered procedure](../../SUBSTEPS.md#internal-composition-and-order-controls).
The [comparison](../../../../../tools/residual/reader_substeps_curricula.py)
requires all three seeds, verifies the checkpoint chains and
checks paired initialization, order and exposure. The final
argument is the cumulative staged step. No blind data were used.

```sh
python -BS -m tools.residual.reader_substeps_curricula packet direct 12288
python -BS -m tools.residual.reader_substeps_curricula packet direct 36864 --match composition
python -BS -m unittest sss_tests.test_reader_substep_curricula
```
