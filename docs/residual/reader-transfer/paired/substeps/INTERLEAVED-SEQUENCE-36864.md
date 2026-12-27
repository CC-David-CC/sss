# Sequence readers at 36,864 updates with interleaved practice

**The reader that improved most on familiar requests still
failed to combine its two reads on BA.** Seed 7613 went from
138 to 674 correct fresh familiar originals. With an external
caller feeding its predicted key into a second read, it passed
528 of 576 strict fresh BA paths. Asked the BA question directly,
it found the correct first row twice, never located both rows
and passed zero strict groups.

The effect of practice order remains unresolved. Compared with
staging at the same total updates, interleaving improved 7613
by 508 correct fresh familiar originals. It cost 7612 and 7614
1,416 and 1,278 respectively. Interleaving had already supplied
6,144 extra composition updates.

This is an intermediate reading of the [locked schedules](../../SUBSTEPS.md).
Each 30,451,712-parameter reader saw 294,912 requests in batches of
eight, including repetitions. Each pair started from identical
weights and shared the same ordered batches for each task up
to the shorter exposure. The staged reader had 12,288 updates
on each of value, field and composition. The interleaved reader had
9,216 updates each on value and field and 18,432 on composition.
This matches total positions. The test of order at equal exposure
still requires the staged and interleaved endpoints at 49,152.

## Practice and fresh answers in both readers

![Correct answers kept or lost after reordering](order-interleaved-36864.svg)

After reordering, the packet readers kept 1,717, 140 and 1,499
fresh familiar answers correct, compared with 133, 467 and 144
for sequence readers in the same seed order. The direction
reversed for 7613. Keeping all 144 successes in sequence seed
7614 reflects its constant output. No key edit produced two
correct familiar answers for that reader.

The [packet comparison](INTERLEAVED-PACKET-36864.md) uses the same
seeds and batches. Rebuild the [figure](../../../../../tools/residual/reader_substeps_order_chart.py)
with `python -BS -m tools.residual.reader_substeps_order_chart interleaved`.

## Did the interleaved readers acquire familiar programs?

No sequence reader retained a strict group on either development
panel across these two readings. The five fresh familiar successes
of 7613 were new. This reader improved from 207 to 947 familiar
practice originals while fresh accuracy rose. Practice was still
below half, so these gains cannot demonstrate delayed transfer
after fit. Seed 7614 gave only one response across all 10,368
fresh familiar views, and one across all 3,456 BA views.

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
|7612|207|144|200|129|220|157|—|—|—|—|False|False|
|7613|193|145|207|138|947|674|—|—|—|—|False|False|
|7614|192|144|192|144|192|144|—|—|—|—|False|False|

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
|7613|validation|familiar|0|0|8|0|0|0|8|0|0|
|7613|validation|omitted|0|0|0|0|0|0|0|0|0|
|7613|fresh|familiar|0|0|5|0|0|0|5|0|0|
|7613|fresh|omitted|0|0|0|0|0|0|0|0|0|
|7614|validation|familiar|0|0|0|0|0|0|0|0|0|
|7614|validation|omitted|0|0|0|0|0|0|0|0|0|
|7614|fresh|familiar|0|0|0|0|0|0|0|0|0|
|7614|fresh|omitted|0|0|0|0|0|0|0|0|0|

## Location and use

Seed 7612 found the first row on 1,726 familiar originals but
both rows on only 125. It answered 26 of those 125 correctly.
Seed 7613 found both locations on 1,346, yet answered only 650
of those correctly. For 7614 even the first row was rarely
correct. The three failures call for separate checks of location,
use of the retrieved information and response collapse.

A correct stop does not explain these differences. All three
interleaved readers stopped correctly on every fresh original,
both familiar and omitted.

The next table compares familiar practice and fresh originals on
the interleaved schedule. Row 1 and Row 2 count top native locations
at blocks four and six. Both requires both correct. Exact there and
Exact elsewhere partition correct stopped answers. This association
does not establish how the model used the located rows.

