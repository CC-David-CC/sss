# Staged readers after 49,152 updates

**No reader retained a strict omitted BA group on either development
panel.** On fresh familiar requests, the packet reader retained 247
more groups on seed 7612, tied at zero on 7613 and retained 29 fewer
on 7614. None reached the strict familiar gate. A single reader or
a single accuracy at the endpoint would give a different impression.

Each 30,451,712-parameter model practiced single reads for 12,288
updates, field selection and next keys for 12,288, then AA, AB and
BB for 24,576. BA stayed outside practice. Paired readers started
from the same weights and followed identical practice orders for
39,321,600 input positions per model. Optimizer and random state
carried across boundaries. The [first composition reading](SWITCH.md)
and [packet series](STAGED.md) retain their original results.

## What did each reader learn?

Apply the [diagnostic rules](../../SUBSTEPS-STALLS.md) to 36,864
and 49,152. Practice and Fresh count familiar originals with
correct symbol and stop, out of 2,304 and 1,728. Stall requires
less than 50% practice and 25% fresh at both readings. Acquired
requires at least 95% practice and 90% fresh at both. A reader
between these thresholds remains unresolved.

Familiar and BA gates require at least 90% retained strict
on each development panel. V gate measures the original
[one-read result](PAIR.md). Lost V requires a previous pass
and fewer than half of 1,152 fresh strict at both later readings.
A false flag for a reader without that prior pass says nothing
about preservation.

|Seed|Reader|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|Familiar gate|BA gate|V gate|V 1|V 2|Lost V|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|2302|1727|2288|1693|False|True|False|False|True|0|0|True|
|7612|sequence|2129|1573|2287|1675|False|False|False|False|False|0|0|False|
|7613|packet|285|164|410|170|True|False|False|False|True|0|0|True|
|7613|sequence|317|166|540|202|True|False|False|False|False|0|0|False|
|7614|packet|222|144|310|170|True|False|False|False|True|0|0|True|
|7614|sequence|1901|1422|1526|1112|False|False|False|False|False|0|0|False|

Both 7613 readers and the 7614 packet reader stalled. They found
the first row on at least 1,714 fresh familiar originals, yet both
rows on only 145–158. Even given two correct locations, only 12–27
answers were correct. They emitted 11 or 12 different responses
over the six views. Low fit here includes failures beyond selection
and is not explained by a single constant response.

Only the packet reader on 7612 passed both original acquisition
thresholds at both readings. The matching sequence reader passed
at the second reading only. On 7614 the sequence reader regressed
from 1,422 to 1,112 fresh correct. Its practice count also fell.
Keep all six histories in the analysis.

## Original answers, locations and edited requests

Replay and Fresh are separate development panels, each with
48 tables. Both have 1,728 familiar and 576 omitted originals.
The practice tables contain 768 omitted originals queried only
for measurement. Strict requires all six views. Familiar groups
can [include BA edits](../BA-VIEWS.md). Kept requires strict at
both composition readings. Row 1 and Row 2 use the top location
at blocks four and six. Exact there counts correct stopped answers
where both locations agree with the oracle. Trace uses the
auxiliary head. All columns after Fresh use fresh tables.

|Seed|Reader|Programs|Practice|Replay|Fresh|Strict|Kept|Row 1|Row 2|Both|Exact there|Trace 1|Trace 2|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|2288|1716|1693|853|549|1708|1709|1708|1693|1711|238|
|7612|packet|omitted|304|232|246|78|0|565|260|260|236|534|29|
|7612|sequence|familiar|2287|1697|1675|506|302|1720|1697|1696|1669|1720|1034|
|7612|sequence|omitted|23|18|17|1|0|482|5|5|5|479|8|
|7613|packet|familiar|410|177|170|0|0|1725|152|152|23|1718|139|
|7613|packet|omitted|55|42|47|0|0|506|0|0|0|532|0|
|7613|sequence|familiar|540|173|202|0|0|1714|146|145|27|1721|154|
|7613|sequence|omitted|50|49|47|0|0|243|15|4|1|206|29|
|7614|packet|familiar|310|150|170|0|0|1720|159|158|12|1721|133|
|7614|packet|omitted|56|41|52|0|0|189|1|0|0|249|43|
|7614|sequence|familiar|1526|1163|1112|74|29|1653|1208|1201|1092|1629|807|
|7614|sequence|omitted|28|18|16|0|0|516|0|0|0|501|0|

