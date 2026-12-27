# Does earlier single-read practice change how packet readers learn?

**Only staged 7612 acquired the familiar programs.** At the
same 24,576 composition updates it answered 1,693 of 1,728
fresh familiar originals correctly, against 144 for direct
7612. The staged advantage was inconsistent across seeds.
Direct 7613 beat staged by 23 originals, and direct 7614
trailed staged by 17. All three direct readers and two
staged readers met the persistent acquisition stall rule.

Each pair started from identical 30,451,712-parameter weights
and saw identical ordered batches of eight composition requests.
The staged arm also completed 12,288 value and 12,288 field
updates first, twice the total training positions by this
reading. The [equal-budget comparison](../../SUBSTEPS.md)
remains open. These results cannot separate prior practice
from extra optimization or changes to AdamW state.

## Where the readers differed

* **Collapse on 7612.** Direct practice found the first row on
  all 1,728 fresh familiar originals, yet returned one response
  across 10,368 views. Changing the key shifted the final state
  by 2,285 in mean Euclidean distance and the symbol logits by
  just 0.014. No key edit changed its response. The staged
  reader got both answers right on 1,668 key edits.
* **Weak acquisition on 7613 and 7614.** Both direct readers
  produced 13 different responses. They changed their response
  on 1,107 and 913 row reorderings. Across the full set of
  1,728 pairs, both responses were correct on 76 and 68 pairs.
  Neither found both rows on any fresh BA original. The 7614
  reader found the first row on 575 of 576.
* **Single reads and transfer.** Every staged reader lost the
  earlier strict value behavior. The direct readers never
  demonstrated that positive. Staged 7612 passed 78 strict
  fresh BA groups at the second reading, all newly correct.
  No reader retained any BA group across the two readings.
  The familiar retention difference ranged from zero to 549
  across seeds on fresh tables. No reader cleared either
  strict retention gate.

The second location distinguishes the strongest trajectory.
For staged 7612 the second-row training loss fell from 1.2270
to 0.0772 nats between blocks. The other five readers ended
between 2.4381 and 2.4754. Each still assigned higher geometric
mean probability to the true second row than to a shifted target.
That separation alone did not yield reliable two-read answers.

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
|7612|staged|2302|1727|2288|1693|False|True|False|False|
|7612|direct|192|144|192|144|True|False|False|False|
|7613|staged|285|164|410|170|True|False|False|False|
|7613|direct|299|163|558|193|True|False|False|False|
|7614|staged|222|144|310|170|True|False|False|False|
|7614|direct|213|151|341|153|True|False|False|False|

## What changed while learning?

![Training loss at matching composition updates](fit-packet.svg)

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
|7612|staged|12288|36864|0.7179|1.3767|0.0209|25.1596|1.2270|18.3972|8.5249|
|7612|staged|24576|49152|0.0524|1.2419|0.0070|26.4141|0.0772|26.0631|5.3168|
|7612|direct|12288|12288|1.2546|1.3338|0.0287|25.9657|2.4835|7.3076|3.9163|
|7612|direct|24576|24576|1.2457|1.2913|0.0037|26.4182|2.4381|7.3251|3.0577|
|7613|staged|12288|36864|1.2616|1.3645|0.0149|24.5816|2.4927|7.0254|3.9459|
|7613|staged|24576|49152|1.2130|1.3304|0.0247|25.1756|2.4594|7.5877|4.1751|
|7613|direct|12288|12288|1.2480|1.3368|0.0347|25.7995|2.4797|8.2315|4.0700|
|7613|direct|24576|24576|1.1907|1.3151|0.0167|26.0088|2.4480|7.5654|4.3812|
|7614|staged|12288|36864|1.2744|1.3826|0.0375|25.2042|2.5216|8.7765|4.4391|
|7614|staged|24576|49152|1.2347|1.3143|0.0180|25.7870|2.4754|9.3818|4.2037|
|7614|direct|12288|12288|1.2536|1.3468|0.0462|25.7630|2.4900|7.9821|3.7933|
|7614|direct|24576|24576|1.2256|1.3196|0.0073|26.1572|2.4702|8.6190|3.4604|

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

### Strict successes retained on the same groups

Each difference is staged minus direct. The same composition
interval does not equalize total training positions. Repeated
tables and related edits are dependent observations.

