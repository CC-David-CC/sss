# Packet readers after 49,152 updates of staged or direct practice

**Practicing one read and field choice first helped one seed
retain familiar programs. The gain did not replicate.**
At the same total budget, staged 7612 retained 549 of 1,728
strict fresh familiar groups. All other readers retained zero.
Neither schedule retained any strict fresh BA groups.
These findings apply to the 30,451,712-parameter packet reader.

This [registered comparison](../../SUBSTEPS.md#pair-the-final-schedule-readings)
starts each pair from the same weights. All readers received
393,216 examples counting repeats and 39,321,600 positions.
Staged practice used 12,288 updates each for one read (V)
and field choice (F), then 24,576 for composition (C).
Direct practice spent all 49,152 updates on C. It had twice
the composition exposure. The separate comparison below
matches C by reading direct practice at its halfway point.
BA, the order B followed by A, was absent from training.
The familiar programs were AA, AB and BB.

## What survived from [36,864](DIRECT-PACKET-36864.md) to 49,152?

The 7612 gain spanned all 48 fresh tables and corresponded
to 0.353 retained groups per runner second. Its 78 strict
fresh BA groups at the endpoint were all new since 36,864.
The one BA group that passed at 36,864 no longer passed.
Even restricting the comparison to familiar requests, the
remaining two seeds tied at zero on both development panels.

A group passes only if all [six responses](../BA-VIEWS.md)
are correct through the stop. Retention requires passing at
both readings. Differences are staged minus direct.
Practice uses 64 tables. Validation and fresh each use 48
other tables with 1,728 familiar groups and 576 BA groups.
Both development panels were scored repeatedly. Two thirds
of familiar groups have an edit that asks for BA.

|Panel|Family|7612|7613|7614|Min|Max|Consistent sign favors|
|---:|---:|---:|---:|---:|---:|---:|---:|
|practice|familiar|746|-2|0|-2|746|unresolved|
|practice|omitted|0|0|0|0|0|unresolved|
|validation|familiar|564|0|0|0|564|unresolved|
|validation|omitted|0|0|0|0|0|unresolved|
|fresh|familiar|549|0|0|0|549|unresolved|
|fresh|omitted|0|0|0|0|0|unresolved|

Both, Staged only, Control only and Neither partition each
panel by retention. New counts retained groups that failed
at 24,576, including possible recoveries. Wins and ties
compare retained counts per table. SD is the sample standard
deviation of those differences. Tables, panels and edits
do not increase the number of independent training seeds.

|Seed|Panel|Family|Both|Staged only|Control only|Neither|Staged new|Control new|Staged wins|Ties|Control wins|SD|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|familiar|0|746|0|1558|746|0|64|0|0|1.07|
|7612|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7612|validation|familiar|0|564|0|1164|564|0|48|0|0|1.08|
|7612|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7612|fresh|familiar|0|549|0|1179|549|0|48|0|0|1.79|
|7612|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7613|practice|familiar|0|0|2|2302|0|2|0|62|2|0.18|
|7613|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7613|validation|familiar|0|0|0|1728|0|0|0|48|0|0.00|
|7613|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7613|fresh|familiar|0|0|0|1728|0|0|0|48|0|0.00|
|7613|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7614|practice|familiar|0|0|0|2304|0|0|0|64|0|0.00|
|7614|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7614|validation|familiar|0|0|0|1728|0|0|0|48|0|0.00|
|7614|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7614|fresh|familiar|0|0|0|1728|0|0|0|48|0|0.00|
|7614|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|

## Did the readers acquire the practiced requests?

Only staged 7612 met both acquisition thresholds. Direct 7612
stalled, as did staged 7613 and 7614. Direct 7613 improved from
1,013 to 2,046 practice answers but only from 181 to 197 fresh
answers. Direct 7614 more than doubled its practice count while
its fresh count rose by two. These gains do not demonstrate
delayed transfer. Neither strict gate passed for any reader.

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
|7612|direct|36864|192|144|192|144|True|False|False|False|
|7613|staged|36864|285|164|410|170|True|False|False|False|
|7613|direct|36864|1013|181|2046|197|False|False|False|False|
|7614|staged|36864|222|144|310|170|True|False|False|False|
|7614|direct|36864|600|171|1232|173|False|False|False|False|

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
|7612|direct|familiar|192|145|144|0|0|0|0|1728|153|153|12|1728|-0.10|
|7612|direct|omitted|64|49|48|0|0|0|0|162|41|9|1|576|-0.08|
|7613|staged|familiar|410|177|170|0|0|0|0|1725|152|152|23|1728|-0.62|
|7613|staged|omitted|55|42|47|0|0|0|0|506|0|0|0|576|-0.97|
|7613|direct|familiar|2046|207|197|0|0|0|0|1727|645|644|98|1718|-6.45|
|7613|direct|omitted|51|37|50|0|0|0|0|217|10|4|0|573|-7.43|
|7614|staged|familiar|310|150|170|0|0|0|0|1720|159|158|12|1728|-0.54|
|7614|staged|omitted|56|41|52|0|0|0|0|189|1|0|0|576|-0.67|
|7614|direct|familiar|1232|171|173|0|0|0|0|1726|431|431|50|1724|-2.59|
|7614|direct|omitted|58|53|45|0|0|0|0|576|0|0|0|573|-3.60|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|1571|869|564|
|7612|validation|omitted|183|71|0|
|7612|fresh|familiar|1549|853|549|
|7612|fresh|omitted|198|78|0|
|7613|validation|familiar|-30|0|0|
|7613|validation|omitted|5|0|0|
|7613|fresh|familiar|-27|0|0|
|7613|fresh|omitted|-3|0|0|
|7614|validation|familiar|-21|0|0|
|7614|validation|omitted|-12|0|0|
|7614|fresh|familiar|-3|0|0|
|7614|fresh|omitted|7|0|0|

### All transitions for direct practice

|Seed|Programs|Panel|N|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|practice|2304|192|0|0|0|0|
|7612|familiar|validation|1728|145|0|0|0|0|
|7612|familiar|fresh|1728|144|0|0|0|0|
|7612|omitted|practice|768|64|0|0|0|0|
|7612|omitted|validation|576|49|0|0|0|0|
|7612|omitted|fresh|576|48|0|0|0|0|
|7613|familiar|practice|2304|2046|85|2|6|83|
|7613|familiar|validation|1728|207|0|0|0|0|
|7613|familiar|fresh|1728|197|0|0|0|0|
|7613|omitted|practice|768|51|0|0|0|0|
|7613|omitted|validation|576|37|0|0|0|0|
|7613|omitted|fresh|576|50|0|0|0|0|
|7614|familiar|practice|2304|1232|12|0|2|12|
|7614|familiar|validation|1728|171|0|0|0|0|
|7614|familiar|fresh|1728|173|0|0|0|0|
|7614|omitted|practice|768|58|0|0|0|0|
|7614|omitted|validation|576|53|0|0|0|0|
|7614|omitted|fresh|576|45|0|0|0|0|

## Where did the answers fail?

All three direct readers found the first row on at least
1,726 of 1,728 fresh familiar originals. Even the best second
location count was only 645. Direct 7613 gave just 98 correct
answers on the 644 originals where both locations were right.
For BA, direct 7614 found the first row every time and the
second row zero times. The observed top locations cannot
identify a causal path or the unrecorded intermediate key.

Within direct practice the two Exact columns count
successes when both locations were right and when only the
first was right. Trace 1 and Trace 2 use auxiliary heads.
The next table follows all 576 fresh BA originals through
the network. Key and order distances measure changes in
state after the corresponding edits.

|Seed|Programs|Row 1|Row 2|Both|Exact|First only|Exact|Trace 1|Trace 2|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|153|153|12|1575|132|1728|141|1728|-0.096|
|7612|omitted|162|41|9|1|153|15|349|43|576|-0.084|
|7613|familiar|1727|645|644|98|1083|99|1720|206|1718|-6.450|
|7613|omitted|217|10|4|0|213|16|200|8|573|-7.429|
|7614|familiar|1726|431|431|50|1295|123|1713|167|1724|-2.589|
|7614|omitted|576|0|0|0|576|45|507|0|573|-3.600|

|Seed|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Margin|Key distance|Order distance|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2|0|45|316|19|51|-0.35|3804.8|16963.6|
|7612|4|162|31|349|20|49|-0.40|5847.5|17463.4|
|7612|6|0|41|15|43|47|-0.08|15241.2|71703.0|
|7612|8|0|57|15|45|48|-0.08|15341.8|73450.9|
|7613|2|148|21|194|36|41|-1.66|1891.2|4605.4|
|7613|4|217|30|200|34|49|-2.72|5789.0|6290.7|
|7613|6|26|10|39|8|48|-4.43|9708.5|9538.7|
|7613|8|47|10|37|9|50|-7.43|16522.1|15966.7|
|7614|2|574|0|484|0|42|-1.27|3038.2|4320.3|
|7614|4|576|0|507|0|33|-1.57|6120.7|5464.9|
|7614|6|96|0|234|0|45|-2.22|9727.8|8161.7|
|7614|8|6|46|215|0|45|-3.60|18492.8|15299.0|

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
|7612|direct|familiar|0|0|0|1|0|1|144|0|144|1|2|10365|
|7612|direct|omitted|0|2|0|1|0|1|48|1|48|1|2|3454|
|7613|staged|familiar|15|1424|8|1366|11|1254|100|739|27|1467|12|3007|
|7613|staged|omitted|1|398|4|422|5|376|26|250|7|507|12|1128|
|7613|direct|familiar|19|1553|19|1538|22|1487|49|1426|18|1560|26|1176|
|7613|direct|omitted|7|512|7|486|8|469|6|496|4|524|18|423|
|7614|staged|familiar|15|947|26|1238|11|909|126|471|29|1437|11|5036|
|7614|staged|omitted|2|423|4|294|1|285|40|186|9|477|11|1044|
|7614|direct|familiar|14|1569|11|1522|17|1493|54|1350|19|1544|21|1242|
|7614|direct|omitted|3|524|3|480|1|443|10|432|9|518|15|535|

Direct 7612 gave one response on 10,365 of 10,368 familiar
views. It preserved 1,584 wrong answers when rows moved.
The other direct readers gave more varied responses but still
failed every strict fresh group. The solver passed every
group. Even the reversed shortcut passed 33 familiar and 11
BA groups, so a small nonzero score alone would be weak evidence.

The next two tables give direct results first on originals
and then on strict groups for the solver and shortcuts.
Shift uses another table's output, AB a fixed program and
Reverse the opposite operation order. Gate refers to the
reader. The final table compares AB and BA on the same key
when the two correct answers coincide or differ.

|Seed|Programs|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|144|144|144|238|129|144|576|1220|
|7612|omitted|576|48|48|48|43|53|38|68|68|
|7613|familiar|1728|144|144|150|238|129|144|576|1220|
|7613|omitted|576|48|48|62|43|53|38|68|68|
|7614|familiar|1728|144|144|162|238|129|144|576|1220|
|7614|omitted|576|48|48|49|43|53|38|68|68|

|Seed|Programs|Distinct|Mode|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|Gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2|10365|1728|0|0|0|0|0|0|0|33|False|
|7612|omitted|2|3454|576|0|0|0|0|0|0|0|11|False|
|7613|familiar|26|1176|1728|0|0|0|0|0|0|0|33|False|
|7613|omitted|18|423|576|0|0|0|0|0|0|0|11|False|
|7614|familiar|21|1242|1728|0|0|0|0|0|0|0|33|False|
|7614|omitted|15|535|576|0|0|0|0|0|0|0|11|False|

|Seed|Endpoints|N|Flips|Both|
|---:|---:|---:|---:|---:|
|7612|equal|68|0|2|
|7612|different|508|1|0|
|7613|equal|68|64|1|
|7613|different|508|465|4|
|7614|equal|68|64|0|
|7614|different|508|462|0|

## If the program stays fixed

Staged 7612 retained between 1,650 and 1,668 of 1,728 fresh
familiar groups on the three views that preserve the program.
Direct 7612 retained none. For the other two seeds the bounds
on the staged advantage include zero.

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
|7612|practice|familiar|direct|192|0|192|0|2110|0|0|0|0|
|7612|practice|omitted|staged|304|115|258|230–275|372|101–115|86–115|0–2|0|
|7612|practice|omitted|direct|64|0|64|0|698|0|0|0|0|
|7612|validation|familiar|staged|1716|1704|1709|0|0|1697–1704|1696–1704|1688–1704|564|
|7612|validation|familiar|direct|145|0|144|0–4|1581|0|0|0|0|
|7612|validation|omitted|staged|232|87|192|170–199|284|71–87|63–87|0–1|0|
|7612|validation|omitted|direct|49|0|48|0–6|520|0|0|0|0|
|7612|fresh|familiar|staged|1693|1668|1682|3–10|0|1657–1668|1657–1668|1650–1668|549|
|7612|fresh|familiar|direct|144|0|144|0|1584|0|0|0|0|
|7612|fresh|omitted|staged|246|105|205|155–189|274|78–105|68–105|0–1|0|
|7612|fresh|omitted|direct|48|0|48|0–2|527|0|0|0|0|
|7613|practice|familiar|staged|410|82|249|1156–1566|1077|0–82|0–72|0–30|0|
|7613|practice|familiar|direct|2046|1814|421|0–26|40|189–421|0–421|2–287|2|
|7613|practice|omitted|staged|55|5|27|390–490|414|0–5|0|0–5|0|
|7613|practice|omitted|direct|51|0|11|579–666|109|0|0|0|0|
|7613|validation|familiar|staged|177|23|94|1120–1397|878|0–23|0–22|0–7|0|
|7613|validation|familiar|direct|207|18|57|1144–1332|270|0–18|0–18|0–18|0|
|7613|validation|omitted|staged|42|3|27|284–362|308|0–3|0|0–3|0|
|7613|validation|omitted|direct|37|3|4|444–505|100|0–3|0|0–3|0|
|7613|fresh|familiar|staged|170|15|100|1099–1403|889|0–15|0–15|0–15|0|
|7613|fresh|familiar|direct|197|19|49|1178–1353|253|0–19|0–19|0–19|0|
|7613|fresh|omitted|staged|47|1|26|305–397|300|0–1|0|0–1|0|
|7613|fresh|omitted|direct|50|7|6|419–483|74|0–6|0|0–1|0|
|7614|practice|familiar|staged|310|36|208|707–1255|1468|0–36|0–36|0–20|0|
|7614|practice|familiar|direct|1232|637|318|296–477|269|12–318|0–318|0–166|0|
|7614|practice|omitted|staged|56|2|39|464–572|463|0–2|0|0–2|0|
|7614|practice|omitted|direct|58|5|20|556–657|176|0–5|0|0–5|0|
|7614|validation|familiar|staged|150|9|117|685–967|1174|0–9|0–9|0–9|0|
|7614|validation|familiar|direct|171|17|51|1242–1403|367|0–17|0–17|0–17|0|
|7614|validation|omitted|staged|41|2|27|361–439|371|0–2|0|0–1|0|
|7614|validation|omitted|direct|53|4|13|421–474|113|0–4|0–1|0–4|0|
|7614|fresh|familiar|staged|170|15|126|622–932|1131|0–15|0–12|0–5|0|
|7614|fresh|familiar|direct|173|14|54|1237–1396|324|0–14|0–14|0–14|0|
|7614|fresh|omitted|staged|52|2|40|321–421|350|0–2|0|0–2|0|
|7614|fresh|omitted|direct|45|3|10|437–489|134|0–3|0|0–3|0|

The lower and upper bounds refer to staged minus direct
for Kept three. A range reflects missing joint counts.
The six-view difference uses observed intersections.

|Seed|Panel|Family|Lower bound|Upper bound|Six-view gain|
|---:|---:|---:|---:|---:|---:|
|7612|practice|familiar|2235|2256|746|
|7612|practice|omitted|0|2|0|
|7612|validation|familiar|1688|1704|564|
|7612|validation|omitted|0|1|0|
|7612|fresh|familiar|1650|1668|549|
|7612|fresh|omitted|0|1|0|
|7613|practice|familiar|-287|28|-2|
|7613|practice|omitted|0|5|0|
|7613|validation|familiar|-18|7|0|
|7613|validation|omitted|-3|3|0|
|7613|fresh|familiar|-19|15|0|
|7613|fresh|omitted|-1|1|0|
|7614|practice|familiar|-166|20|0|
|7614|practice|omitted|-5|2|0|
|7614|validation|familiar|-17|9|0|
|7614|validation|omitted|-4|1|0|
|7614|fresh|familiar|-14|5|0|
|7614|fresh|omitted|-3|2|0|

Across all four programs, Lost and Gained refer to
correctness before and after reordering at 49,152.

|Seed|Panel|Schedule|N|Original|Reordered|Both|Lost|Gained|Lost familiar|Lost BA|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|staged|3072|2592|2590|2514|78|76|32|46|
|7612|practice|direct|3072|256|258|256|0|2|0|0|
|7613|practice|staged|3072|465|413|276|189|137|161|28|
|7613|practice|direct|3072|2097|501|432|1665|69|1625|40|
|7614|practice|staged|3072|366|322|247|119|75|102|17|
|7614|practice|direct|3072|1290|473|338|952|135|914|38|
|7612|validation|staged|2304|1948|1946|1901|47|45|7|40|
|7612|validation|direct|2304|194|192|192|2|0|1|1|
|7613|validation|staged|2304|219|219|121|98|98|83|15|
|7613|validation|direct|2304|244|223|61|183|162|150|33|
|7614|validation|staged|2304|191|219|144|47|75|33|14|
|7614|validation|direct|2304|224|207|64|160|143|120|40|
|7612|fresh|staged|2304|1939|1951|1887|52|64|11|41|
|7612|fresh|direct|2304|192|192|192|0|0|0|0|
|7613|fresh|staged|2304|217|230|126|91|104|70|21|
|7613|fresh|direct|2304|247|242|55|192|187|148|44|
|7614|fresh|staged|2304|222|232|166|56|66|44|12|
|7614|fresh|direct|2304|218|226|64|154|162|119|35|

## Single reads, field choice and externally sequenced calls

No direct reader had practiced a standalone value or field
request. They answered no fresh destination or next-key
original correctly. The [staged readers](STAGED.md) had
practiced those requests and subsequently lost them.
Neither schedule retained a functioning supplied BA path.

The first table counts strict groups on 1,152 fresh requests
per prompt and 1,072 conflicting field choices. Supplied BA
requires two correct calls across every view of a group.
Shift and Start score final answers on originals after
offsetting the emitted key or reusing the starting key.
The next table counts stopped originals for direct practice
except for Conflict strict and Path strict.

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|0|0|0|0|0|0|15|
|7612|direct|0|0|0|0|0|0|48|
|7613|staged|0|0|0|0|0|0|48|
|7613|direct|0|0|0|0|0|0|50|
|7614|staged|0|0|0|0|0|0|45|
|7614|direct|0|0|0|0|0|0|47|

|Seed|Value|Destination|Next key|Conflict strict|Final|Shift|Original|Path strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|96|0|0|0|0|0|48|0|
|7613|101|0|0|0|0|0|50|0|
|7614|102|0|0|0|0|0|47|0|

Each interval spans 3,072 updates. C loss is the mean
answer and stop loss for composition practice. Row through
New describe single-value requests on the fresh panel.

|Seed|Step|C loss|Row|Symbol|Stop|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|39936|1.2452|703|96|1150|96|0|0|0|0|
|7612|43008|1.2455|981|95|1152|95|0|0|0|0|
|7612|46080|1.2451|751|96|1152|96|0|0|0|0|
|7612|49152|1.2450|806|96|1152|96|0|0|0|0|
|7613|39936|0.8286|1085|104|1152|104|0|0|0|0|
|7613|43008|0.6506|999|92|1151|91|0|0|0|0|
|7613|46080|0.4855|1008|99|1143|98|0|0|0|0|
|7613|49152|0.2817|1095|101|1147|101|0|0|0|0|
|7614|39936|1.0898|1147|101|1151|100|0|0|0|0|
|7614|43008|1.0528|1151|98|1134|97|0|0|0|0|
|7614|46080|0.9826|1152|97|1152|97|0|0|0|0|
|7614|49152|0.8622|1150|103|1148|102|0|0|0|0|

## What if both readers receive 24,576 composition batches?

The earlier direct checkpoints also had zero strict fresh
groups. Staged 7612 already had a large advantage on fresh
familiar originals when composition exposure was matched.
For 7613 direct practice led by 23 originals, while for 7614
staged practice led by 17. This comparison cannot separate
the content of the extra lessons from their cost.

Here staged practice used twice as many total positions.
Kept compares adjacent saves within each schedule. Their
composition histories differ at the preceding save, so
the paired difference in retention is left blank.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|49152|12288|12288|24576|39321600|917.33|1553.36|134.55|
|7612|direct|24576|0|0|24576|19660800|478.06|766.95|33.56|
|7613|staged|49152|12288|12288|24576|39321600|916.40|1516.28|103.70|
|7613|direct|24576|0|0|24576|19660800|498.90|901.29|28.15|
|7614|staged|49152|12288|12288|24576|39321600|919.13|1464.40|48.69|
|7614|direct|24576|0|0|24576|19660800|498.47|915.95|42.88|

|Seed|Schedule|Family|Practice|Replay|Fresh|Strict|Kept|Lost|Gained|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|2288|1716|1693|853|549|45|304|1708|1709|1708|1693|1713|12.33|
|7612|staged|omitted|304|232|246|78|0|1|78|565|260|260|236|575|-2.58|
|7612|direct|familiar|192|144|144|0|0|0|0|1728|140|140|16|1728|-0.10|
|7612|direct|omitted|64|48|48|0|0|0|0|242|49|23|4|576|-0.10|
|7613|staged|familiar|410|177|170|0|0|0|0|1725|152|152|23|1728|-0.62|
|7613|staged|omitted|55|42|47|0|0|0|0|506|0|0|0|576|-0.97|
|7613|direct|familiar|558|182|193|0|0|0|0|1727|185|185|25|1728|-0.96|
|7613|direct|omitted|53|37|43|0|0|0|0|142|0|0|0|575|-1.19|
|7614|staged|familiar|310|150|170|0|0|0|0|1720|159|158|12|1728|-0.54|
|7614|staged|omitted|56|41|52|0|0|0|0|189|1|0|0|576|-0.67|
|7614|direct|familiar|341|149|153|0|0|0|0|1725|156|156|12|1725|-0.52|
|7614|direct|omitted|62|42|50|0|0|0|0|575|0|0|0|576|-0.55|

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|1668|1721|1360|1694|1363|1436|1682|46|1358|366|25|893|
|7612|staged|omitted|105|542|240|554|245|284|205|97|238|338|24|326|
|7612|direct|familiar|0|0|0|0|0|0|144|0|144|0|1|10368|
|7612|direct|omitted|0|0|0|0|0|0|48|0|48|0|1|3456|
|7613|staged|familiar|15|1424|8|1366|11|1254|100|739|27|1467|12|3007|
|7613|staged|omitted|1|398|4|422|5|376|26|250|7|507|12|1128|
|7613|direct|familiar|20|1525|20|1392|20|1448|76|1107|22|1541|13|2075|
|7613|direct|omitted|2|506|8|374|4|410|16|403|6|533|13|611|
|7614|staged|familiar|15|947|26|1238|11|909|126|471|29|1437|11|5036|
|7614|staged|omitted|2|423|4|294|1|285|40|186|9|477|11|1044|
|7614|direct|familiar|19|1309|8|1375|3|1227|68|913|35|1398|13|3552|
|7614|direct|omitted|4|500|2|447|3|379|21|322|5|460|13|1062|

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|0|0|0|0|0|0|15|
|7612|direct|0|0|0|0|0|0|48|
|7613|staged|0|0|0|0|0|0|48|
|7613|direct|0|0|0|0|0|0|38|
|7614|staged|0|0|0|0|0|0|45|
|7614|direct|0|0|0|0|0|0|61|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|1572|869|—|
|7612|validation|omitted|184|71|—|
|7612|fresh|familiar|1549|853|—|
|7612|fresh|omitted|198|78|—|
|7613|validation|familiar|-5|0|—|
|7613|validation|omitted|5|0|—|
|7613|fresh|familiar|-23|0|—|
|7613|fresh|omitted|4|0|—|
|7614|validation|familiar|1|0|—|
|7614|validation|omitted|-1|0|—|
|7614|fresh|familiar|17|0|—|
|7614|fresh|omitted|2|0|—|

## Retained fresh groups per second

Runner time includes restart, evaluation and save. Relay
is separate and can overlap the save. Use each history's
own seconds. Neither measure includes time queued between
launches. V, F and C count updates. The second table uses
the measured intersections above.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|49152|12288|12288|24576|39321600|917.33|1553.36|134.55|
|7612|direct|49152|0|0|49152|39321600|955.22|1510.06|59.51|
|7613|staged|49152|12288|12288|24576|39321600|916.40|1516.28|103.70|
|7613|direct|49152|0|0|49152|39321600|976.47|1643.40|53.90|
|7614|staged|49152|12288|12288|24576|39321600|919.13|1464.40|48.69|
|7614|direct|49152|0|0|49152|39321600|978.20|1667.34|77.14|

|Seed|Schedule|Family|Kept|New retained|Run s|Kept/s|New retained/s|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|549|549|1553.36|0.353427|0.353427|
|7612|staged|omitted|0|0|1553.36|0.000000|0.000000|
|7612|direct|familiar|0|0|1510.06|0.000000|0.000000|
|7612|direct|omitted|0|0|1510.06|0.000000|0.000000|
|7613|staged|familiar|0|0|1516.28|0.000000|0.000000|
|7613|staged|omitted|0|0|1516.28|0.000000|0.000000|
|7613|direct|familiar|0|0|1643.40|0.000000|0.000000|
|7613|direct|omitted|0|0|1643.40|0.000000|0.000000|
|7614|staged|familiar|0|0|1464.40|0.000000|0.000000|
|7614|staged|omitted|0|0|1464.40|0.000000|0.000000|
|7614|direct|familiar|0|0|1667.34|0.000000|0.000000|
|7614|direct|omitted|0|0|1667.34|0.000000|0.000000|

For direct practice, Low and High bound new retained groups
from the public totals alone. Charged adds the whole relay
time to runner time. The last three timing columns cover
the four blocks. The others cover only the final block.

|Seed|Programs|Low|High|Low/s|High/s|Charged low/s|Charged high/s|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|0|0|0.0000|0.0000|0.0000|0.0000|
|7612|omitted|0|0|0.0000|0.0000|0.0000|0.0000|
|7613|familiar|0|0|0.0000|0.0000|0.0000|0.0000|
|7613|omitted|0|0|0.0000|0.0000|0.0000|0.0000|
|7614|familiar|0|0|0.0000|0.0000|0.0000|0.0000|
|7614|omitted|0|0|0.0000|0.0000|0.0000|0.0000|

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Elapsed|Archive|All train|All elapsed|All archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2.20|3.90|49.99|7.84|238.73|61.69|4.42|368.86|10.63|955.22|1510.06|59.51|
|7613|2.25|3.91|50.54|7.71|238.50|61.73|7.97|372.70|15.03|976.47|1643.40|53.90|
|7614|2.30|3.92|50.05|7.91|239.74|61.71|10.03|375.75|16.23|978.20|1667.34|77.14|

## Reproduction

All three final direct histories passed parent replay,
split restart, archive readback and independent CPU checks.
Earlier attempts and the [prior block](DIRECT-PACKET-36864.md)
remain part of the record. No protected data entered this audit.

Use the [comparison runner](../../SUBSTEPS.md#rebuild-the-panels-and-compare-schedules)
at `9b093bd` and the [schedule audit](../../../../../tools/residual/reader_substeps_schedule_pairs.py).
These [paired counts](schedule-pairs-packet-direct.json) come from three saved
boundaries per arm. Original group flags remain private.
The public checks verify the endpoints, transitions and
bounds. They cannot recover the underlying group assignments.

[7612](compare-7612-packet-direct-49152.json) · [7613](compare-7613-packet-direct-49152.json) · [7614](compare-7614-packet-direct-49152.json)

```sh
python -BS -m tools.residual.reader_substeps_schedule_pairs packet direct
python -BS -m tools.residual.reader_substeps_schedule_edits packet direct
python -BS -m tools.residual.reader_substeps_trajectories packet direct
python -BS -m tools.residual.reader_substeps_curricula packet direct 49152 --match composition
python -BS -m unittest sss_tests.test_reader_substep_direct_packet_49152
```
