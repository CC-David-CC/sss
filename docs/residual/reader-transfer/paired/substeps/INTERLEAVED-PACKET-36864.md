# Packet readers at 36,864 updates with interleaved practice

**An external caller could complete BA with two of the three
readers. Neither reader could reliably perform BA in one request.**
When the caller reused their emitted keys, 7612 and 7614 passed
530 and 523 of 576 fresh BA groups. In the native task, all three
found the first row on every fresh BA original. None found the
second row even once. None passed a strict BA group.

Since the [previous reading](EQUAL-C-PACKET.md), 7614 improved
from 125 strict supplied BA paths to 523. It also improved from
226 to 1,545 correct familiar originals. The strong result depends
on the task and the seed. Seed 7613 remained near chance on
familiar requests and never passed a strict supplied BA path
at either reading.

This is an intermediate reading of the [locked schedules](../../SUBSTEPS.md).
Each 30,451,712-parameter reader saw 294,912 requests in batches of
eight, including repetitions. Each pair started from identical
weights and shared the same ordered batches for each task up
to the shorter exposure. The staged reader had 12,288 updates
on each of value, field and composition. The interleaved reader had
9,216 updates each on value and field and 18,432 on composition.
This matches total positions. The test of order at equal exposure
still requires the staged and interleaved endpoints at 49,152.

## Did the interleaved readers acquire familiar programs?

The 7614 reader had just 405 correct familiar practice answers at
24,576 updates. At 36,864 it had 2,058. Its rise on fresh tables
accompanied practice gains, so this does not show delayed transfer
after practice fit. All 401 strict fresh familiar groups were new.
Only 7612 retained any strict groups, keeping 50 of 54 and adding
540. No reader passed either retention gate.

