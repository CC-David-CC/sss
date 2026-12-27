# Packet readers after 49,152 updates of staged or interleaved practice

**Interleaving preserved enough single reads for one
externally controlled BA solution. No reader retained a
strict BA group when given both operations at once.** For
7612 an external caller translating the first value into a
key retained 536 of 576 fresh groups and 546 on replay.
Only this seed and this form of the first call cleared
90% retention on both panels. The caller chose the order,
translated a symbol and issued a second request.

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

## What survived from [36,864](INTERLEAVED-PACKET-36864.md) to 49,152?

Staging retained 21 more fresh familiar groups for 7612.
The schedules tied at zero for 7613. Interleaving retained
213 more for 7614, winning on all 48 fresh tables for that
seed. The directions disagree across seeds. For 7612
the rates were close, 0.3534 and 0.3528 familiar groups
per runner second. For 7614 the rates were zero and 0.1390.

A group passes only if all [six responses](../BA-VIEWS.md)
are correct through the stop. Retention requires passing at
both readings. Differences are staged minus interleaved.
Practice uses 64 tables. Validation and fresh each use 48
other tables with 1,728 familiar groups and 576 BA groups.
Both development panels were scored repeatedly. Two thirds
of familiar groups have an edit that asks for BA.

|Panel|Family|7612|7613|7614|Min|Max|Consistent sign favors|
|---:|---:|---:|---:|---:|---:|---:|---:|
|practice|familiar|-2|0|-283|-283|0|unresolved|
|practice|omitted|0|0|0|0|0|unresolved|
|validation|familiar|25|0|-206|-206|25|unresolved|
|validation|omitted|0|0|0|0|0|unresolved|
|fresh|familiar|21|0|-213|-213|21|unresolved|
|fresh|omitted|0|0|0|0|0|unresolved|

Both, Staged only, Control only and Neither partition each
panel by retention. New counts retained groups that failed
at 24,576, including possible recoveries. Wins and ties
compare retained counts per table. SD is the sample standard
deviation of those differences. Tables, panels and edits
do not increase the number of independent training seeds.

|Seed|Panel|Family|Both|Staged only|Control only|Neither|Staged new|Control new|Staged wins|Ties|Control wins|SD|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|familiar|703|43|45|1513|746|668|17|25|22|1.38|
|7612|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7612|validation|familiar|516|48|23|1141|564|504|18|21|9|1.96|
|7612|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7612|fresh|familiar|480|69|48|1131|549|485|17|17|14|2.86|
|7612|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7613|practice|familiar|0|0|0|2304|0|0|0|64|0|0.00|
|7613|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7613|validation|familiar|0|0|0|1728|0|0|0|48|0|0.00|
|7613|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7613|fresh|familiar|0|0|0|1728|0|0|0|48|0|0.00|
|7613|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7614|practice|familiar|0|0|283|2021|0|283|0|0|64|1.51|
|7614|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7614|validation|familiar|0|0|206|1522|0|206|0|0|48|1.58|
|7614|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7614|fresh|familiar|0|0|213|1515|0|213|0|0|48|1.37|
|7614|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|

## Did the readers acquire the practiced requests?

Only staged 7612 met the two-reading acquisition rule.
Interleaved 7612 reached both thresholds at the endpoint,
having missed them at its first 12,288 composition updates.
The acquisition and retention intervals differ because
the interleaved schedule includes other tasks throughout.

Both versions of 7613 stalled. Seed 7614 escaped the stall
flag with interleaving but fell from 1,545 to 1,369 fresh
familiar answers over the last block. Its retained advantage
survives a narrower test. Requiring the original, changed
key and reordered table at both readings gives interleaving
at least 604 more familiar groups for 7614.

