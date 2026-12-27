# Three packet schedules after the same 12,288 composition updates

**Two readers could follow BA when an external caller split
the task into two questions. Neither could do it reliably in
one request.** With interleaved practice, 7612 and 7614 passed
488 and 125 of 576 fresh BA groups when the caller reused their
predicted values. Seed 7613 passed none. All three passed zero
strict BA groups on their own. No reader on any schedule
exceeded the reversed-operation control's 11 strict BA groups.

Familiar requests told a different story. After the same
composition batches, 7612 answered 144 of 1,728 fresh originals
under direct practice, 975 under interleaving and 1,727 after
staging. Neither of the other seeds exceeded 226 on any
schedule. These are development data. All seeds continue.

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
|7612|direct|12288|0|0|0|0|98304|239.5|392.4|16.6|
|7612|interleaved|24576|49152|16379|16391|16382|98304|475.8|763.2|31.4|
|7612|staged|36864|98304|32768|32795|32741|98304|684.8|1156.4|92.5|
|7613|direct|12288|0|0|0|0|98304|259.2|531.2|17.1|
|7613|interleaved|24576|49152|16403|16368|16381|98304|473.6|765.0|38.1|
|7613|staged|36864|98304|32778|32749|32777|98304|682.1|1145.3|86.9|
|7614|direct|12288|0|0|0|0|98304|260.2|547.7|32.3|
|7614|interleaved|24576|49152|16379|16365|16408|98304|472.5|760.0|33.0|
|7614|staged|36864|98304|32762|32773|32769|98304|685.2|1100.2|38.3|

For the three new interleaved blocks alone, the times below
include the restored endpoint replay, split verification and
four assessments. Elapsed covers the runner. Archive gives
the separate verified transfer.

|Seed|Setup|Restore|Replay|Split|Training|Probes|Save|Elapsed|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2.111|3.889|49.889|8.017|237.595|61.529|9.741|372.893|15.624|
|7613|2.135|3.892|50.512|8.152|237.086|61.457|13.080|376.431|19.631|
|7614|2.113|3.914|49.848|7.859|236.204|61.355|9.999|371.410|16.730|

## What changed during composition practice?

For 7612, the mean second-row loss fell from 2.48 nats
under direct training to 2.02 with interleaving and 1.23
with staging. The first-row loss stayed below 0.04 in all
three. In 7613 the second-row loss stayed near 2.49 across
schedules. The interval averages can hide changes late
in training.

Average each loss over the 12,288 C updates alone. Answer
includes symbol and stop. Helper combines auxiliary terms.
First and Second give negative log probabilities of the
correct rows at blocks four and six. Shift uses the previous
example's target as a diagnostic. Norm precedes clipping.
The audit also matches five batch overlap statistics across
the three schedules.

|Seed|Schedule|Answer|Helper|First|Shift 1|Second|Shift 2|Norm|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|direct|1.2546|1.3338|0.0287|25.9657|2.4835|7.3076|3.9163|
|7612|interleaved|1.2104|1.3505|0.0310|25.7207|2.0235|11.8807|5.7943|
|7612|staged|0.7179|1.3767|0.0209|25.1596|1.2270|18.3972|8.5249|
|7613|direct|1.2480|1.3368|0.0347|25.7995|2.4797|8.2315|4.0700|
|7613|interleaved|1.2580|1.3404|0.0320|25.4055|2.4924|7.4550|4.2504|
|7613|staged|1.2616|1.3645|0.0149|24.5816|2.4927|7.0254|3.9459|
|7614|direct|1.2536|1.3468|0.0462|25.7630|2.4900|7.9821|3.7933|
|7614|interleaved|1.2526|1.3386|0.0238|25.6806|2.2932|9.9652|6.1390|
|7614|staged|1.2744|1.3826|0.0375|25.2042|2.5216|8.7765|4.4391|

## Where did the reader lose the answer?

Interleaved 7614 located both rows on 1,164 fresh familiar
requests. It gave a correct stopped answer on only 172 of
those. Interleaved 7612 found both on 1,292 and answered
939 of those correctly. This comparison conditions on where
attention peaked. It cannot establish the effect of forcing
a different row.

