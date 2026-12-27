# Three sequence schedules after the same 12,288 composition updates

**Staging led on familiar requests for two seeds. None
of the nine sequence readers passed even one strict fresh
BA group.** After the same composition batches, staged
7612 and 7614 answered 1,573 and 1,422 familiar originals
out of 1,728. Their interleaved counterparts answered 129
and 144. For 7613 every schedule stayed at or below 166.

The interleaved readers also failed in different ways.
Seed 7614 returned a single response across all views of
each two-read family. Seed 7613 found both rows on 474
fresh familiar originals, but only 44 of those responses
were correct. These checkpoints precede the fixed endpoint.

Every reader practiced the same 98,304 two-read requests,
counting repeats, with the same batch partners in the same
order for each seed. Starting weights match within a seed.
The direct reader saw only these requests. Interleaving added
6,144 single-read and 6,144 field updates. Staging added
12,288 of each before the first two-read update. Time, task
mix and optimizer history differ. The [registered test of order](../../SUBSTEPS.md#equal-total-training)
requires equal exposure to all three tasks at 49,152 updates.

## How much training did this take?

V, the three F columns and C count requests, eight per update
and 100 positions per request. Prompt frequencies vary because
the last field permutation can be incomplete. Train and Run
sum training and full runner seconds respectively. Run includes
training. Relay gives separate archive seconds. These are
individual costs. The relay overlaps saving and some earlier
runs overlapped each other. Do not sum these clocks.

|Seed|Schedule|Updates|V|F value|F destination|F key|C|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|direct|12288|0|0|0|0|98304|166.6|313.1|16.6|
|7612|interleaved|24576|49152|16379|16391|16382|98304|336.3|606.9|25.2|
|7612|staged|36864|98304|32768|32795|32741|98304|491.2|900.2|48.8|
|7613|direct|12288|0|0|0|0|98304|166.5|312.4|14.7|
|7613|interleaved|24576|49152|16403|16368|16381|98304|334.6|605.8|27.5|
|7613|staged|36864|98304|32778|32749|32777|98304|492.9|894.3|42.0|
|7614|direct|12288|0|0|0|0|98304|165.3|311.7|16.1|
|7614|interleaved|24576|49152|16379|16365|16408|98304|336.4|613.3|32.7|
|7614|staged|36864|98304|32762|32773|32769|98304|493.6|895.9|44.1|

For the three new interleaved blocks alone, the times below
include the restored endpoint replay, split verification and
four assessments. Elapsed covers the runner. Archive gives
the separate verified transfer.

|Seed|Setup|Restore|Replay|Split|Training|Probes|Save|Elapsed|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2.122|3.917|48.957|7.495|168.118|58.353|4.297|293.344|10.324|
|7613|2.124|3.917|50.184|5.787|166.698|58.386|10.031|297.212|17.332|
|7614|2.137|3.911|48.992|7.220|167.924|58.521|9.831|298.619|16.829|

## What changed during composition practice?

The second-row loss averaged 0.80 and 1.20 nats for staged
7612 and 7614. All seven other histories averaged at least
2.48. Mean answer loss on composition practice stayed above
1.25 nats in all three interleaved histories. Learning to
locate the first row in 7612 and 7613 was insufficient.

Average each loss over the 12,288 C updates alone. Answer
includes symbol and stop. Helper combines auxiliary terms.
First and Second give negative log probabilities of the
correct rows at blocks four and six. Shift uses the previous
example's target as a diagnostic. Norm precedes clipping.
The audit also matches five batch overlap statistics across
the three schedules.

|Seed|Schedule|Answer|Helper|First|Shift 1|Second|Shift 2|Norm|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|direct|1.2412|1.7962|0.6600|18.6854|2.5187|7.0106|4.4377|
|7612|interleaved|1.2589|1.6132|0.4224|21.9937|2.5051|7.9704|4.3191|
|7612|staged|0.6967|0.9043|0.0743|21.5228|0.7965|15.6219|18.4003|
|7613|direct|1.2531|2.5171|2.1077|9.1379|2.5377|7.0138|6.0561|
|7613|interleaved|1.2564|1.5333|0.2525|23.2871|2.4849|6.9505|5.0986|
|7613|staged|1.2327|1.4539|0.0732|21.8165|2.5699|6.2283|5.4457|
|7614|direct|1.2491|1.6404|0.4556|14.7481|2.5060|7.0586|5.6956|
|7614|interleaved|1.2577|2.7720|2.5292|7.4075|2.5346|6.6601|5.6152|
|7614|staged|0.9234|1.0766|0.1603|15.0978|1.2028|9.6258|25.1058|

## Where did the reader lose the answer?

Interleaved 7613 changed 887 responses when the requested
key changed on familiar tables. Just six pairs had both
answers right. Seed 7614 gave the same response before and
after every key edit and every row shuffle. Its 144 correct
familiar originals survived shuffling, yet no key pair passed.
The solver passed every group. Even the reversed-operation
shortcut beat all nine readers on strict BA.

Practice counts stopped originals on practice tables, 2,304
familiar and 768 omitted. BA was always excluded from training.
Replay and Fresh count originals on the original and additional
development tables, each with 1,728 familiar AA, AB and BB
and 576 omitted BA. Remaining columns use Fresh. Row 1 and
Row 2 are native top locations at blocks four and six. Exact
there requires a correct stopped answer and both locations.
Strict requires [all six views](../BA-VIEWS.md).

Three counts correct original, key change and row reorder
together. Located also requires both original locations correct.
Ranges give [bounds](../../../../../tools/residual/reader_substeps_program.py)
from available intersections. Kept compares to the previous
12,288 **total** updates within that reader. Direct has no
earlier native reading, interleaved had 6,144 C updates and
staged had none. These retention intervals differ.

|Seed|Schedule|Family|Practice|Replay|Fresh|Row 1|Row 2|Both|Exact there|Strict|Three|Located|Kept three|Kept strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|direct|familiar|383|192|219|1713|142|141|45|0|0–32|0–32|—|—|
|7612|direct|omitted|53|48|45|34|2|0|0|0|0–1|0|—|—|
|7612|interleaved|familiar|200|145|129|1723|130|130|27|0|0–4|0–4|0–4|0|
|7612|interleaved|omitted|79|44|55|573|1|1|0|0|0–5|0|0–3|0|
|7612|staged|familiar|2129|1572|1573|1727|1675|1675|1559|378|1336–1431|1322–1431|0–12|0|
|7612|staged|omitted|18|24|32|554|7|7|4|0|0–2|0–2|0–2|0|
|7613|direct|familiar|218|144|143|1721|150|150|11|0|0–8|0–8|—|—|
|7613|direct|omitted|54|47|50|569|0|0|0|0|0–3|0|—|—|
|7613|interleaved|familiar|207|154|138|1714|474|474|44|0|0–6|0–6|0|0|
|7613|interleaved|omitted|71|56|54|121|9|0|0|0|0–4|0|0–1|0|
|7613|staged|familiar|317|162|166|1728|155|155|16|0|0–15|0–15|0–15|0|
|7613|staged|omitted|67|38|47|389|1|1|0|0|0–4|0|0–4|0|
|7614|direct|familiar|309|188|173|1697|145|143|30|0|0–14|0–14|—|—|
|7614|direct|omitted|50|44|49|0|42|0|0|0|0–2|0|—|—|
|7614|interleaved|familiar|192|144|144|142|128|11|0|0|0|0|0|0|
|7614|interleaved|omitted|64|48|48|32|0|0|0|0|0|0|0|0|
|7614|staged|familiar|1901|1447|1422|1728|1599|1599|1416|217|1036–1168|1030–1168|0–13|0|
|7614|staged|omitted|10|9|12|564|0|0|0|0|0–1|0|0–1|0|

## Did the interleaved reader learn the single read?

At 21,504 updates 7613 answered just 103 fresh value
originals and passed zero strict groups. At 24,576 it
answered 874 and passed 360. Practice fit rose from 148
to 1,178 in the same interval. This is early evidence of
acquisition without prior practice fit. None of the three
readers retained a single strict value group across that
interval. The delayed-transfer and retention gates remain
unmet.

In 7613 the caller could already use the emitted value for
a second question. Both calls were correct on 338 BA originals.
The final answer was correct 341 times and fell to 11 after
shifting the emitted key. Only 67 paths survived every edit,
and none were retained. Native BA remained at zero strict.

Every 3,072 updates, prompt 26 gives strict group counts on
1,536 practice and 1,152 requests per development panel. Fit
counts correct practice originals. Replay kept uses validation.
Kept, lost and new compare fresh groups to the preceding reading.
Row counts correct top locations, Exact includes stop, and Key
and Order require both answers correct. Losses are interval
means for symbol and stop on the respective training tasks.
The intervening probes do not measure two-read answers.

|Seed|Updates|V loss|F loss|C loss|Fit|Practice|Replay|Fresh|Replay kept|Kept|Lost|New|Row|Exact|Key|Order|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|12288|1.2546|1.2696|1.2554|129|0|0|1|0|0|0|1|1152|85|4|47|
|7612|15360|1.2549|1.2662|1.2534|139|0|0|0|0|0|1|0|1152|89|3|51|
|7612|18432|1.2214|1.2522|1.2544|339|3|4|1|0|0|0|1|1141|258|51|178|
|7612|21504|0.8164|1.0082|1.2590|377|13|9|5|0|0|1|5|1152|282|46|277|
|7612|24576|0.7023|0.9122|1.2569|601|57|45|36|0|0|5|36|1146|438|142|407|
|7613|12288|1.2531|1.2655|1.2520|130|0|0|0|0|0|0|0|1152|94|0|89|
|7613|15360|1.2540|1.2682|1.2516|132|0|0|0|0|0|0|0|1152|90|1|70|
|7613|18432|1.2529|1.2627|1.2518|128|0|0|0|0|0|0|0|1152|96|0|96|
|7613|21504|1.2530|1.2615|1.2507|148|0|0|0|0|0|0|0|1149|103|4|76|
|7613|24576|0.9087|1.0936|1.2555|1178|497|380|360|0|0|0|360|1147|874|650|767|
|7614|12288|1.2552|1.2642|1.2543|128|0|0|0|0|0|0|0|93|96|0|96|
|7614|15360|1.2513|1.2643|1.2549|128|0|0|0|0|0|0|0|102|96|0|67|
|7614|18432|1.2517|1.2663|1.2542|128|0|0|0|0|0|0|0|97|96|0|96|
|7614|21504|1.2530|1.2593|1.2520|128|0|0|0|0|0|0|0|101|96|0|96|
|7614|24576|1.2559|1.2625|1.2547|128|0|0|0|0|0|0|0|90|96|0|96|

## Single reads and an externally supplied loop

Row counts correct original locations for prompt 26. Value,
Destination and Key count strict groups for prompts 26, 29
and 30 on 1,152 fresh requests. On the 1,072 disagreements
between destination and next key, Changed counts different
first symbols and Both fields requires both stopped answers
correct. Agree counts matches between the recoded value and
the emitted next key including stop, even if both are wrong.
Conflict requires both fields correct on every view. Path requires
both calls on all views of a BA group. Shift and Start count
correct final answers on originals with a shifted or initial
key in place of the first call's output.

|Seed|Schedule|Row|Value|Destination|Key|Changed|Both fields|Agree|Conflict|Path|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|direct|1137|0|0|0|58|0|0|0|0|0|43|
|7612|interleaved|1146|36|0|42|971|42|271|0|0|31|40|
|7612|staged|1144|0|0|0|99|0|0|0|0|0|47|
|7613|direct|859|0|0|0|191|0|0|0|0|0|52|
|7613|interleaved|1147|360|0|183|816|35|641|0|31|15|39|
|7613|staged|1149|0|0|0|83|0|0|0|0|0|41|
|7614|direct|770|0|0|0|12|0|0|0|0|0|51|
|7614|interleaved|90|0|0|0|774|10|0|0|0|48|48|
|7614|staged|1152|0|0|0|42|0|0|0|0|0|54|

For interleaved readers alone, the fresh field readings below
split the first symbol from the stop. Kept uses 21,504 as the
reference for prompt 26 and 12,288 for prompts 29 and 30.
Mode counts the most frequent response across views. The
last five columns count strict successes under controls.
Exact there counts stopped answers with a correct row.

|Seed|Prompt|Row|Exact there|Symbol|Stop|Exact|Strict|Kept|Distinct|Mode|Solver|Constant|Blind|Shift|ID|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1146|438|438|1152|438|36|0|6|2382|1152|0|0|0|0|
|7612|29|1149|95|95|1152|95|0|0|2|3808|1152|0|0|0|0|
|7612|30|1147|445|446|1152|446|42|0|6|2377|1152|0|0|0|0|
|7613|26|1147|874|874|1152|874|360|0|11|869|1152|0|0|0|0|
|7613|29|1147|87|87|1152|87|0|0|4|2954|1152|0|0|0|0|
|7613|30|1146|696|696|1152|696|183|0|12|967|1152|0|0|0|0|
|7614|26|90|8|96|1152|96|0|0|1|5760|1152|0|0|0|0|
|7614|29|102|9|98|1152|98|0|0|2|4158|1152|0|0|0|0|
|7614|30|100|14|96|1152|96|0|0|1|5760|1152|0|0|0|0|

For the same readers, recode the emitted value from prompt
26 or use the key from prompt 30 directly. Valid requires
an in-range key and stop. First and Both count correct calls
on the 576 fresh BA originals. Final counts the final answer
even if the intermediate answer was wrong. Kept compares
strict paths with 12,288. This diagnostic supplies the two
operations in sequence and charges an extra model call.
Call times were not measured separately.

|Seed|Prompt|Valid|First|Both|Lost after first|Final|Strict|Kept|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|576|213|86|127|101|0|0|30|40|
|7612|30|576|220|78|142|101|0|0|31|40|
|7613|26|576|430|338|92|341|67|0|11|39|
|7613|30|576|316|249|67|256|31|0|15|39|
|7614|26|576|48|6|42|48|0|0|48|48|
|7614|30|576|48|7|41|48|0|0|48|48|

## Paired changes and controls

Each edit column counts pairs with both stopped answers
correct. The key and either operation change the target.
Order and alternative paths preserve it. Flips include stop
changes. Stop counts correct original stops and Margin gives
the mean true symbol logit minus the best alternative.
Distinct counts responses across all views. The second
table gives strict solver and negative control counts.
AB fixes both operations. Reverse swaps them.

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Stop|Margin|Distinct|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|direct|familiar|32|1545|6|883|12|1018|142|766|21|1588|1728|-0.58|12|
|7612|direct|omitted|1|548|0|113|2|202|35|178|7|534|576|-0.77|12|
|7612|interleaved|familiar|4|789|4|899|2|828|105|444|87|605|1728|-0.32|8|
|7612|interleaved|omitted|5|403|2|441|2|328|42|145|27|269|576|-2.61|8|
|7612|staged|familiar|1431|1704|998|1665|1005|1268|1478|200|1009|705|1728|6.57|12|
|7612|staged|omitted|2|564|28|533|19|132|10|162|27|543|576|-9.12|12|
|7613|direct|familiar|8|1057|3|701|4|581|134|111|43|1017|1728|-0.31|4|
|7613|direct|omitted|3|419|1|139|0|53|46|49|13|397|576|-0.38|4|
|7613|interleaved|familiar|6|887|5|815|1|446|123|230|102|499|1727|-0.33|11|
|7613|interleaved|omitted|4|341|1|201|1|296|43|170|26|291|576|-0.39|11|
|7613|staged|familiar|15|1467|11|1104|6|1069|75|1047|24|1440|1728|-0.49|12|
|7613|staged|omitted|4|483|3|222|2|285|17|360|10|482|576|-0.56|12|
|7614|direct|familiar|14|1377|8|773|8|938|113|718|17|1434|1728|-0.38|11|
|7614|direct|omitted|2|445|0|63|2|262|34|196|7|488|576|-0.43|10|
|7614|interleaved|familiar|0|0|0|0|0|0|144|0|144|0|1728|-0.24|1|
|7614|interleaved|omitted|0|0|0|0|0|0|48|0|48|0|576|-0.24|1|
|7614|staged|familiar|1168|1693|745|1649|776|1148|1290|306|834|810|1728|2.86|12|
|7614|staged|omitted|1|557|7|537|0|28|8|126|10|560|576|-7.24|12|

|Seed|Schedule|Family|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|direct|familiar|1728|0|0|0|0|0|0|0|33|
|7612|direct|omitted|576|0|0|0|0|0|0|0|11|
|7612|interleaved|familiar|1728|0|0|0|0|0|0|0|33|
|7612|interleaved|omitted|576|0|0|0|0|0|0|0|11|
|7612|staged|familiar|1728|0|0|0|0|0|0|0|33|
|7612|staged|omitted|576|0|0|0|0|0|0|0|11|
|7613|direct|familiar|1728|0|0|0|0|0|0|0|33|
|7613|direct|omitted|576|0|0|0|0|0|0|0|11|
|7613|interleaved|familiar|1728|0|0|0|0|0|0|0|33|
|7613|interleaved|omitted|576|0|0|0|0|0|0|0|11|
|7613|staged|familiar|1728|0|0|0|0|0|0|0|33|
|7613|staged|omitted|576|0|0|0|0|0|0|0|11|
|7614|direct|familiar|1728|0|0|0|0|0|0|0|33|
|7614|direct|omitted|576|0|0|0|0|0|0|0|11|
|7614|interleaved|familiar|1728|0|0|0|0|0|0|0|33|
|7614|interleaved|omitted|576|0|0|0|0|0|0|0|11|
|7614|staged|familiar|1728|0|0|0|0|0|0|0|33|
|7614|staged|omitted|576|0|0|0|0|0|0|0|11|

## Same total updates, different tasks

At the same 24,576 total updates the two schedules differed
by at most 12 fresh familiar originals within each seed. All
differences changed sign across the two development panels
for familiar originals. Neither schedule had any retained
strict two-read group on either panel.

Both readers below used 19,660,800 positions. Staged had yet
to train on a two-operation prompt. Kept, lost and gained use
the previous 12,288-update reading. The second table reports
staged minus interleaved on the two development panels.

|Seed|Schedule|Family|Practice|Replay|Fresh|Strict|Kept|Lost|Gained|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|207|157|128|0|0|0|0|1713|81|81|76|1728|-11.37|
|7612|staged|omitted|67|51|51|0|0|0|0|559|3|3|0|576|-11.01|
|7612|interleaved|familiar|200|145|129|0|0|0|0|1723|130|130|27|1728|-0.32|
|7612|interleaved|omitted|79|44|55|0|0|0|0|573|1|1|0|576|-2.61|
|7613|staged|familiar|174|152|150|0|0|0|0|1422|65|51|5|1728|-0.44|
|7613|staged|omitted|65|57|47|0|0|0|0|573|18|18|0|576|-0.45|
|7613|interleaved|familiar|207|154|138|0|0|0|0|1714|474|474|44|1727|-0.33|
|7613|interleaved|omitted|71|56|54|0|0|0|0|121|9|0|0|576|-0.39|
|7614|staged|familiar|210|151|135|0|0|0|0|960|119|68|53|1728|-7.65|
|7614|staged|omitted|70|55|49|0|0|0|0|514|2|2|1|576|-8.26|
|7614|interleaved|familiar|192|144|144|0|0|0|0|142|128|11|0|1728|-0.24|
|7614|interleaved|omitted|64|48|48|0|0|0|0|32|0|0|0|576|-0.24|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|12|0|0|
|7612|validation|omitted|7|0|0|
|7612|fresh|familiar|-1|0|0|
|7612|fresh|omitted|-4|0|0|
|7613|validation|familiar|-2|0|0|
|7613|validation|omitted|1|0|0|
|7613|fresh|familiar|12|0|0|
|7613|fresh|omitted|-7|0|0|
|7614|validation|familiar|7|0|0|
|7614|validation|omitted|7|0|0|
|7614|fresh|familiar|-9|0|0|
|7614|fresh|omitted|1|0|0|

## Reproduce

Use the [generator](../../../../../sss/suites/ascii_school/reader_substeps.py),
[oracle](../../../../../sss/suites/ascii_school/reader_compose.py)
and [runner](../../../../../sss_integration/reader_substeps_compare.py)
at `9b093bd` following the [restart procedure](../../SUBSTEPS.md).
Continue each sequence interleaved reader from its 12,288
checkpoint to 24,576 with all AdamW state. All three boundary
replays, split checks and archive readbacks passed. The
[comparison](../../../../../tools/residual/reader_substeps_equal_c.py)
also uses the original direct and staged histories from the
[matched composition report](FIT-SEQUENCE.md). No blind evaluation.

[7612](compare-7612-sequence-interleaved-24576.json) ·
[7613](compare-7613-sequence-interleaved-24576.json) ·
[7614](compare-7614-sequence-interleaved-24576.json) ·
[Tests](../../../../../sss_tests/test_reader_substep_equal_c.py)

```sh
python -BS -m tools.residual.reader_substeps_equal_c sequence
python -BS -m tools.residual.reader_substeps_curricula sequence interleaved 24576
python -BS -m unittest sss_tests.test_reader_substep_equal_c
```