|Seed|Step|Panel|N|Exact|Percent|Row 1|Row 2|Both|Exact there|Exact elsewhere|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|24576|practice|2304|200|8.68|2299|213|213|39|161|
|7612|24576|fresh|1728|129|7.47|1723|130|130|27|102|
|7612|36864|practice|2304|220|9.55|2300|216|216|31|189|
|7612|36864|fresh|1728|157|9.09|1726|125|125|26|131|
|7613|24576|practice|2304|207|8.98|2289|669|667|55|152|
|7613|24576|fresh|1728|138|7.99|1714|474|474|44|94|
|7613|36864|practice|2304|947|41.10|2301|1742|1742|911|36|
|7613|36864|fresh|1728|674|39.00|1728|1346|1346|650|24|
|7614|24576|practice|2304|192|8.33|195|169|11|0|192|
|7614|24576|fresh|1728|144|8.33|142|128|11|0|144|
|7614|36864|practice|2304|192|8.33|190|191|15|1|191|
|7614|36864|fresh|1728|144|8.33|143|145|13|0|144|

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
|7612|staged|familiar|2129|1572|1573|378|0|0|378|1727|1675|1675|1559|1728|6.57|
|7612|staged|omitted|18|24|32|0|0|0|0|554|7|7|4|576|-9.12|
|7612|interleaved|familiar|220|138|157|0|0|0|0|1726|125|125|26|1728|-0.37|
|7612|interleaved|omitted|73|47|50|0|0|0|0|575|0|0|0|576|-4.24|
|7613|staged|familiar|317|162|166|0|0|0|0|1728|155|155|16|1728|-0.49|
|7613|staged|omitted|67|38|47|0|0|0|0|389|1|1|0|576|-0.56|
|7613|interleaved|familiar|947|694|674|5|0|0|5|1728|1346|1346|650|1728|-0.58|
|7613|interleaved|omitted|49|42|30|0|0|0|0|2|21|0|0|576|-3.94|
|7614|staged|familiar|1901|1447|1422|217|0|0|217|1728|1599|1599|1416|1728|2.86|
|7614|staged|omitted|10|9|12|0|0|0|0|564|0|0|0|576|-7.24|
|7614|interleaved|familiar|192|144|144|0|0|0|0|143|145|13|0|1728|-0.31|
|7614|interleaved|omitted|64|48|48|0|0|0|0|41|0|0|0|576|-0.31|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|1434|373|0|
|7612|validation|omitted|-23|0|0|
|7612|fresh|familiar|1416|378|0|
|7612|fresh|omitted|-18|0|0|
|7613|validation|familiar|-532|-8|0|
|7613|validation|omitted|-4|0|0|
|7613|fresh|familiar|-508|-5|0|
|7613|fresh|omitted|17|0|0|
|7614|validation|familiar|1303|245|0|
|7614|validation|omitted|-39|0|0|
|7614|fresh|familiar|1278|217|0|
|7614|fresh|omitted|-36|0|0|

## Which changes mattered?

Seed 7613 changed its response on 1,554 familiar key edits
but answered both requests correctly only 258 times. Of the
674 original successes, 207 failed when the rows moved. On BA
it got only two key pairs right. The solver passed all 576
strict BA groups. Reversing the operations passed 11, ahead
of all three readers.

The supplied loop passed 228 strict BA paths for 7612 and none
for 7614. Shifting the predicted key before the second call left
7612 and 7613 with just three and zero correct final answers on
the originals. This check tests use of the emitted key by the
external caller. Native answers never receive it.

Key and operation edits change the answer. Order and an alternative
path preserve it. Count both correct and all response flips separately.
Distinct and Mode cover all six views. The control table gives
interleaved correct first symbols on originals, bounded when stop
fails, then strict solver and shortcut counts. Reverse swaps the
requested operations.

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|1431|1704|998|1665|1005|1268|1478|200|1009|705|12|928|
|7612|staged|omitted|2|564|28|533|19|132|10|162|27|543|12|324|
|7612|interleaved|familiar|10|985|8|1114|7|784|133|321|107|580|12|5512|
|7612|interleaved|omitted|5|540|6|520|1|404|39|100|23|328|12|1133|
|7613|staged|familiar|15|1467|11|1104|6|1069|75|1047|24|1440|12|3564|
|7613|staged|omitted|4|483|3|222|2|285|17|360|10|482|12|1151|
|7613|interleaved|familiar|258|1554|136|1382|198|1518|467|737|290|1045|12|2160|
|7613|interleaved|omitted|2|523|8|358|12|508|11|378|18|523|12|686|
|7614|staged|familiar|1168|1693|745|1649|776|1148|1290|306|834|810|12|1025|
|7614|staged|omitted|1|557|7|537|0|28|8|126|10|560|12|349|
|7614|interleaved|familiar|0|0|0|0|0|0|144|0|144|0|1|10368|
|7614|interleaved|omitted|0|0|0|0|0|0|48|0|48|0|1|3456|