On BA, interleaved 7612 changed its answer on 477 key edits,
but got both answers right only once. Reordering the same
records changed 299 answers. Both versions were right just
24 times. All original stops were correct.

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
|7612|direct|familiar|192|144|144|1728|122|122|12|0|0|0|—|—|
|7612|direct|omitted|64|48|48|460|47|36|4|0|0|0|—|—|
|7612|interleaved|familiar|1389|964|975|1726|1292|1292|939|54|398–538|362–538|0–4|0|
|7612|interleaved|omitted|59|38|40|418|0|0|0|0|0–1|0|0–1|0|
|7612|staged|familiar|2302|1725|1727|1728|1727|1727|1727|594|1721–1722|1721–1722|2–10|0|
|7612|staged|omitted|23|18|23|576|22|22|16|1|1|0–1|0–1|0|
|7613|direct|familiar|299|182|163|1726|133|132|9|0|0–9|0–9|—|—|
|7613|direct|omitted|70|41|50|146|0|0|0|0|0–1|0|—|—|
|7613|interleaved|familiar|190|141|143|1727|146|146|14|0|0–1|0–1|0|0|
|7613|interleaved|omitted|66|49|50|270|49|24|1|0|0|0|0|0|
|7613|staged|familiar|285|152|164|1728|109|109|12|0|0–16|0–12|0–12|0|
|7613|staged|omitted|68|48|48|480|0|0|0|0|0–3|0|0–3|0|
|7614|direct|familiar|213|145|151|1728|138|138|16|0|0–8|0–8|—|—|
|7614|direct|omitted|65|52|46|540|0|0|0|0|0|0|—|—|
|7614|interleaved|familiar|405|259|226|1728|1164|1164|172|0|0–26|0–26|0|0|
|7614|interleaved|omitted|55|57|54|576|43|43|4|0|0–5|0–4|0|0|
|7614|staged|familiar|222|148|144|1726|143|143|13|0|0–5|0–5|0–5|0|
|7614|staged|omitted|63|42|44|0|0|0|0|0|0–4|0|0–4|0|

## Did the interleaved reader learn the single read?

Seed 7612 rose from 54 to 854 strict fresh answers in one
interval. At 24,576 updates it passed 1,060 but retained
only 873. Seed 7614 gained 547 and lost 19 in the last
interval. Seed 7613 still had no strict successes despite
finding 1,151 of the 1,152 rows. None passed the 90% retained
gate on both development panels. The rises occurred alongside
practice improvement. They do not demonstrate delayed transfer
after practice fit.

The field prompts separate copying from selecting a field.
For 7612, recoding the value agreed with the predicted next
key on 1,040 of 1,072 conflicts. Changing the prompt from
destination to key changed 883 symbols, yet both answers
were correct on just 77 conflicts. None survived every edit.
The external loop using the recoded value got 560 BA finals
correct. Shifting the emitted key reduced this to zero.
The ability to use the supplied loop did not extend to the
native BA request.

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
|7612|12288|1.1827|1.1982|1.2593|410|23|12|13|0|0|0|13|1152|304|64|279|
|7612|15360|0.7533|0.9833|1.2624|663|78|73|54|0|0|13|54|1144|504|196|451|
|7612|18432|0.3778|0.7209|1.2612|1460|1185|849|854|63|40|14|814|1151|1082|1020|1028|
|7612|21504|0.1074|0.5247|1.1760|1480|1279|997|949|730|704|150|245|1143|1105|1058|1067|
|7612|24576|0.0616|0.4823|0.9288|1495|1342|984|1060|848|873|76|187|1151|1136|1120|1106|
|7613|12288|1.2568|1.2737|1.2558|128|0|0|0|0|0|0|0|1145|96|0|96|
|7613|15360|1.2558|1.2695|1.2551|128|0|0|0|0|0|0|0|1152|96|0|96|
|7613|18432|1.2554|1.2693|1.2544|128|0|0|0|0|0|0|0|1152|96|0|96|
|7613|21504|1.2538|1.2642|1.2519|128|0|0|0|0|0|0|0|1152|96|0|96|
|7613|24576|1.2504|1.2710|1.2500|123|0|0|0|0|0|0|0|1151|98|0|44|
|7614|12288|1.2553|1.2679|1.2535|128|0|0|0|0|0|0|0|1152|96|0|96|
|7614|15360|1.2484|1.2621|1.2511|128|0|0|0|0|0|0|0|1152|94|0|92|
|7614|18432|1.2487|1.2488|1.2495|138|0|0|0|0|0|0|0|1152|102|5|85|
|7614|21504|1.0227|1.1039|1.2514|708|75|54|52|0|0|0|52|1152|516|224|426|
|7614|24576|0.3084|0.6657|1.2177|1277|754|553|580|29|33|19|547|1152|966|802|885|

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
|7612|direct|824|0|0|0|0|0|0|0|0|0|48|
|7612|interleaved|1151|1060|0|917|883|77|1040|0|426|1|39|
|7612|staged|1151|0|0|0|448|0|0|0|0|0|0|
|7613|direct|1151|0|0|0|14|0|0|0|0|0|52|
|7613|interleaved|1151|0|0|0|0|0|0|0|0|48|47|
|7613|staged|1120|0|0|0|215|0|0|0|0|0|52|
|7614|direct|1152|0|0|0|8|0|0|0|0|0|45|
|7614|interleaved|1152|580|1|731|940|89|801|1|155|11|38|
|7614|staged|1149|0|0|0|127|0|0|0|0|0|44|

