# What did the readers learn after 18,432 composition updates?

**Two seeds retained more familiar groups after longer field
practice. The third retained 349 fewer. None retained a
single BA group.** At the same composition exposure, the
later switch gained 235 and 179 retained familiar groups
for seeds 7612 and 7613 respectively. For 7614 it retained
217 against 566. These comparisons cover 1,728 groups per
seed on fresh tables.

Earlier 7614 passed three of 576 strict BA groups, all new.
It lost its one prior success. Later 7614 lost its one success
too and gained none. No other reader passed a fresh BA group.
The reversed-operation control passed 11.

This sixth reading uses development data.
Each seed saw the same 147,456 composition examples including
repeats in each history. The later switch used 19,660,800
more training positions for field practice. All changes in the
table are later minus earlier. [The primary comparison](../../SUBSTEPS-FIELD-SWITCH.md#comparisons-fixed-before-the-switch)
requires the same groups to pass at 12,288 and 24,576 composition
updates. Here we measure the shorter interval from the
[15,360 reading](SWITCH-15360.md). The primary and equal-total
comparisons remain open.

|Seed|Family|Row 2 early|Late|Δ|Exact at both early|Late|Δ|Exact early|Late|Δ|Strict early|Late|Δ|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1632|1727|95|1563|1726|163|1573|1726|153|400|612|212|
|7612|omitted|0|0|0|0|0|0|0|40|40|0|0|0|
|7613|familiar|1580|1715|135|1417|1670|253|1419|1670|251|297|490|193|
|7613|omitted|0|0|0|0|0|0|28|9|-19|0|0|0|
|7614|familiar|1720|1490|-230|1713|1460|-253|1715|1560|-155|609|390|-219|
|7614|omitted|28|16|-12|7|11|4|53|19|-34|3|0|-3|

## Where did correct answers and locations coincide?

![Location and answer outcomes for all six matched readings](switch-locations-18432.svg)

The gaps on familiar originals were mostly visible by the
second location. For 7613 the later reader found both rows
135 more times and gave 253 more correct answers with both
rows located. The earlier reader lost 238 correct answers
overall since the previous reading and the later one lost 37.
For 7614 the earlier reader answered 1,713 correctly with
both locations right against 1,460 later. The later reader
also answered 100 originals correctly without both top
locations. Attention alone cannot explain those successes.

On BA, both 7612 readers located every first row and no
second rows. Earlier 7612 flipped on 574 key edits and got
neither answer right on any of those pairs. Later 7612
answered 40 originals correctly but only one key pair.
Across the six readers at most five key pairs and 33
reordered pairs had both stopped answers correct.

Only earlier 7614 passed a strict isolated value group,
one of 1,152. That reader produced one correct destination
symbol. None of the six produced a correct isolated next
key or passed a strict supplied path.

## Which programs account for strict retention?

Each program has 576 groups per panel. Prior and Now refer to
15,360 and 18,432 composition updates. Kept requires all six views
correct at both readings.

AB contributed 1,163 of the earlier readers’ 1,180
retained familiar groups and 1,222 of 1,245 later.
Across all six histories AA contributed zero. A strict AA
or BB group can require a BA answer on an operation edit.
The original and six-view counts answer different questions.

The later 7612 reader retained 561 of 564 previous fresh AB
successes, compared with 69 of 71 in the preceding interval.
For 7613 the earlier reader lost 252 of 518 AB successes and
gained 13. Its later counterpart lost 82 of 529 and gained 38.

|Seed|Panel|Switch|AA prior|Now|Kept|AB prior|Now|Kept|BB prior|Now|Kept|BA prior|Now|Kept|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|0|0|0|468|385|334|0|1|0|0|0|0|
|7612|validation|49152|1|0|0|568|562|554|47|41|19|0|3|0|
|7612|fresh|24576|0|0|0|474|400|346|0|0|0|0|0|0|
|7612|fresh|49152|2|1|0|564|572|561|47|39|20|0|0|0|
|7613|validation|24576|1|0|0|499|271|250|25|14|4|0|2|0|
|7613|validation|49152|0|0|0|532|504|466|5|9|0|0|0|0|
|7613|fresh|24576|4|1|0|518|279|266|28|17|2|0|0|0|
|7613|fresh|49152|0|0|0|529|485|447|6|5|0|0|0|0|
|7614|validation|24576|1|1|0|567|565|556|45|32|10|2|1|0|
|7614|validation|49152|5|1|0|277|403|228|31|17|4|0|0|0|
|7614|fresh|24576|4|4|0|573|554|551|47|51|15|1|3|0|
|7614|fresh|49152|2|0|0|265|379|214|16|11|3|1|0|0|

### Does a wrong BA answer reproduce AB?

Pair AB and BA on each key and table. Equal and Different
refer to the oracle answers. Both requires two correct stopped
answers. Reverse min and Max bound how many wrong BA answers
match the correct AB answer where the targets differ.

On the 508 pairs requiring different AB and BA answers,
later 7612 changed its answer 470 times and got both right
35 times. Only 36 to 40 wrong BA answers could match the
correct AB answer. Most failures therefore need an explanation
beyond swapping the operation order. The evidence is less
specific for earlier 7613, where the range is 0 to 328.

|Seed|Panel|Switch|Familiar|BA|AB errors ≤|Equal|Flips|Both|Different|Flips|Both|Reverse min|Max|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|1559|3|169|51|48|1|525|518|2|0|176|
|7612|validation|49152|1722|42|6|51|44|7|525|488|34|31|43|
|7612|fresh|24576|1573|0|155|68|67|0|508|503|0|0|160|
|7612|fresh|49152|1726|40|2|68|63|5|508|470|35|36|40|
|7613|validation|24576|1413|35|305|51|47|3|525|498|25|0|332|
|7613|validation|49152|1670|9|58|51|51|0|525|523|9|0|60|
|7613|fresh|24576|1419|28|297|68|64|1|508|477|25|0|328|
|7613|fresh|49152|1670|9|58|68|66|2|508|503|7|0|63|
|7614|validation|24576|1720|34|8|51|50|1|525|488|33|29|45|
|7614|validation|49152|1589|20|139|51|50|1|525|513|18|0|151|
|7614|fresh|24576|1715|53|13|68|60|8|508|472|45|23|49|
|7614|fresh|49152|1560|19|168|68|68|0|508|497|19|0|179|

### Matched groups and tables

Shared, Early only, Late only and Neither classify each group
by adjacent retention. Wins, ties and losses count tables where
the later switch kept more, as many or fewer groups than the
earlier switch. The 48 tables recur across programs and seeds.

The opposite effects on AB extend across the fresh tables.
Later 7612 retained more groups on all 48, later 7613 on
44, and later 7614 on none. Restricting the test to the
original, a new key and a row permutation preserves the
directions across familiar programs. Earlier 7614 kept at
least 1,685 such groups across both readings. The later
history kept at most 1,184.

|Seed|Panel|Program|Shared|Early only|Late only|Neither|Late minus early|Wins|Ties|Losses|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|AA|0|0|0|576|0|0|48|0|
|7612|validation|AB|322|12|232|10|220|46|2|0|
|7612|validation|BB|0|0|19|557|19|19|29|0|
|7612|validation|BA|0|0|0|576|0|0|48|0|
|7612|fresh|AA|0|0|0|576|0|0|48|0|
|7612|fresh|AB|337|9|224|6|215|48|0|0|
|7612|fresh|BB|0|0|20|556|20|20|28|0|
|7612|fresh|BA|0|0|0|576|0|0|48|0|
|7613|validation|AA|0|0|0|576|0|0|48|0|
|7613|validation|AB|201|49|265|61|216|42|2|4|
|7613|validation|BB|0|4|0|572|-4|0|44|4|
|7613|validation|BA|0|0|0|576|0|0|48|0|
|7613|fresh|AA|0|0|0|576|0|0|48|0|
|7613|fresh|AB|211|55|236|74|181|44|0|4|
|7613|fresh|BB|0|2|0|574|-2|0|46|2|
|7613|fresh|BA|0|0|0|576|0|0|48|0|
|7614|validation|AA|0|0|0|576|0|0|48|0|
|7614|validation|AB|223|333|5|15|-328|0|0|48|
|7614|validation|BB|1|9|3|563|-6|2|37|9|
|7614|validation|BA|0|0|0|576|0|0|48|0|
|7614|fresh|AA|0|0|0|576|0|0|48|0|
|7614|fresh|AB|200|351|14|11|-337|0|0|48|
|7614|fresh|BB|0|15|3|558|-12|2|32|14|
|7614|fresh|BA|0|0|0|576|0|0|48|0|

## Restart and timing

In the latest waves, retained fresh familiar groups per
second across three readers were 0.807 earlier and 0.841
later. Including each fork’s full prefix and continuation
time changes that comparison to 0.0648 earlier and 0.0397
later. BA retention was zero under either accounting.

The launch connection for later 7612 closed with status
143 after its parent transfer. The original trainer and
checkpoint holder stayed live. We verified the measured
restart steps, run digest, archive bytes and sender
acknowledgment independently. No training was repeated.

## Within-program changes

The [edit audit](SWITCH-EDITS.md) compares stopped answers for
the original, a changed key and reordered rows. Both right
refers first to keys, then to order. Three requires all three
answers correct. Located additionally requires both original
locations correct. Kept three uses both adjacent readings.
Ranges give logical bounds where paired counts were unavailable.

### Fresh development tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|1573|1705|1435|0–17|1635|1526|109|1388–1435|1378–1435|1243–1435|
|7612|familiar|49152|1726|1728|1724|0|1724|1724|0|1722–1724|1722–1724|1705–1716|
|7612|omitted|24576|0|574|0|574|566|0|566|0|0|0|
|7612|omitted|49152|40|389|1|310–388|344|24|320|0–1|0|0|
|7613|familiar|24576|1419|1685|1175|22–65|1627|1375|252|1131–1175|1129–1175|989–1175|
|7613|familiar|49152|1670|1721|1615|0–3|1674|1651|23|1596–1615|1596–1615|1524–1615|
|7613|omitted|24576|28|504|0|448–504|434|21|413|0|0|0|
|7613|omitted|49152|9|562|0|544–558|532|6|526|0|0|0|
|7614|familiar|24576|1715|1727|1702|0|1710|1707|3|1694–1702|1692–1702|1685–1702|
|7614|familiar|49152|1560|1704|1404|0–12|1620|1531|89|1375–1404|1275–1404|755–1184|
|7614|omitted|24576|53|458|5|357–453|327|33|294|3–5|0–5|0–1|
|7614|omitted|49152|19|561|1|524–539|507|9|498|0–1|0–1|0–1|

### Original validation tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|1559|1710|1399|0–9|1644|1526|118|1366–1399|1345–1399|1216–1399|
|7612|familiar|49152|1722|1728|1716|0|1719|1718|1|1712–1716|1712–1716|1702–1716|
|7612|omitted|24576|3|573|0|567–570|557|2|555|0|0|0|
|7612|omitted|49152|42|374|4|294–370|400|25|375|3–4|0|0|
|7613|familiar|24576|1413|1684|1169|27–71|1573|1345|228|1101–1169|1097–1169|944–1169|
|7613|familiar|49152|1670|1722|1628|10–16|1656|1638|18|1596–1628|1594–1628|1533–1628|
|7613|omitted|24576|35|531|3|464–509|400|21|379|2–3|0|0–1|
|7613|omitted|49152|9|564|0|546–558|532|7|525|0|0|0|
|7614|familiar|24576|1720|1725|1712|0|1720|1716|4|1708–1712|1708–1712|1692–1712|
|7614|familiar|49152|1589|1709|1462|0–12|1604|1543|61|1416–1462|1306–1462|829–1212|
|7614|omitted|24576|34|466|3|401–463|321|18|303|1–3|0–3|0–2|
|7614|omitted|49152|20|558|0|518–536|501|10|491|0|0|0|

### Practice tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|2154|2284|2014|0–10|2217|2104|113|1964–2014|1937–2014|1830–2014|
|7612|familiar|49152|2302|2304|2300|0|2296|2296|0|2294–2296|2294–2296|2275–2290|
|7612|omitted|24576|3|765|0|759–762|753|1|752|0|0|0|
|7612|omitted|49152|39|422|0|344–422|497|26|471|0|0|0|
|7613|familiar|24576|1945|2260|1629|0–43|2194|1867|327|1551–1629|1545–1629|1489–1629|
|7613|familiar|49152|2265|2300|2226|0|2270|2244|26|2205–2226|2205–2226|2137–2226|
|7613|omitted|24576|38|697|5|626–692|557|30|527|3–5|0|0–1|
|7613|omitted|49152|11|749|0|727–746|718|9|709|0|0|0|
|7614|familiar|24576|2293|2302|2282|0|2289|2289|0|2278–2282|2278–2282|2263–2282|
|7614|familiar|49152|2159|2275|2018|0–4|2165|2107|58|1966–2018|1767–1960|1333–1751|
|7614|omitted|24576|58|639|7|530–632|428|27|401|3–7|0–7|0–3|
|7614|omitted|49152|22|748|0|704–724|664|11|653|0|0|0|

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

### Earlier switch at 24,576, read at 43,008

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2154|1559|386|1728|1632|1632|1563|1573|1728|1573|400|346|128|54|
|7612|omitted|3|3|0|576|0|0|0|0|576|0|0|0|0|0|
|7613|familiar|1945|1413|285|1728|1580|1580|1417|1419–1454|1693|1419|297|268|282|29|
|7613|omitted|38|35|2|573|0|0|0|28–31|573|28|0|0|0|0|
|7614|familiar|2293|1720|598|1726|1720|1720|1713|1715|1728|1715|609|566|58|43|
|7614|omitted|58|34|1|551|28|28|7|53|576|53|3|0|1|3|

### Later switch at 49,152, read at 67,584

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2302|1722|603|1728|1727|1727|1726|1726|1728|1726|612|581|32|31|
|7612|omitted|39|42|3|576|0|0|0|40|576|40|0|0|0|0|
|7613|familiar|2265|1670|513|1728|1715|1715|1670|1670–1680|1718|1670|490|447|88|43|
|7613|omitted|11|9|0|576|0|0|0|9–12|573|9|0|0|0|0|
|7614|familiar|2159|1589|421|1728|1490|1490|1460|1560|1728|1560|390|217|66|173|
|7614|omitted|22|20|0|576|16|16|11|19|576|19|0|0|1|0|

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
|7612|26|1152|91|1152|91|0|1061|0|0|
|7612|29|1152|0|1152|0|0|1152|0|0|
|7612|30|1152|0|1152|0|0|1152|0|0|
|7613|26|1152|158|1135|156|2|979|15|0|
|7613|29|1152|0|1135|0|0|1135|17|0|
|7613|30|1152|0|1135|0|0|1135|17|0|
|7614|26|1144|84|1152|84|0|1068|0|1|
|7614|29|1101|1|1152|1|0|1151|0|0|
|7614|30|1126|0|1152|0|0|1152|0|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|43|
|7613|0|0|0|0|0|0|0|0|0|16|
|7614|1|0|0|0|0|0|0|0|0|14|

### Later switch

|Seed|Prompt|Row|Symbol|Stop|Exact|Symbol only|Stop only|Neither|Strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1152|84|1152|84|0|1068|0|0|
|7612|29|1152|0|1152|0|0|1152|0|0|
|7612|30|1152|0|1152|0|0|1152|0|0|
|7613|26|1152|74|1149|73|1|1076|2|0|
|7613|29|1152|0|1149|0|0|1149|3|0|
|7613|30|1152|0|1149|0|0|1149|3|0|
|7614|26|1152|96|1152|96|0|1056|0|0|
|7614|29|1152|0|1152|0|0|1152|0|0|
|7614|30|1152|0|1152|0|0|1152|0|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|63|
|7613|0|0|0|0|0|0|0|0|0|39|
|7614|0|0|0|0|0|0|0|0|0|2|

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
|7612|familiar|1435|1705|1022|1673|946|1145|1526|93|1034|684|12|923|91|76|
|7612|omitted|0|574|0|535|0|15|0|10|0|566|12|325|0|0|
|7613|familiar|1175|1685|795|1644|872|1466|1375|101|941|620|28|1204|91|79|
|7613|omitted|0|504|25|526|22|334|21|142|21|552|26|526|0|0|
|7614|familiar|1702|1727|1191|1662|1188|1625|1707|18|1191|537|12|1170|91|89|
|7614|omitted|5|458|53|520|52|473|33|249|53|523|12|589|0|0|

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
|7612|familiar|1724|1728|1190|1687|1188|1629|1724|4|1190|538|12|1403|91|91|
|7612|omitted|1|389|40|535|40|477|24|232|40|536|12|862|0|0|
|7613|familiar|1615|1721|1071|1686|1112|1230|1651|54|1077|645|19|934|91|73|
|7613|omitted|0|562|7|538|6|84|6|44|9|565|19|335|0|0|
|7614|familiar|1404|1704|956|1656|1020|1210|1531|108|1006|677|13|958|91|88|
|7614|omitted|1|561|18|526|14|68|9|69|18|551|13|317|0|0|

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
|7612|familiar|2|63|21|1727|91|144|0|-1.154|2.676|
|7612|familiar|4|1728|91|1727|91|139|0|-1.580|2.929|
|7612|familiar|6|79|1632|189|231|1177|109|0.812|0.906|
|7612|familiar|8|696|36|178|226|1573|400|7.321|0.286|
|7612|omitted|2|0|48|576|0|48|0|-1.174|2.684|
|7612|omitted|4|576|0|576|0|52|0|-1.478|2.846|
|7612|omitted|6|34|0|107|0|18|0|-3.981|4.668|
|7612|omitted|8|218|14|101|0|0|0|-10.143|10.192|
|7613|familiar|2|114|78|1728|91|0|0|-15.768|16.406|
|7613|familiar|4|1728|91|1728|91|35|0|-10.059|10.399|
|7613|familiar|6|86|1580|93|212|1052|67|1.191|3.116|
|7613|familiar|8|407|113|117|210|1419|297|4.655|0.528|
|7613|omitted|2|48|0|575|0|0|0|-16.155|16.720|
|7613|omitted|4|573|0|563|0|2|0|-11.126|11.418|
|7613|omitted|6|133|0|20|0|30|0|-12.600|12.978|
|7613|omitted|8|281|6|27|0|28|0|-4.168|4.925|
|7614|familiar|2|117|155|1728|91|0|0|-3.115|4.159|
|7614|familiar|4|1726|92|1728|91|0|0|-2.908|4.149|
|7614|familiar|6|91|1720|88|226|1241|125|1.768|0.781|
|7614|familiar|8|917|132|88|239|1715|609|11.867|0.073|
|7614|omitted|2|49|5|535|3|0|0|-2.971|4.102|
|7614|omitted|4|551|1|457|4|1|0|-2.635|3.935|
|7614|omitted|6|25|28|72|0|36|0|-3.602|4.667|
|7614|omitted|8|127|24|75|0|53|3|-6.609|7.224|

### Later switch

|Seed|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Margin|NLL|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2|118|120|1722|92|144|0|-2.324|3.234|
|7612|familiar|4|1728|91|1724|91|135|0|-2.494|3.468|
|7612|familiar|6|91|1727|121|214|1186|99|1.751|0.783|
|7612|familiar|8|153|119|112|234|1726|612|13.327|0.005|
|7612|omitted|2|48|0|321|2|48|0|-2.338|3.243|
|7612|omitted|4|576|0|305|2|49|0|-2.111|3.120|
|7612|omitted|6|29|0|8|0|41|0|-4.276|4.902|
|7612|omitted|8|126|6|10|0|40|0|-9.035|9.578|
|7613|familiar|2|96|48|1728|91|144|0|-1.670|3.205|
|7613|familiar|4|1728|91|1728|91|113|0|-2.390|3.637|
|7613|familiar|6|82|1715|115|228|917|44|1.176|0.938|
|7613|familiar|8|147|94|112|241|1670|490|8.370|0.110|
|7613|omitted|2|11|37|560|0|48|0|-1.711|3.193|
|7613|omitted|4|576|0|563|0|34|0|-2.514|3.705|
|7613|omitted|6|33|0|69|0|29|0|-5.472|5.975|
|7613|omitted|8|77|12|45|0|9|0|-10.876|10.982|
|7614|familiar|2|48|0|1728|91|0|0|-5.320|6.188|
|7614|familiar|4|1728|91|1728|91|10|0|-4.111|5.030|
|7614|familiar|6|100|1490|135|223|202|0|-2.373|3.139|
|7614|familiar|8|82|157|106|225|1560|390|7.916|0.571|
|7614|omitted|2|34|3|576|0|0|0|-5.373|6.216|
|7614|omitted|4|576|0|576|0|1|0|-4.201|5.092|
|7614|omitted|6|37|16|72|14|17|0|-5.898|6.559|
|7614|omitted|8|38|3|47|27|19|0|-11.373|11.593|

## Time to verified checkpoints

Seconds by seed include the prior endpoint replay, split
restart, training, assessment and save. Archive is the
separate verified transfer.

### Earlier switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|6.19|34.27|445.15|4.46|336.52|445.44|2.87|1274.95|40|
|7613|5.87|33.02|445.51|4.39|356.79|445.97|2.71|1294.31|37|
|7614|5.99|32.92|444.96|4.15|372.27|445.33|2.84|1308.51|37|

### Later switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|5.75|32.28|445.31|4.38|352.18|445.71|2.64|1288.31|36|
|7613|5.99|34.11|445.78|4.47|365.38|446.21|2.91|1304.88|39|
|7614|5.75|39.81|446.04|4.39|378.99|445.79|3.64|1324.45|39|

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
|49152|61440|13|1359|1367|1383|1477|5940|28326|33605|
|24576|36864|13|1359|1361|1374|1468|5949|15108|35086|
|24576|39936|12|1409|1395|1398|1642|7591|16750|36740|
|49152|64512|13|1369|1377|1424|1517|7457|29843|38270|
|49152|67584|9|1352|1369|1392|1480|8937|31323|39759|
|24576|43008|12|1345|1359|1375|1463|9054|18213|41234|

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
|49152|61440|familiar|22|200|405|354|138|0.424509|0.022135|
|49152|61440|omitted|0|0|0|0|1|0.000000|0.000000|
|24576|36864|familiar|95|59|549|443|170|0.478883|0.046532|
|24576|36864|omitted|0|0|0|3|1|0.000000|0.000000|
|24576|39936|familiar|239|281|534|594|92|0.641900|0.062925|
|24576|39936|omitted|0|0|0|1|3|0.000000|0.000000|
|49152|64512|familiar|70|406|231|724|274|0.466051|0.023691|
|49152|64512|omitted|0|0|0|1|0|0.000000|0.000000|
|49152|67584|familiar|581|447|217|247|186|0.841216|0.039747|
|49152|67584|omitted|0|0|0|0|1|0.000000|0.000000|
|24576|43008|familiar|346|268|566|126|468|0.806562|0.064789|
|24576|43008|omitted|0|0|0|3|1|0.000000|0.000000|

## Reproduce

Use training revision `f64e611` and the [registered launch
instructions](../../SUBSTEPS-FIELD-SWITCH.md#reproduce-a-switch-block).
Use field endpoint and start 49152 and 64512 for the late run,
then 24576 and 39936 for the early run. Each reader used its
own verified parent, including optimizer history. All six
boundary replays, split restarts, CPU checks and archive
readbacks passed. Assessments used development data only.

[Earlier aggregate](switch-24576-43008.jsonl) ·
[Later aggregate](switch-49152-67584.jsonl) ·
[Clock](switch-clock-12.jsonl) ·
[Program counts](switch-programs-18432.json) ·
[Generator](../../../../../sss/suites/ascii_school/reader_substeps_field_switch.py) ·
[Runner](../../../../../sss_integration/reader_substeps_p4.py) ·
[Audit](../../../../../tools/residual/reader_substeps_field_switch.py) ·
[Clock audit](../../../../../tools/residual/reader_substeps_switch_clock.py)

```sh
python -BS -m tools.residual.reader_substeps_field_switch 24576 43008
python -BS -m tools.residual.reader_substeps_field_switch 49152 67584 --pair
python -BS -m tools.residual.reader_substeps_switch_clock 12
python -BS -m tools.residual.reader_substeps_switch_programs 18432
python -BS -m tools.residual.reader_substeps_switch_edits 18432
python -BS -m tools.residual.reader_substeps_switch_chart 18432
python -BS -m unittest sss_tests.test_reader_substep_switch_18432
```

Use the [program audit](../../../../../tools/residual/reader_substeps_switch_programs.py)
with the total-update directories 39,936, 43,008, 64,512
and 67,584 in that order to rebuild the program counts from
authenticated records. The [edit audit](../../../../../tools/residual/reader_substeps_switch_edits.py)
and [chart](../../../../../tools/residual/reader_substeps_switch_chart.py)
need only the aggregate files. These descriptive breakdowns
leave the original assessments and gates in place.
