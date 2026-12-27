# Packet readers at 36,864 updates with direct practice

**Two readers improved on practice tables. Reordering alone
broke 726 of 1,013 correct familiar answers for 7613 and 396
of 600 for 7614.** None of the three direct readers passed a
strict familiar or BA group on either development panel.
All three still met the acquisition stall rule.

This is an intermediate reading of the [locked schedules](../../SUBSTEPS.md).
Each 30,451,712-parameter reader saw 294,912 requests in batches of
eight, including repetitions. Each pair started from identical
weights and shared the same ordered batches for each task up
to the shorter exposure. The staged reader had 12,288 updates
on each of value, field and composition. The direct reader spent all
36,864 updates on composition.
This matches total positions. The test of order at equal exposure
still requires the staged and interleaved endpoints at 49,152.

## Did the direct readers acquire familiar programs?

Since [24,576 updates](FIT-PACKET.md), seed 7613 improved
from 558 to 1,013 on practice originals while falling from
193 to 181 on fresh originals. Seed 7614 gained 259 practice
answers and 18 fresh ones. Seed 7612 stayed at 192 and 144.
No reader had reached even half of the familiar practice set.
The evidence cannot establish delayed transfer after fit.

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
|7612|192|144|192|144|192|144|True|False|True|False|False|False|
|7613|299|163|558|193|1013|181|True|False|True|False|False|False|
|7614|213|151|341|153|600|171|True|False|True|False|False|False|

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

For 7613 both locations were correct on 866 practice originals
and 402 fresh originals. Correct stopped answers within those
sets numbered 435 and 55 respectively. On BA this reader found
the first row on 357 fresh originals and the second row on none.
Seed 7614 found all 576 first rows on BA, but only two second
rows and neither of those responses was right.

At equal total updates staged 7612 answered 1,727 fresh familiar
originals versus 144 under direct practice. Direct practice led
by 17 and 27 on 7613 and 7614. Staged 7612 passed just one BA
group, below the reversed control at 11. None of the six
retained a BA group.

The next table compares familiar practice and fresh originals on
the direct schedule. Row 1 and Row 2 count top native locations
at blocks four and six. Both requires both correct. Exact there and
Exact elsewhere partition correct stopped answers. This association
does not establish how the model used the located rows.

|Seed|Step|Panel|N|Exact|Percent|Row 1|Row 2|Both|Exact there|Exact elsewhere|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|24576|practice|2304|192|8.33|2304|343|343|39|153|
|7612|24576|fresh|1728|144|8.33|1728|140|140|16|128|
|7612|36864|practice|2304|192|8.33|2304|434|434|45|147|
|7612|36864|fresh|1728|144|8.33|1727|137|137|15|129|
|7613|24576|practice|2304|558|24.22|2301|359|359|98|460|
|7613|24576|fresh|1728|193|11.17|1727|185|185|25|168|
|7613|36864|practice|2304|1013|43.97|2294|868|866|435|578|
|7613|36864|fresh|1728|181|10.47|1719|405|402|55|126|
|7614|24576|practice|2304|341|14.80|2301|279|279|43|298|
|7614|24576|fresh|1728|153|8.85|1725|156|156|12|141|
|7614|36864|practice|2304|600|26.04|2304|336|336|102|498|
|7614|36864|fresh|1728|171|9.90|1728|160|160|29|142|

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
|7612|staged|familiar|2302|1725|1727|594|0|0|594|1728|1727|1727|1727|1728|10.51|
|7612|staged|omitted|23|18|23|1|0|0|1|576|22|22|16|576|-12.18|
|7612|direct|familiar|192|144|144|0|0|0|0|1727|137|137|15|1728|-0.07|
|7612|direct|omitted|63|47|48|0|0|0|0|267|35|13|1|575|-0.07|
|7613|staged|familiar|285|152|164|0|0|0|0|1728|109|109|12|1728|-0.58|
|7613|staged|omitted|68|48|48|0|0|0|0|480|0|0|0|576|-0.59|
|7613|direct|familiar|1013|166|181|0|0|0|0|1719|405|402|55|1727|-1.88|
|7613|direct|omitted|55|47|55|0|0|0|0|357|0|0|0|574|-3.07|
|7614|staged|familiar|222|148|144|0|0|0|0|1726|143|143|13|1728|-0.32|
|7614|staged|omitted|63|42|44|0|0|0|0|0|0|0|0|576|-0.27|
|7614|direct|familiar|600|174|171|0|0|0|0|1728|160|160|29|1724|-1.07|
|7614|direct|omitted|63|65|58|0|0|0|0|576|2|2|0|573|-1.30|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|1581|589|0|
|7612|validation|omitted|-29|1|0|
|7612|fresh|familiar|1583|594|0|
|7612|fresh|omitted|-25|1|0|
|7613|validation|familiar|-14|0|0|
|7613|validation|omitted|1|0|0|
|7613|fresh|familiar|-17|0|0|
|7613|fresh|omitted|-7|0|0|
|7614|validation|familiar|-26|0|0|
|7614|validation|omitted|-23|0|0|
|7614|fresh|familiar|-27|0|0|
|7614|fresh|omitted|-14|0|0|