## Were the same requests retained?

The table compares six-view native successes retained across
36,864 and 49,152. P denotes packet, S sequence. Both, P only,
S only and Neither partition the requests in each panel. New
counts retained groups absent at 24,576 for that same reader.
The last four columns compare the counts per table, with ties
included and sample SD of the signed P minus S difference.
Practice has 64 tables. Each table contributes 36 familiar and
12 omitted requests. Modified views and repeated readings do
not supply independent replications.

|Seed|Panel|Order|Both|P only|S only|Neither|P new|S new|P wins|Ties|S wins|SD|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|familiar|459|287|23|1535|746|482|61|2|1|2.27|
|7612|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7612|validation|familiar|314|250|12|1152|564|326|47|1|0|2.18|
|7612|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7612|fresh|familiar|273|276|29|1150|549|302|47|0|1|2.80|
|7612|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7613|practice|familiar|0|0|0|2304|0|0|0|64|0|0.00|
|7613|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7613|validation|familiar|0|0|0|1728|0|0|0|48|0|0.00|
|7613|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7613|fresh|familiar|0|0|0|1728|0|0|0|48|0|0.00|
|7613|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7614|practice|familiar|0|0|41|2263|0|41|0|33|31|0.78|
|7614|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7614|validation|familiar|0|0|51|1677|0|51|0|19|29|1.06|
|7614|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7614|fresh|familiar|0|0|29|1699|0|29|0|25|23|0.74|
|7614|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|

On seed 7612, 273 familiar requests were retained by both readers.
The packet reader retained more on 47 of 48 fresh tables. The
sequence reader alone retained another 29 requests. On 7614 the
sequence advantage spanned 23 tables. On omitted BA the 7612
packet reader reached 78 strict groups at the last reading, but
none were also strict at the previous reading. A later reading
is needed to test whether any persist.

## Which edits changed the response?

Key and operation edits require a new answer. Order and alternate
paths preserve it. Each edit column counts pairs with two correct
stopped answers. Flips count any changed response, including the
stop. Flipping alone is insufficient evidence of correct use.

|Seed|Reader|Programs|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|1668|1721|1360|1694|1363|1436|1682|46|1358|366|
|7612|packet|omitted|105|542|240|554|245|284|205|97|238|338|
|7612|sequence|familiar|1624|1719|1111|1687|1090|1323|1647|73|1109|614|
|7612|sequence|omitted|1|550|17|537|16|181|8|179|17|556|
|7613|packet|familiar|15|1424|8|1366|11|1254|100|739|27|1467|
|7613|packet|omitted|1|398|4|422|5|376|26|250|7|507|
|7613|sequence|familiar|30|1603|11|1263|13|1447|67|1281|22|1577|
|7613|sequence|omitted|4|521|1|231|5|443|10|416|4|529|
|7614|packet|familiar|15|947|26|1238|11|909|126|471|29|1437|
|7614|packet|omitted|2|423|4|294|1|285|40|186|9|477|
|7614|sequence|familiar|705|1650|486|1617|536|1152|912|634|577|1007|
|7614|sequence|omitted|1|544|10|527|4|64|4|246|13|549|

Distinct and Mode count unique and most frequent responses across
views. Solver and shortcut columns count strict groups. AB always
applies the same program and Reverse swaps the requested order.

|Seed|Reader|Programs|Distinct|Mode|Solver|Constant|Blind|ID|Shift|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|25|893|1728|0|0|0|0|0|0|0|33|
|7612|packet|omitted|24|326|576|0|0|0|0|0|0|0|11|
|7612|sequence|familiar|12|934|1728|0|0|0|0|0|0|0|33|
|7612|sequence|omitted|12|331|576|0|0|0|0|0|0|0|11|
|7613|packet|familiar|12|3007|1728|0|0|0|0|0|0|0|33|
|7613|packet|omitted|12|1128|576|0|0|0|0|0|0|0|11|
|7613|sequence|familiar|12|1444|1728|0|0|0|0|0|0|0|33|
|7613|sequence|omitted|12|503|576|0|0|0|0|0|0|0|11|
|7614|packet|familiar|11|5036|1728|0|0|0|0|0|0|0|33|
|7614|packet|omitted|11|1044|576|0|0|0|0|0|0|0|11|
|7614|sequence|familiar|12|1275|1728|0|0|0|0|0|0|0|33|
|7614|sequence|omitted|12|464|576|0|0|0|0|0|0|0|11|