|Seed|Family|Symbol|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|157|1728|0|0|0|0|0|0|0|33|
|7612|omitted|50|576|0|0|0|0|0|0|0|11|
|7613|familiar|674|1728|0|0|0|0|0|0|0|33|
|7613|omitted|30|576|0|0|0|0|0|0|0|11|
|7614|familiar|144|1728|0|0|0|0|0|0|0|33|
|7614|omitted|48|576|0|0|0|0|0|0|0|11|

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
|7612|practice|interleaved|3072|293|272|229|64|43|48|16|
|7613|practice|staged|3072|384|341|179|205|162|165|40|
|7613|practice|interleaved|3072|996|1006|676|320|330|292|28|
|7614|practice|staged|3072|1911|1902|1732|179|170|172|7|
|7614|practice|interleaved|3072|256|256|256|0|0|0|0|
|7612|validation|staged|2304|1596|1611|1489|107|122|86|21|
|7612|validation|interleaved|2304|185|186|148|37|38|25|12|
|7613|validation|staged|2304|200|213|83|117|130|95|22|
|7613|validation|interleaved|2304|736|728|499|237|229|211|26|
|7614|validation|staged|2304|1456|1456|1330|126|126|120|6|
|7614|validation|interleaved|2304|192|192|192|0|0|0|0|
|7612|fresh|staged|2304|1605|1584|1488|117|96|95|22|
|7612|fresh|interleaved|2304|207|210|172|35|38|24|11|
|7613|fresh|staged|2304|213|233|92|121|141|91|30|
|7613|fresh|interleaved|2304|704|694|478|226|216|207|19|
|7614|fresh|staged|2304|1434|1425|1298|136|127|132|4|
|7614|fresh|interleaved|2304|192|192|192|0|0|0|0|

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
|7612|interleaved|759|1|751|0|228|3|40|
|7613|staged|0|0|0|0|0|0|41|
|7613|interleaved|1106|0|1097|0|528|0|38|
|7614|staged|0|0|0|0|0|0|54|
|7614|interleaved|0|0|0|0|0|48|48|

### Did the answer change when the requested field changed?