## Which changes mattered?

Direct 7612 gave the same response on 10,365 of 10,368 fresh
familiar views. It never flipped on a key change. Direct 7613
flipped 1,546 times and got both answers right on 22 pairs.
Across all programs, reordering fresh tables changed its total
from 236 to 231. That five-answer decline hides 156 losses
and 151 gains. For staged 7612 only five of its 1,727 correct
fresh familiar answers failed the reordering test.

All six readers also scored zero strict on the isolated value,
destination, next key, conflict and supplied BA path measures.
The direct schedule had no earlier isolated training phase
from which to infer forgetting.

Key and operation edits change the answer. Order and an alternative
path preserve it. Count both correct and all response flips separately.
Distinct and Mode cover all six views. The control table gives
direct correct first symbols on originals, bounded when stop
fails, then strict solver and shortcut counts. Reverse swaps the
requested operations.

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|1726|1727|1173|1687|1173|1202|1722|6|1173|555|12|886|
|7612|staged|omitted|1|574|23|535|23|50|16|42|23|553|12|309|
|7612|direct|familiar|0|0|0|1|0|1|144|0|144|1|2|10365|
|7612|direct|omitted|0|2|0|1|0|1|48|1|48|1|2|3454|
|7613|staged|familiar|16|1237|8|1113|5|1192|127|428|44|1209|9|4263|
|7613|staged|omitted|3|500|4|379|1|338|33|184|14|453|8|836|
|7613|direct|familiar|22|1546|10|1542|19|1458|61|1297|24|1551|21|1521|
|7613|direct|omitted|1|510|4|478|5|420|19|409|10|523|17|645|
|7614|staged|familiar|5|904|4|860|6|776|90|669|45|1004|6|5584|
|7614|staged|omitted|4|247|0|246|4|300|26|214|17|306|6|1731|
|7614|direct|familiar|14|1551|24|1484|23|1429|65|1171|28|1563|15|1663|
|7614|direct|omitted|7|483|6|440|9|423|18|361|6|525|15|659|

|Seed|Family|Symbol|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|144|1728|0|0|0|0|0|0|0|33|
|7612|omitted|48–49|576|0|0|0|0|0|0|0|11|
|7613|familiar|181–182|1728|0|0|0|0|0|0|0|33|
|7613|omitted|55–57|576|0|0|0|0|0|0|0|11|
|7614|familiar|171–175|1728|0|0|0|0|0|0|0|33|
|7614|omitted|58–61|576|0|0|0|0|0|0|0|11|

### Reordering the same records

