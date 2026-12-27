# What did the readers learn after 15,360 composition updates?

**Longer field practice still gave no consistent advantage
on familiar questions, and no reader retained a strict BA
group.** Later minus earlier, the three readers answered
60 more, 50 more and 289 fewer familiar originals correctly
on fresh tables. The differences in retained strict familiar
groups were −169, +125 and −303. The two histories for 7614
each solved just one strict BA group at this reading. Neither
kept any from the prior reading. The reversed-operation
control passed 11 of 576.

This fifth reading uses development data.
Each seed saw the same 122,880 composition examples including
repeats in each history. The later switch used 19,660,800
more training positions for field practice. All changes in the
table are later minus earlier. [The primary comparison](../../SUBSTEPS-FIELD-SWITCH.md#comparisons-fixed-before-the-switch)
requires the same groups to pass at 12,288 and 24,576 composition
updates. Here we measure the shorter interval from the
[12,288 reading](SWITCH-12288.md). The primary and equal-total
comparisons remain open.

|Seed|Family|Row 2 early|Late|Δ|Exact at both early|Late|Δ|Exact early|Late|Δ|Strict early|Late|Δ|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1660|1726|66|1636|1721|85|1662|1722|60|474|613|139|
|7612|omitted|0|0|0|0|0|0|0|49|49|0|0|0|
|7613|familiar|1723|1721|-2|1655|1706|51|1657|1707|50|550|535|-15|
|7613|omitted|0|0|0|0|0|0|29|6|-23|0|0|0|
|7614|familiar|1728|1441|-287|1725|1352|-373|1725|1436|-289|624|283|-341|
|7614|omitted|45|50|5|4|33|29|47|47|0|1|1|0|

## Where did correct answers and locations coincide?

![Location and answer outcomes for all five matched readings](switch-locations-15360.svg)

All six readers found the first row on every familiar
original. For 7614, the earlier history found both rows on
all 1,728 requests and answered 1,725 correctly. The later
history found both on 1,441 and answered 1,352 of those
correctly. It answered another 84 correctly without both
locations. These are top attention scores, so the split does
not establish which evidence caused the answers.

For BA, both histories of 7612 and 7613 located the first row
on all 576 questions and the second on none. Earlier 7612
changed 572 answers under key edits yet got zero pairs right.
Later 7612 answered 49 originals and 36 reordered pairs
correctly but again got zero key pairs right.

All six still located at least 1,144 of 1,152 rows on each
isolated prompt. None produced a correct destination or next
key symbol. None passed a strict value group or supplied
two-call path. A correct stop alone hid these failures.

## Which programs account for strict retention?

Each program has 576 groups per panel. Prior and Now refer to
12,288 and 15,360 composition updates. Kept requires all six views
correct at both readings.

AB accounted for 1,049 of 1,054 retained fresh familiar groups
after the earlier switch and 706 of 707 after the later one.
Across both switches no reader retained any AA group. Changing
one operation in AA or BB can ask for BA, so a failure on
those strict groups need not mean failure on the original.

For 7612 the later reader passed 564 fresh AB groups, up
from 71. Only 69 passed at both readings. Earlier 7612
passed fewer now (474) but retained 239. Evaluating just
the latest checkpoint would reverse this comparison.

|Seed|Panel|Switch|AA prior|Now|Kept|AB prior|Now|Kept|BB prior|Now|Kept|BA prior|Now|Kept|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|0|0|0|249|468|233|1|0|0|0|0|0|
|7612|validation|49152|0|1|0|67|568|66|4|47|2|0|0|0|
|7612|fresh|24576|0|0|0|254|474|239|3|0|0|0|0|0|
|7612|fresh|49152|0|2|0|71|564|69|9|47|1|0|0|0|
|7613|validation|24576|0|1|0|263|499|251|22|25|3|0|0|0|
|7613|validation|49152|0|0|0|424|532|394|0|5|0|0|0|0|
|7613|fresh|24576|1|4|0|284|518|277|19|28|4|1|0|0|
|7613|fresh|49152|0|0|0|431|529|406|3|6|0|0|0|0|
|7614|validation|24576|1|1|0|548|567|541|35|45|1|1|2|0|
|7614|validation|49152|0|5|0|466|277|247|9|31|1|0|0|0|
|7614|fresh|24576|4|4|0|536|573|533|45|47|1|2|1|0|
|7614|fresh|49152|0|2|0|465|265|231|2|16|0|0|1|0|

### Does a wrong BA answer reproduce AB?

Pair AB and BA on each key and table. Equal and Different
refer to the oracle answers. Both requires two correct stopped
answers. Reverse min and Max bound how many wrong BA answers
match the correct AB answer where the targets differ.

On the 508 fresh pairs with different targets, earlier 7614
returned two correct answers on 41. Between 40 and 46 wrong
BA answers matched the correct AB answer. The other errors
require another explanation. Later 7614 had the same 47 BA
originals correct by count, but the much wider 0–306 bound
leaves the role of reversal uncertain. A flip by itself gives
little evidence here. Earlier 7612 flipped on 503 of these
pairs without getting both answers right on any.

|Seed|Panel|Switch|Familiar|BA|AB errors ≤|Equal|Flips|Both|Different|Flips|Both|Reverse min|Max|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|1659|2|69|51|49|1|525|523|1|0|71|
|7612|validation|49152|1725|47|3|51|46|5|525|478|42|44|50|
|7612|fresh|24576|1662|0|66|68|68|0|508|503|0|0|71|
|7612|fresh|49152|1722|49|6|68|62|6|508|465|43|37|49|
|7613|validation|24576|1673|27|55|51|51|0|525|499|27|0|81|
|7613|validation|49152|1703|6|25|51|50|1|525|524|5|0|26|
|7613|fresh|24576|1657|29|58|68|67|1|508|483|28|0|83|
|7613|fresh|49152|1707|6|21|68|68|0|508|502|6|0|27|
|7614|validation|24576|1721|45|7|51|46|5|525|463|40|55|69|
|7614|validation|49152|1453|56|275|51|47|4|525|509|43|0|291|
|7614|fresh|24576|1725|47|3|68|62|6|508|465|41|40|46|
|7614|fresh|49152|1436|47|292|68|63|3|508|494|33|0|306|

### Matched groups and tables

Shared, Early only, Late only and Neither classify each group
by adjacent retention. Wins, ties and losses count tables where
the later switch kept more, as many or fewer groups than the
earlier switch. The 48 tables recur across programs and seeds.

Later 7614 retained fewer AB groups on every fresh table.
Later 7613 retained more on 34 tables and fewer on seven.
The same directions hold when requiring only the original,
changed key and reordered answers to stay correct across
both readings, aggregated over familiar programs. For 7614,
at most 1,184 such groups survived with the later switch,
compared with at least 1,677 earlier. For 7613 the lower
bound of 1,402 later exceeds the earlier upper bound of
1,303.

Across the three readers together, adjacent familiar retention
per second including the training prefix was 0.0629 earlier
and 0.0237 later. Both BA rates were zero. These rates cover
one interval and include the cost of extra field practice.

|Seed|Panel|Program|Shared|Early only|Late only|Neither|Late minus early|Wins|Ties|Losses|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|AA|0|0|0|576|0|0|48|0|
|7612|validation|AB|28|205|38|305|-167|1|3|44|
|7612|validation|BB|0|0|2|574|2|2|46|0|
|7612|validation|BA|0|0|0|576|0|0|48|0|
|7612|fresh|AA|0|0|0|576|0|0|48|0|
|7612|fresh|AB|32|207|37|300|-170|4|1|43|
|7612|fresh|BB|0|0|1|575|1|1|47|0|
|7612|fresh|BA|0|0|0|576|0|0|48|0|
|7613|validation|AA|0|0|0|576|0|0|48|0|
|7613|validation|AB|163|88|231|94|143|34|8|6|
|7613|validation|BB|0|3|0|573|-3|0|45|3|
|7613|validation|BA|0|0|0|576|0|0|48|0|
|7613|fresh|AA|0|0|0|576|0|0|48|0|
|7613|fresh|AB|200|77|206|93|129|34|7|7|
|7613|fresh|BB|0|4|0|572|-4|0|44|4|
|7613|fresh|BA|0|0|0|576|0|0|48|0|
|7614|validation|AA|0|0|0|576|0|0|48|0|
|7614|validation|AB|233|308|14|21|-294|1|0|47|
|7614|validation|BB|0|1|1|574|0|1|46|1|
|7614|validation|BA|0|0|0|576|0|0|48|0|
|7614|fresh|AA|0|0|0|576|0|0|48|0|
|7614|fresh|AB|213|320|18|25|-302|0|0|48|
|7614|fresh|BB|0|1|0|575|-1|0|47|1|
|7614|fresh|BA|0|0|0|576|0|0|48|0|

## Restart and timing

On the way to 39,936 updates, the earlier 7614 reader rejected
the incoming checkpoint at the digest check before training.
The archived source passed verification. The transfer ended
with status 143. Its cause is unresolved. The first attempt
was preserved. A fresh read of the same parent reproduced the
36,864 boundary and matched the reference at step 36,866.
The retry started 78 seconds after the original launch. This
interval falls inside the three-reader wave clock. The per-seed
runner times cover successful attempts only.

The local connections for earlier 7612 and 7614 and later
7612 also closed with status 143 after the restart checks.
The remote training processes continued. We checked the
saved run digests and matched sender acknowledgments against
independently verified archive readbacks. We repeated only
the interrupted readiness checks. No training was repeated
for these disconnects.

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
|7612|familiar|24576|1662|1718|1598|0–2|1695|1647|48|1583–1598|1557–1598|948–1155|
|7612|familiar|49152|1722|1727|1716|0|1719|1717|2|1711–1716|1710–1716|525–643|
|7612|omitted|24576|0|572|0|572|571|0|571|0|0|0|
|7612|omitted|49152|49|149|0|51–149|432|36|396|0|0|0|
|7613|familiar|24576|1657|1728|1634|48|1628|1609|19|1586–1609|1584–1609|1043–1303|
|7613|familiar|49152|1707|1726|1686|0|1680|1677|3|1656–1677|1655–1677|1402–1499|
|7613|omitted|24576|29|525|1|468–519|390|16|374|0–1|0|0–1|
|7613|omitted|49152|6|568|0|556–564|518|2|516|0|0|0|
|7614|familiar|24576|1725|1727|1722|0|1722|1722|0|1719–1722|1719–1722|1677–1694|
|7614|familiar|49152|1436|1684|1184|0–40|1528|1360|168|1108–1184|1024–1184|898–1184|
|7614|omitted|24576|47|292|1|199–291|399|33|366|1|0–1|0–1|
|7614|omitted|49152|47|554|3|463–485|414|19|395|1–3|0–3|0|

### Original validation tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|1659|1719|1592|0–2|1695|1645|50|1578–1592|1535–1592|954–1156|
|7612|familiar|49152|1725|1725|1722|0|1721|1721|0|1718–1721|1717–1721|566–648|
|7612|omitted|24576|2|573|0|569–572|567|2|565|0|0|0|
|7612|omitted|49152|47|170|0|76–170|417|36|381|0|0|0|
|7613|familiar|24576|1673|1723|1643|20–25|1609|1601|8|1571–1601|1571–1601|957–1252|
|7613|familiar|49152|1703|1725|1680|0–2|1693|1688|5|1665–1680|1665–1680|1401–1493|
|7613|omitted|24576|27|523|1|470–522|394|15|379|0–1|0|0–1|
|7613|omitted|49152|6|570|1|559–565|532|3|529|0–1|0|0|
|7614|familiar|24576|1721|1727|1714|0|1720|1719|1|1712–1714|1712–1714|1679–1705|
|7614|familiar|49152|1453|1679|1212|0–34|1534|1382|152|1141–1212|1057–1212|945–1212|
|7614|omitted|24576|45|308|2|220–306|402|37|365|2|0–2|0–1|
|7614|omitted|49152|56|538|1|427–465|401|24|377|0–1|0–1|0|

### Practice tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|2246|2295|2190|0–2|2272|2226|46|2170–2190|2076–2152|1474–1709|
|7612|familiar|49152|2297|2304|2290|0|2293|2292|1|2285–2290|2283–2290|1034–1195|
|7612|omitted|24576|4|766|0|758–760|759|4|755|0|0|0|
|7612|omitted|49152|69|208|3|73–205|564|49|515|2–3|0|0–3|
|7613|familiar|24576|2299|2304|2294|0|2250|2247|3|2242–2247|2241–2247|1614–1876|
|7613|familiar|49152|2284|2300|2264|0|2262|2256|6|2236–2256|2236–2256|1915–2021|
|7613|omitted|24576|40|710|1|631–689|553|22|531|1|0|0–1|
|7613|omitted|49152|3|759|0|753–759|713|0|713|0|0|0|
|7614|familiar|24576|2300|2303|2296|0|2294|2293|1|2289–2293|2289–2293|2236–2260|
|7614|familiar|49152|2018|2257|1751|0–19|2111|1938|173|1671–1751|1490–1751|1583–1751|
|7614|omitted|24576|64|439|3|314–436|538|47|491|1–3|0–3|0–3|
|7614|omitted|49152|59|735|7|624–657|555|27|528|3–7|0–7|0|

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

### Earlier switch at 24,576, read at 39,936

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2246|1659|468|1728|1660|1660|1636|1662|1728|1662|474|239|18|235|
|7612|omitted|4|2|0|576|0|0|0|0|576|0|0|0|0|0|
|7613|familiar|2299|1673|525|1728|1723|1723|1655|1657–1722|1663|1657|550|281|23|269|
|7613|omitted|40|27|0|576|0|0|0|29–45|560|29|0|0|1|0|
|7614|familiar|2300|1721|613|1728|1728|1728|1725|1725|1728|1725|624|534|51|90|
|7614|omitted|64|45|2|183|45|30|4|47|576|47|1|0|2|1|

### Later switch at 49,152, read at 64,512

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2297|1725|616|1728|1726|1726|1721|1722–1723|1727|1722|613|70|10|543|
|7612|omitted|69|47|0|576|0|0|0|49|576|49|0|0|0|0|
|7613|familiar|2284|1703|537|1728|1721|1721|1706|1707–1714|1721|1707|535|406|28|129|
|7613|omitted|3|6|0|576|0|0|0|6|576|6|0|0|0|0|
|7614|familiar|2018|1453|313|1728|1441|1441|1352|1436|1728|1436|283|231|236|52|
|7614|omitted|59|56|0|568|50|50|33|47|576|47|1|0|0|1|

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
|7612|26|1152|88|1152|88|0|1064|0|0|
|7612|29|1152|0|1152|0|0|1152|0|0|
|7612|30|1152|0|1152|0|0|1152|0|0|
|7613|26|1146|126|1118|124|2|994|32|0|
|7613|29|1146|0|1119|0|0|1119|33|0|
|7613|30|1146|0|1118|0|0|1118|34|0|
|7614|26|1152|86|1152|86|0|1066|0|0|
|7614|29|1144|0|1152|0|0|1152|0|0|
|7614|30|1147|0|1152|0|0|1152|0|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|46|
|7613|0|0|0|0|0|0|0|0|0|0|
|7614|0|0|0|0|0|0|0|0|0|56|

### Later switch

|Seed|Prompt|Row|Symbol|Stop|Exact|Symbol only|Stop only|Neither|Strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1152|83|1152|83|0|1069|0|0|
|7612|29|1152|0|1152|0|0|1152|0|0|
|7612|30|1152|0|1152|0|0|1152|0|0|
|7613|26|1152|91|1148|88|3|1060|1|0|
|7613|29|1152|0|1150|0|0|1150|2|0|
|7613|30|1152|0|1148|0|0|1148|4|0|
|7614|26|1152|85|1151|85|0|1066|1|0|
|7614|29|1152|0|1151|0|0|1151|1|0|
|7614|30|1152|0|1151|0|0|1151|1|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|22|
|7613|0|0|0|0|0|0|0|0|0|6|
|7614|0|0|0|0|0|0|0|0|0|10|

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
|7612|familiar|1598|1718|1054|1680|1058|1162|1647|33|1054|673|12|936|91|75|
|7612|omitted|0|572|0|536|0|16|0|5|0|575|12|315|0|0|
|7613|familiar|1634|1728|1119|1685|1117|1462|1609|100|1127|563|32|1009|91|87|
|7613|omitted|1|525|29|533|29|312|16|186|29|547|28|495|0|0|
|7614|familiar|1722|1727|1199|1676|1193|1665|1722|6|1199|529|12|1812|91|91|
|7614|omitted|1|292|47|524|47|513|33|177|47|529|12|1223|0|0|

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
|7612|familiar|1716|1727|1193|1680|1194|1666|1717|9|1193|534|13|2053|91|90|
|7612|omitted|0|149|49|528|48|514|36|144|49|526|13|1489|0|0|
|7613|familiar|1686|1726|1128|1686|1128|1199|1677|48|1130|595|21|881|91|88|
|7613|omitted|0|568|6|536|6|51|2|58|6|569|17|304|0|0|
|7614|familiar|1184|1684|856|1657|871|1260|1360|200|934|744|12|999|91|80|
|7614|omitted|3|554|38|535|37|130|19|162|42|528|12|349|0|0|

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
|7612|familiar|2|30|58|1727|91|144|0|-1.298|2.757|
|7612|familiar|4|1728|91|1728|91|127|0|-1.835|3.091|
|7612|familiar|6|52|1660|217|211|1152|95|1.195|0.864|
|7612|familiar|8|838|120|239|200|1662|474|7.252|0.167|
|7612|omitted|2|5|43|576|0|48|0|-1.318|2.765|
|7612|omitted|4|576|0|576|0|47|0|-1.692|3.003|
|7612|omitted|6|20|0|134|0|22|0|-4.949|5.483|
|7612|omitted|8|255|12|172|0|0|0|-10.369|10.390|
|7613|familiar|2|105|134|1728|91|0|0|-18.677|18.733|
|7613|familiar|4|1728|91|1728|91|23|0|-10.369|10.722|
|7613|familiar|6|93|1723|155|247|1286|161|4.995|1.350|
|7613|familiar|8|537|111|157|244|1657|550|11.088|0.024|
|7613|omitted|2|48|0|561|0|0|0|-18.769|18.826|
|7613|omitted|4|576|0|501|0|0|0|-11.739|12.102|
|7613|omitted|6|110|0|100|0|25|0|-14.751|15.141|
|7613|omitted|8|155|14|118|0|29|0|-9.288|9.699|
|7614|familiar|2|91|138|1728|91|7|0|-2.125|3.785|
|7614|familiar|4|1728|91|1728|91|9|0|-2.920|4.216|
|7614|familiar|6|91|1728|95|248|1596|446|2.963|0.337|
|7614|familiar|8|646|165|94|251|1725|624|11.888|0.004|
|7614|omitted|2|12|25|540|5|2|0|-1.875|3.678|
|7614|omitted|4|183|31|525|5|20|0|-1.647|3.474|
|7614|omitted|6|20|45|298|1|54|0|-5.770|6.466|
|7614|omitted|8|91|44|307|0|47|1|-11.519|12.344|

### Later switch

|Seed|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Margin|NLL|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2|94|128|1728|91|144|0|-1.698|3.084|
|7612|familiar|4|1728|91|1728|91|128|0|-2.490|3.487|
|7612|familiar|6|90|1726|165|219|1454|288|2.270|0.470|
|7612|familiar|8|181|157|165|217|1722|613|11.945|0.022|
|7612|omitted|2|48|0|151|8|48|0|-1.696|3.074|
|7612|omitted|4|576|0|139|7|54|0|-1.641|2.977|
|7612|omitted|6|19|0|27|17|49|0|-4.342|4.925|
|7612|omitted|8|224|13|24|17|49|0|-8.749|9.227|
|7613|familiar|2|119|42|1728|91|2|0|-2.014|3.527|
|7613|familiar|4|1728|91|1728|91|104|0|-2.368|3.732|
|7613|familiar|6|91|1721|277|221|836|36|1.379|0.794|
|7613|familiar|8|295|94|236|237|1707|535|8.297|0.048|
|7613|omitted|2|44|31|576|0|2|0|-1.982|3.506|
|7613|omitted|4|576|0|576|0|36|0|-2.462|3.798|
|7613|omitted|6|44|0|133|0|20|0|-5.856|6.370|
|7613|omitted|8|23|11|124|0|6|0|-10.814|10.891|
|7614|familiar|2|48|0|1728|91|2|0|-4.912|5.488|
|7614|familiar|4|1728|91|1728|91|74|0|-3.487|4.477|
|7614|familiar|6|92|1441|212|212|313|1|-1.900|2.768|
|7614|familiar|8|181|116|183|201|1436|283|6.978|1.225|
|7614|omitted|2|0|48|575|0|0|0|-4.957|5.526|
|7614|omitted|4|568|1|574|0|29|0|-3.466|4.476|
|7614|omitted|6|37|50|116|17|26|0|-5.065|5.773|
|7614|omitted|8|74|12|92|12|47|1|-10.948|11.566|

## Time to verified checkpoints

Seconds by seed include the prior endpoint replay, split
restart, training, assessment and save. Archive is the
separate verified transfer.

### Earlier switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|6.51|72.06|445.21|4.73|368.79|445.57|2.80|1345.72|35|
|7613|5.94|68.10|445.75|4.60|357.80|445.94|2.85|1331.03|37|
|7614|6.21|57.08|445.18|4.23|372.16|445.75|2.94|1333.60|38|

### Later switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|5.76|33.60|445.24|4.37|371.13|445.60|2.80|1308.54|36|
|7613|6.39|37.62|445.52|4.44|367.28|446.16|2.90|1310.35|39|
|7614|5.84|33.76|445.20|4.20|412.55|445.97|3.51|1351.09|43|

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

## Reproduce

Use training revision `f64e611` and the [registered launch
instructions](../../SUBSTEPS-FIELD-SWITCH.md#reproduce-a-switch-block).
Use field endpoint and start 24576 and 36864 for the early run,
then 49152 and 61440 for the late run. Each reader used its
own verified parent, including optimizer history. All six
boundary replays, split restarts, CPU checks and archive
readbacks passed. Assessments used development data only.

[Earlier aggregate](switch-24576-39936.jsonl) ·
[Later aggregate](switch-49152-64512.jsonl) ·
[Clock](switch-clock-10.jsonl) ·
[Program counts](switch-programs-15360.json) ·
[Generator](../../../../../sss/suites/ascii_school/reader_substeps_field_switch.py) ·
[Runner](../../../../../sss_integration/reader_substeps_p4.py) ·
[Audit](../../../../../tools/residual/reader_substeps_field_switch.py) ·
[Clock audit](../../../../../tools/residual/reader_substeps_switch_clock.py)

```sh
python -BS -m tools.residual.reader_substeps_field_switch 24576 39936
python -BS -m tools.residual.reader_substeps_field_switch 49152 64512 --pair
python -BS -m tools.residual.reader_substeps_switch_clock 10
python -BS -m tools.residual.reader_substeps_switch_programs 15360
python -BS -m tools.residual.reader_substeps_switch_edits 15360
python -BS -m tools.residual.reader_substeps_switch_chart 15360
python -BS -m unittest sss_tests.test_reader_substep_switch_15360
```

Use the [program audit](../../../../../tools/residual/reader_substeps_switch_programs.py)
with the total-update directories 36,864, 39,936, 61,440
and 64,512 in that order to rebuild the program counts from
authenticated records. The [edit audit](../../../../../tools/residual/reader_substeps_switch_edits.py)
and [chart](../../../../../tools/residual/reader_substeps_switch_chart.py)
need only the aggregate files. These descriptive breakdowns
leave the original assessments and gates in place.