For interleaved readers alone, the fresh field readings below
split the first symbol from the stop. Kept uses 21,504 as the
reference for prompt 26 and 12,288 for prompts 29 and 30.
Mode counts the most frequent response across views. The
last five columns count strict successes under controls.
Exact there counts stopped answers with a correct row.

|Seed|Prompt|Row|Exact there|Symbol|Stop|Exact|Strict|Kept|Distinct|Mode|Solver|Constant|Blind|Shift|ID|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1151|1136|1136|1152|1136|1060|873|12|509|1152|0|0|0|0|
|7612|29|1151|88|88|1150|88|0|0|11|2485|1152|0|0|0|0|
|7612|30|1152|1110|1111|1151|1110|917|0|25|514|1152|0|0|0|0|
|7613|26|1151|98|98|1152|98|0|0|3|2858|1152|0|0|0|0|
|7613|29|1151|96|96|1152|96|0|0|1|5760|1152|0|0|0|0|
|7613|30|1151|96|96|1152|96|0|0|1|5760|1152|0|0|0|0|
|7614|26|1152|966|966|1152|966|580|33|12|884|1152|0|0|0|0|
|7614|29|1152|103|103|1152|103|1|0|9|3550|1152|0|0|0|0|
|7614|30|1152|1018|1018|1152|1018|731|0|11|960|1152|0|0|0|0|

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
|7612|26|576|568|560|8|560|488|0|0|39|
|7612|30|574|556|548|8|548|426|0|1|39|
|7613|26|576|49|4|45|48|0|0|48|47|
|7613|30|576|48|2|46|48|0|0|48|47|
|7614|26|576|486|405|81|405|125|0|11|38|
|7614|30|576|503|416|87|417|155|0|11|38|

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
|7612|direct|familiar|0|0|0|0|0|0|144|0|144|0|1728|-0.09|1|
|7612|direct|omitted|0|0|0|0|0|0|48|0|48|0|576|-0.09|1|
|7612|interleaved|familiar|538|1633|423|1603|417|1524|835|526|525|1057|1728|0.31|12|
|7612|interleaved|omitted|1|477|21|525|17|468|24|299|19|541|576|-5.04|13|
|7612|staged|familiar|1726|1727|1173|1687|1173|1202|1722|6|1173|555|1728|10.51|12|
|7612|staged|omitted|1|574|23|535|23|50|16|42|23|553|576|-12.18|12|
|7613|direct|familiar|9|1395|11|1425|14|1406|102|683|24|1502|1728|-0.44|11|
|7613|direct|omitted|1|358|3|389|2|382|34|153|12|494|576|-0.84|11|
|7613|interleaved|familiar|1|101|0|112|5|905|83|684|131|142|1728|-0.10|3|
|7613|interleaved|omitted|0|26|0|20|3|285|24|284|47|22|576|-0.10|3|
|7613|staged|familiar|16|1237|8|1113|5|1192|127|428|44|1209|1728|-0.58|9|
|7613|staged|omitted|3|500|4|379|1|338|33|184|14|453|576|-0.59|8|
|7614|direct|familiar|8|682|12|822|4|933|133|190|73|955|1728|-0.15|4|
|7614|direct|omitted|0|278|2|184|2|323|42|82|23|317|576|-0.14|4|
|7614|interleaved|familiar|26|1361|18|1413|24|1314|170|482|131|827|1728|-0.50|13|
|7614|interleaved|omitted|5|504|10|505|6|506|30|223|17|477|576|-3.89|13|
|7614|staged|familiar|5|904|4|860|6|776|90|669|45|1004|1728|-0.32|6|
|7614|staged|omitted|4|247|0|246|4|300|26|214|17|306|576|-0.27|6|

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