[Compare the same answers after row and key changes](REORDER-36864.md).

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
|7612|practice|staged|3072|2325|2324|2314|11|10|1|10|
|7612|practice|direct|3072|255|256|255|0|1|0|0|
|7613|practice|staged|3072|353|348|271|82|77|59|23|
|7613|practice|direct|3072|1068|465|301|767|164|726|41|
|7614|practice|staged|3072|285|296|181|104|115|79|25|
|7614|practice|direct|3072|663|408|232|431|176|396|35|
|7612|validation|staged|2304|1743|1748|1738|5|10|3|2|
|7612|validation|direct|2304|191|192|191|0|1|0|0|
|7613|validation|staged|2304|200|202|150|50|52|36|14|
|7613|validation|direct|2304|213|227|67|146|160|110|36|
|7614|validation|staged|2304|190|200|120|70|80|53|17|
|7614|validation|direct|2304|239|216|80|159|136|115|44|
|7612|fresh|staged|2304|1750|1748|1738|12|10|5|7|
|7612|fresh|direct|2304|192|192|192|0|0|0|0|
|7613|fresh|staged|2304|212|211|160|52|51|37|15|
|7613|fresh|direct|2304|236|231|80|156|151|120|36|
|7614|fresh|staged|2304|188|199|116|72|83|54|18|
|7614|fresh|direct|2304|229|221|83|146|138|106|40|

### Isolated questions and two calls

The three single prompts have 1,152 fresh groups each. Conflict
uses the 1,072 groups with distinct destination and next-key targets.
Supplied BA counts strict paths when a separate loop feeds the
emitted next key into a second call. Shift and Start count exact
final answers on 576 originals with an offset or the original key.
Keep this external assistance separate from native composition.

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|0|0|0|0|0|0|0|
|7612|direct|0|0|0|0|0|0|48|
|7613|staged|0|0|0|0|0|0|52|
|7613|direct|0|0|0|0|0|0|45|
|7614|staged|0|0|0|0|0|0|44|
|7614|direct|0|0|0|0|0|0|48|

## Time and evidence

Direct practice used 716–738 training seconds per seed,
compared with 682–685 for staging. None of those time
differences yielded retained strict successes at this reading.
The [earlier throughput comparison](DIRECT-TIMING.md) explains
which runs shared the training device. Clocks belong to individual
histories and can overlap.

V, F and C count updates. Run includes checks and probes. Relay
overlaps saving. For direct practice report retained fresh groups
per runner second. For the sustained range charge the sum of
runner and relay times, an upper bound on their combined duration.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|36864|12288|12288|12288|29491200|684.82|1156.42|92.48|
|7612|direct|36864|0|0|36864|29491200|716.49|1141.19|48.88|
|7613|staged|36864|12288|12288|12288|29491200|682.13|1145.34|86.87|
|7613|direct|36864|0|0|36864|29491200|737.97|1270.70|38.88|
|7614|staged|36864|12288|12288|12288|29491200|685.20|1100.23|38.27|
|7614|direct|36864|0|0|36864|29491200|738.45|1291.59|60.91|

|Seed|Family|Runner s|Charged s|Kept/s|Sustained min/s|Max/s|
|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1141.19|1190.07|0.00000|0.00000|0.00000|
|7612|omitted|1141.19|1190.07|0.00000|0.00000|0.00000|
|7613|familiar|1270.70|1309.57|0.00000|0.00000|0.00000|
|7613|omitted|1270.70|1309.57|0.00000|0.00000|0.00000|
|7614|familiar|1291.59|1352.50|0.00000|0.00000|0.00000|
|7614|omitted|1291.59|1352.50|0.00000|0.00000|0.00000|

The connection to direct 7612 closed after the 33,792 reading.
The original guarded process continued to 36,864. A new
connection verified the pinned source, incoming checkpoint
identity, all four saved row digests and endpoint against
the archive receipt. No training was repeated. An independent
CPU check linked the result to its earlier history.

The [runs](../../SUBSTEPS.md#rebuild-the-panels-and-compare-schedules)
use the generator and comparison runner at `9b093bd`.
[7612](compare-7612-packet-direct-36864.json) · [7613](compare-7613-packet-direct-36864.json) · [7614](compare-7614-packet-direct-36864.json). All three parent, split, row and
archive checks passed. No protected evaluation. Reproduce with
the [reducer](../../../../../tools/residual/reader_substeps_middle.py)
and [checks](../../../../../sss_tests/test_reader_substep_middle.py).

```sh
python -BS -m tools.residual.reader_substeps_middle packet direct
python -BS -m unittest sss_tests.test_reader_substep_middle
```