At each sampled block, Row and Trace score both target locations.
Stop and Exact use the free output on originals. Margin compares
the correct symbol logit with the strongest alternative. Distances
measure mean Euclidean change in prompt state under a key edit
and a reorder. These diagnostics do not intervene on the pathway.

|Seed|Reader|Programs|Block|Row 1|Row 2|Trace 1|Trace 2|Stop|Exact|Margin|Key distance|Order distance|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|2|0|47|1711|90|1728|141|-2.50|53.8|522.7|
|7612|packet|familiar|4|1708|91|1711|90|1624|33|-4.06|9625.0|672.4|
|7612|packet|familiar|6|91|1709|100|238|1702|882|0.22|16904.1|1242.8|
|7612|packet|familiar|8|201|25|105|232|1713|1693|12.33|35466.1|2198.2|
|7612|packet|omitted|2|0|48|548|3|576|47|-2.47|156.1|546.9|
|7612|packet|omitted|4|565|0|534|5|547|9|-3.88|8908.3|757.9|
|7612|packet|omitted|6|35|260|47|29|566|77|-3.06|13691.3|2369.0|
|7612|packet|omitted|8|145|15|48|32|575|246|-2.58|23752.0|4983.9|
|7612|sequence|familiar|2|31|75|1720|91|1728|0|-6.19|141.0|293.1|
|7612|sequence|familiar|4|1720|91|1720|92|1728|5|-5.94|2463.8|350.3|
|7612|sequence|familiar|6|92|1697|92|1034|1728|25|-3.64|3853.0|549.7|
|7612|sequence|familiar|8|162|829|91|1017|1728|1675|9.75|36751.5|7459.1|
|7612|sequence|omitted|2|18|27|482|0|576|0|-6.37|97.9|372.1|
|7612|sequence|omitted|4|482|1|479|0|576|4|-6.03|2632.3|619.5|
|7612|sequence|omitted|6|45|5|45|8|576|4|-6.51|3965.5|1174.1|
|7612|sequence|omitted|8|66|14|38|8|576|17|-11.07|33584.9|12024.7|
|7613|packet|familiar|2|118|78|1718|91|1728|144|-0.42|119.1|4549.0|
|7613|packet|familiar|4|1725|91|1718|91|1728|154|-0.36|2321.3|4814.5|
|7613|packet|familiar|6|277|152|159|139|1728|158|-0.39|2972.5|4745.3|
|7613|packet|familiar|8|1230|89|90|137|1728|170|-0.62|4413.9|4931.9|
|7613|packet|omitted|2|27|0|512|2|576|48|-0.48|279.2|4674.0|
|7613|packet|omitted|4|506|0|532|0|576|49|-0.69|1490.9|4850.7|
|7613|packet|omitted|6|49|0|74|0|576|49|-0.76|2785.2|4730.1|
|7613|packet|omitted|8|401|2|155|0|576|47|-0.97|4972.8|5179.0|
|7613|sequence|familiar|2|1085|91|1690|92|1728|131|-1.23|7890.2|6293.0|
|7613|sequence|familiar|4|1714|90|1721|91|1728|130|-0.87|9781.5|8063.9|
|7613|sequence|familiar|6|156|146|141|154|1727|141|-0.91|10898.7|8985.8|
|7613|sequence|familiar|8|156|104|175|141|1728|202|-1.09|16835.2|13013.4|
|7613|sequence|omitted|2|281|12|208|22|576|48|-1.29|8785.5|7073.0|
|7613|sequence|omitted|4|243|20|206|21|576|66|-0.92|10407.2|8483.0|
|7613|sequence|omitted|6|74|15|55|29|575|55|-1.00|11619.8|9449.5|
|7613|sequence|omitted|8|56|13|63|30|576|47|-1.29|17773.3|13734.2|
|7614|packet|familiar|2|4|93|1719|93|1728|144|-0.47|1504.3|9092.0|
|7614|packet|familiar|4|1720|91|1721|93|1728|151|-0.46|2678.5|9228.1|
|7614|packet|familiar|6|84|159|175|133|1728|155|-0.48|3708.9|9514.6|
|7614|packet|familiar|8|115|19|166|133|1728|170|-0.54|4226.3|9612.2|
|7614|packet|omitted|2|0|3|145|30|576|48|-0.52|1348.3|8891.3|
|7614|packet|omitted|4|189|28|249|23|576|45|-0.51|2455.4|9048.2|
|7614|packet|omitted|6|11|1|14|43|576|50|-0.62|3400.0|9015.3|
|7614|packet|omitted|8|23|39|19|44|576|52|-0.67|3557.2|9026.2|
|7614|sequence|familiar|2|594|114|1630|92|1728|0|-7.37|269.0|329.7|
|7614|sequence|familiar|4|1653|91|1629|92|1728|0|-6.18|7073.1|981.8|
|7614|sequence|familiar|6|82|1208|100|807|1728|177|-4.13|17511.0|5719.2|
|7614|sequence|familiar|8|90|639|100|810|1728|1112|1.48|105381.6|41018.4|
|7614|sequence|omitted|2|239|7|500|0|576|0|-7.37|306.0|345.0|
|7614|sequence|omitted|4|516|5|501|0|576|0|-6.30|7165.8|1760.7|
|7614|sequence|omitted|6|34|0|46|0|576|12|-6.67|17569.0|7571.6|
|7614|sequence|omitted|8|42|5|42|0|576|16|-5.69|103645.4|48196.6|