At equal total practice, interleaved 7612 outscored staged
7612 by 849 familiar originals on fresh tables. At equal
composition exposure, staging led by 752. Which budget is
held fixed changes the answer. No difference in retained
six-view groups appeared at the common total.

Both readers below used 19,660,800 positions. Staged had yet
to train on a two-operation prompt. Kept, lost and gained use
the previous 12,288-update reading. The second table reports
staged minus interleaved on the two development panels.

|Seed|Schedule|Family|Practice|Replay|Fresh|Strict|Kept|Lost|Gained|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|213|157|126|0|0|0|0|1728|91|91|89|1728|-16.29|
|7612|staged|omitted|71|54|54|0|0|0|0|562|0|0|0|576|-15.88|
|7612|interleaved|familiar|1389|964|975|54|0|0|54|1726|1292|1292|939|1728|0.31|
|7612|interleaved|omitted|59|38|40|0|0|0|0|418|0|0|0|576|-5.04|
|7613|staged|familiar|209|158|130|0|0|0|0|1728|91|91|91|1728|-19.71|
|7613|staged|omitted|71|51|52|0|0|0|0|576|0|0|0|576|-19.05|
|7613|interleaved|familiar|190|141|143|0|0|0|0|1727|146|146|14|1728|-0.10|
|7613|interleaved|omitted|66|49|50|0|0|0|0|270|49|24|1|576|-0.10|
|7614|staged|familiar|206|153|134|0|0|0|0|1452|91|82|82|1725|-21.98|
|7614|staged|omitted|71|52|53|0|0|0|0|576|0|0|0|575|-22.08|
|7614|interleaved|familiar|405|259|226|0|0|0|0|1728|1164|1164|172|1728|-0.50|
|7614|interleaved|omitted|55|57|54|0|0|0|0|576|43|43|4|576|-3.89|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|-807|-48|0|
|7612|validation|omitted|16|0|0|
|7612|fresh|familiar|-849|-54|0|
|7612|fresh|omitted|14|0|0|
|7613|validation|familiar|17|0|0|
|7613|validation|omitted|2|0|0|
|7613|fresh|familiar|-13|0|0|
|7613|fresh|omitted|2|0|0|
|7614|validation|familiar|-106|0|0|
|7614|validation|omitted|-5|0|0|
|7614|fresh|familiar|-92|0|0|
|7614|fresh|omitted|-1|0|0|

## Reproduce

Use the [generator](../../../../../sss/suites/ascii_school/reader_substeps.py),
[oracle](../../../../../sss/suites/ascii_school/reader_compose.py)
and [runner](../../../../../sss_integration/reader_substeps_compare.py)
at `9b093bd` following the [restart procedure](../../SUBSTEPS.md).
Continue each packet interleaved reader from its 12,288
checkpoint to 24,576 with all AdamW state. All three boundary
replays, split checks and archive readbacks passed. The
[comparison](../../../../../tools/residual/reader_substeps_equal_c.py)
also uses the original direct and staged histories from the
[matched composition report](FIT-PACKET.md). No blind evaluation.

[7612](compare-7612-packet-interleaved-24576.json) ·
[7613](compare-7613-packet-interleaved-24576.json) ·
[7614](compare-7614-packet-interleaved-24576.json) ·
[Tests](../../../../../sss_tests/test_reader_substep_equal_c.py)

```sh
python -BS -m tools.residual.reader_substeps_equal_c packet
python -BS -m tools.residual.reader_substeps_curricula packet interleaved 24576
python -BS -m unittest sss_tests.test_reader_substep_equal_c
```
