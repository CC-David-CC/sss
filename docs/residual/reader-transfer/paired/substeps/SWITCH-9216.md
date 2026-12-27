# What did the readers learn after 9,216 composition updates?

**One reader answered every familiar original correctly on
practice, validation and fresh tables. On fresh BA requests it
answered 45 of 576 correctly and passed zero complete groups.**
That reader was 7614 after the earlier switch. It got all 1,728
fresh key contrasts and row shuffles right, including stop.
Changing either operation gave 1,197 correct pairs out of
1,728. The new operations can require BA.

With additional field practice, 7613 answered 260 more familiar
originals correctly. Seeds 7612 and 7614 answered 283 and 147
fewer correctly. From the
[previous reading](SWITCH-6144.md) to this one, the earlier
switch kept 615 strict familiar groups across the three seeds.
The later switch kept 126. Seed 7614 alone accounted for 570
of the 615. AB accounted for 610 of 615 early and all 126 late.
Neither switch kept a strict BA group on fresh
tables. These adjacent counts give no consistent advantage
across seeds.

These are the third matched readings on development data.
Each seed saw the same 73,728 composition examples including
repeats in each history. The later switch used 19,660,800
more training positions for field practice. All changes in the
table are later minus earlier. The [registered comparisons](../../SUBSTEPS-FIELD-SWITCH.md)
at longer intervals remain open.

|Seed|Family|Row 2 early|Late|Δ|Exact at both early|Late|Δ|Exact early|Late|Δ|Strict early|Late|Δ|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1291|1179|-112|1217|813|-404|1242|959|-283|143|59|-84|
|7612|omitted|0|0|0|0|0|0|14|22|8|1|0|-1|
|7613|familiar|1449|1489|40|1151|1426|275|1190|1450|260|106|275|169|
|7613|omitted|1|0|-1|0|0|0|27|11|-16|0|0|0|
|7614|familiar|1728|1584|-144|1728|1570|-158|1728|1581|-147|624|431|-193|
|7614|omitted|1|0|-1|0|0|0|45|23|-22|0|1|1|

## Where did correct answers and locations coincide?

![Location and answer outcomes for all three matched readings](switch-locations-9216.svg)

In 7614 after the earlier switch, both native top locations
and the stopped answer were right on every fresh familiar
original. On BA, the first location was correct 114 times,
the second once and both together **zero** times. All 45
correct BA answers therefore came with at least one missed
location. These associations alone cannot establish which
rows the reader used.

After the later switch, 7612 and 7613 each located the first
row on all 576 BA originals. Neither located the second on
any of them. They answered 22 and 11 correctly. All three late
readers also located the requested row on every isolated
field prompt, yet gave **zero** correct destination answers
and **zero** correct recoded keys. The supplied loop failed
to recover a strict BA path in any of the six histories.

The solver passed every group. Reversing the operations
passed 11 strict BA groups, more than any trained reader.
All six readers failed the learned isolated-read control at
this reading. High familiar accuracy does not establish
retained independent use of the original skills.

## Which programs account for strict retention?

Each program has 576 groups per panel. Prior and Now refer to
6,144 and 9,216 composition updates. Kept requires all six views
correct at both readings. On fresh tables the early 7614 reader
passed every familiar original and reorder. As predicted by the
[view mapping](SWITCH-PROGRAMS.md), all 576 AB groups passed
and the 45 correct BA originals gave 45 strict BB groups.
Only three AA groups passed both required BA views. The 624
strict familiar groups include all three programs.