|Seed|Panel|Family|Staged kept|Direct kept|Difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|564|0|564|
|7612|validation|omitted|0|0|0|
|7612|fresh|familiar|549|0|549|
|7612|fresh|omitted|0|0|0|
|7613|validation|familiar|0|0|0|
|7613|validation|omitted|0|0|0|
|7613|fresh|familiar|0|0|0|
|7613|fresh|omitted|0|0|0|
|7614|validation|familiar|0|0|0|
|7614|validation|omitted|0|0|0|
|7614|fresh|familiar|0|0|0|
|7614|fresh|omitted|0|0|0|

### Single reads, field choice and external reuse

The first three columns after Schedule count strict successes
on 1,152 fresh groups each. Conflict uses the 1,072 requests
where destination and next key differ. Supplied BA requires
both calls with a key bridge on all six views. Shift and Start
score final exact originals with an offset key or the initial key.

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|0|0|0|0|0|0|15|
|7612|direct|0|0|0|0|0|0|48|
|7613|staged|0|0|0|0|0|0|48|
|7613|direct|0|0|0|0|0|0|38|
|7614|staged|0|0|0|0|0|0|45|
|7614|direct|0|0|0|0|0|0|61|

The initial retained value counts use 9,216 and 12,288 total
updates. V strict 1 and 2 count fresh strict value groups
at the two composition readings. Lost V requires an earlier
isolated value pass and under half strict at both later
readings. A dash marks an unavailable positive. Rates divide
fresh retained strict groups by the per-reader run and relay
seconds including earlier practice.

|Seed|Schedule|Initial replay kept|Fresh kept|V strict 1|V strict 2|Lost V|Run + relay s|Familiar kept/s|BA kept/s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|1079|1108|0|0|True|1687.91|0.32525|0.00000|
|7612|direct|0|0|0|0|—|800.51|0.00000|0.00000|
|7613|staged|1152|1152|0|0|True|1619.98|0.00000|0.00000|
|7613|direct|0|0|0|0|—|929.43|0.00000|0.00000|
|7614|staged|1152|1152|0|0|True|1513.10|0.00000|0.00000|
|7614|direct|0|0|0|0|—|958.83|0.00000|0.00000|

## Causal edits and controls

Each edit column counts pairs with both stopped answers
correct. A changed key or either changed operation requires
a new answer. Reordering and the alternative path preserve
the answer. Flips include stop changes. Distinct counts
different responses and Mode the highest frequency across
10,368 familiar or 3,456 BA views.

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

For both readings, Symbol gives the first-token count or
its possible range when stops failed. NLL is original
symbol loss in nats. Symbol-only flips are unavailable.

