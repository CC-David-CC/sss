# Can sequence readers learn two reads without earlier field practice?

**All three direct sequence readers stalled on the familiar
requests.** They found the first row on 1,636 to 1,724 of
1,728 fresh originals. Only 127 to 158 second locations
were correct. All generated the correct stop, and none
passed a six-view group. The solver passed every group.

Staging helped most for 7612. At the second reading its
familiar count was 1,675 against 147 for direct practice.
On the same 1,728 requests it got 1,624 key contrasts and
1,647 row shuffles right on both sides. On the omitted BA
program it located the second row only five times out of
576, gave 17 correct answers and got one key contrast right.
No reader retained a strict BA group.

The other seeds tell different stories. Staged 7613 also
stalled. Staged 7614 fell from 1,422 to 1,112 fresh familiar
answers and lost 188 of its 217 strict groups. Its mean
training loss on answers still fell from 0.9234 to 0.5081
nats between blocks. None of the staged sequence readers met
the acquisition rule across both readings. The reversed
program control passed 11 BA groups at the end, above every
learned reader. The isolated value gate also failed.

## What the comparison matches

Each pair started from the same weights and saw the same
196,608 composition examples in the same minibatches, including
repeats. Staged readers had an additional 24,576 updates
on single reads and field choice. That doubled their training
positions and changed the optimizer state at the switch.
The [packet comparison](FIT-PACKET.md) also found three
direct stalls. Those readers share seeds and tasks with the
sequence comparison. Claims about order require the matched
interleaving study. Direct and interleaved runs continue to
49,152 total updates under the [fixed protocol](../../SUBSTEPS.md).

## Did they acquire familiar requests?