Readings 1, 2 and 3 are 12,288, 24,576 and 36,864 total updates.
Practice and Fresh give correct familiar originals out of 2,304
and 1,728. They require the answer and stop. The [stall test](../../SUBSTEPS-STALLS.md#when-to-investigate)
requires 12,288 composition updates between readings. These
intervals include just 6,144, so those cells are blank.
The last two columns require 90% strict retention across readings
2 and 3 on both development panels, separately for familiar
programs and the omitted combination BA.

|Seed|Practice 1|Fresh 1|Practice 2|Fresh 2|Practice 3|Fresh 3|Stall 1–2|Acquired 1–2|Stall 2–3|Acquired 2–3|Familiar gate|BA gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|193|146|1389|975|2295|1722|—|—|—|—|False|False|
|7613|192|144|190|143|192|144|—|—|—|—|False|False|
|7614|192|144|405|226|2058|1545|—|—|—|—|False|False|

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
|7612|validation|familiar|0|48|583|0|37|11|546|37|37|
|7612|validation|omitted|0|0|0|0|0|0|0|0|0|
|7612|fresh|familiar|0|54|590|0|50|4|540|50|50|
|7612|fresh|omitted|0|0|0|0|0|0|0|0|0|
|7613|validation|familiar|0|0|0|0|0|0|0|0|0|
|7613|validation|omitted|0|0|0|0|0|0|0|0|0|
|7613|fresh|familiar|0|0|0|0|0|0|0|0|0|
|7613|fresh|omitted|0|0|0|0|0|0|0|0|0|
|7614|validation|familiar|0|0|402|0|0|0|402|0|0|
|7614|validation|omitted|0|0|1|0|0|0|1|0|0|
|7614|fresh|familiar|0|0|401|0|0|0|401|0|0|
|7614|fresh|omitted|0|0|0|0|0|0|0|0|0|

## Location and use

On fresh familiar originals, 7612 and 7614 answered correctly
in 1,721 of 1,727 and 1,542 of 1,578 cases where both locations
were correct. For 7613 the corresponding count was 14 of 141.
The most frequent response of 7613 accounted for 9,888 of
10,368 views. It answered only 192 of 2,304 familiar practice
originals correctly. Poor acquisition limits any inference about
generalization for this reader.

At equal total work the interleaved 7614 answered 1,401 more
fresh familiar originals than its staged counterpart. For 7612
and 7613 the differences were −5 and −20. The interleaved
readers had already seen 6,144 additional composition batches.

The next table compares familiar practice and fresh originals on
the interleaved schedule. Row 1 and Row 2 count top native locations
at blocks four and six. Both requires both correct. Exact there and
Exact elsewhere partition correct stopped answers. This association
does not establish how the model used the located rows.

|Seed|Step|Panel|N|Exact|Percent|Row 1|Row 2|Both|Exact there|Exact elsewhere|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|24576|practice|2304|1389|60.29|2303|1775|1775|1347|42|
|7612|24576|fresh|1728|975|56.42|1726|1292|1292|939|36|
|7612|36864|practice|2304|2295|99.61|2304|2303|2303|2295|0|
|7612|36864|fresh|1728|1722|99.65|1728|1727|1727|1721|1|
|7613|24576|practice|2304|190|8.25|2303|232|232|19|171|
|7613|24576|fresh|1728|143|8.28|1727|146|146|14|129|
|7613|36864|practice|2304|192|8.33|2304|297|297|27|165|
|7613|36864|fresh|1728|144|8.33|1728|141|141|14|130|
|7614|24576|practice|2304|405|17.58|2304|1645|1645|327|78|
|7614|24576|fresh|1728|226|13.08|1728|1164|1164|172|54|
|7614|36864|practice|2304|2058|89.32|2304|2101|2101|2053|5|
|7614|36864|fresh|1728|1545|89.41|1728|1578|1578|1542|3|

### Staging at equal total work

The next tables include both schedules. Practice also probes 768 BA
originals on training tables, excluded from every update. Replay uses
the original validation panel. Fresh uses 48 additional development
tables. Both panels have 1,728 familiar and 576 BA groups. From Strict
onward the columns use fresh groups. Kept, Lost and Gained refer to
24,576. Margin compares the correct symbol logit to its best rival.
Differences are staged minus interleaved.

|Seed|Schedule|Family|Practice|Replay|Fresh|Strict|Kept|Lost|Gained|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|2302|1725|1727|594|0|0|594|1728|1727|1727|1727|1728|10.51|
|7612|staged|omitted|23|18|23|1|0|0|1|576|22|22|16|576|-12.18|
|7612|interleaved|familiar|2295|1720|1722|590|50|4|540|1728|1727|1727|1721|1728|9.85|
|7612|interleaved|omitted|48|23|28|0|0|0|0|576|0|0|0|573|-6.88|
|7613|staged|familiar|285|152|164|0|0|0|0|1728|109|109|12|1728|-0.58|
|7613|staged|omitted|68|48|48|0|0|0|0|480|0|0|0|576|-0.59|
|7613|interleaved|familiar|192|144|144|0|0|0|0|1728|141|141|14|1728|-0.12|
|7613|interleaved|omitted|57|47|46|0|0|0|0|576|0|0|0|576|-0.11|
|7614|staged|familiar|222|148|144|0|0|0|0|1726|143|143|13|1728|-0.32|
|7614|staged|omitted|63|42|44|0|0|0|0|0|0|0|0|576|-0.27|
|7614|interleaved|familiar|2058|1537|1545|401|0|0|401|1728|1578|1578|1542|1728|4.10|
|7614|interleaved|omitted|64|44|33|0|0|0|0|576|0|0|0|576|-8.42|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|5|6|-37|
|7612|validation|omitted|-5|1|0|
|7612|fresh|familiar|5|4|-50|
|7612|fresh|omitted|-5|1|0|
|7613|validation|familiar|8|0|0|
|7613|validation|omitted|1|0|0|
|7613|fresh|familiar|20|0|0|
|7613|fresh|omitted|2|0|0|
|7614|validation|familiar|-1389|-402|0|
|7614|validation|omitted|-2|-1|0|
|7614|fresh|familiar|-1401|-401|0|
|7614|fresh|omitted|11|0|0|

## Which changes mattered?

Seed 7614 got 1,368 familiar key pairs right and held 1,499
answers correct after reordering. On BA it changed 529 responses
when the key changed but got no pair right. The solver passed
every group. The reversed-operation control passed 11 strict
BA groups, above every learned count.

The isolated answers separate the tasks further. Seed 7614 could
give the next key across all edits on 1,110 fresh groups, but
never gave the correct destination across all edits. Shifting
its predicted key in the external loop left just one correct BA
final answer. That control checks the caller's dependence on the
key. It cannot show how a native two-read answer was computed.

Key and operation edits change the answer. Order and an alternative
path preserve it. Count both correct and all response flips separately.
Distinct and Mode cover all six views. The control table gives
interleaved correct first symbols on originals, bounded when stop
fails, then strict solver and shortcut counts. Reverse swaps the
requested operations.

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|1726|1727|1173|1687|1173|1202|1722|6|1173|555|12|886|
|7612|staged|omitted|1|574|23|535|23|50|16|42|23|553|12|309|
|7612|interleaved|familiar|1716|1727|1168|1675|1178|1571|1717|6|1168|560|15|1128|
|7612|interleaved|omitted|0|486|28|525|28|419|16|258|28|548|15|575|
|7613|staged|familiar|16|1237|8|1113|5|1192|127|428|44|1209|9|4263|
|7613|staged|omitted|3|500|4|379|1|338|33|184|14|453|8|836|
|7613|interleaved|familiar|0|36|1|84|1|142|140|64|136|88|2|9888|
|7613|interleaved|omitted|0|40|1|46|1|68|34|156|42|46|2|3106|
|7614|staged|familiar|5|904|4|860|6|776|90|669|45|1004|6|5584|
|7614|staged|omitted|4|247|0|246|4|300|26|214|17|306|6|1731|
|7614|interleaved|familiar|1368|1698|948|1655|1014|1569|1499|113|1045|597|19|1074|
|7614|interleaved|omitted|0|529|28|525|28|437|25|120|27|537|21|446|

|Seed|Family|Symbol|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1722|1728|0|0|0|0|0|0|0|33|
|7612|omitted|28–31|576|0|0|0|0|0|0|0|11|
|7613|familiar|144|1728|0|0|0|0|0|0|0|33|
|7613|omitted|46|576|0|0|0|0|0|0|0|11|
|7614|familiar|1545|1728|0|0|0|0|0|0|0|33|
|7614|omitted|33|576|0|0|0|0|0|0|0|11|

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
|7612|practice|staged|3072|2325|2324|2314|11|10|1|10|
|7612|practice|interleaved|3072|2343|2341|2310|33|31|4|29|
|7613|practice|staged|3072|353|348|271|82|77|59|23|
|7613|practice|interleaved|3072|249|256|236|13|20|4|9|
|7614|practice|staged|3072|285|296|181|104|115|79|25|
|7614|practice|interleaved|3072|2122|2098|2046|76|52|57|19|
|7612|validation|staged|2304|1743|1748|1738|5|10|3|2|
|7612|validation|interleaved|2304|1743|1749|1725|18|24|7|11|
|7613|validation|staged|2304|200|202|150|50|52|36|14|
|7613|validation|interleaved|2304|191|193|183|8|10|0|8|
|7614|validation|staged|2304|190|200|120|70|80|53|17|
|7614|validation|interleaved|2304|1581|1550|1515|66|35|54|12|
|7612|fresh|staged|2304|1750|1748|1738|12|10|5|7|
|7612|fresh|interleaved|2304|1750|1752|1733|17|19|5|12|
|7613|fresh|staged|2304|212|211|160|52|51|37|15|
|7613|fresh|interleaved|2304|190|192|174|16|18|4|12|
|7614|fresh|staged|2304|188|199|116|72|83|54|18|
|7614|fresh|interleaved|2304|1578|1564|1524|54|40|46|8|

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
|7612|interleaved|1128|0|1075|0|530|0|38|
|7613|staged|0|0|0|0|0|0|52|
|7613|interleaved|0|0|0|0|0|48|44|
|7614|staged|0|0|0|0|0|0|44|
|7614|interleaved|1061|0|1110|0|523|1|37|

### Did the answer change when the requested field changed?

For 7612, 922 of 1,072 fresh conflict rows triggered a symbol
change. Only 76 had two correct answers. At least 828 of the
846 failed flips had the key right and the destination wrong.
For 7614 the lower bound was 844 of 854. Even when the two
correct symbols matched, 7612 and 7614 changed 66 and 75 of
80 outputs respectively. In contrast, 7613 never changed its
symbol on either subset and got no conflict pair right.

This secondary check follows inspection of packet seed 7612 at
36,864. Compare destination and next-key requests on the same
row. Their correct symbols differ on conflict rows and match
on coincide rows. Flips count changes to the first symbol.
Both counts two correct stopped answers on the original.
Strict also requires both answers on every edit.

Failed flips count changed symbols without two correct answers.
For conflict rows subtract Both from Flips. On coincide rows
every flip fails. Key only bounds how many failed flips had a
correct stopped next key and an incorrect destination response.
For an entire panel let K count key-only successes and F count
pairs with at least one failure. Among W failed flips in a
subset, the interval runs from max(0, K + W − F) to min(K, W).
These bounds cannot identify which particular answer was wrong.

|Seed|Step|Panel|Targets|N|Flips|Both|Failed flips|Key only min|Max|Strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|24576|practice|conflict|1424|1180|118|1062|987|1062|1|
|7612|24576|practice|coincide|112|86|26|86|11|86|0|
|7612|24576|validation|conflict|1054|872|85|787|718|787|0|
|7612|24576|validation|coincide|98|87|11|87|18|87|0|
|7612|24576|fresh|conflict|1072|883|77|806|764|806|0|
|7612|24576|fresh|coincide|80|73|7|73|31|73|0|
|7612|36864|practice|conflict|1424|1223|142|1081|1069|1081|0|
|7612|36864|practice|coincide|112|89|23|89|77|89|0|
|7612|36864|validation|conflict|1054|902|89|813|808|813|1|
|7612|36864|validation|coincide|98|88|10|88|83|88|0|
|7612|36864|fresh|conflict|1072|922|76|846|828|846|0|
|7612|36864|fresh|coincide|80|66|13|66|48|66|0|
|7613|24576|practice|conflict|1424|0|0|0|0|0|0|
|7613|24576|practice|coincide|112|0|8|0|0|0|0|
|7613|24576|validation|conflict|1054|0|0|0|0|0|0|
|7613|24576|validation|coincide|98|0|6|0|0|0|0|
|7613|24576|fresh|conflict|1072|0|0|0|0|0|0|
|7613|24576|fresh|coincide|80|0|4|0|0|0|0|
|7613|36864|practice|conflict|1424|0|0|0|0|0|0|
|7613|36864|practice|coincide|112|0|2|0|0|0|0|
|7613|36864|validation|conflict|1054|0|0|0|0|0|0|
|7613|36864|validation|coincide|98|0|8|0|0|0|0|
|7613|36864|fresh|conflict|1072|0|0|0|0|0|0|
|7613|36864|fresh|coincide|80|0|10|0|0|0|0|
|7614|24576|practice|conflict|1424|1245|111|1134|953|1134|0|
|7614|24576|practice|coincide|112|94|18|94|0|94|0|
|7614|24576|validation|conflict|1054|903|62|841|699|841|0|
|7614|24576|validation|coincide|98|82|15|82|0|82|0|
|7614|24576|fresh|conflict|1072|940|89|851|717|851|1|
|7614|24576|fresh|coincide|80|69|11|69|0|69|0|
|7614|36864|practice|conflict|1424|1276|138|1138|1134|1138|1|
|7614|36864|practice|coincide|112|100|12|100|96|100|0|
|7614|36864|validation|conflict|1054|934|80|854|838|854|0|
|7614|36864|validation|coincide|98|80|18|80|64|80|0|
|7614|36864|fresh|conflict|1072|931|77|854|844|854|0|
|7614|36864|fresh|coincide|80|75|5|75|65|75|0|

## Time and evidence

Only 7612 had a nonzero fresh retention rate. Its 50 retained
familiar groups took 1,129.53 cumulative runner seconds, or
0.044 groups per second. At this reading 7614 had no retained
groups to charge against its recent gain.

V, F and C count updates. Run includes checks and probes. Relay
overlaps saving. For interleaved practice report retained fresh groups
per runner second. For the sustained range charge the sum of
runner and relay times, an upper bound on their combined duration.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|36864|12288|12288|12288|29491200|684.82|1156.42|92.48|
|7612|interleaved|36864|9216|9216|18432|29491200|711.83|1129.53|41.98|
|7613|staged|36864|12288|12288|12288|29491200|682.13|1145.34|86.87|
|7613|interleaved|36864|9216|9216|18432|29491200|710.20|1137.62|54.39|
|7614|staged|36864|12288|12288|12288|29491200|685.20|1100.23|38.27|
|7614|interleaved|36864|9216|9216|18432|29491200|709.70|1159.87|74.23|

|Seed|Family|Runner s|Charged s|Kept/s|Sustained min/s|Max/s|
|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1129.53|1171.51|0.04427|0.04268|0.04268|
|7612|omitted|1129.53|1171.51|0.00000|0.00000|0.00000|
|7613|familiar|1137.62|1192.01|0.00000|0.00000|0.00000|
|7613|omitted|1137.62|1192.01|0.00000|0.00000|0.00000|
|7614|familiar|1159.87|1234.11|0.00000|0.00000|0.00000|
|7614|omitted|1159.87|1234.11|0.00000|0.00000|0.00000|

All three third blocks ran serially. The checkpoint transfers
took 10.627, 16.330 and 41.275 seconds respectively. Every seed
continues to 49,152 updates regardless of this reading.

The [runs](../../SUBSTEPS.md#rebuild-the-panels-and-compare-schedules)
use the generator and comparison runner at `9b093bd`.
[7612](compare-7612-packet-interleaved-36864.json) · [7613](compare-7613-packet-interleaved-36864.json) · [7614](compare-7614-packet-interleaved-36864.json). All three parent, split, row and
archive checks passed. No protected evaluation. Reproduce with
the [reducer](../../../../../tools/residual/reader_substeps_middle.py)
and [checks](../../../../../sss_tests/test_reader_substep_middle.py).

```sh
python -BS -m tools.residual.reader_substeps_middle packet interleaved
python -BS -m unittest sss_tests.test_reader_substep_middle
```