Seed 7613 changed its symbol on 1,009 of 1,072 fresh conflicts
but answered both field requests correctly on only 112. Of the
897 failed flips, at least 886 had a correct next key. Even when
the two targets coincided, 78 of 80 responses changed symbol.
Seed 7614 went from 774 conflict flips to none and lost all ten
original pairs it had answered correctly. No interleaved sequence
reader passed a strict fresh conflict at either reading.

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
|7612|24576|practice|conflict|1424|1299|40|1259|319|544|0|
|7612|24576|practice|coincide|112|100|12|100|0|100|1|
|7612|24576|validation|conflict|1054|956|28|928|242|428|0|
|7612|24576|validation|coincide|98|86|10|86|0|86|0|
|7612|24576|fresh|conflict|1072|971|42|929|223|402|0|
|7612|24576|fresh|coincide|80|77|2|77|0|77|0|
|7612|36864|practice|conflict|1424|1153|97|1056|897|1056|0|
|7612|36864|practice|coincide|112|84|26|84|0|84|0|
|7612|36864|validation|conflict|1054|850|65|785|660|785|0|
|7612|36864|validation|coincide|98|82|16|82|0|82|0|
|7612|36864|fresh|conflict|1072|876|81|795|670|795|0|
|7612|36864|fresh|coincide|80|61|18|61|0|61|1|
|7613|24576|practice|conflict|1424|1101|60|1041|464|882|0|
|7613|24576|practice|coincide|112|83|17|83|0|83|0|
|7613|24576|validation|conflict|1054|799|42|757|300|641|0|
|7613|24576|validation|coincide|98|74|12|74|0|74|0|
|7613|24576|fresh|conflict|1072|816|35|781|325|657|0|
|7613|24576|fresh|coincide|80|62|4|62|0|62|0|
|7613|36864|practice|conflict|1424|1308|147|1161|1146|1161|0|
|7613|36864|practice|coincide|112|108|4|108|93|108|0|
|7613|36864|validation|conflict|1054|960|76|884|868|884|0|
|7613|36864|validation|coincide|98|95|3|95|79|95|0|
|7613|36864|fresh|conflict|1072|1009|112|897|886|897|0|
|7613|36864|fresh|coincide|80|78|2|78|67|78|0|
|7614|24576|practice|conflict|1424|996|12|984|0|112|0|
|7614|24576|practice|coincide|112|87|4|87|0|87|0|
|7614|24576|validation|conflict|1054|760|5|755|0|87|0|
|7614|24576|validation|coincide|98|69|4|69|0|69|0|
|7614|24576|fresh|conflict|1072|774|10|764|0|83|0|
|7614|24576|fresh|coincide|80|57|3|57|0|57|0|
|7614|36864|practice|conflict|1424|0|0|0|0|0|0|
|7614|36864|practice|coincide|112|0|10|0|0|0|0|
|7614|36864|validation|conflict|1054|0|0|0|0|0|0|
|7614|36864|validation|coincide|98|0|16|0|0|0|0|
|7614|36864|fresh|conflict|1072|0|0|0|0|0|0|
|7614|36864|fresh|coincide|80|0|2|0|0|0|0|

## Time and evidence

The interleaved readers spent 904–914 seconds each in the
runner through this reading. All three fresh retention rates
were zero for both program families.

V, F and C count updates. Run includes checks and probes. Relay
overlaps saving. For interleaved practice report retained fresh groups
per runner second. For the sustained range charge the sum of
runner and relay times, an upper bound on their combined duration.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|36864|12288|12288|12288|29491200|491.17|900.22|48.78|
|7612|interleaved|36864|9216|9216|18432|29491200|504.82|906.33|41.98|
|7613|staged|36864|12288|12288|12288|29491200|492.85|894.28|41.97|
|7613|interleaved|36864|9216|9216|18432|29491200|502.55|904.17|44.59|
|7614|staged|36864|12288|12288|12288|29491200|493.57|895.92|44.08|
|7614|interleaved|36864|9216|9216|18432|29491200|504.70|913.16|49.28|

|Seed|Family|Runner s|Charged s|Kept/s|Sustained min/s|Max/s|
|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|906.33|948.30|0.00000|0.00000|0.00000|
|7612|omitted|906.33|948.30|0.00000|0.00000|0.00000|
|7613|familiar|904.17|948.76|0.00000|0.00000|0.00000|
|7613|omitted|904.17|948.76|0.00000|0.00000|0.00000|
|7614|familiar|913.16|962.44|0.00000|0.00000|0.00000|
|7614|omitted|913.16|962.44|0.00000|0.00000|0.00000|

The third blocks ran serially and the verified relays took
16.727, 17.128 and 16.627 seconds in seed order. The three
readers continue to the original 49,152-update endpoint.

The [runs](../../SUBSTEPS.md#rebuild-the-panels-and-compare-schedules)
use the generator and comparison runner at `9b093bd`.
[7612](compare-7612-sequence-interleaved-36864.json) · [7613](compare-7613-sequence-interleaved-36864.json) · [7614](compare-7614-sequence-interleaved-36864.json). All three parent, split, row and
archive checks passed. No protected evaluation. Reproduce with
the [reducer](../../../../../tools/residual/reader_substeps_middle.py)
and [checks](../../../../../sss_tests/test_reader_substep_middle.py).

```sh
python -BS -m tools.residual.reader_substeps_middle sequence interleaved
python -BS -m unittest sss_tests.test_reader_substep_middle
```