The [stall rule](../../SUBSTEPS-STALLS.md#when-to-investigate)
uses the last two full multiples of 12,288 composition
updates. First step gives the earlier reading in total
updates. The second reading is at 49,152. Practice and
Fresh count correct familiar originals out of 2,304 and
1,728. The two gates require at least 90% strict retention
on each development panel over the final two save boundaries.

|Seed|Schedule|First step|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|Familiar gate|BA gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|36864|2302|1727|2288|1693|False|True|False|False|
|7612|interleaved|24576|1389|975|2301|1680|False|False|False|False|
|7613|staged|36864|285|164|410|170|True|False|False|False|
|7613|interleaved|24576|190|143|418|293|True|False|False|False|
|7614|staged|36864|222|144|310|170|True|False|False|False|
|7614|interleaved|24576|405|226|1861|1369|False|False|False|False|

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
|7612|staged|familiar|2288|1716|1693|853|549|45|304|1708|1709|1708|1693|1713|12.33|
|7612|staged|omitted|304|232|246|78|0|1|78|565|260|260|236|575|-2.58|
|7612|interleaved|familiar|2301|1697|1680|584|528|62|56|1728|1721|1721|1680|1690|10.71|
|7612|interleaved|omitted|48|36|48|4|0|0|4|576|0|0|0|564|-8.01|
|7613|staged|familiar|410|177|170|0|0|0|0|1725|152|152|23|1728|-0.62|
|7613|staged|omitted|55|42|47|0|0|0|0|506|0|0|0|576|-0.97|
|7613|interleaved|familiar|418|286|293|0|0|0|0|1728|863|863|195|1728|-0.59|
|7613|interleaved|omitted|61|38|43|0|0|0|0|483|17|15|3|576|-6.53|
|7614|staged|familiar|310|150|170|0|0|0|0|1720|159|158|12|1728|-0.54|
|7614|staged|omitted|56|41|52|0|0|0|0|189|1|0|0|576|-0.67|
|7614|interleaved|familiar|1861|1348|1369|270|213|188|57|1728|1397|1397|1342|1728|5.47|
|7614|interleaved|omitted|52|34|42|1|0|0|1|526|4|4|2|576|-3.37|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|19|286|25|
|7612|validation|omitted|196|69|0|
|7612|fresh|familiar|13|269|21|
|7612|fresh|omitted|198|74|0|
|7613|validation|familiar|-109|0|0|
|7613|validation|omitted|4|0|0|
|7613|fresh|familiar|-123|0|0|
|7613|fresh|omitted|4|0|0|
|7614|validation|familiar|-1198|-263|-206|
|7614|validation|omitted|7|0|0|
|7614|fresh|familiar|-1199|-270|-213|
|7614|fresh|omitted|10|-1|0|

### All transitions for interleaved practice

|Seed|Programs|Panel|N|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|practice|2304|2301|811|748|48|63|
|7612|familiar|validation|1728|1697|583|539|44|44|
|7612|familiar|fresh|1728|1680|584|528|62|56|
|7612|omitted|practice|768|48|0|0|1|0|
|7612|omitted|validation|576|36|2|0|0|2|
|7612|omitted|fresh|576|48|4|0|0|4|
|7613|familiar|practice|2304|418|1|0|0|1|
|7613|familiar|validation|1728|286|0|0|0|0|
|7613|familiar|fresh|1728|293|0|0|0|0|
|7613|omitted|practice|768|61|0|0|0|0|
|7613|omitted|validation|576|38|0|0|0|0|
|7613|omitted|fresh|576|43|0|0|0|0|
|7614|familiar|practice|2304|1861|389|283|267|106|
|7614|familiar|validation|1728|1348|263|206|196|57|
|7614|familiar|fresh|1728|1369|270|213|188|57|
|7614|omitted|practice|768|52|2|0|2|2|
|7614|omitted|validation|576|34|0|0|1|0|
|7614|omitted|fresh|576|42|1|0|0|1|

## Where did the answers fail?

For interleaved 7612, the first location was correct on
all 576 fresh BA originals. The second was never correct.
The staged reader located both rows 260 times and answered
236 of those correctly. All 78 of its strict BA successes
at 49,152 were new since the prior reading.

The 7613 interleaved reader found both rows on 863 familiar
originals, yet gave a correct stopped answer on only 195
of those. It stopped correctly on every original. This
leaves an answer error even when the top locations line up.
The recorded locations cannot identify which values the
reader actually used.

Within interleaved practice the two Exact columns count
successes when both locations were right and when only the
first was right. Trace 1 and Trace 2 use auxiliary heads.
The next table follows all 576 fresh BA originals through
the network. Key and order distances measure changes in
state after the corresponding edits.

|Seed|Programs|Row 1|Row 2|Both|Exact|First only|Exact|Trace 1|Trace 2|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|1721|1721|1680|7|0|1728|226|1690|10.706|
|7612|omitted|576|0|0|0|576|48|576|0|564|-8.008|
|7613|familiar|1728|863|863|195|865|98|1727|161|1728|-0.587|
|7613|omitted|483|17|15|3|468|30|335|10|576|-6.533|
|7614|familiar|1728|1397|1397|1342|331|27|1728|209|1728|5.473|
|7614|omitted|526|4|4|2|522|33|570|1|576|-3.373|

|Seed|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Margin|Key distance|Order distance|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2|576|0|576|0|44|-2.71|1799.9|1153.1|
|7612|4|576|0|576|0|37|-3.02|9092.7|1243.3|
|7612|6|102|0|27|0|50|-4.27|16764.3|5008.4|
|7612|8|201|0|29|0|48|-8.01|43624.3|15813.4|
|7613|2|0|37|307|14|37|-1.70|217.1|1284.7|
|7613|4|483|5|335|13|39|-3.57|8434.2|3453.7|
|7613|6|27|17|311|10|22|-5.52|11711.0|5975.8|
|7613|8|151|30|302|12|43|-6.53|16247.7|9493.7|
|7614|2|317|21|569|0|48|-2.09|321.5|1156.8|
|7614|4|526|3|570|0|63|-3.50|7209.7|2027.9|
|7614|6|36|4|95|1|53|-3.14|17446.7|6000.5|
|7614|8|35|0|88|0|42|-3.37|25588.8|10866.0|

### Edits and controls

Key and operation changes require different answers. Order
and alternative paths preserve them. Each edit column counts
both responses correct. Flips count changes including stops.
Distinct and Mode give response diversity and the most
frequent response count over all six views.

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|1668|1721|1360|1694|1363|1436|1682|46|1358|366|25|893|
|7612|staged|omitted|105|542|240|554|245|284|205|97|238|338|24|326|
|7612|interleaved|familiar|1662|1728|1159|1676|1151|1539|1657|67|1162|545|26|988|
|7612|interleaved|omitted|8|509|47|526|47|391|32|193|48|527|26|430|
|7613|staged|familiar|15|1424|8|1366|11|1254|100|739|27|1467|12|3007|
|7613|staged|omitted|1|398|4|422|5|376|26|250|7|507|12|1128|
|7613|interleaved|familiar|55|1463|31|1486|33|1364|192|657|121|1037|12|2481|
|7613|interleaved|omitted|1|445|9|496|5|510|22|196|15|497|13|1075|
|7614|staged|familiar|15|947|26|1238|11|909|126|471|29|1437|11|5036|
|7614|staged|omitted|2|423|4|294|1|285|40|186|9|477|11|1044|
|7614|interleaved|familiar|1065|1670|777|1644|843|1414|1319|176|943|608|13|1686|
|7614|interleaved|omitted|3|515|29|524|33|362|20|229|35|522|13|530|

Interleaved 7612 changed its response on 509 BA key edits,
but only eight pairs had both answers right. It changed
193 responses after reordering alone. The solver passed
all 576 strict groups. The reversed program passed 11,
more than any interleaved reader. A change in the response
alone gives little evidence of using the requested key.

The next two tables give interleaved results first on originals
and then on strict groups for the solver and shortcuts.
Shift uses another table's output, AB a fixed program and
Reverse the opposite operation order. Gate refers to the
reader. The final table compares AB and BA on the same key
when the two correct answers coincide or differ.

|Seed|Programs|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|144|0|157|238|129|144|576|1220|
|7612|omitted|576|48|0|41|43|53|38|68|68|
|7613|familiar|1728|144|144|165|238|129|144|576|1220|
|7613|omitted|576|48|48|37|43|53|38|68|68|
|7614|familiar|1728|144|144|159|238|129|144|576|1220|
|7614|omitted|576|48|48|49|43|53|38|68|68|

|Seed|Programs|Distinct|Mode|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|Gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|26|988|1728|0|0|0|0|0|0|0|33|False|
|7612|omitted|26|430|576|0|0|0|0|0|0|0|11|False|
|7613|familiar|12|2481|1728|0|0|0|0|0|0|0|33|False|
|7613|omitted|13|1075|576|0|0|0|0|0|0|0|11|False|
|7614|familiar|13|1686|1728|0|0|0|0|0|0|0|33|False|
|7614|omitted|13|530|576|0|0|0|0|0|0|0|11|False|

|Seed|Endpoints|N|Flips|Both|
|---:|---:|---:|---:|---:|
|7612|equal|68|63|5|
|7612|different|508|472|42|
|7613|equal|68|62|3|
|7613|different|508|454|6|
|7614|equal|68|62|5|
|7614|different|508|473|27|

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
|7612|practice|familiar|staged|2288|2272|2256|0|3|2240–2256|2238–2256|2235–2256|746|
|7612|practice|familiar|interleaved|2301|2298|2296|0|0|2293–2296|2293–2296|2271–2286|748|
|7612|practice|omitted|staged|304|115|258|230–275|372|101–115|86–115|0–2|0|
|7612|practice|omitted|interleaved|48|2|32|589–674|514|0–2|0|0–2|0|
|7612|validation|familiar|staged|1716|1704|1709|0|0|1697–1704|1696–1704|1688–1704|564|
|7612|validation|familiar|interleaved|1697|1680|1693|12–14|1|1676–1680|1675–1680|1653–1680|539|
|7612|validation|omitted|staged|232|87|192|170–199|284|71–87|63–87|0–1|0|
|7612|validation|omitted|interleaved|36|5|23|442–504|383|2–5|0|0|0|
|7612|fresh|familiar|staged|1693|1668|1682|3–10|0|1657–1668|1657–1668|1650–1668|549|
|7612|fresh|familiar|interleaved|1680|1662|1657|30|4|1639–1657|1639–1657|1622–1657|528|
|7612|fresh|omitted|staged|246|105|205|155–189|274|78–105|68–105|0–1|0|
|7612|fresh|omitted|interleaved|48|8|32|421–488|351|4–8|0|0|0|
|7613|practice|familiar|staged|410|82|249|1156–1566|1077|0–82|0–72|0–30|0|
|7613|practice|familiar|interleaved|418|64|285|1235–1532|1194|1–64|0–64|0|0|
|7613|practice|omitted|staged|55|5|27|390–490|414|0–5|0|0–5|0|
|7613|practice|omitted|interleaved|61|4|37|470–584|447|0–4|0–1|0|0|
|7613|validation|familiar|staged|177|23|94|1120–1397|878|0–23|0–22|0–7|0|
|7613|validation|familiar|interleaved|286|45|198|947–1201|859|0–45|0–45|0|0|
|7613|validation|omitted|staged|42|3|27|284–362|308|0–3|0|0–3|0|
|7613|validation|omitted|interleaved|38|2|25|364–436|325|0–2|0|0–1|0|
|7613|fresh|familiar|staged|170|15|100|1099–1403|889|0–15|0–15|0–15|0|
|7613|fresh|familiar|interleaved|293|55|192|932–1197|879|0–55|0–55|0|0|
|7613|fresh|omitted|staged|47|1|26|305–397|300|0–1|0|0–1|0|
|7613|fresh|omitted|interleaved|43|1|22|360–444|358|0–1|0–1|0|0|
|7614|practice|familiar|staged|310|36|208|707–1255|1468|0–36|0–36|0–20|0|
|7614|practice|familiar|interleaved|1861|1498|1776|0–80|258|1413–1498|1329–1498|879–1498|283|
|7614|practice|omitted|staged|56|2|39|464–572|463|0–2|0|0–2|0|
|7614|practice|omitted|interleaved|52|2|28|566–666|449|2|0–2|0–2|0|
|7614|validation|familiar|staged|150|9|117|685–967|1174|0–9|0–9|0–9|0|
|7614|validation|familiar|interleaved|1348|1054|1290|0–86|247|996–1054|978–1054|570–1054|206|
|7614|validation|omitted|staged|41|2|27|361–439|371|0–2|0|0–1|0|
|7614|validation|omitted|interleaved|34|3|14|447–509|331|0–3|0–2|0–1|0|
|7614|fresh|familiar|staged|170|15|126|622–932|1131|0–15|0–12|0–5|0|
|7614|fresh|familiar|interleaved|1369|1065|1319|0–55|233|1015–1065|988–1065|609–1065|213|
|7614|fresh|omitted|staged|52|2|40|321–421|350|0–2|0|0–2|0|
|7614|fresh|omitted|interleaved|42|3|20|434–495|327|1–3|0–2|0|0|

The lower and upper bounds refer to staged minus interleaved
for Kept three. A range reflects missing joint counts.
The six-view difference uses observed intersections.

|Seed|Panel|Family|Lower bound|Upper bound|Six-view gain|
|---:|---:|---:|---:|---:|---:|
|7612|practice|familiar|-51|-15|-2|
|7612|practice|omitted|-2|2|0|
|7612|validation|familiar|8|51|25|
|7612|validation|omitted|0|1|0|
|7612|fresh|familiar|-7|46|21|
|7612|fresh|omitted|0|1|0|
|7613|practice|familiar|0|30|0|
|7613|practice|omitted|0|5|0|
|7613|validation|familiar|0|7|0|
|7613|validation|omitted|-1|3|0|
|7613|fresh|familiar|0|15|0|
|7613|fresh|omitted|0|1|0|
|7614|practice|familiar|-1498|-859|-283|
|7614|practice|omitted|-2|2|0|
|7614|validation|familiar|-1054|-561|-206|
|7614|validation|omitted|-1|1|0|
|7614|fresh|familiar|-1065|-604|-213|
|7614|fresh|omitted|0|2|0|

Across all four programs, Lost and Gained refer to
correctness before and after reordering at 49,152.

|Seed|Panel|Schedule|N|Original|Reordered|Both|Lost|Gained|Lost familiar|Lost BA|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|staged|3072|2592|2590|2514|78|76|32|46|
|7612|practice|interleaved|3072|2349|2341|2328|21|13|5|16|
|7613|practice|staged|3072|465|413|276|189|137|161|28|
|7613|practice|interleaved|3072|479|485|322|157|163|133|24|
|7614|practice|staged|3072|366|322|247|119|75|102|17|
|7614|practice|interleaved|3072|1913|1908|1804|109|104|85|24|
|7612|validation|staged|2304|1948|1946|1901|47|45|7|40|
|7612|validation|interleaved|2304|1733|1755|1716|17|39|4|13|
|7613|validation|staged|2304|219|219|121|98|98|83|15|
|7613|validation|interleaved|2304|324|347|223|101|124|88|13|
|7614|validation|staged|2304|191|219|144|47|75|33|14|
|7614|validation|interleaved|2304|1382|1379|1304|78|75|58|20|
|7612|fresh|staged|2304|1939|1951|1887|52|64|11|41|
|7612|fresh|interleaved|2304|1728|1742|1689|39|53|23|16|
|7613|fresh|staged|2304|217|230|126|91|104|70|21|
|7613|fresh|interleaved|2304|336|337|214|122|123|101|21|
|7614|fresh|staged|2304|222|232|166|56|66|44|12|
|7614|fresh|interleaved|2304|1411|1399|1339|72|60|50|22|

## Single reads, field choice and externally sequenced calls

Every interleaved reader solved at least 750 strict groups
on each of the value and next-key prompts. Field choice remained
weak. Only one of the three readers solved even one strict
conflict group. For 7612 the caller using the explicit
next-key prompt obtained 546 strict fresh BA groups at the
last reading but retained only 501, below the required 519.
With value translation the same reader got both calls right
on 564 fresh originals. Shifting the key gave zero correct
final answers and reusing the starting key gave 37.

For 7613 the translated path rose from zero to 420 strict
fresh groups. All were new, so this rise has no retention
confirmation. Neither of its first-call conditions passed
the gate. These are separate tests of whether the caller
can use the skills available at a checkpoint.

The first table counts strict groups on 1,152 fresh requests
per prompt and 1,072 conflicting field choices. Supplied BA
requires two correct calls across every view of a group.
Shift and Start score final answers on originals after
offsetting the emitted key or reusing the starting key.
The next table counts stopped originals for interleaved practice
except for Conflict strict and Path strict.

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|0|0|0|0|0|0|15|
|7612|interleaved|1121|0|1103|0|546|0|37|
|7613|staged|0|0|0|0|0|0|48|
|7613|interleaved|949|1|750|1|337|27|38|
|7614|staged|0|0|0|0|0|0|45|
|7614|interleaved|1079|0|996|0|469|0|35|

|Seed|Value|Destination|Next key|Conflict strict|Final|Shift|Original|Path strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|1132|106|1132|0|563|0|37|546|
|7613|1107|96|1032|1|499|27|38|337|
|7614|1126|100|1093|0|544|0|35|469|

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
|7612|staged|26|0|0|0|0|0|0|0|56|14|44|44|15|False|False|
|7612|staged|30|0|0|0|0|0|0|0|0|0|0|0|15|False|False|
|7612|interleaved|26|546|556|556|536|20|20|0|567|564|0|0|37|True|False|
|7612|interleaved|30|541|530|546|501|29|45|0|565|563|0|0|37|False|False|
|7613|staged|26|0|0|0|0|0|0|0|43|4|45|44|48|False|False|
|7613|staged|30|0|0|0|0|0|0|0|0|0|0|0|48|False|False|
|7613|interleaved|26|0|0|420|0|0|420|0|537|531|0|27|38|False|False|
|7613|interleaved|30|0|0|337|0|0|337|0|505|499|0|27|38|False|False|
|7614|staged|26|0|0|0|0|0|0|0|49|4|51|41|45|False|False|
|7614|staged|30|0|0|0|0|0|0|0|0|0|0|0|45|False|False|
|7614|interleaved|26|462|526|512|475|51|37|0|568|555|0|0|35|False|False|
|7614|interleaved|30|426|523|469|435|88|34|0|557|544|0|0|35|False|False|

Each interval spans 3,072 updates. C loss is the mean
answer and stop loss for composition practice. Row through
New describe single-value requests on the fresh panel.

|Seed|Step|C loss|Row|Symbol|Stop|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|39936|0.0592|1148|1148|1152|1148|1132|1108|20|24|
|7612|43008|0.0588|1152|1151|1152|1151|1144|1124|8|20|
|7612|46080|0.0515|1152|1138|1147|1133|1074|1066|78|8|
|7612|49152|0.0567|1152|1151|1133|1132|1121|1053|21|68|
|7613|39936|1.2524|1145|106|1152|106|0|0|0|0|
|7613|43008|1.2525|1152|286|1152|286|5|0|0|5|
|7613|46080|1.2533|1150|1037|1143|1028|781|1|4|780|
|7613|49152|1.2421|1152|1107|1152|1107|949|645|136|304|
|7614|39936|0.4052|1152|1073|1152|1073|892|876|185|16|
|7614|43008|0.4015|1152|1096|1152|1096|942|835|57|107|
|7614|46080|0.3263|1152|1137|1152|1137|1125|934|8|191|
|7614|49152|0.3147|1152|1126|1152|1126|1079|1075|50|4|

## Retained fresh groups per second

Runner time includes restart, evaluation and save. Relay
is separate and can overlap the save. Use each history's
own seconds. Neither measure includes time queued between
launches. V, F and C count updates. The second table uses
the measured intersections above.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|49152|12288|12288|24576|39321600|917.33|1553.36|134.55|
|7612|interleaved|49152|12288|12288|24576|39321600|948.63|1496.45|52.30|
|7613|staged|49152|12288|12288|24576|39321600|916.40|1516.28|103.70|
|7613|interleaved|49152|12288|12288|24576|39321600|947.84|1511.69|71.62|
|7614|staged|49152|12288|12288|24576|39321600|919.13|1464.40|48.69|
|7614|interleaved|49152|12288|12288|24576|39321600|946.54|1532.42|90.25|

|Seed|Schedule|Family|Kept|New retained|Run s|Kept/s|New retained/s|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|549|549|1553.36|0.353427|0.353427|
|7612|staged|omitted|0|0|1553.36|0.000000|0.000000|
|7612|interleaved|familiar|528|485|1496.45|0.352834|0.324100|
|7612|interleaved|omitted|0|0|1496.45|0.000000|0.000000|
|7613|staged|familiar|0|0|1516.28|0.000000|0.000000|
|7613|staged|omitted|0|0|1516.28|0.000000|0.000000|
|7613|interleaved|familiar|0|0|1511.69|0.000000|0.000000|
|7613|interleaved|omitted|0|0|1511.69|0.000000|0.000000|
|7614|staged|familiar|0|0|1464.40|0.000000|0.000000|
|7614|staged|omitted|0|0|1464.40|0.000000|0.000000|
|7614|interleaved|familiar|213|213|1532.42|0.138996|0.138996|
|7614|interleaved|omitted|0|0|1532.42|0.000000|0.000000|

For interleaved practice, Low and High bound new retained groups
from the public totals alone. Charged adds the whole relay
time to runner time. The last three timing columns cover
the four blocks. The others cover only the final block.

|Seed|Programs|Low|High|Low/s|High/s|Charged low/s|Charged high/s|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|474|528|0.3167|0.3528|0.3061|0.3409|
|7612|omitted|0|0|0.0000|0.0000|0.0000|0.0000|
|7613|familiar|0|0|0.0000|0.0000|0.0000|0.0000|
|7613|omitted|0|0|0.0000|0.0000|0.0000|0.0000|
|7614|familiar|213|213|0.1390|0.1390|0.1313|0.1313|
|7614|omitted|0|0|0.0000|0.0000|0.0000|0.0000|

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Elapsed|Archive|All train|All elapsed|All archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2.19|3.95|50.03|8.00|236.80|61.52|4.32|366.92|10.32|948.63|1496.45|52.30|
|7613|2.22|3.86|50.57|8.20|237.65|61.66|9.84|374.07|17.23|947.84|1511.69|71.62|
|7614|2.18|3.88|49.96|7.94|236.84|61.56|10.07|372.55|16.02|946.54|1532.42|90.25|

## Reproduction

All three final interleaved blocks passed boundary replay,
split restart and checkpoint readback. The paired reduction
checked all 18 saved records. The [two-call audit](../../../../../tools/residual/reader_substeps_calls.py)
uses the stored intersections for both prompts. Results
use development tables only.

Use the [comparison runner](../../SUBSTEPS.md#rebuild-the-panels-and-compare-schedules)
at `9b093bd` and the [schedule audit](../../../../../tools/residual/reader_substeps_schedule_pairs.py).
These [paired counts](schedule-pairs-packet-interleaved.json) come from three saved
boundaries per arm. Original group flags remain private.
The public checks verify the endpoints, transitions and
bounds. They cannot recover the underlying group assignments.

[7612](compare-7612-packet-interleaved-49152.json) · [7613](compare-7613-packet-interleaved-49152.json) · [7614](compare-7614-packet-interleaved-49152.json)

```sh
python -BS -m tools.residual.reader_substeps_schedule_pairs packet interleaved
python -BS -m tools.residual.reader_substeps_schedule_edits packet interleaved
python -BS -m tools.residual.reader_substeps_calls packet interleaved
python -BS -m tools.residual.reader_substeps_trajectories packet interleaved
python -BS -m unittest sss_tests.test_reader_substep_interleaved_packet_49152
```