|Seed|Schedule|C updates|Family|Symbol|Stop|Distinct|Mode|Key|Order|Alt|NLL|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|12288|familiar|1727|1728|12|886|1726|1722|1173|0.0087|
|7612|staged|12288|omitted|23|576|12|309|1|16|23|12.4284|
|7612|staged|24576|familiar|1693–1708|1713|25|893|1668|1682|1358|0.1297|
|7612|staged|24576|omitted|246–247|575|24|326|105|205|238|6.0874|
|7612|direct|12288|familiar|144|1728|1|10368|0|144|144|2.4868|
|7612|direct|12288|omitted|48|576|1|3456|0|48|48|2.4870|
|7612|direct|24576|familiar|144|1728|1|10368|0|144|144|2.4866|
|7612|direct|24576|omitted|48|576|1|3456|0|48|48|2.4866|
|7613|staged|12288|familiar|164|1728|9|4263|16|127|44|2.5366|
|7613|staged|12288|omitted|48|576|8|836|3|33|14|2.5485|
|7613|staged|24576|familiar|170|1728|12|3007|15|100|27|2.5372|
|7613|staged|24576|omitted|47|576|12|1128|1|26|7|2.6515|
|7613|direct|12288|familiar|163|1728|11|2903|9|102|24|2.5159|
|7613|direct|12288|omitted|50|576|11|1227|1|34|12|2.6351|
|7613|direct|24576|familiar|193|1728|13|2075|20|76|22|2.6467|
|7613|direct|24576|omitted|43–44|575|13|611|2|16|6|2.7887|
|7614|staged|12288|familiar|144|1728|6|5584|5|90|45|2.5075|
|7614|staged|12288|omitted|44|576|6|1731|4|26|17|2.5041|
|7614|staged|24576|familiar|170|1728|11|5036|15|126|29|2.5274|
|7614|staged|24576|omitted|52|576|11|1044|2|40|9|2.5604|
|7614|direct|12288|familiar|151|1728|4|7052|8|133|73|2.4898|
|7614|direct|12288|omitted|46|576|4|2040|0|42|23|2.4889|
|7614|direct|24576|familiar|153–156|1725|13|3552|19|68|35|2.5400|
|7614|direct|24576|omitted|50|576|13|1062|4|21|5|2.5504|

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
|7612|staged|familiar|2|0|47|1711|90|0.021|0.033|141|-2.500|53.81|0.1116|522.7|1.886|0.000376|
|7612|staged|familiar|4|1708|91|1711|90|0.989|0.052|33|-4.056|9625|25.58|672.4|1.967|0.08315|
|7612|staged|familiar|6|91|1709|100|238|0.053|0.989|882|0.219|1.69e+04|35.91|1243|2.58|8.738|
|7612|staged|familiar|8|201|25|105|232|0.125|0.037|1693|12.335|3.547e+04|53.95|2198|3.796|29.7|
|7612|staged|omitted|2|0|48|548|3|0.013|0.070|47|-2.465|156.1|0.6795|546.9|1.952|0.002252|
|7612|staged|omitted|4|565|0|534|5|0.980|0.000|9|-3.879|8908|22.85|757.9|2.157|-0.01385|
|7612|staged|omitted|6|35|260|47|29|0.055|0.408|77|-3.060|1.369e+04|28.42|2369|5.285|3.004|
|7612|staged|omitted|8|145|15|48|32|0.105|0.047|246|-2.576|2.375e+04|41.63|4984|10.23|9.007|
|7612|direct|familiar|2|52|90|1727|91|0.029|0.043|144|-0.303|286.5|0.2231|1788|1.686|0.0002425|
|7612|direct|familiar|4|1728|91|1727|91|1.000|0.053|144|-0.280|412.9|0.3247|1676|1.322|0.0001769|
|7612|direct|familiar|6|271|140|410|156|0.063|0.083|144|-0.098|2287|0.01445|8480|0.05636|8.151e-06|
|7612|direct|familiar|8|445|99|464|154|0.034|0.049|144|-0.099|2285|0.01369|8568|0.05345|7.526e-06|
|7612|direct|omitted|2|0|47|489|12|0.011|0.074|48|-0.280|211.2|0.1423|1810|1.792|-0.0003057|
|7612|direct|omitted|4|242|37|489|12|0.377|0.061|48|-0.249|583.7|0.5654|1936|1.714|0.0003799|
|7612|direct|omitted|6|0|49|0|48|0.008|0.073|48|-0.096|4216|0.05101|9341|0.1656|4.31e-05|
|7612|direct|omitted|8|98|37|0|47|0.055|0.039|48|-0.097|4195|0.04848|9465|0.157|4.081e-05|
|7613|staged|familiar|2|118|78|1718|91|0.054|0.040|144|-0.417|119.1|0.09776|4549|4.427|-0.0001648|
|7613|staged|familiar|4|1725|91|1718|91|0.991|0.053|154|-0.362|2321|3.051|4814|4.174|-0.008516|
|7613|staged|familiar|6|277|152|159|139|0.053|0.084|158|-0.390|2972|3.45|4745|3.393|0.02049|
|7613|staged|familiar|8|1230|89|90|137|0.311|0.047|170|-0.619|4414|4.562|4932|3.224|0.07264|
|7613|staged|omitted|2|27|0|512|2|0.050|0.023|48|-0.481|279.2|0.3098|4674|5.182|0.0004029|
|7613|staged|omitted|4|506|0|532|0|0.767|0.004|49|-0.695|1491|2.196|4851|3.886|-0.02558|
|7613|staged|omitted|6|49|0|74|0|0.094|0.002|49|-0.763|2785|3.656|4730|2.883|0.01095|
|7613|staged|omitted|8|401|2|155|0|0.309|0.030|47|-0.966|4973|5.989|5179|4.029|0.003739|
|7613|direct|familiar|2|412|33|1722|90|0.259|0.029|148|-0.357|1156|1.08|2781|1.447|0.02147|
|7613|direct|familiar|4|1727|91|1721|90|0.998|0.053|155|-0.676|3505|3.723|3523|2.627|0.09015|
|7613|direct|familiar|6|42|185|103|150|0.028|0.091|183|-0.848|5253|4.681|4155|3.103|0.1421|
|7613|direct|familiar|8|302|99|106|150|0.069|0.065|193|-0.960|6267|5.566|4719|3.693|0.1731|
|7613|direct|omitted|2|259|4|188|30|0.235|0.030|49|-0.408|1143|1.039|2827|1.445|0.002618|
|7613|direct|omitted|4|142|35|183|32|0.239|0.059|44|-0.863|4027|4.242|3985|3.279|0.004539|
|7613|direct|omitted|6|16|0|53|0|0.029|0.002|45|-1.044|5759|5.343|4873|4.036|-0.02278|
|7613|direct|omitted|8|31|21|53|0|0.030|0.042|43|-1.193|6797|6.25|5657|4.771|-0.04478|
|7614|staged|familiar|2|4|93|1719|93|0.024|0.050|144|-0.471|1504|0.3036|9092|2.341|-0.0008302|
|7614|staged|familiar|4|1720|91|1721|93|0.995|0.053|151|-0.459|2678|1.442|9228|2.54|0.01639|
|7614|staged|familiar|6|84|159|175|133|0.047|0.083|155|-0.484|3709|2.015|9515|2.242|0.04098|
|7614|staged|familiar|8|115|19|166|133|0.108|0.026|170|-0.544|4226|2.621|9612|2.335|0.07379|
|7614|staged|omitted|2|0|3|145|30|0.001|0.039|48|-0.518|1348|0.3609|8891|3.342|-0.001064|
|7614|staged|omitted|4|189|28|249|23|0.320|0.049|45|-0.508|2455|1.905|9048|3.653|-0.02003|
|7614|staged|omitted|6|11|1|14|43|0.041|0.029|50|-0.623|3400|2.788|9015|2.874|0.001951|
|7614|staged|omitted|8|23|39|19|44|0.096|0.043|52|-0.672|3557|3.109|9026|2.701|0.01049|
|7614|direct|familiar|2|1717|89|1724|92|0.630|0.051|153|-0.481|1803|1.79|2117|1.411|0.008735|
|7614|direct|familiar|4|1725|91|1718|92|0.998|0.053|161|-0.546|2966|2.383|2612|1.587|0.02542|
|7614|direct|familiar|6|305|156|339|134|0.066|0.083|155|-0.515|3521|2.438|2872|1.61|0.034|
|7614|direct|familiar|8|167|0|342|136|0.041|0.009|153|-0.517|3659|2.455|2938|1.617|0.03735|
|7614|direct|omitted|2|570|0|562|0|0.812|0.011|43|-0.506|2093|2.012|2223|1.544|-0.01096|
|7614|direct|omitted|4|575|0|567|0|0.997|0.000|49|-0.529|3377|2.652|2740|1.682|0.02257|
|7614|direct|omitted|6|121|0|193|0|0.089|0.000|48|-0.537|3898|2.605|2949|1.689|0.01359|
|7614|direct|omitted|8|0|49|193|0|0.003|0.081|50|-0.547|4055|2.663|3030|1.734|0.009328|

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
|7612|staged|49152|12288|12288|24576|39321600|917.33|1553.36|134.55|
|7612|direct|24576|0|0|24576|19660800|478.06|766.95|33.56|
|7613|staged|49152|12288|12288|24576|39321600|916.40|1516.28|103.70|
|7613|direct|24576|0|0|24576|19660800|498.90|901.29|28.15|
|7614|staged|49152|12288|12288|24576|39321600|919.13|1464.40|48.69|
|7614|direct|24576|0|0|24576|19660800|498.47|915.95|42.88|