## What survived composition practice?

Loss averages composition answer and stop loss over the preceding
3,072 updates. All other columns measure fresh one-read performance
on 1,152 originals. Strict requires all five views. Kept, Lost and
New compare consecutive probes, starting at 36,864.

|Seed|Reader|Step|Loss|Row|Symbol|Stop|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|39936|0.064|1149|112|1152|112|0|0|0|0|
|7612|packet|43008|0.047|1152|71|1152|71|0|0|0|0|
|7612|packet|46080|0.039|1151|120|1152|120|0|0|0|0|
|7612|packet|49152|0.059|1099|105|1142|105|0|0|0|0|
|7612|sequence|39936|0.105|1143|80|1152|80|0|0|0|0|
|7612|sequence|43008|0.104|1146|102|1152|102|0|0|0|0|
|7612|sequence|46080|0.086|1078|81|1152|81|0|0|0|0|
|7612|sequence|49152|0.067|1000|79|1152|79|0|0|0|0|
|7613|packet|39936|1.225|1061|89|1152|89|0|0|0|0|
|7613|packet|43008|1.216|852|93|1152|93|0|0|0|0|
|7613|packet|46080|1.213|1111|106|1147|105|0|0|0|0|
|7613|packet|49152|1.199|1125|83|1152|83|0|0|0|0|
|7613|sequence|39936|1.215|1077|101|1152|101|0|0|0|0|
|7613|sequence|43008|1.205|1121|93|1152|93|0|0|0|0|
|7613|sequence|46080|1.180|1128|88|1152|88|0|0|0|0|
|7613|sequence|49152|1.156|1140|84|1152|84|0|0|0|0|
|7614|packet|39936|1.244|1148|96|1152|96|0|0|0|0|
|7614|packet|43008|1.236|1118|109|1152|109|0|0|0|0|
|7614|packet|46080|1.231|1096|86|1152|86|0|0|0|0|
|7614|packet|49152|1.227|1132|106|1152|106|0|0|0|0|
|7614|sequence|39936|0.577|1105|116|1152|116|0|0|0|0|
|7614|sequence|43008|0.676|895|97|1152|97|0|0|0|0|
|7614|sequence|46080|0.411|1132|93|1152|93|0|0|0|0|
|7614|sequence|49152|0.369|1105|99|1152|99|0|0|0|0|

Value, Destination and Next key count correct stopped answers.
Conflicts counts strict selection on 1,072 fresh conflicts. First
and Both score an external loop on 576 BA originals, first the
emitted next key, then both calls. Strict requires both across
six views. Shift changes the emitted key. Start substitutes the
original key. These two controls count correct final answers.