The [stall diagnostic](../../SUBSTEPS-STALLS.md#when-to-investigate)
uses two measurements separated by 12,288 composition updates.
Practice counts 2,304 AA, AB and BB originals on practice
tables. Fresh counts 1,728 on 48 additional development tables.
A correct original includes the stop. Stall requires less than
half correct on practice and a quarter on fresh tables at both
readings. Acquired requires at least 95% and 90% respectively
at both. The two stricter gates require retaining 90% of all
six-view groups on each development panel, by family.

|Seed|Schedule|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|Familiar gate|BA gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|2129|1573|2287|1675|False|False|False|False|
|7612|direct|383|219|335|147|True|False|False|False|
|7613|staged|317|166|540|202|True|False|False|False|
|7613|direct|218|143|328|179|True|False|False|False|
|7614|staged|1901|1422|1526|1112|False|False|False|False|
|7614|direct|309|173|415|188|True|False|False|False|

## What changed while learning?

![Training loss at matching composition updates](fit-sequence.svg)

Each point averages 3,072 training updates. Interval means
are weighted by update count to align the finer initial
readings with the staged run. The table below averages
the first and second 12,288-update blocks separately.

Answer averages cross-entropy for the symbol and stop.
Helper combines row and field supervision over depth.
First and Second measure negative log probability on the
target rows at blocks four and six. Shift uses the preceding
example's target in the same batch as a diagnostic. It is
excluded from the optimized loss. Norm is the mean gradient
norm before clipping. These are training measurements.

|Seed|Schedule|C updates|Total|Answer|Helper|First|Shift 1|Second|Shift 2|Norm|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|12288|36864|0.6967|0.9043|0.0743|21.5228|0.7965|15.6219|18.4003|
|7612|staged|24576|49152|0.0901|0.5162|0.0131|25.5876|0.0993|23.9504|8.4294|
|7612|direct|12288|12288|1.2412|1.7962|0.6600|18.6854|2.5187|7.0106|4.4377|
|7612|direct|24576|24576|1.1901|1.3787|0.0850|22.7172|2.4447|9.0986|4.8802|
|7613|staged|12288|36864|1.2327|1.4539|0.0732|21.8165|2.5699|6.2283|5.4457|
|7613|staged|24576|49152|1.1889|1.4046|0.1161|22.0949|2.4855|7.8883|6.6031|
|7613|direct|12288|12288|1.2531|2.5171|2.1077|9.1379|2.5377|7.0138|6.0561|
|7613|direct|24576|24576|1.2307|1.4183|0.1331|16.9898|2.5114|7.2402|5.9359|
|7614|staged|12288|36864|0.9234|1.0766|0.1603|15.0978|1.2028|9.6258|25.1058|
|7614|staged|24576|49152|0.5081|0.8367|0.1493|16.0254|0.7175|10.6937|39.5714|
|7614|direct|12288|12288|1.2491|1.6404|0.4556|14.7481|2.5060|7.0586|5.6956|
|7614|direct|24576|24576|1.2068|1.3601|0.0744|18.1452|2.4777|8.2346|4.4450|

## Where the free reader succeeded

Results below use 24,576 composition updates. The replay
panel uses the original validation tables, with the same
denominators as the fresh panel. Omitted counts BA requests,
768 on practice tables and 576 per development panel. BA
never entered training. Strict requires all six views,
including [edits crossing families](../BA-VIEWS.md).
From Strict onward the columns refer to fresh tables.
Kept, Lost and Gained use the preceding composition boundary.
Row 1 and Row 2 use top locations at blocks four and six.
Exact there counts correct answers within Both. Margin is
the mean true-symbol logit minus the strongest alternative.

|Seed|Schedule|Family|Practice|Replay|Fresh|Strict|Kept|Lost|Gained|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|2287|1697|1675|506|302|76|204|1720|1697|1696|1669|1728|9.75|
|7612|staged|omitted|23|18|17|1|0|0|1|482|5|5|5|576|-11.07|
|7612|direct|familiar|335|148|147|0|0|0|0|1724|158|157|26|1728|-0.60|
|7612|direct|omitted|62|45|51|0|0|0|0|0|0|0|0|576|-0.67|
|7613|staged|familiar|540|173|202|0|0|0|0|1714|146|145|27|1728|-1.09|
|7613|staged|omitted|50|49|47|0|0|0|0|243|15|4|1|576|-1.29|
|7613|direct|familiar|328|183|179|0|0|0|0|1701|127|123|13|1728|-0.43|
|7613|direct|omitted|55|46|42|0|0|0|0|564|0|0|0|576|-0.53|
|7614|staged|familiar|1526|1163|1112|74|29|188|45|1653|1208|1201|1092|1728|1.48|
|7614|staged|omitted|28|18|16|0|0|0|0|516|0|0|0|576|-5.69|
|7614|direct|familiar|415|184|188|0|0|0|0|1636|154|147|17|1728|-0.74|
|7614|direct|omitted|60|41|52|0|0|0|0|150|41|12|0|576|-0.95|

### Strict successes retained on the same groups

Each difference is staged minus direct. The same composition
interval does not equalize total training positions. Repeated
tables and related edits are dependent observations.

|Seed|Panel|Family|Staged kept|Direct kept|Difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|326|0|326|
|7612|validation|omitted|0|0|0|
|7612|fresh|familiar|302|0|302|
|7612|fresh|omitted|0|0|0|
|7613|validation|familiar|0|0|0|
|7613|validation|omitted|0|0|0|
|7613|fresh|familiar|0|0|0|
|7613|fresh|omitted|0|0|0|
|7614|validation|familiar|51|0|51|
|7614|validation|omitted|0|0|0|
|7614|fresh|familiar|29|0|29|
|7614|fresh|omitted|0|0|0|

### Single reads, field choice and external reuse

The first three columns after Schedule count strict successes
on 1,152 fresh groups each. Conflict uses the 1,072 requests
where destination and next key differ. Supplied BA requires
both calls with a key bridge on all six views. Shift and Start
score final exact originals with an offset key or the initial key.

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|0|0|0|0|0|0|75|
|7612|direct|0|0|0|0|0|0|54|
|7613|staged|0|0|0|0|0|0|47|
|7613|direct|0|0|0|0|0|0|45|
|7614|staged|0|0|0|0|0|0|52|
|7614|direct|0|0|0|0|0|0|50|

The initial retained value counts use 9,216 and 12,288 total
updates. V strict 1 and 2 count fresh strict value groups
at the two composition readings. Lost V requires an earlier
isolated value pass and under half strict at both later
readings. A dash marks an unavailable positive. Rates divide
fresh retained strict groups by the per-reader run and relay
seconds including earlier practice.

|Seed|Schedule|Initial replay kept|Fresh kept|V strict 1|V strict 2|Lost V|Run + relay s|Familiar kept/s|BA kept/s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|498|501|0|0|—|1258.38|0.23999|0.00000|
|7612|direct|0|0|0|0|—|642.64|0.00000|0.00000|
|7613|staged|0|0|0|0|—|1238.16|0.00000|0.00000|
|7613|direct|0|0|0|0|—|629.40|0.00000|0.00000|
|7614|staged|364|384|0|0|—|1253.92|0.02313|0.00000|
|7614|direct|0|0|0|0|—|641.50|0.00000|0.00000|

## Causal edits and controls

Each edit column counts pairs with both stopped answers
correct. A changed key or either changed operation requires
a new answer. Reordering and the alternative path preserve
the answer. Flips include stop changes. Distinct counts
different responses and Mode the highest frequency across
10,368 familiar or 3,456 BA views.

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|1624|1719|1111|1687|1090|1323|1647|73|1109|614|12|934|
|7612|staged|omitted|1|550|17|537|16|181|8|179|17|556|12|331|
|7612|direct|familiar|11|1395|5|1066|8|1198|36|1272|17|1456|12|2852|
|7612|direct|omitted|2|441|3|344|2|400|14|425|5|490|12|944|
|7613|staged|familiar|30|1603|11|1263|13|1447|67|1281|22|1577|12|1444|
|7613|staged|omitted|4|521|1|231|5|443|10|416|4|529|12|503|
|7613|direct|familiar|17|1339|21|1154|9|1277|132|512|21|1561|11|2572|
|7613|direct|omitted|4|521|3|174|1|255|29|202|5|533|11|648|
|7614|staged|familiar|705|1650|486|1617|536|1152|912|634|577|1007|12|1275|
|7614|staged|omitted|1|544|10|527|4|64|4|246|13|549|12|464|
|7614|direct|familiar|25|1458|18|1273|16|1343|81|1082|19|1544|12|2094|
|7614|direct|omitted|2|489|2|237|4|285|26|303|7|526|12|573|

For both readings, Symbol gives the first-token count or
its possible range when stops failed. NLL is original
symbol loss in nats. Symbol-only flips are unavailable.

|Seed|Schedule|C updates|Family|Symbol|Stop|Distinct|Mode|Key|Order|Alt|NLL|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|12288|familiar|1573|1728|12|928|1431|1478|1009|0.5990|
|7612|staged|12288|omitted|32|576|12|324|2|10|27|9.4509|
|7612|staged|24576|familiar|1675|1728|12|934|1624|1647|1109|0.2274|
|7612|staged|24576|omitted|17|576|12|331|1|8|17|11.4158|
|7612|direct|12288|familiar|219|1728|12|1559|32|142|21|2.5179|
|7612|direct|12288|omitted|45|576|12|661|1|35|7|2.5831|
|7612|direct|24576|familiar|147|1728|12|2852|11|36|17|2.5481|
|7612|direct|24576|omitted|51|576|12|944|2|14|5|2.5695|
|7613|staged|12288|familiar|166|1728|12|3564|15|75|24|2.5095|
|7613|staged|12288|omitted|47|576|12|1151|4|17|10|2.5447|
|7613|staged|24576|familiar|202|1728|12|1444|30|67|22|2.7117|
|7613|staged|24576|omitted|47|576|12|503|4|10|4|2.8179|
|7613|direct|12288|familiar|143|1728|4|6125|8|134|43|2.4940|
|7613|direct|12288|omitted|50|576|4|1603|3|46|13|2.5002|
|7613|direct|24576|familiar|179|1728|11|2572|17|132|21|2.4947|
|7613|direct|24576|omitted|42|576|11|648|4|29|5|2.5288|
|7614|staged|12288|familiar|1422|1728|12|1025|1168|1290|834|0.7054|
|7614|staged|12288|omitted|12|576|12|349|1|8|10|7.4390|
|7614|staged|24576|familiar|1112|1728|12|1275|705|912|577|1.7684|
|7614|staged|24576|omitted|16|576|12|464|1|4|13|6.1179|
|7614|direct|12288|familiar|173|1728|11|3694|14|113|17|2.4954|
|7614|direct|12288|omitted|49|576|10|1079|2|34|7|2.5190|
|7614|direct|24576|familiar|188|1728|12|2094|25|81|19|2.5589|
|7614|direct|24576|omitted|52|576|12|573|2|26|7|2.6454|

Controls count strict groups. Shift assigns another table's
answer, AB fixes the operations and Reverse swaps their order.

|Seed|Schedule|Family|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|1728|0|0|0|0|0|0|0|33|
|7612|staged|omitted|576|0|0|0|0|0|0|0|11|
|7612|direct|familiar|1728|0|0|0|0|0|0|0|33|
|7612|direct|omitted|576|0|0|0|0|0|0|0|11|
|7613|staged|familiar|1728|0|0|0|0|0|0|0|33|
|7613|staged|omitted|576|0|0|0|0|0|0|0|11|
|7613|direct|familiar|1728|0|0|0|0|0|0|0|33|
|7613|direct|omitted|576|0|0|0|0|0|0|0|11|
|7614|staged|familiar|1728|0|0|0|0|0|0|0|33|
|7614|staged|omitted|576|0|0|0|0|0|0|0|11|
|7614|direct|familiar|1728|0|0|0|0|0|0|0|33|
|7614|direct|omitted|576|0|0|0|0|0|0|0|11|

## Pass by pass

Row and Trace count native and auxiliary top locations on
fresh originals. Mass is mean native probability on that
location. Key and Order give mean Euclidean distances between
original and edited states and between their symbol logits.
Key contrast measures the change in preference for the new
correct symbol over the old one, edited minus original.
Positive values can coexist with two wrong answers. Absolute
state scales can differ across runs. The distance analysis
is descriptive and was added after inspecting the first seed.

|Seed|Schedule|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Mass 1|Mass 2|Exact|Margin|Key state|Logits|Order state|Logits|Key contrast|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|2|31|75|1720|91|0.022|0.032|0|-6.187|141|0.4542|293.1|1.088|0.0009744|
|7612|staged|familiar|4|1720|91|1720|92|0.995|0.053|5|-5.940|2464|9.783|350.3|1.538|0.03177|
|7612|staged|familiar|6|92|1697|92|1034|0.054|0.975|25|-3.644|3853|15.72|549.7|2.259|5.745|
|7612|staged|familiar|8|162|829|91|1017|0.068|0.225|1675|9.749|3.675e+04|36.96|7459|14.95|25.58|
|7612|staged|omitted|2|18|27|482|0|0.029|0.032|0|-6.371|97.9|0.3101|372.1|1.374|-0.00234|
|7612|staged|omitted|4|482|1|479|0|0.820|0.002|4|-6.031|2632|10.68|619.5|2.808|-0.05872|
|7612|staged|omitted|6|45|5|45|8|0.076|0.012|4|-6.508|3966|16.54|1174|5.126|-0.5086|
|7612|staged|omitted|8|66|14|38|8|0.082|0.017|17|-11.069|3.358e+04|42.57|1.202e+04|21.26|-0.9945|
|7612|direct|familiar|2|197|84|1704|90|0.087|0.045|139|-0.593|1812|2.128|2736|2.74|0.01181|
|7612|direct|familiar|4|1724|91|1724|91|0.996|0.053|145|-0.890|3104|3.663|3567|3.829|0.03048|
|7612|direct|familiar|6|314|158|289|160|0.060|0.085|154|-0.569|3997|3.535|4270|3.582|0.03775|
|7612|direct|familiar|8|562|39|290|158|0.158|0.045|147|-0.597|5064|3.352|5179|3.219|0.0499|
|7612|direct|omitted|2|177|19|0|37|0.151|0.030|44|-0.574|1746|2.108|2801|2.837|0.01275|
|7612|direct|omitted|4|0|37|0|37|0.000|0.066|48|-1.083|3590|4.528|4127|4.738|-0.098|
|7612|direct|omitted|6|138|0|139|0|0.097|0.000|47|-0.683|4539|4.223|5004|4.485|-0.04873|
|7612|direct|omitted|8|145|27|125|0|0.156|0.027|51|-0.668|5656|3.658|6126|3.723|-0.03108|
|7613|staged|familiar|2|1085|91|1690|92|0.376|0.042|131|-1.226|7890|12.31|6293|10.52|-0.01545|
|7613|staged|familiar|4|1714|90|1721|91|0.982|0.052|130|-0.868|9781|9.686|8064|8.485|0.01943|
|7613|staged|familiar|6|156|146|141|154|0.051|0.082|141|-0.913|1.09e+04|9.549|8986|8.368|0.03565|
|7613|staged|familiar|8|156|104|175|141|0.078|0.045|202|-1.094|1.684e+04|13.64|1.301e+04|11.14|0.2185|
|7613|staged|omitted|2|281|12|208|22|0.301|0.028|48|-1.290|8786|13.03|7073|11.67|-0.05935|
|7613|staged|omitted|4|243|20|206|21|0.413|0.033|66|-0.920|1.041e+04|10.42|8483|9.261|0.033|
|7613|staged|omitted|6|74|15|55|29|0.054|0.039|55|-1.005|1.162e+04|10.71|9450|8.949|0.03033|
|7613|staged|omitted|8|56|13|63|30|0.096|0.023|47|-1.290|1.777e+04|14.69|1.373e+04|11.75|-0.01866|
|7613|direct|familiar|2|116|66|1692|88|0.060|0.035|183|-0.440|9276|3.949|2521|1.334|0.06082|
|7613|direct|familiar|4|1701|92|1708|90|0.983|0.053|175|-0.473|9568|4.441|2860|1.464|0.05545|
|7613|direct|familiar|6|105|127|25|165|0.054|0.082|166|-0.440|9242|4.18|3135|1.528|0.06313|
|7613|direct|familiar|8|277|44|12|157|0.060|0.029|179|-0.426|1.049e+04|4.4|3658|1.642|0.07221|
|7613|direct|omitted|2|50|24|552|0|0.070|0.034|59|-0.544|6157|4.242|2031|1.502|-0.03943|
|7613|direct|omitted|4|564|0|563|0|0.979|0.000|51|-0.523|6294|5.21|2285|1.587|-0.03934|
|7613|direct|omitted|6|23|0|8|0|0.072|0.001|54|-0.530|6395|4.354|2426|1.389|-0.02317|
|7613|direct|omitted|8|62|43|5|0|0.059|0.046|42|-0.531|8576|5.226|3192|1.801|-0.001637|
|7614|staged|familiar|2|594|114|1630|92|0.178|0.047|0|-7.372|269|0.525|329.7|0.5007|0.0004826|
|7614|staged|familiar|4|1653|91|1629|92|0.950|0.052|0|-6.175|7073|8.731|981.8|1.331|0.06569|
|7614|staged|familiar|6|82|1208|100|807|0.048|0.684|177|-4.129|1.751e+04|20.78|5719|7.628|4.708|
|7614|staged|familiar|8|90|639|100|810|0.044|0.180|1112|1.480|1.054e+05|16.19|4.102e+04|8.461|8.925|
|7614|staged|omitted|2|239|7|500|0|0.193|0.014|0|-7.370|306|0.6434|345|0.5467|0.002064|
|7614|staged|omitted|4|516|5|501|0|0.890|0.006|0|-6.304|7166|9.074|1761|2.451|-0.1474|
|7614|staged|omitted|6|34|0|46|0|0.057|0.004|12|-6.667|1.757e+04|21.72|7572|10.22|-0.07804|
|7614|staged|omitted|8|42|5|42|0|0.055|0.017|16|-5.688|1.036e+05|16.68|4.82e+04|10.04|-0.8186|
|7614|direct|familiar|2|285|65|1632|87|0.135|0.033|131|-0.388|841.5|0.7916|1558|1.219|0.01196|
|7614|direct|familiar|4|1636|91|1643|89|0.923|0.051|129|-0.687|2323|3.072|2120|2.112|0.07524|
|7614|direct|familiar|6|156|154|212|140|0.052|0.083|190|-0.685|2880|3.79|2493|2.699|0.09388|
|7614|direct|familiar|8|172|69|213|141|0.075|0.040|188|-0.738|3801|4.453|3136|3.279|0.1359|
|7614|direct|omitted|2|71|25|111|37|0.120|0.036|48|-0.391|970|0.8983|1463|1.106|-0.0158|
|7614|direct|omitted|4|150|33|129|32|0.301|0.055|32|-0.803|2525|3.496|1994|2.027|-0.01694|
|7614|direct|omitted|6|64|41|69|42|0.038|0.048|60|-0.818|3119|4.087|2330|2.668|0.009319|
|7614|direct|omitted|8|51|23|63|42|0.071|0.037|52|-0.950|4233|4.961|3036|3.524|-0.01373|

## Budget and reproduction

Run includes training, evaluation and local checkpoint work.
Relay gives the separately recorded archive time and can
overlap a save. Treat run plus relay as a cost estimate. Concurrent
readers can overlap, so adding rows does not recover calendar
time. See the [first-block timing comparison](DIRECT-TIMING.md).
All new boundaries passed exact replay, split restart,
archive and independent aggregate checks. The protected
assessment was untouched.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|49152|12288|12288|24576|39321600|653.02|1192.98|65.40|
|7612|direct|24576|0|0|24576|19660800|333.57|610.59|32.05|
|7613|staged|49152|12288|12288|24576|39321600|659.82|1186.87|51.29|
|7613|direct|24576|0|0|24576|19660800|333.14|603.85|25.55|
|7614|staged|49152|12288|12288|24576|39321600|659.51|1192.51|61.41|
|7614|direct|24576|0|0|24576|19660800|331.79|609.05|32.45|

Continue from the [first direct blocks](DIRECT-PAIR.md) at
`9b093bd` using the [registered procedure](../../SUBSTEPS.md#internal-composition-and-order-controls),
schedule direct, architecture sequence, end 24576 and seeds
7612–7614. Retain AdamW state, RNG and the seeded cursor.
Use the [staged histories](STAGED-PAIR.md) for the other arm.

[Generator](../../../../../sss/suites/ascii_school/reader_substeps.py) ·
[Ordered losses](../../../../../sss_integration/reader_ordered.py) ·
[Assessment](../../../../../sss_integration/reader_compose_eval.py) ·
[Runner](../../../../../sss_integration/reader_substeps_compare.py) ·
[Matched batches](../../../../../tools/residual/reader_substeps_curricula.py) ·
[Audit](../../../../../tools/residual/reader_substeps_direct_fit.py) ·
[Tests](../../../../../sss_tests/test_reader_substep_direct_fit.py)

[7612](compare-7612-sequence-direct-24576.json) · [7613](compare-7613-sequence-direct-24576.json) · [7614](compare-7614-sequence-direct-24576.json)

```sh
python -BS -m tools.residual.reader_substeps_direct_fit sequence
python -BS -m tools.residual.reader_substeps_direct_fit sequence --svg
python -BS -m unittest sss_tests.test_reader_substep_direct_fit
```