|Seed|Panel|Switch|AA prior|Now|Kept|AB prior|Now|Kept|BB prior|Now|Kept|BA prior|Now|Kept|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|1|0|0|30|148|13|2|5|0|1|0|0|
|7612|validation|49152|0|0|0|28|45|12|4|4|0|0|0|0|
|7612|fresh|24576|0|0|0|38|139|17|2|4|0|0|1|0|
|7612|fresh|49152|0|1|0|16|58|9|1|0|0|0|0|0|
|7613|validation|24576|0|0|0|50|106|23|6|6|0|0|0|0|
|7613|validation|49152|0|0|0|134|260|74|0|2|0|0|0|0|
|7613|fresh|24576|1|0|0|60|103|28|13|3|0|0|0|0|
|7613|fresh|49152|0|0|0|132|273|82|3|2|0|0|0|0|
|7614|validation|24576|4|1|0|562|576|562|39|41|4|4|0|0|
|7614|validation|49152|2|2|0|48|417|41|6|25|1|1|0|0|
|7614|fresh|24576|1|3|0|565|576|565|46|45|5|3|0|0|
|7614|fresh|49152|2|2|0|36|415|35|4|14|0|2|1|0|

### Does a wrong BA answer reproduce AB?

Pair AB and BA on each key and table. Equal and Different
refer to the oracle answers. Both requires two correct stopped
answers. Reverse min and Max bound how many wrong BA answers
match the correct AB answer where the targets differ.

For early 7614 every AB original was right. Of 508 fresh pairs
with different targets, the reader changed its response on
469 and answered just 38 pairs correctly. That leaves 39
wrong BA answers equal to AB and 431 wrong answers different
from AB. Even on the 68 equal-target pairs, 61 responses
changed. Simply reusing the AB answer explains few failures.

|Seed|Panel|Switch|Familiar|BA|AB errors ≤|Equal|Flips|Both|Different|Flips|Both|Reverse min|Max|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|1253|17|428|51|45|3|525|494|13|0|459|
|7612|validation|49152|941|37|531|51|46|3|525|497|22|0|503|
|7612|fresh|24576|1242|14|437|68|63|3|508|488|11|0|457|
|7612|fresh|49152|959|22|518|68|60|3|508|481|12|0|496|
|7613|validation|24576|1184|28|470|51|49|2|525|490|19|0|505|
|7613|validation|49152|1444|18|284|51|47|2|525|516|12|0|293|
|7613|fresh|24576|1190|27|473|68|63|1|508|481|15|0|493|
|7613|fresh|49152|1450|11|278|68|68|0|508|488|9|0|298|
|7614|validation|24576|1728|41|0|51|47|4|525|471|37|54|54|
|7614|validation|49152|1582|35|146|51|43|7|525|467|25|0|204|
|7614|fresh|24576|1728|45|0|68|61|7|508|469|38|39|39|
|7614|fresh|49152|1581|23|147|68|63|5|508|443|17|0|212|

### Matched groups and tables

Shared, Early only, Late only and Neither classify each group
by adjacent retention. Wins, ties and losses count tables where
the later switch kept more, as many or fewer groups than the
earlier switch. The 48 tables recur across programs and seeds.

|Seed|Panel|Program|Shared|Early only|Late only|Neither|Late minus early|Wins|Ties|Losses|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|AA|0|0|0|576|0|0|48|0|
|7612|validation|AB|0|13|12|551|-1|8|32|8|
|7612|validation|BB|0|0|0|576|0|0|48|0|
|7612|validation|BA|0|0|0|576|0|0|48|0|
|7612|fresh|AA|0|0|0|576|0|0|48|0|
|7612|fresh|AB|0|17|9|550|-8|7|29|12|
|7612|fresh|BB|0|0|0|576|0|0|48|0|
|7612|fresh|BA|0|0|0|576|0|0|48|0|
|7613|validation|AA|0|0|0|576|0|0|48|0|
|7613|validation|AB|7|16|67|486|51|28|15|5|
|7613|validation|BB|0|0|0|576|0|0|48|0|
|7613|validation|BA|0|0|0|576|0|0|48|0|
|7613|fresh|AA|0|0|0|576|0|0|48|0|
|7613|fresh|AB|9|19|73|475|54|33|7|8|
|7613|fresh|BB|0|0|0|576|0|0|48|0|
|7613|fresh|BA|0|0|0|576|0|0|48|0|
|7614|validation|AA|0|0|0|576|0|0|48|0|
|7614|validation|AB|41|521|0|14|-521|0|0|48|
|7614|validation|BB|0|4|1|571|-3|1|43|4|
|7614|validation|BA|0|0|0|576|0|0|48|0|
|7614|fresh|AA|0|0|0|576|0|0|48|0|
|7614|fresh|AB|35|530|0|11|-530|0|0|48|
|7614|fresh|BB|0|5|0|571|-5|0|43|5|
|7614|fresh|BA|0|0|0|576|0|0|48|0|