|Seed|Reader|Step|Value|Destination|Next key|Conflicts|First|Both|Strict|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|24576|1137|590|1129|121|567|556|490|2|41|
|7612|packet|36864|91|0|0|0|0|0|0|0|0|
|7612|packet|49152|105|0|0|0|0|0|0|0|15|
|7612|sequence|24576|1141|106|1142|1|567|566|542|3|38|
|7612|sequence|36864|98|0|0|0|0|0|0|0|47|
|7612|sequence|49152|79|0|0|0|0|0|0|0|75|
|7613|packet|24576|1150|1150|1151|1055|575|574|568|0|38|
|7613|packet|36864|92|0|0|0|0|0|0|0|52|
|7613|packet|49152|83|0|0|0|0|0|0|0|48|
|7613|sequence|24576|100|107|95|0|46|3|0|44|38|
|7613|sequence|36864|93|0|0|0|0|0|0|0|41|
|7613|sequence|49152|84|0|0|0|0|0|0|0|47|
|7614|packet|24576|1149|1122|1145|945|574|572|556|0|38|
|7614|packet|36864|92|0|0|0|0|0|0|0|44|
|7614|packet|49152|106|0|0|0|0|0|0|0|45|
|7614|sequence|24576|933|97|939|0|470|379|96|20|41|
|7614|sequence|36864|92|0|0|0|0|0|0|0|54|
|7614|sequence|49152|99|0|0|0|0|0|0|0|52|

All three packet readers lost strict value performance by the
registered diagnostic. No sequence reader had cleared the initial
value gate. At 49,152 all six had zero strict value groups and
zero correct stopped next keys on these BA requests. Even strong
familiar performance on 7612 did not preserve the separately
prompted component calls. This leaves open whether the computation
itself changed or access under the earlier prompts failed.

## Timing and reproducibility

Seconds below cover the last 12,288 updates. Cumulative adds
elapsed and archive times over four successful blocks. Training
excludes restart checks, evaluation and archiving.

|Seed|Reader|Setup|Restore|Replay|Split|Train|Probes|Save|Elapsed|Archive|Cumulative|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|2.21|3.86|50.47|7.68|232.50|61.70|38.44|396.94|42.07|1687.91|
|7612|sequence|2.23|3.88|50.33|5.63|161.86|58.43|10.31|292.76|16.62|1258.38|
|7613|packet|2.21|3.88|50.40|7.77|234.28|61.73|10.59|370.94|16.83|1619.98|
|7613|sequence|2.22|3.90|49.37|7.12|166.97|58.60|4.33|292.60|9.32|1238.16|
|7614|packet|2.17|3.89|49.93|8.26|233.93|61.62|4.29|364.17|10.42|1513.10|
|7614|sequence|2.19|3.89|50.44|5.64|165.94|58.55|9.84|296.58|17.33|1253.92|

Using cumulative seconds and newly retained familiar groups on
fresh tables, 7612 yielded 0.325 groups per second for packet and
0.240 for sequence. On 7614 only sequence had a positive rate
(0.023). Both rates on 7613 and all omitted rates were zero.
The direction varies with the seed.

The first concurrent sequence attempts for 7613 and 7614 yielded
to a resource guard after about 367 seconds. The specific trigger
was unrecorded. Neither produced an endpoint. Separate retries
from the same 36,864 parents reproduced the saved model, training
interval and probe records at 39,936, 43,008 and 46,080 excluding
clocks. The table excludes that interrupted wall time, queues
and independent checks. Resource sharing differed across runs.

Follow the [schedule and generator](../../SUBSTEPS.md), the
[oracle](../../../../../sss/suites/ascii_school/reader_compose.py),
the [runner](../../../../../sss_integration/reader_substeps_compare.py)
at `9b093bd` and [reducer](../../../../../tools/residual/reader_substeps_compare.py)
at `44b28aa`. Sequence aggregates for [7612](compare-7612-sequence-staged-49152.json),
[7613](compare-7613-sequence-staged-49152.json) and
[7614](compare-7614-sequence-staged-49152.json) complete the
[paired report](../../../../../tools/residual/reader_substeps_switch.py).
The [overlap audit](../../../../../tools/residual/reader_substeps_native_pairs.py)
checks the [counts](native-pairs.json) against public histories and
hashes. Exact overlaps require the original private success masks.
No blind data were accessed. Direct and interleaved contrasts
remain separate.

```sh
python -BS -m tools.residual.reader_substeps_native_pairs
python -BS -m unittest sss_tests.test_reader_substep_native_pairs sss_tests.test_reader_substep_switch
```