Continue from the [first direct blocks](DIRECT-PAIR.md) at
`9b093bd` using the [registered procedure](../../SUBSTEPS.md#internal-composition-and-order-controls),
schedule direct, architecture packet, end 24576 and seeds
7612–7614. Retain AdamW state, RNG and the seeded cursor.
Use the [staged histories](STAGED-PAIR.md) for the other arm.

[Generator](../../../../../sss/suites/ascii_school/reader_substeps.py) ·
[Ordered losses](../../../../../sss_integration/reader_ordered.py) ·
[Assessment](../../../../../sss_integration/reader_compose_eval.py) ·
[Runner](../../../../../sss_integration/reader_substeps_compare.py) ·
[Matched batches](../../../../../tools/residual/reader_substeps_curricula.py) ·
[Audit](../../../../../tools/residual/reader_substeps_direct_fit.py) ·
[Tests](../../../../../sss_tests/test_reader_substep_direct_fit.py)

[7612](compare-7612-packet-direct-24576.json) · [7613](compare-7613-packet-direct-24576.json) · [7614](compare-7614-packet-direct-24576.json)

```sh
python -BS -m tools.residual.reader_substeps_direct_fit packet
python -BS -m tools.residual.reader_substeps_direct_fit packet --svg
python -BS -m unittest sss_tests.test_reader_substep_direct_fit
```