## Within-program changes

The [edit audit](SWITCH-EDITS.md) compares stopped answers for
the original, a changed key and reordered rows. Both right
refers first to keys, then to order. Three requires all three
answers correct. Located additionally requires both original
locations correct. Kept three uses both adjacent readings.
Ranges give logical bounds where paired counts were unavailable.

On fresh BA requests, early 7614 changed its response to
278 key edits without getting a single pair right. Reordering
left 436 responses unchanged, of which 400 repeated a mistake.
The same reader retained at least 1,710 of 1,728 three-view
familiar successes across the two readings.

### Fresh development tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|1242|1651|895|62–139|1450|1151|299|804–895|779–895|17–485|
|7612|familiar|49152|959|1633|523|238–333|1520|887|633|451–523|305–523|9–332|
|7612|omitted|24576|14|547|1|520–546|485|10|475|1|0|0|
|7612|omitted|49152|22|535|0|491–532|456|15|441|0|0|0|
|7613|familiar|24576|1190|1646|820|86–168|1553|1119|434|749–820|710–820|28–595|
|7613|familiar|49152|1450|1687|1215|2–43|1624|1416|208|1181–1215|1157–1215|208–837|
|7613|omitted|24576|27|539|1|486–523|426|20|406|0–1|0|0–1|
|7613|omitted|49152|11|554|0|532–554|511|8|503|0|0|0|
|7614|familiar|24576|1728|1728|1728|0|1728|1728|0|1728|1728|1710–1716|
|7614|familiar|49152|1581|1702|1437|0–3|1686|1567|119|1423–1437|1412–1437|80–529|
|7614|omitted|24576|45|278|0|188–278|436|36|400|0|0|0|
|7614|omitted|49152|23|530|1|485–529|413|15|398|1|0|0–1|

### Original validation tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|1253|1670|905|69–127|1463|1160|303|812–905|782–905|13–427|
|7612|familiar|49152|941|1636|491|245–337|1501|864|637|414–491|285–491|12–337|
|7612|omitted|24576|17|548|0|514–542|479|6|473|0|0|0|
|7612|omitted|49152|37|541|0|467–502|444|28|416|0|0|0|
|7613|familiar|24576|1184|1641|808|81–168|1515|1098|417|722–808|675–808|23–571|
|7613|familiar|49152|1444|1688|1205|5–45|1586|1395|191|1156–1205|1123–1205|197–871|
|7613|omitted|24576|28|534|2|480–522|437|18|419|0–2|0–1|0–2|
|7613|omitted|49152|18|550|1|515–541|514|12|502|0–1|0|0|
|7614|familiar|24576|1728|1728|1728|0|1728|1728|0|1728|1728|1705–1710|
|7614|familiar|49152|1582|1700|1440|0–4|1682|1569|113|1427–1440|1411–1440|156–564|
|7614|omitted|24576|41|282|3|203–279|422|27|395|0–3|0|0–3|
|7614|omitted|49152|35|528|0|458–506|438|20|418|0|0|0|

### Practice tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|1688|2221|1225|70–153|1957|1562|395|1099–1225|1053–1225|25–690|
|7612|familiar|49152|1406|2195|826|209–318|2020|1313|707|733–826|481–826|17–553|
|7612|omitted|24576|19|741|1|704–731|649|11|638|0–1|0|0–1|
|7612|omitted|49152|26|716|0|664–716|601|15|586|0|0|0|
|7613|familiar|24576|1695|2197|1227|34–141|2097|1619|478|1151–1227|1056–1227|42–855|
|7613|familiar|49152|1954|2244|1641|0–37|2147|1905|242|1592–1641|1539–1641|402–1213|
|7613|omitted|24576|42|713|2|631–686|571|28|543|0–2|0|0–2|
|7613|omitted|49152|15|740|0|710–738|688|11|677|0|0|0|
|7614|familiar|24576|2304|2304|2304|0|2304|2304|0|2304|2304|2282–2289|
|7614|familiar|49152|2125|2274|1950|0–4|2254|2112|142|1937–1950|1906–1950|212–758|
|7614|omitted|24576|77|382|3|231–379|581|54|527|3|0|0|
|7614|omitted|49152|35|729|2|661–700|574|17|557|2|0|0–2|

