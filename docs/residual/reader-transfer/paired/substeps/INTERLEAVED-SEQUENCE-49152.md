# Sequence readers after 49,152 updates of staged or interleaved practice

**Two interleaved readers could complete most fresh BA
requests when an external caller asked for one read at
a time. Neither retained enough to pass.** With a caller
that translated the first value into a key, seeds 7612 and
7613 got both reads right on 556 and 568 of 576 originals.
Seed 7614 got four right. No reader in either schedule
retained a strict BA group when given both operations
in a single prompt.

This [registered comparison](../../SUBSTEPS.md#pair-the-final-schedule-readings)
starts each pair from the same weights. All readers received
393,216 examples counting repeats and 39,321,600 positions.
Staged practice used 12,288 updates each for one read (V)
and field choice (F), then 24,576 for composition (C).
Interleaved practice repeated V, F, C, C from the start.
The schedules used the same minibatches in the same order
within each task. They differed in when each task occurred.
BA, the order B followed by A, was absent from training.
The familiar programs were AA, AB and BB.

## What survived from [36,864](INTERLEAVED-SEQUENCE-36864.md) to 49,152?

Staging retained 302 more fresh familiar groups for 7612,
two fewer for 7613 and 29 more for 7614. The seed directions
disagree. For 7612 staging won on all 48 tables and retained
0.253 groups per runner second. Its advantage persists even
when counting just the original, changed key and reordered
rows. At least 1,194 more groups passed those three views at
both readings. For 7613 the bounds on this difference include
zero.

A group passes only if all [six responses](../BA-VIEWS.md)
are correct through the stop. Retention requires passing at
both readings. Differences are staged minus interleaved.
Practice uses 64 tables. Validation and fresh each use 48
other tables with 1,728 familiar groups and 576 BA groups.
Both development panels were scored repeatedly. Two thirds
of familiar groups have an edit that asks for BA.

|Panel|Family|7612|7613|7614|Min|Max|Consistent sign favors|
|---:|---:|---:|---:|---:|---:|---:|---:|
|practice|familiar|482|-4|41|-4|482|unresolved|
|practice|omitted|0|0|0|0|0|unresolved|
|validation|familiar|326|-1|51|-1|326|unresolved|
|validation|omitted|0|0|0|0|0|unresolved|
|fresh|familiar|302|-2|29|-2|302|unresolved|
|fresh|omitted|0|0|0|0|0|unresolved|

Both, Staged only, Control only and Neither partition each
panel by retention. New counts retained groups that failed
at 24,576, including possible recoveries. Wins and ties
compare retained counts per table. SD is the sample standard
deviation of those differences. Tables, panels and edits
do not increase the number of independent training seeds.

|Seed|Panel|Family|Both|Staged only|Control only|Neither|Staged new|Control new|Staged wins|Ties|Control wins|SD|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|familiar|0|482|0|1822|482|0|64|0|0|2.06|
|7612|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7612|validation|familiar|0|326|0|1402|326|0|48|0|0|2.22|
|7612|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7612|fresh|familiar|0|302|0|1426|302|0|48|0|0|2.07|
|7612|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7613|practice|familiar|0|0|4|2300|0|4|0|60|4|0.24|
|7613|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7613|validation|familiar|0|0|1|1727|0|1|0|47|1|0.14|
|7613|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7613|fresh|familiar|0|0|2|1726|0|2|0|46|2|0.20|
|7613|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7614|practice|familiar|0|41|0|2263|41|0|31|33|0|0.78|
|7614|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7614|validation|familiar|0|51|0|1677|51|0|29|19|0|1.06|
|7614|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7614|fresh|familiar|0|29|0|1699|29|0|23|25|0|0.74|
|7614|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|

## Did the readers acquire the practiced requests?

None met the two-reading acquisition rule. Staged 7612 had
already answered 1,573 fresh originals correctly at 36,864,
but its 2,129 practice successes fell short of 95%. It met
both cutoffs at the last reading only. Staged 7614 lost
ground on practice and fresh tables.

Interleaved 7612 and 7614 stalled, as did staged 7613.
Interleaved 7613 improved from 138 to 1,228 fresh familiar
answers over the second half of training. Of 115 strict
groups at the endpoint, 113 were new since 36,864.

The [stall rule](../../SUBSTEPS-STALLS.md#when-to-investigate)
uses the last two full multiples of 12,288 composition
updates. First step gives the earlier reading in total
updates. The second reading is at 49,152. Practice and
Fresh count correct familiar originals out of 2,304 and
1,728. The two gates require at least 90% strict retention
on each development panel over the final two save boundaries.

|Seed|Schedule|First step|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|Familiar gate|BA gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|36864|2129|1573|2287|1675|False|False|False|False|
|7612|interleaved|24576|200|129|244|140|True|False|False|False|
|7613|staged|36864|317|166|540|202|True|False|False|False|
|7613|interleaved|24576|207|138|1741|1228|False|False|False|False|
|7614|staged|36864|1901|1422|1526|1112|False|False|False|False|
|7614|interleaved|24576|192|144|199|153|True|False|False|False|

### Exact responses and locations

Practice, Replay and Fresh count correct stopped originals
on practice, validation and fresh tables. All remaining
columns use fresh tables. Kept, Lost and Gained compare
strict groups with 36,864. Row 1 and Row 2 count native
top locations at blocks four and six. Exact there requires
both locations and the stopped answer correct. Margin
compares the true symbol logit with the best alternative.

|Seed|Schedule|Family|Practice|Replay|Fresh|Strict|Kept|Lost|Gained|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|2287|1697|1675|506|302|76|204|1720|1697|1696|1669|1728|9.75|
|7612|staged|omitted|23|18|17|1|0|0|1|482|5|5|5|576|-11.07|
|7612|interleaved|familiar|244|144|140|0|0|0|0|1726|125|125|43|1728|-0.49|
|7612|interleaved|omitted|81|50|47|0|0|0|0|575|11|11|2|576|-1.00|
|7613|staged|familiar|540|173|202|0|0|0|0|1714|146|145|27|1728|-1.09|
|7613|staged|omitted|50|49|47|0|0|0|0|243|15|4|1|576|-1.29|
|7613|interleaved|familiar|1741|1227|1228|115|2|3|113|1718|1510|1510|1212|1727|1.22|
|7613|interleaved|omitted|84|71|68|1|0|0|1|241|103|94|44|576|-3.95|
|7614|staged|familiar|1526|1163|1112|74|29|188|45|1653|1208|1201|1092|1728|1.48|
|7614|staged|omitted|28|18|16|0|0|0|0|516|0|0|0|576|-5.69|
|7614|interleaved|familiar|199|149|153|0|0|0|0|148|147|9|2|1728|-0.34|
|7614|interleaved|omitted|61|45|43|0|0|0|0|49|0|0|0|576|-0.34|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|1553|530|326|
|7612|validation|omitted|-32|1|0|
|7612|fresh|familiar|1535|506|302|
|7612|fresh|omitted|-30|1|0|
|7613|validation|familiar|-1054|-101|-1|
|7613|validation|omitted|-22|0|0|
|7613|fresh|familiar|-1026|-115|-2|
|7613|fresh|omitted|-21|-1|0|
|7614|validation|familiar|1014|95|51|
|7614|validation|omitted|-27|0|0|
|7614|fresh|familiar|959|74|29|
|7614|fresh|omitted|-27|0|0|

### All transitions for interleaved practice

|Seed|Programs|Panel|N|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|practice|2304|244|0|0|0|0|
|7612|familiar|validation|1728|144|0|0|0|0|
|7612|familiar|fresh|1728|140|0|0|0|0|
|7612|omitted|practice|768|81|0|0|0|0|
|7612|omitted|validation|576|50|0|0|0|0|
|7612|omitted|fresh|576|47|0|0|0|0|
|7613|familiar|practice|2304|1741|202|4|6|198|
|7613|familiar|validation|1728|1227|101|1|7|100|
|7613|familiar|fresh|1728|1228|115|2|3|113|
|7613|omitted|practice|768|84|2|0|1|2|
|7613|omitted|validation|576|71|0|0|0|0|
|7613|omitted|fresh|576|68|1|0|0|1|
|7614|familiar|practice|2304|199|0|0|0|0|
|7614|familiar|validation|1728|149|0|0|0|0|
|7614|familiar|fresh|1728|153|0|0|0|0|
|7614|omitted|practice|768|61|0|0|0|0|
|7614|omitted|validation|576|45|0|0|0|0|
|7614|omitted|fresh|576|43|0|0|0|0|

## Where did the answers fail?

Interleaved 7612 located the first row on 575 of 576 fresh
BA originals. Its first trace head found 574. At the second
read those counts fell to 11 and four. Only two of the 11
with both top locations correct produced the right answer.
All 576 responses stopped correctly.

For 7613 the second location was right on 1,510 of 1,728
familiar originals and 103 of 576 BA originals. Even the
first location fell to 241 of 576 on BA. Seed 7614 struggled
at the first location on both families. The recorded top
locations cannot show which intermediate key a reader used.

Within interleaved practice the two Exact columns count
successes when both locations were right and when only the
first was right. Trace 1 and Trace 2 use auxiliary heads.
The next table follows all 576 fresh BA originals through
the network. Key and order distances measure changes in
state after the corresponding edits.

|Seed|Programs|Row 1|Row 2|Both|Exact|First only|Exact|Trace 1|Trace 2|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1726|125|125|43|1601|97|1725|149|1728|-0.491|
|7612|omitted|575|11|11|2|564|45|574|4|576|-0.999|
|7613|familiar|1718|1510|1510|1212|208|15|1719|959|1727|1.217|
|7613|omitted|241|103|94|44|147|11|238|51|576|-3.952|
|7614|familiar|148|147|9|2|139|20|143|158|1728|-0.337|
|7614|omitted|49|0|0|0|49|2|11|23|576|-0.336|

|Seed|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Margin|Key distance|Order distance|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2|42|23|575|0|51|-0.68|1415.6|559.5|
|7612|4|575|0|574|0|41|-1.32|4851.9|1317.1|
|7612|6|177|11|299|4|38|-1.11|5531.1|1680.0|
|7612|8|243|27|322|2|47|-1.00|5725.3|2153.2|
|7613|2|6|38|233|24|0|-1.65|316.9|1156.8|
|7613|4|241|25|238|24|30|-2.64|4153.1|2349.0|
|7613|6|17|103|189|51|56|-4.35|10706.4|7911.8|
|7613|8|113|36|194|50|68|-3.95|26500.8|20818.4|
|7614|2|16|31|11|36|44|-0.54|27460.4|4270.3|
|7614|4|49|4|11|32|48|-0.51|27270.2|4250.3|
|7614|6|42|0|28|23|48|-0.44|26777.4|4186.7|
|7614|8|26|31|20|25|43|-0.34|25441.4|4149.7|

### Edits and controls

Key and operation changes require different answers. Order
and alternative paths preserve them. Each edit column counts
both responses correct. Flips count changes including stops.
Distinct and Mode give response diversity and the most
frequent response count over all six views.

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|1624|1719|1111|1687|1090|1323|1647|73|1109|614|12|934|
|7612|staged|omitted|1|550|17|537|16|181|8|179|17|556|12|331|
|7612|interleaved|familiar|10|1184|12|1175|3|603|100|480|99|631|11|4705|
|7612|interleaved|omitted|1|413|2|367|1|217|29|136|29|213|11|1669|
|7613|staged|familiar|30|1603|11|1263|13|1447|67|1281|22|1577|12|1444|
|7613|staged|omitted|4|521|1|231|5|443|10|416|4|529|12|503|
|7613|interleaved|familiar|875|1659|587|1457|665|1621|985|610|691|907|13|1051|
|7613|interleaved|omitted|10|533|53|359|47|513|11|426|61|503|12|349|
|7614|staged|familiar|705|1650|486|1617|536|1152|912|634|577|1007|12|1275|
|7614|staged|omitted|1|544|10|527|4|64|4|246|13|549|12|464|
|7614|interleaved|familiar|8|426|4|225|0|144|144|99|110|398|3|9109|
|7614|interleaved|omitted|0|166|0|61|0|18|36|53|32|164|3|2935|

Interleaved 7613 changed 533 BA responses when the key
changed. Only ten pairs were correct on both requests. It
also changed 426 responses after reordering alone. Seed
7614 produced just three distinct responses over the BA
views. Its 36 correct order pairs came with zero correct
key pairs. The solver passed all 576 strict groups. The
reversed program passed 11, more than any reader here.

The next two tables give interleaved results first on originals
and then on strict groups for the solver and shortcuts.
Shift uses another table's output, AB a fixed program and
Reverse the opposite operation order. Gate refers to the
reader. The final table compares AB and BA on the same key
when the two correct answers coincide or differ.

|Seed|Programs|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|144|144|156|238|129|144|576|1220|
|7612|omitted|576|48|48|55|43|53|38|68|68|
|7613|familiar|1728|144|144|149|238|129|144|576|1220|
|7613|omitted|576|48|48|49|43|53|38|68|68|
|7614|familiar|1728|144|0|152|238|129|144|576|1220|
|7614|omitted|576|48|0|39|43|53|38|68|68|

|Seed|Programs|Distinct|Mode|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|Gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|11|4705|1728|0|0|0|0|0|0|0|33|False|
|7612|omitted|11|1669|576|0|0|0|0|0|0|0|11|False|
|7613|familiar|13|1051|1728|0|0|0|0|0|0|0|33|False|
|7613|omitted|12|349|576|0|0|0|0|0|0|0|11|False|
|7614|familiar|3|9109|1728|0|0|0|0|0|0|0|33|False|
|7614|omitted|3|2935|576|0|0|0|0|0|0|0|11|False|

|Seed|Endpoints|N|Flips|Both|
|---:|---:|---:|---:|---:|
|7612|equal|68|44|2|
|7612|different|508|355|3|
|7613|equal|68|63|4|
|7613|different|508|476|40|
|7614|equal|68|8|7|
|7614|different|508|70|0|

## If the program stays fixed

This [descriptive audit](../../SUBSTEPS.md#how-much-of-the-practiced-computation-survives-edits)
compares the original, a changed key and a reordered table.
Three requires all three stopped responses correct. Also
located adds both native top locations on the original.
Kept three requires all three views at both readings.
Both wrong flips counts changes of response on key edits
when neither response was correct. Same wrong counts a
repeated wrong response on reordered rows.

|Seed|Panel|Family|Schedule|Exact|Key pair|Order pair|Both wrong flips|Same wrong|Three|Also located|Kept three|Kept six|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|familiar|staged|2287|2271|2236|0–1|4|2220–2236|2218–2236|1766–1965|482|
|7612|practice|familiar|interleaved|244|16|168|1151–1607|1521|0–16|0–16|0–12|0|
|7612|practice|omitted|staged|23|1|10|687–723|546|0–1|0–1|0–1|0|
|7612|practice|omitted|interleaved|81|3|56|375–531|535|0–3|0–3|0–3|0|
|7612|validation|familiar|staged|1697|1666|1652|0|1|1621–1652|1620–1652|1234–1427|326|
|7612|validation|familiar|interleaved|144|11|107|945–1211|1138|0–11|0–11|0–3|0|
|7612|validation|omitted|staged|18|1|6|514–541|400|1|0–1|0–1|0|
|7612|validation|omitted|interleaved|50|2|41|285–381|393|0–2|0–2|0–2|0|
|7612|fresh|familiar|staged|1675|1624|1647|0–2|8|1596–1624|1590–1624|1204–1431|302|
|7612|fresh|familiar|interleaved|140|10|100|914–1174|1148|0–10|0–10|0–10|0|
|7612|fresh|omitted|staged|17|1|8|517–543|389|1|0–1|0–1|0|
|7612|fresh|omitted|interleaved|47|1|29|320–412|411|0–1|0–1|0–1|0|
|7613|practice|familiar|staged|540|141|142|1218–1365|419|0–141|0–94|0–44|0|
|7613|practice|familiar|interleaved|1741|1322|1429|56–144|146|1010–1322|992–1322|4–375|4|
|7613|practice|omitted|staged|50|3|17|604–671|171|0–3|0–2|0–3|0|
|7613|practice|omitted|interleaved|84|12|22|562–612|207|2–12|0–12|0–4|0|
|7613|validation|familiar|staged|173|20|44|1266–1402|374|0–20|0–12|0–11|0|
|7613|validation|familiar|interleaved|1227|870|966|54–144|132|609–870|596–870|1–291|1|
|7613|validation|omitted|staged|49|3|10|442–481|132|0–3|0–2|0–2|0|
|7613|validation|omitted|interleaved|71|9|10|403–443|119|0–9|0–9|0–2|0|
|7613|fresh|familiar|staged|202|30|67|1229–1354|380|0–30|0–27|0–15|0|
|7613|fresh|familiar|interleaved|1228|875|985|78–147|133|632–875|616–875|2–258|2|
|7613|fresh|omitted|staged|47|4|10|431–486|150|0–4|0–1|0–4|0|
|7613|fresh|omitted|interleaved|68|10|11|407–450|139|1–10|0–10|0–2|0|
|7614|practice|familiar|staged|1526|1014|1258|175–266|269|746–1014|723–1014|41–1014|41|
|7614|practice|familiar|interleaved|199|7|187|125–509|1952|0–7|0|0|0|
|7614|practice|omitted|staged|28|4|5|674–716|423|0–4|0–2|0|0|
|7614|practice|omitted|interleaved|61|2|55|82–200|630|0–2|0|0|0|
|7614|validation|familiar|staged|1163|779|943|104–181|214|559–779|534–779|51–779|51|
|7614|validation|familiar|interleaved|149|4|138|98–388|1495|0–4|0|0|0|
|7614|validation|omitted|staged|18|0|7|505–540|332|0|0|0|0|
|7614|validation|omitted|interleaved|45|1|41|57–145|486|0–1|0|0|0|
|7614|fresh|familiar|staged|1112|705|912|131–209|182|505–705|485–705|29–705|29|
|7614|fresh|familiar|interleaved|153|8|144|128–418|1485|0–8|0–2|0|0|
|7614|fresh|omitted|staged|16|1|4|513–543|326|0–1|0|0–1|0|
|7614|fresh|omitted|interleaved|43|0|36|80–166|487|0|0|0|0|

The lower and upper bounds refer to staged minus interleaved
for Kept three. A range reflects missing joint counts.
The six-view difference uses observed intersections.

|Seed|Panel|Family|Lower bound|Upper bound|Six-view gain|
|---:|---:|---:|---:|---:|---:|
|7612|practice|familiar|1754|1965|482|
|7612|practice|omitted|-3|1|0|
|7612|validation|familiar|1231|1427|326|
|7612|validation|omitted|-2|1|0|
|7612|fresh|familiar|1194|1431|302|
|7612|fresh|omitted|-1|1|0|
|7613|practice|familiar|-375|40|-4|
|7613|practice|omitted|-4|3|0|
|7613|validation|familiar|-291|10|-1|
|7613|validation|omitted|-2|2|0|
|7613|fresh|familiar|-258|13|-2|
|7613|fresh|omitted|-2|4|0|
|7614|practice|familiar|41|1014|41|
|7614|practice|omitted|0|0|0|
|7614|validation|familiar|51|779|51|
|7614|validation|omitted|0|0|0|
|7614|fresh|familiar|29|705|29|
|7614|fresh|omitted|0|1|0|

Across all four programs, Lost and Gained refer to
correctness before and after reordering at 49,152.

|Seed|Panel|Schedule|N|Original|Reordered|Both|Lost|Gained|Lost familiar|Lost BA|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|staged|3072|2310|2282|2246|64|36|51|13|
|7612|practice|interleaved|3072|325|297|224|101|73|76|25|
|7613|practice|staged|3072|590|346|159|431|187|398|33|
|7613|practice|interleaved|3072|1825|1796|1451|374|345|312|62|
|7614|practice|staged|3072|1554|1563|1263|291|300|268|23|
|7614|practice|interleaved|3072|260|266|242|18|24|12|6|
|7612|validation|staged|2304|1715|1694|1658|57|36|45|12|
|7612|validation|interleaved|2304|194|199|148|46|51|37|9|
|7613|validation|staged|2304|222|204|54|168|150|129|39|
|7613|validation|interleaved|2304|1298|1295|976|322|319|261|61|
|7614|validation|staged|2304|1181|1148|950|231|198|220|11|
|7614|validation|interleaved|2304|194|195|179|15|16|11|4|
|7612|fresh|staged|2304|1692|1709|1655|37|54|28|9|
|7612|fresh|interleaved|2304|187|173|129|58|44|40|18|
|7613|fresh|staged|2304|249|250|77|172|173|135|37|
|7613|fresh|interleaved|2304|1296|1294|996|300|298|243|57|
|7614|fresh|staged|2304|1128|1180|916|212|264|200|12|
|7614|fresh|interleaved|2304|196|190|180|16|10|9|7|

## Single reads, field choice and externally sequenced calls

The difference between answering now and retaining an
answer is clearest for interleaved 7613. With the caller
translating a value, 536 strict fresh groups passed at
36,864 and 547 at 49,152. Only 510 passed both times.
The replay panel retained 482. Each needed at least 519.
Shifting the returned key gave zero correct final answers
on the fresh originals. Reusing the initial key gave 37.

With a direct request for the next key the same reader
retained 474 fresh groups. Neither form of the first call
passed for any seed. Field selection also remained weak.
Across the three interleaved readers only 7612 solved even
one strict conflict group.

The first table counts strict groups on 1,152 fresh requests
per prompt and 1,072 conflicting field choices. Supplied BA
requires two correct calls across every view of a group.
Shift and Start score final answers on originals after
offsetting the emitted key or reusing the starting key.
The next table counts stopped originals for interleaved practice
except for Conflict strict and Path strict.

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|0|0|0|0|0|0|75|
|7612|interleaved|1060|1|1056|1|493|1|40|
|7613|staged|0|0|0|0|0|0|47|
|7613|interleaved|1119|0|1058|0|517|1|37|
|7614|staged|0|0|0|0|0|0|52|
|7614|interleaved|0|0|0|0|0|48|39|

|Seed|Value|Destination|Next key|Conflict strict|Final|Shift|Original|Path strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|1132|98|1131|1|553|1|40|493|
|7613|1144|101|1129|0|559|1|37|517|
|7614|92|96|96|0|48|48|39|0|

### Which externally sequenced paths lasted?

Use both calls on every view at 36,864 and 49,152.
The [direct controls and definitions](CALLS-49152.md)
use the same gate. Replay kept is on the original validation
tables. Prior, Now, Kept, Lost and New are strict BA groups
on the fresh panel. First, Both and Final only count fresh
originals at 49,152. A correct final answer after a wrong
first call appears under Final only. Prompt 26 requires
translating the value into a key. Prompt 30 requests the
key explicitly. Both conditions supply the program externally.

|Seed|Schedule|First prompt|Replay kept|Prior|Now|Kept|Lost|New|Native kept|First|Both|Final only|Shift|Start|Path gate|Native gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|26|0|0|0|0|0|0|0|36|1|36|52|75|False|False|
|7612|staged|30|0|0|0|0|0|0|0|0|0|0|0|75|False|False|
|7612|interleaved|26|206|228|497|206|22|291|0|565|556|0|1|40|False|False|
|7612|interleaved|30|195|228|493|206|22|287|0|562|553|0|1|40|False|False|
|7613|staged|26|0|0|0|0|0|0|0|39|4|44|48|47|False|False|
|7613|staged|30|0|0|0|0|0|0|0|0|0|0|0|47|False|False|
|7613|interleaved|26|482|536|547|510|26|37|0|571|568|0|0|37|False|False|
|7613|interleaved|30|444|528|517|474|54|43|0|562|559|0|1|37|False|False|
|7614|staged|26|0|0|0|0|0|0|0|48|4|49|44|52|False|False|
|7614|staged|30|0|0|0|0|0|0|0|0|0|0|0|52|False|False|
|7614|interleaved|26|0|0|0|0|0|0|0|50|4|39|45|39|False|False|
|7614|interleaved|30|0|0|0|0|0|0|0|48|3|45|48|39|False|False|

Each interval spans 3,072 updates. C loss is the mean
answer and stop loss for composition practice. Row through
New describe single-value requests on the fresh panel.

|Seed|Step|C loss|Row|Symbol|Stop|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|39936|1.2599|1143|1085|1152|1085|885|616|143|269|
|7612|43008|1.2581|1151|1102|1151|1101|924|741|144|183|
|7612|46080|1.2583|1151|1107|1152|1107|959|776|148|183|
|7612|49152|1.2581|1149|1132|1152|1132|1060|879|80|181|
|7613|39936|0.8341|1152|1147|1152|1147|1130|1084|22|46|
|7613|43008|0.7794|1150|1143|1152|1143|1108|1087|43|21|
|7613|46080|0.6731|1139|1128|1152|1128|1032|1000|108|32|
|7613|49152|0.5881|1149|1144|1152|1144|1119|1004|28|115|
|7614|39936|1.2538|97|96|1152|96|0|0|0|0|
|7614|43008|1.2564|100|96|1152|96|0|0|0|0|
|7614|46080|1.2537|100|91|1152|91|0|0|0|0|
|7614|49152|1.2503|101|92|1152|92|0|0|0|0|

## Retained fresh groups per second

Runner time includes restart, evaluation and save. Relay
is separate and can overlap the save. Use each history's
own seconds. Neither measure includes time queued between
launches. V, F and C count updates. The second table uses
the measured intersections above.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|49152|12288|12288|24576|39321600|653.02|1192.98|65.40|
|7612|interleaved|49152|12288|12288|24576|39321600|673.39|1205.94|59.61|
|7613|staged|49152|12288|12288|24576|39321600|659.82|1186.87|51.29|
|7613|interleaved|49152|12288|12288|24576|39321600|669.11|1201.43|61.41|
|7614|staged|49152|12288|12288|24576|39321600|659.51|1192.51|61.41|
|7614|interleaved|49152|12288|12288|24576|39321600|672.84|1212.29|64.21|

|Seed|Schedule|Family|Kept|New retained|Run s|Kept/s|New retained/s|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|302|302|1192.98|0.253148|0.253148|
|7612|staged|omitted|0|0|1192.98|0.000000|0.000000|
|7612|interleaved|familiar|0|0|1205.94|0.000000|0.000000|
|7612|interleaved|omitted|0|0|1205.94|0.000000|0.000000|
|7613|staged|familiar|0|0|1186.87|0.000000|0.000000|
|7613|staged|omitted|0|0|1186.87|0.000000|0.000000|
|7613|interleaved|familiar|2|2|1201.43|0.001665|0.001665|
|7613|interleaved|omitted|0|0|1201.43|0.000000|0.000000|
|7614|staged|familiar|29|29|1192.51|0.024319|0.024319|
|7614|staged|omitted|0|0|1192.51|0.000000|0.000000|
|7614|interleaved|familiar|0|0|1212.29|0.000000|0.000000|
|7614|interleaved|omitted|0|0|1212.29|0.000000|0.000000|

For interleaved practice, Low and High bound new retained groups
from the public totals alone. Charged adds the whole relay
time to runner time. The last three timing columns cover
the four blocks. The others cover only the final block.

|Seed|Programs|Low|High|Low/s|High/s|Charged low/s|Charged high/s|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|0|0|0.0000|0.0000|0.0000|0.0000|
|7612|omitted|0|0|0.0000|0.0000|0.0000|0.0000|
|7613|familiar|2|2|0.0017|0.0017|0.0016|0.0016|
|7613|omitted|0|0|0.0000|0.0000|0.0000|0.0000|
|7614|familiar|0|0|0.0000|0.0000|0.0000|0.0000|
|7614|omitted|0|0|0.0000|0.0000|0.0000|0.0000|

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Elapsed|Archive|All train|All elapsed|All archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2.22|3.86|49.05|7.13|168.57|58.45|10.26|299.61|17.63|673.39|1205.94|59.61|
|7613|2.19|3.86|50.40|5.63|166.56|58.49|10.04|297.26|16.83|669.11|1201.43|61.41|
|7614|2.23|3.87|49.05|7.20|168.15|58.44|10.09|299.13|14.93|672.84|1212.29|64.21|

## Reproduction

All three final interleaved blocks passed boundary replay,
split restart, independent CPU checks and archive readback.
The paired reduction verified all 18 saved inputs. The
[two-call audit](../../../../../tools/residual/reader_substeps_calls.py)
checks the retained intersections for both prompts. These
are development results only.

Use the [comparison runner](../../SUBSTEPS.md#rebuild-the-panels-and-compare-schedules)
at `9b093bd` and the [schedule audit](../../../../../tools/residual/reader_substeps_schedule_pairs.py).
These [paired counts](schedule-pairs-sequence-interleaved.json) come from three saved
boundaries per arm. Original group flags remain private.
The public checks verify the endpoints, transitions and
bounds. They cannot recover the underlying group assignments.

[7612](compare-7612-sequence-interleaved-49152.json) · [7613](compare-7613-sequence-interleaved-49152.json) · [7614](compare-7614-sequence-interleaved-49152.json)

```sh
python -BS -m tools.residual.reader_substeps_schedule_pairs sequence interleaved
python -BS -m tools.residual.reader_substeps_schedule_edits sequence interleaved
python -BS -m tools.residual.reader_substeps_calls sequence interleaved
python -BS -m tools.residual.reader_substeps_trajectories sequence interleaved
python -BS -m unittest sss_tests.test_reader_substep_interleaved_sequence_49152
```
