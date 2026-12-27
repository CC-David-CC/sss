# Sequence readers at 36,864 updates with direct practice

**All three direct sequence readers improved on practice
originals since 24,576. Fewer of their correct fresh answers
survived reordering than at 12,288.** Across all three readings
none passed a strict familiar or BA group on either development
panel. Each reader met the persistent acquisition stall rule.

This is an intermediate reading of the [locked schedules](../../SUBSTEPS.md).
Each 30,451,712-parameter reader saw 294,912 requests in batches of
eight, including repetitions. Each pair started from identical
weights and shared the same ordered batches for each task up
to the shorter exposure. The staged reader had 12,288 updates
on each of value, field and composition. The direct reader spent all
36,864 updates on composition.
This matches total positions. The test of order at equal exposure
still requires the staged and interleaved endpoints at 49,152.

## Practice and fresh answers in both readers

![Correct answers kept or lost after reordering](order-direct-36864.svg)

Between the first and third readings, sequence 7612 went
from 142 fresh familiar answers correct on both orders to
42. Seed 7613 went from 134 to 121 and 7614 from 113 to 35.
The matched packet counts at this reading were 144, 61 and
65. The unchanged 144 for packet 7612 came with zero correct
key pairs. We cannot infer that it used the table.

Reordering cost direct sequence 7612, 7613 and 7614
respectively 621, 246 and 668 correct familiar answers on
practice tables. For 7614 that left just 121 of its 789
original successes. The losses exceed its 374-answer gain
on the original order since 24,576.

The [packet comparison](DIRECT-PACKET-36864.md) uses the same
seeds and batches. Rebuild the [figure](../../../../../tools/residual/reader_substeps_order_chart.py)
with `python -BS -m tools.residual.reader_substeps_order_chart direct`.

## Did the direct readers acquire familiar programs?

Since [24,576 updates](FIT-SEQUENCE.md), seed 7612 rose from
335 to 827 correct familiar practice originals. Fresh originals
rose from 147 to 153. Seed 7613 gained 147 practice and 34
fresh answers. Seed 7614 gained 374 practice answers and lost
18 fresh ones. None had fit half the familiar practice set,
so this comparison cannot test generalization after fit.