## What each reader could still do

Practice counts stopped originals on familiar tables, with
2,304 familiar and 768 BA requests. BA requests were excluded
from all updates. Replay uses the original validation tables.
Fresh uses 48 additional development tables. Each evaluation
panel contains 1,728 familiar requests and 576 BA requests.
From Row 1 onward, the columns refer to fresh tables.

Row 1 and Row 2 use native top locations at blocks four and
six respectively. Exact there requires the correct stopped
answer and both locations correct. Symbol counts correct
first outputs, bounded when stops failed. Strict requires
[all six views](../BA-VIEWS.md). Kept, lost and new refer to
the preceding wave in the same history.

### Earlier switch at 24,576, read at 33,792

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1688|1253|153|1605|1291|1282|1217|1242|1728|1242|143|17|23|126|
|7612|omitted|19|17|0|559|0|0|0|14|576|14|1|0|0|1|
|7613|familiar|1695|1184|112|1722|1449|1449|1151|1190–1195|1723|1190|106|28|46|78|
|7613|omitted|42|28|0|576|1|1|0|27|576|27|0|0|0|0|
|7614|familiar|2304|1728|618|1728|1728|1728|1728|1728|1728|1728|624|570|42|54|
|7614|omitted|77|41|0|114|1|0|0|45|576|45|0|0|3|0|

### Later switch at 49,152, read at 58,368

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1406|941|49|1728|1179|1179|813|959|1728|959|59|9|8|50|
|7612|omitted|26|37|0|576|0|0|0|22|576|22|0|0|0|0|
|7613|familiar|1954|1444|262|1728|1489|1489|1426|1450|1728|1450|275|82|53|193|
|7613|omitted|15|18|0|576|0|0|0|11|576|11|0|0|0|0|
|7614|familiar|2125|1582|444|1728|1584|1584|1570|1581|1728|1581|431|35|7|396|
|7614|omitted|35|35|0|445|0|0|0|23|576|23|1|0|2|1|

## Isolated reads and external reuse

Prompt 26 asks for the value, 29 for the destination and 30
for the value recoded as a key. Each has 1,152 fresh originals.
Row uses block four. V counts strict value groups and Field
counts strict choices on 1,072 conflicts. The supplied loop
uses prompt 30 to bridge two calls on BA. First and Both calls
count correct originals, and Path strict requires both calls on
every view. Shift and Start give final exact answers after
substituting an offset key or the original key.

### Earlier switch

|Seed|Prompt|Row|Symbol|Stop|Exact|Symbol only|Stop only|Neither|Strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1113|36|1152|36|0|1116|0|0|
|7612|29|1114|0|1152|0|0|1152|0|0|
|7612|30|1113|0|1152|0|0|1152|0|0|
|7613|26|1149|77|1150|77|0|1073|2|0|
|7613|29|1149|0|1150|0|0|1150|2|0|
|7613|30|1149|0|1150|0|0|1150|2|0|
|7614|26|1152|91|1152|91|0|1061|0|0|
|7614|29|1062|0|1152|0|0|1152|0|0|
|7614|30|1142|0|1152|0|0|1152|0|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|23|
|7613|0|0|0|0|0|0|0|0|0|16|
|7614|0|0|0|0|0|0|0|0|1|56|

### Later switch

|Seed|Prompt|Row|Symbol|Stop|Exact|Symbol only|Stop only|Neither|Strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1152|67|1152|67|0|1085|0|0|
|7612|29|1152|0|1152|0|0|1152|0|0|
|7612|30|1152|0|1152|0|0|1152|0|0|
|7613|26|1152|102|1152|102|0|1050|0|0|
|7613|29|1152|0|1152|0|0|1152|0|0|
|7613|30|1152|0|1152|0|0|1152|0|0|
|7614|26|1152|87|1152|87|0|1065|0|0|
|7614|29|1152|0|1152|0|0|1152|0|0|
|7614|30|1152|0|1152|0|0|1152|0|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|47|
|7613|0|0|0|0|0|0|0|0|0|64|
|7614|0|0|0|0|0|0|0|0|0|8|

## Did the answer change for the right reason?

Key and operation edits change the correct answer. Order and
alternative paths preserve it. Each column counts pairs with
both stopped answers correct. Flips include stop changes.
Distinct and Mode count response types and the frequency of
the most common response across all six views. Repeated
counts originals where both reads target the same row.

The second table for each reader counts strict groups for the
solver and negative controls. Shift uses another table's
output. AB fixes the operations and Reverse swaps their order.

### Earlier switch

|Seed|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|Repeated|Exact there|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|895|1651|664|1630|685|1275|1151|278|736|898|12|959|91|15|
|7612|omitted|1|547|8|540|5|151|10|91|6|548|12|343|0|0|
|7613|familiar|820|1646|536|1618|629|1294|1119|175|674|858|21|1405|91|24|
|7613|omitted|1|539|18|532|15|186|20|150|20|538|14|439|0|0|
|7614|familiar|1728|1728|1197|1678|1197|1643|1728|0|1197|531|12|1038|91|91|
|7614|omitted|0|278|45|526|45|491|36|140|45|531|12|463|0|0|

|Seed|Family|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|0|0|0|0|0|0|0|33|
|7612|omitted|576|0|0|0|0|0|0|0|11|
|7613|familiar|1728|0|0|0|0|0|0|0|33|
|7613|omitted|576|0|0|0|0|0|0|0|11|
|7614|familiar|1728|0|0|0|0|0|0|0|33|
|7614|omitted|576|0|0|0|0|0|0|0|11|

### Later switch

|Seed|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|Repeated|Exact there|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|523|1633|348|1622|427|1255|887|208|553|833|12|1087|91|52|
|7612|omitted|0|535|12|534|7|157|15|120|11|545|12|382|0|0|
|7613|familiar|1215|1687|825|1649|910|1194|1416|104|827|881|13|994|91|20|
|7613|omitted|0|554|9|531|4|66|8|65|5|567|13|319|0|0|
|7614|familiar|1437|1702|975|1664|1052|1398|1567|42|1057|590|12|1149|91|83|
|7614|omitted|1|530|21|534|18|254|15|163|21|550|12|380|0|0|

|Seed|Family|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|0|0|0|0|0|0|0|33|
|7612|omitted|576|0|0|0|0|0|0|0|11|
|7613|familiar|1728|0|0|0|0|0|0|0|33|
|7613|omitted|576|0|0|0|0|0|0|0|11|
|7614|familiar|1728|0|0|0|0|0|0|0|33|
|7614|omitted|576|0|0|0|0|0|0|0|11|

## Evidence through the reader

Each block gives native and auxiliary top locations for
both rows on fresh originals, exact stopped answers and
strict groups. Margin is the mean true symbol logit minus
the best alternative. NLL is the mean symbol loss in nats.

### Earlier switch