Readings 1, 2 and 3 are 12,288, 24,576 and 36,864 total updates.
Practice and Fresh give correct familiar originals out of 2,304
and 1,728. They require the answer and stop. The [stall and acquisition
rules](../../SUBSTEPS-STALLS.md#when-to-investigate) require two consecutive
readings at fixed composition intervals.
The last two columns require 90% strict retention across readings
2 and 3 on both development panels, separately for familiar
programs and the omitted combination BA.

|Seed|Practice 1|Fresh 1|Practice 2|Fresh 2|Practice 3|Fresh 3|Stall 1–2|Acquired 1–2|Stall 2–3|Acquired 2–3|Familiar gate|BA gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|383|219|335|147|827|153|True|False|True|False|False|False|
|7613|218|143|328|179|475|213|True|False|True|False|False|False|
|7614|309|173|415|188|789|170|True|False|True|False|False|False|

## What survived across readings?

For each panel, First, Middle and Final give strict group counts
at the three readings. Strict requires all [six views](../BA-VIEWS.md).
Lost and New compare readings 2 and 3. The sustained range counts
groups that failed at reading 1 and passed at both later readings.
We can bound that count without reconstructing any private masks.
Among M middle successes, let L also pass the first reading and R
also pass the third. At least max(0, R − L) and at most min(R, M − L)
of the R groups can have failed the first reading. This descriptive
measure leaves the registered endpoint unchanged.

|Seed|Panel|Family|First|Middle|Final|Kept 1–2|Kept 2–3|Lost|New|Sustained min|Max|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|0|0|0|0|0|0|0|0|0|
|7612|validation|omitted|0|0|0|0|0|0|0|0|0|
|7612|fresh|familiar|0|0|0|0|0|0|0|0|0|
|7612|fresh|omitted|0|0|0|0|0|0|0|0|0|
|7613|validation|familiar|0|0|0|0|0|0|0|0|0|
|7613|validation|omitted|0|0|0|0|0|0|0|0|0|
|7613|fresh|familiar|0|0|0|0|0|0|0|0|0|
|7613|fresh|omitted|0|0|0|0|0|0|0|0|0|
|7614|validation|familiar|0|0|0|0|0|0|0|0|0|
|7614|validation|omitted|0|0|0|0|0|0|0|0|0|
|7614|fresh|familiar|0|0|0|0|0|0|0|0|0|
|7614|fresh|omitted|0|0|0|0|0|0|0|0|0|

## Location and use

Direct 7613 located the first row on 1,720 fresh familiar
originals and both rows on 154. Only 22 of those 154 led to
the right stopped answer. On BA the same reader found 568
of 576 first rows but only one second row. Direct 7614 found
just 30 BA first rows and got both rows right once.

At the same total updates staged 7612 and 7614 answered
1,573 and 1,422 fresh familiar originals, while staged 7613
answered 166 against 213 direct. All six readers produced
a stop on every fresh original. None passed a strict BA
group or a strict isolated value, field or supplied BA path
test at this reading.

The next table compares familiar practice and fresh originals on
the direct schedule. Row 1 and Row 2 count top native locations
at blocks four and six. Both requires both correct. Exact there and
Exact elsewhere partition correct stopped answers. This association
does not establish how the model used the located rows.

|Seed|Step|Panel|N|Exact|Percent|Row 1|Row 2|Both|Exact there|Exact elsewhere|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|24576|practice|2304|335|14.54|2294|345|343|75|260|
|7612|24576|fresh|1728|147|8.51|1724|158|157|26|121|
|7612|36864|practice|2304|827|35.89|2264|467|462|222|605|
|7612|36864|fresh|1728|153|8.85|1690|160|157|23|130|
|7613|24576|practice|2304|328|14.24|2295|249|248|46|282|
|7613|24576|fresh|1728|179|10.36|1701|127|123|13|166|
|7613|36864|practice|2304|475|20.62|2297|337|335|90|385|
|7613|36864|fresh|1728|213|12.33|1720|156|154|22|191|
|7614|24576|practice|2304|415|18.01|2189|303|291|71|344|
|7614|24576|fresh|1728|188|10.88|1636|154|147|17|171|
|7614|36864|practice|2304|789|34.24|2074|427|392|175|614|
|7614|36864|fresh|1728|170|9.84|1537|136|124|22|148|

### Staging at equal total work

The next tables include both schedules. Practice also probes 768 BA
originals on training tables, excluded from every update. Replay uses
the original validation panel. Fresh uses 48 additional development
tables. Both panels have 1,728 familiar and 576 BA groups. From Strict
onward the columns use fresh groups. Kept, Lost and Gained refer to
24,576. Margin compares the correct symbol logit to its best rival.
Differences are staged minus direct.

|Seed|Schedule|Family|Practice|Replay|Fresh|Strict|Kept|Lost|Gained|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|2129|1572|1573|378|0|0|378|1727|1675|1675|1559|1728|6.57|
|7612|staged|omitted|18|24|32|0|0|0|0|554|7|7|4|576|-9.12|
|7612|direct|familiar|827|188|153|0|0|0|0|1690|160|157|23|1728|-1.68|
|7612|direct|omitted|59|52|50|0|0|0|0|50|0|0|0|576|-1.57|
|7613|staged|familiar|317|162|166|0|0|0|0|1728|155|155|16|1728|-0.49|
|7613|staged|omitted|67|38|47|0|0|0|0|389|1|1|0|576|-0.56|
|7613|direct|familiar|475|190|213|0|0|0|0|1720|156|154|22|1728|-0.77|
|7613|direct|omitted|46|36|56|0|0|0|0|568|1|1|1|576|-0.89|
|7614|staged|familiar|1901|1447|1422|217|0|0|217|1728|1599|1599|1416|1728|2.86|
|7614|staged|omitted|10|9|12|0|0|0|0|564|0|0|0|576|-7.24|
|7614|direct|familiar|789|163|170|0|0|0|0|1537|136|124|22|1728|-1.42|
|7614|direct|omitted|42|47|45|0|0|0|0|30|34|1|0|576|-1.47|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|1384|373|0|
|7612|validation|omitted|-28|0|0|
|7612|fresh|familiar|1420|378|0|
|7612|fresh|omitted|-18|0|0|
|7613|validation|familiar|-28|0|0|
|7613|validation|omitted|2|0|0|
|7613|fresh|familiar|-47|0|0|
|7613|fresh|omitted|-9|0|0|
|7614|validation|familiar|1284|245|0|
|7614|validation|omitted|-38|0|0|
|7614|fresh|familiar|1252|217|0|
|7614|fresh|omitted|-33|0|0|

## Which changes mattered?

Direct 7612 changed 1,614 of 1,728 responses when the key
changed on fresh familiar questions. Only 15 pairs had two
correct responses. Staged 7612 had 1,431 correct pairs.
On BA that contrast fell to three correct pairs for direct
and two for staged. Both had more than 500 flips.

Reordering all four programs on fresh tables increased
direct 7614’s correct total by eight. It gained 180 and
lost 172. Only 43 original successes stayed correct.
On the validation panel staged 7614’s total of 1,456
was unchanged but 126 successes were lost and replaced.

Key and operation edits change the answer. Order and an alternative
path preserve it. Count both correct and all response flips separately.
Distinct and Mode cover all six views. The control table gives
direct correct first symbols on originals, bounded when stop
fails, then strict solver and shortcut counts. Reverse swaps the
requested operations.

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|1431|1704|998|1665|1005|1268|1478|200|1009|705|12|928|
|7612|staged|omitted|2|564|28|533|19|132|10|162|27|543|12|324|
|7612|direct|familiar|15|1614|13|1396|8|1396|42|1337|11|1597|12|1387|
|7612|direct|omitted|3|531|5|364|4|486|9|446|3|535|12|525|
|7613|staged|familiar|15|1467|11|1104|6|1069|75|1047|24|1440|12|3564|
|7613|staged|omitted|4|483|3|222|2|285|17|360|10|482|12|1151|
|7613|direct|familiar|32|1538|23|1397|13|1312|121|959|24|1580|12|1605|
|7613|direct|omitted|5|518|5|335|5|256|21|293|4|536|12|504|
|7614|staged|familiar|1168|1693|745|1649|776|1148|1290|306|834|810|12|1025|
|7614|staged|omitted|1|557|7|537|0|28|8|126|10|560|12|349|
|7614|direct|familiar|21|1557|10|1286|15|1480|35|1404|14|1558|12|1358|
|7614|direct|omitted|4|533|2|252|5|452|8|443|6|514|12|536|

|Seed|Family|Symbol|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|153|1728|0|0|0|0|0|0|0|33|
|7612|omitted|50|576|0|0|0|0|0|0|0|11|
|7613|familiar|213|1728|0|0|0|0|0|0|0|33|
|7613|omitted|56|576|0|0|0|0|0|0|0|11|
|7614|familiar|170|1728|0|0|0|0|0|0|0|33|
|7614|omitted|45|576|0|0|0|0|0|0|0|11|

### Reordering the same records

Five views permute the full set of original calls across all
four programs. Subtract five times the original successes from
the count across views to recover [reordered answers](../BA-VIEWS.md).
Both requires the same group correct before and after reordering.
Lost counts originally correct groups that failed after the edit.
Those losses can be split by family. The recovered reordered
total pools all programs, including BA. Losses under reordering
are evidence of sensitivity to position. These counts alone
cannot establish a unique cause.

|Seed|Panel|Schedule|N|Original|Reordered|Both|Lost|Gained|Lost familiar|Lost BA|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|staged|3072|2147|2154|2017|130|137|115|15|
|7612|practice|direct|3072|886|386|219|667|167|621|46|
|7613|practice|staged|3072|384|341|179|205|162|165|40|
|7613|practice|direct|3072|521|396|247|274|149|246|28|
|7614|practice|staged|3072|1911|1902|1732|179|170|172|7|
|7614|practice|direct|3072|831|338|130|701|208|668|33|
|7612|validation|staged|2304|1596|1611|1489|107|122|86|21|
|7612|validation|direct|2304|240|216|56|184|160|143|41|
|7613|validation|staged|2304|200|213|83|117|130|95|22|
|7613|validation|direct|2304|226|212|114|112|98|92|20|
|7614|validation|staged|2304|1456|1456|1330|126|126|120|6|
|7614|validation|direct|2304|210|206|41|169|165|130|39|
|7612|fresh|staged|2304|1605|1584|1488|117|96|95|22|
|7612|fresh|direct|2304|203|224|51|152|173|111|41|
|7613|fresh|staged|2304|213|233|92|121|141|91|30|
|7613|fresh|direct|2304|269|246|142|127|104|92|35|
|7614|fresh|staged|2304|1434|1425|1298|136|127|132|4|
|7614|fresh|direct|2304|215|223|43|172|180|135|37|

### Isolated questions and two calls

The three single prompts have 1,152 fresh groups each. Conflict
uses the 1,072 groups with distinct destination and next-key targets.
Supplied BA counts strict paths when a separate loop feeds the
emitted next key into a second call. Shift and Start count exact
final answers on 576 originals with an offset or the original key.
Keep this external assistance separate from native composition.

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|0|0|0|0|0|0|47|
|7612|direct|0|0|0|0|0|0|48|
|7613|staged|0|0|0|0|0|0|41|
|7613|direct|0|0|0|0|0|0|57|
|7614|staged|0|0|0|0|0|0|54|
|7614|direct|0|0|0|0|0|0|46|

## Time and evidence

Training took 498–500 seconds per direct reader and
491–494 per staged reader. No direct reader had a retained
strict group to credit against that cost.

V, F and C count updates. Run includes checks and probes. Relay
overlaps saving. For direct practice report retained fresh groups
per runner second. For the sustained range charge the sum of
runner and relay times, an upper bound on their combined duration.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|36864|12288|12288|12288|29491200|491.17|900.22|48.78|
|7612|direct|36864|0|0|36864|29491200|499.54|954.37|93.97|
|7613|staged|36864|12288|12288|12288|29491200|492.85|894.28|41.97|
|7613|direct|36864|0|0|36864|29491200|500.02|902.24|41.57|
|7614|staged|36864|12288|12288|12288|29491200|493.57|895.92|44.08|
|7614|direct|36864|0|0|36864|29491200|498.05|906.83|48.28|

|Seed|Family|Runner s|Charged s|Kept/s|Sustained min/s|Max/s|
|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|954.37|1048.35|0.00000|0.00000|0.00000|
|7612|omitted|954.37|1048.35|0.00000|0.00000|0.00000|
|7613|familiar|902.24|943.82|0.00000|0.00000|0.00000|
|7613|omitted|902.24|943.82|0.00000|0.00000|0.00000|
|7614|familiar|906.83|955.11|0.00000|0.00000|0.00000|
|7614|omitted|906.83|955.11|0.00000|0.00000|0.00000|

The third block for 7612 spent 61.924 seconds relaying
the archive. The launch connection for 7613 closed with
status 143 while training continued remotely. We waited
for the original guarded process to finish and checked
the pinned source, parent identity, four row digests and
endpoint against the archive receipt on a new connection.
The independent CPU check passed. No training was repeated.

The [runs](../../SUBSTEPS.md#rebuild-the-panels-and-compare-schedules)
use the generator and comparison runner at `9b093bd`.
[7612](compare-7612-sequence-direct-36864.json) · [7613](compare-7613-sequence-direct-36864.json) · [7614](compare-7614-sequence-direct-36864.json). All three parent, split, row and
archive checks passed. No protected evaluation. Reproduce with
the [reducer](../../../../../tools/residual/reader_substeps_middle.py)
and [checks](../../../../../sss_tests/test_reader_substep_middle.py).

```sh
python -BS -m tools.residual.reader_substeps_middle sequence direct
python -BS -m unittest sss_tests.test_reader_substep_middle
```