|Seed|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Margin|NLL|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2|137|91|1461|90|144|0|-0.869|2.629|
|7612|familiar|4|1605|94|1447|88|120|0|-1.619|2.860|
|7612|familiar|6|10|1291|223|181|919|40|0.022|1.554|
|7612|familiar|8|786|96|224|186|1242|143|1.896|1.263|
|7612|omitted|2|24|24|538|0|48|0|-0.861|2.630|
|7612|omitted|4|559|0|538|0|40|0|-1.557|2.821|
|7612|omitted|6|6|0|112|0|33|0|-3.201|4.011|
|7612|omitted|8|166|8|125|0|14|1|-5.177|5.541|
|7613|familiar|2|99|99|1668|91|0|0|-20.109|20.121|
|7613|familiar|4|1722|91|1661|90|29|0|-11.979|12.192|
|7613|familiar|6|42|1449|174|176|912|38|1.039|2.573|
|7613|familiar|8|191|75|89|191|1190|106|2.884|0.893|
|7613|omitted|2|44|3|473|0|0|0|-19.346|19.361|
|7613|omitted|4|576|0|437|0|5|0|-12.642|12.846|
|7613|omitted|6|40|1|32|0|18|0|-11.656|12.005|
|7613|omitted|8|78|28|38|0|27|0|-4.328|4.975|
|7614|familiar|2|135|141|1728|91|145|0|-1.497|3.333|
|7614|familiar|4|1728|91|1728|91|63|0|-2.401|3.776|
|7614|familiar|6|91|1728|110|247|1028|55|1.824|1.041|
|7614|familiar|8|509|123|107|242|1728|624|12.215|0.000|
|7614|omitted|2|34|31|554|0|50|0|-1.449|3.242|
|7614|omitted|4|114|33|534|0|44|0|-1.685|3.274|
|7614|omitted|6|44|1|118|0|45|0|-6.544|7.227|
|7614|omitted|8|63|31|144|0|45|0|-10.769|11.529|

### Later switch

|Seed|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Margin|NLL|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2|90|138|1713|91|144|0|-1.558|2.865|
|7612|familiar|4|1728|91|1721|91|154|0|-1.992|3.158|
|7612|familiar|6|11|1179|181|171|874|37|0.156|1.335|
|7612|familiar|8|159|245|142|171|959|59|1.092|1.101|
|7612|omitted|2|48|0|563|0|48|0|-1.540|2.864|
|7612|omitted|4|576|0|565|0|37|0|-2.086|3.207|
|7612|omitted|6|4|0|36|0|20|0|-4.103|4.890|
|7612|omitted|8|69|27|40|0|22|0|-5.368|6.028|
|7613|familiar|2|48|0|1728|91|144|0|-1.713|3.156|
|7613|familiar|4|1728|91|1728|91|145|0|-2.688|3.732|
|7613|familiar|6|4|1489|35|145|685|11|-0.662|1.967|
|7613|familiar|8|67|134|33|152|1450|275|3.212|0.841|
|7613|omitted|2|0|48|576|0|48|0|-1.724|3.158|
|7613|omitted|4|576|0|575|0|46|0|-2.700|3.736|
|7613|omitted|6|3|0|15|0|30|0|-5.579|6.104|
|7613|omitted|8|11|1|12|0|11|0|-6.729|6.938|
|7614|familiar|2|46|0|1728|91|144|0|-2.550|3.446|
|7614|familiar|4|1728|91|1728|91|131|0|-1.894|3.205|
|7614|familiar|6|87|1584|138|200|614|10|-0.892|1.974|
|7614|familiar|8|698|198|117|194|1581|431|4.482|0.320|
|7614|omitted|2|0|49|574|0|48|0|-2.590|3.474|
|7614|omitted|4|445|9|576|0|44|0|-1.919|3.192|
|7614|omitted|6|48|0|85|0|33|0|-3.635|4.513|
|7614|omitted|8|337|2|68|0|23|1|-6.011|6.352|

## Time to verified checkpoints

Seconds by seed include the prior endpoint replay, split
restart, training, assessment and save. Archive is the
separate verified transfer.

### Earlier switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|6.63|37.12|445.30|4.38|368.64|445.76|2.79|1310.66|40|
|7613|5.86|37.44|445.76|4.81|375.09|446.24|2.81|1318.06|44|
|7614|5.74|40.71|445.14|4.85|384.49|445.84|3.16|1329.97|44|

### Later switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|7.22|37.52|445.33|4.84|369.53|446.16|2.85|1313.48|38|
|7613|5.77|38.19|445.67|4.45|363.06|446.25|2.88|1306.32|36|
|7614|6.34|37.05|445.08|4.86|382.65|445.59|2.83|1324.45|40|

### Concurrent runs and retained groups

Wave spans the first launch through the last archive
acknowledgement. With prefix charges only the selected
fork's waves and its [field history](P4-PREFIX-CLOCK.md).
Elapsed counts shared work once and includes gaps and both
forks. Times are in seconds. The [clock rules](../../SUBSTEPS-FIELD-SWITCH.md#measuring-time-through-verified-archival)
also specify how interrupted field attempts enter the prefix.

|Fork|End|Gap|7612|7613|7614|Wave|Fork waves|With prefix|Elapsed|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|24576|27648|717|1371|1375|1407|1501|1501|10660|24604|
|49152|52224|12|1361|1372|1378|1478|1478|23864|26094|
|49152|55296|12|1364|1377|1392|1491|2969|25355|27597|
|24576|30720|14|1372|1375|1383|1483|2984|12143|29094|
|24576|33792|12|1377|1390|1403|1497|4481|13640|30603|
|49152|58368|18|1378|1374|1395|1494|4463|26849|32115|

Both rates use the sum of the three fresh Kept counts on
that line. A group can recur across waves. These rates
measure adjacent retention and do not establish sustained
acquisition across the registered milestones.

|Fork|End|Family|7612 kept|7613 kept|7614 kept|New|Lost|Kept/wave s|Kept/with prefix s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|24576|27648|familiar|0|0|0|548|0|0.000000|0.000000|
|24576|27648|omitted|0|0|0|1|0|0.000000|0.000000|
|49152|52224|familiar|0|0|0|59|0|0.000000|0.000000|
|49152|52224|omitted|0|0|0|1|0|0.000000|0.000000|
|49152|55296|familiar|0|16|0|178|43|0.010731|0.000631|
|49152|55296|omitted|0|0|0|2|1|0.000000|0.000000|
|24576|30720|familiar|0|10|470|246|68|0.323668|0.039529|
|24576|30720|omitted|0|0|0|3|1|0.000000|0.000000|
|24576|33792|familiar|17|28|570|258|111|0.410822|0.045088|
|24576|33792|omitted|0|0|0|1|3|0.000000|0.000000|
|49152|58368|familiar|9|82|35|639|68|0.084337|0.004693|
|49152|58368|omitted|0|0|0|1|2|0.000000|0.000000|

## Reproduce

Use training revision `f64e611` and the [registered launch
instructions](../../SUBSTEPS-FIELD-SWITCH.md#reproduce-a-switch-block).
Use field endpoint and start 24576 and 30720 for the early run,
then 49152 and 55296 for the late run. Each reader used its
own verified parent, including optimizer history. All six
boundary replays, split restarts, CPU checks and archive
readbacks passed. Assessments used development data only.

[Earlier aggregate](switch-24576-33792.jsonl) ·
[Later aggregate](switch-49152-58368.jsonl) ·
[Clock](switch-clock-6.jsonl) ·
[Program counts](switch-programs-9216.json) ·
[Generator](../../../../../sss/suites/ascii_school/reader_substeps_field_switch.py) ·
[Runner](../../../../../sss_integration/reader_substeps_p4.py) ·
[Audit](../../../../../tools/residual/reader_substeps_field_switch.py) ·
[Clock audit](../../../../../tools/residual/reader_substeps_switch_clock.py)

```sh
python -BS -m tools.residual.reader_substeps_field_switch 24576 33792
python -BS -m tools.residual.reader_substeps_field_switch 49152 58368 --pair
python -BS -m tools.residual.reader_substeps_switch_clock 6
python -BS -m tools.residual.reader_substeps_switch_programs 9216
python -BS -m tools.residual.reader_substeps_switch_edits 9216
python -BS -m tools.residual.reader_substeps_switch_chart 9216
python -BS -m unittest sss_tests.test_reader_substep_switch_9216
```

Use the [program audit](../../../../../tools/residual/reader_substeps_switch_programs.py)
with the total-update directories 30,720, 33,792, 55,296
and 58,368 in that order to rebuild the program counts from
authenticated records. The [edit audit](../../../../../tools/residual/reader_substeps_switch_edits.py)
and [chart](../../../../../tools/residual/reader_substeps_switch_chart.py)
need only the aggregate files. These descriptive breakdowns
leave the original assessments and gates in place.
