# Interleaving three tasks from initialization

**None of the six interleaved readers retained a single strict
value group between 9,216 and 12,288 updates on either
development panel.** With isolated practice the packet readers
retained 1,108, 1,152 and 1,152 of the 1,152 fresh groups.
The sequence readers retained 501, 0 and 384. No interleaved
reader solved a strict two-operation group on either panel.

This is the first 12,288-update boundary of the
[matched comparison](../../SUBSTEPS.md). The readers within each
seed started from the same weights and saw the same batches in
the same order. Each cycle contains one value batch, one field
batch and two composition batches of eight examples. The
[packet report](INTERLEAVED-FIRST.md) counts the additional
value questions in the field bank. The two other schedules
practice [only values](PAIR.md) or [only composition](DIRECT-PAIR.md)
up to this point. Task exposure differs at equal total updates.

## Which single reads stayed correct?

![Retained fresh value groups over training time for all 18 readers](value-cost.svg)

Each dot pairs a reading with the previous one. Intervals vary
from 96 to 3,072 updates. For a comparison at the same updates,
the table uses 9,216 and 12,288. Kept and Replay kept count the
intersection of strict successes on five views, separately on
48 tables per panel. Each panel has 1,152 value requests.
Kept, Lost and New refer to fresh groups. Kept/s divides that
intersection by training seconds from initialization.

Practice and Fresh count correct stopped originals at 12,288,
out of 1,536 and 1,152 respectively. Strict uses all five fresh
views at 12,288. Fit is the second of the first two consecutive
readings at or above 95% exact practice. Gate is the first
reading with at least 90% retained strict on both development
panels. A dash means the condition has yet to occur.

|Seed|Reader|Arm|Fit|Gate|Practice|Fresh|Replay kept|Strict|Kept|Lost|New|Train s|Kept/s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|staged|4608|4608|1506|1144|1079|1108|1108|44|0|225.47|4.914|
|7612|packet|direct|—|—|128|96|0|0|0|0|0|239.50|0.000|
|7612|packet|interleaved|—|—|410|304|0|13|0|0|13|238.22|0.000|
|7613|packet|staged|2304|3072|1536|1152|1152|1152|1152|0|0|225.28|5.114|
|7613|packet|direct|—|—|128|92|0|0|0|0|0|259.18|0.000|
|7613|packet|interleaved|—|—|128|96|0|0|0|0|0|236.48|0.000|
|7614|packet|staged|2304|4608|1536|1152|1152|1152|1152|0|0|228.33|5.045|
|7614|packet|direct|—|—|132|97|0|0|0|0|0|260.19|0.000|
|7614|packet|interleaved|—|—|128|96|0|0|0|0|0|236.29|0.000|
|7612|sequence|staged|—|—|1512|1136|498|1074|501|49|573|164.03|3.054|
|7612|sequence|direct|—|—|145|98|0|0|0|0|0|166.62|0.000|
|7612|sequence|interleaved|—|—|129|85|0|1|0|0|1|168.20|0.000|
|7613|sequence|staged|—|—|219|92|0|0|0|0|0|165.98|0.000|
|7613|sequence|direct|—|—|133|94|0|0|0|0|0|166.51|0.000|
|7613|sequence|interleaved|—|—|130|94|0|0|0|0|0|167.93|0.000|
|7614|sequence|staged|—|—|1307|963|364|523|384|438|139|165.15|2.325|
|7614|sequence|direct|—|—|145|99|0|0|0|0|0|165.31|0.000|
|7614|sequence|interleaved|—|—|128|96|0|0|0|0|0|168.43|0.000|

A high single reading can conceal unstable behavior. Isolated
sequence reader 7612 passed 1,074 fresh groups at the endpoint,
but 573 of them were new. Interleaved packet reader 7612 passed
13 and its sequence counterpart passed one. All were new.

## Sequence reader learning curves

V, F and C loss are mean per-token training cross-entropies
for answers and stops in the preceding interval, before adding
auxiliary objectives. Row counts correct top locations at block
four on fresh originals. Symbol and Stop score the two output
tokens individually. Isolated uses only V at the same update.

|Seed|Step|V loss|F loss|C loss|Row|Symbol|Stop|Exact|Strict|Isolated exact|Isolated strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|—|—|—|48|0|0|0|0|0|0|
|7612|96|1.5426|2.1267|1.5920|47|96|1152|96|0|96|0|
|7612|288|1.2990|1.4460|1.3053|90|96|1152|96|0|96|0|
|7612|576|1.2823|1.3078|1.2897|97|96|1152|96|0|96|0|
|7612|1152|1.2770|1.3009|1.2698|102|96|1152|96|0|96|0|
|7612|1728|1.2661|1.2895|1.2641|136|96|1152|96|0|96|0|
|7612|2304|1.2574|1.2789|1.2631|172|96|1152|96|0|96|0|
|7612|3072|1.2594|1.2760|1.2608|274|96|1152|96|0|96|0|
|7612|4608|1.2590|1.2774|1.2578|1065|96|1152|96|0|95|0|
|7612|6144|1.2562|1.2937|1.2566|1151|96|1152|96|0|92|0|
|7612|9216|1.2551|1.2723|1.2558|1152|96|1152|96|0|958|550|
|7612|12288|1.2546|1.2696|1.2554|1152|85|1152|85|1|1136|1074|
|7613|0|—|—|—|52|0|0|0|0|0|0|
|7613|96|1.5614|2.1772|1.5637|48|96|1152|96|0|96|0|
|7613|288|1.3235|1.5174|1.3225|49|96|1152|96|0|96|0|
|7613|576|1.2669|1.3263|1.2762|102|96|1152|96|0|96|0|
|7613|1152|1.2639|1.3034|1.2681|169|96|1152|96|0|96|0|
|7613|1728|1.2663|1.3257|1.2673|308|96|1152|96|0|96|0|
|7613|2304|1.2705|1.2802|1.2581|691|96|1152|96|0|96|0|
|7613|3072|1.2611|1.2803|1.2637|1035|92|1152|92|0|115|0|
|7613|4608|1.2604|1.2852|1.2603|1152|101|1152|101|0|90|0|
|7613|6144|1.2548|1.2778|1.2546|1152|93|1152|93|0|84|0|
|7613|9216|1.2537|1.2707|1.2540|1149|96|1152|96|0|98|0|
|7613|12288|1.2531|1.2655|1.2520|1152|94|1152|94|0|92|0|
|7614|0|—|—|—|48|0|0|0|0|0|0|
|7614|96|1.5629|2.1279|1.5872|50|96|1152|96|0|96|0|
|7614|288|1.2970|1.3721|1.3036|54|96|1152|96|0|94|0|
|7614|576|1.2775|1.3224|1.2821|52|96|1152|96|0|96|0|
|7614|1152|1.2778|1.2959|1.2667|96|96|1152|96|0|96|0|
|7614|1728|1.2592|1.2883|1.2694|93|96|1152|96|0|90|0|
|7614|2304|1.2674|1.2827|1.2615|97|96|1152|96|0|96|0|
|7614|3072|1.2612|1.2817|1.2592|88|96|1152|96|0|94|0|
|7614|4608|1.2595|1.2776|1.2612|94|96|1152|96|0|98|0|
|7614|6144|1.2564|1.2711|1.2558|95|96|1152|96|0|98|0|
|7614|9216|1.2555|1.2731|1.2552|94|96|1152|96|0|1076|822|
|7614|12288|1.2552|1.2642|1.2543|93|96|1152|96|0|963|523|

Prompts 26, 29 and 30 ask for a value, a destination and the
value encoded as a key. Key and Order require both responses
to be correct. Distinct and Mode count different responses and
the largest frequency over all 5,760 views. The four controls
count strict groups.

|Seed|Prompt|Exact|Strict|Key pair|Order pair|Distinct|Mode|Solver|Constant|Blind|Shift|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|85|1|4|47|2|3707|1152|0|0|0|
|7612|29|96|0|0|96|1|5760|1152|0|0|0|
|7612|30|96|0|0|96|1|5760|1152|0|0|0|
|7613|26|94|0|0|89|4|5495|1152|0|0|0|
|7613|29|104|0|3|79|3|4773|1152|0|0|0|
|7613|30|102|0|4|78|3|4657|1152|0|0|0|
|7614|26|96|0|0|96|1|5760|1152|0|0|0|
|7614|29|96|0|0|96|1|5760|1152|0|0|0|
|7614|30|96|0|0|96|1|5760|1152|0|0|0|

The first four scores after Schedule are strict fresh value,
destination, next key and field conflict. The conflict subset
has 1,072 groups. Supplied BA requires both calls across all
views of each of 576 BA groups with the generated key passed
to the second call. Shift and Start count final exact originals
with an offset or initial key.

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|1074|0|0|0|0|0|37|
|7612|interleaved|1|0|0|0|0|48|45|
|7613|staged|0|0|0|0|0|0|54|
|7613|interleaved|0|0|0|0|0|47|51|
|7614|staged|523|0|0|0|0|0|39|
|7614|interleaved|0|0|0|0|0|48|48|

## Two-operation answers without external calls

Familiar covers AA, AB and BB. Omitted is BA. Practice has
2,304 familiar and 768 BA originals. BA on practice tables was
never a training example. Replay uses the original validation
tables. Fresh uses additional development tables excluded from
practice. Both have 1,728 familiar and 576 BA originals. Strict
requires all six views, including [operation changes](../BA-VIEWS.md).
No prior composition reading exists for retention.

Row 1 and Row 2 count correct top locations at blocks four and
six on fresh originals. Both counts their intersection. Exact
there counts stopped answers correct within it. Stop is scored
independently. Margin is the mean true answer symbol logit minus
the largest competing logit.

|Seed|Reader|Family|Practice|Replay|Fresh|Replay strict|Fresh strict|Kept|Lost|New|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|193|154|146|0|0|—|—|—|1728|144|144|20|1728|-0.42|
|7612|packet|omitted|52|46|50|0|0|—|—|—|576|0|0|0|576|-1.03|
|7612|sequence|familiar|207|138|144|0|0|—|—|—|1728|143|143|19|1728|-0.18|
|7612|sequence|omitted|70|43|49|0|0|—|—|—|294|1|0|0|576|-0.19|
|7613|packet|familiar|192|144|144|0|0|—|—|—|1721|125|125|16|1728|-0.33|
|7613|packet|omitted|64|48|48|0|0|—|—|—|82|47|7|1|576|-0.33|
|7613|sequence|familiar|193|147|145|0|0|—|—|—|1728|140|140|16|1728|-0.25|
|7613|sequence|omitted|64|48|51|0|0|—|—|—|77|16|2|0|576|-0.24|
|7614|packet|familiar|192|144|144|0|0|—|—|—|1728|143|143|12|1728|-0.19|
|7614|packet|omitted|64|48|48|0|0|—|—|—|575|0|0|0|576|-0.19|
|7614|sequence|familiar|192|144|144|0|0|—|—|—|140|143|15|1|1728|-0.27|
|7614|sequence|omitted|64|48|48|0|0|—|—|—|49|0|0|0|576|-0.27|

The largest difference in first location occurred on familiar
requests for 7614. The packet reader found all 1,728 first rows,
the sequence reader 140. Both gave 144 correct stopped answers.
Neither solved even one complete group. Both stopped correctly
on every original. The gap in row scores alone supplies no
evidence of useful composition.

## Evidence edits and controls

Each edit counts correct stopped answers on both members on
fresh tables. Key and operation edits require a different
answer. Reordering and alternative paths preserve the answer.
Flips include changes to either token. Distinct and Mode use
all 10,368 familiar or 3,456 BA views.

|Seed|Reader|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|4|338|6|1149|3|386|141|64|47|1149|5|7247|
|7612|packet|omitted|3|447|4|491|3|386|27|282|7|491|5|1662|
|7612|sequence|familiar|4|580|8|524|2|370|106|548|97|626|3|8028|
|7612|sequence|omitted|3|276|2|136|0|138|29|258|27|242|2|2384|
|7613|packet|familiar|0|0|0|0|0|0|144|0|144|0|1|10368|
|7613|packet|omitted|0|0|0|0|0|0|48|0|48|0|1|3456|
|7613|sequence|familiar|0|108|1|20|2|24|136|105|138|108|4|10005|
|7613|sequence|omitted|1|43|1|6|0|8|46|41|46|36|4|3335|
|7614|packet|familiar|0|0|0|0|0|0|144|0|144|0|1|10368|
|7614|packet|omitted|0|0|0|0|0|0|48|0|48|0|1|3456|
|7614|sequence|familiar|0|0|0|0|0|0|144|0|144|0|1|10368|
|7614|sequence|omitted|0|0|0|0|0|0|48|0|48|0|1|3456|

Both readers for 7614 and the packet reader for 7613 gave one
response per family across all fresh views. For 7612 the
sequence reader changed its answer on 580 familiar key edits
and 548 irrelevant reorderings. It got both sides right on just
four key pairs. A response change alone is weak evidence here.

The solver and negative controls count strict groups. Shift
assigns responses from the previous table. AB fixes the program.

|Seed|Reader|Family|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|1728|0|0|0|0|0|0|0|33|
|7612|packet|omitted|576|0|0|0|0|0|0|0|11|
|7612|sequence|familiar|1728|0|0|0|0|0|0|0|33|
|7612|sequence|omitted|576|0|0|0|0|0|0|0|11|
|7613|packet|familiar|1728|0|0|0|0|0|0|0|33|
|7613|packet|omitted|576|0|0|0|0|0|0|0|11|
|7613|sequence|familiar|1728|0|0|0|0|0|0|0|33|
|7613|sequence|omitted|576|0|0|0|0|0|0|0|11|
|7614|packet|familiar|1728|0|0|0|0|0|0|0|33|
|7614|packet|omitted|576|0|0|0|0|0|0|0|11|
|7614|sequence|familiar|1728|0|0|0|0|0|0|0|33|
|7614|sequence|omitted|576|0|0|0|0|0|0|0|11|

## Evidence at each block

Row and Trace give native and auxiliary top locations on the
fresh originals. Relevant sums the three answer-changing
both-correct counts. Nuisance sums the two answer-preserving
counts. These pairs share originals. All scores at earlier
blocks are diagnostic. Every free answer uses the final block.

|Seed|Reader|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Relevant|Nuisance|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|2|1692|95|1724|92|142|0|10|223|-0.29|
|7612|packet|familiar|4|1728|91|1720|93|152|0|20|204|-0.44|
|7612|packet|familiar|6|547|144|118|141|149|0|15|187|-0.47|
|7612|packet|familiar|8|582|0|107|143|146|0|13|188|-0.42|
|7612|packet|omitted|2|576|0|572|0|43|0|3|65|-0.43|
|7612|packet|omitted|4|576|0|557|0|48|0|10|40|-0.93|
|7612|packet|omitted|6|467|0|173|0|48|0|11|29|-1.07|
|7612|packet|omitted|8|9|51|148|0|50|0|10|34|-1.03|
|7612|sequence|familiar|2|82|104|1728|91|149|0|4|266|-0.16|
|7612|sequence|familiar|4|1728|91|1728|91|141|0|11|169|-0.18|
|7612|sequence|familiar|6|28|143|1084|145|146|0|14|201|-0.18|
|7612|sequence|familiar|8|362|103|1076|146|144|0|14|203|-0.18|
|7612|sequence|omitted|2|25|23|292|15|48|0|0|87|-0.17|
|7612|sequence|omitted|4|294|15|290|15|49|0|4|52|-0.19|
|7612|sequence|omitted|6|22|1|242|20|50|0|5|56|-0.19|
|7612|sequence|omitted|8|35|13|240|20|49|0|5|56|-0.19|
|7613|packet|familiar|2|45|55|1728|91|144|0|0|288|-0.30|
|7613|packet|familiar|4|1721|91|1728|91|144|0|0|288|-0.30|
|7613|packet|familiar|6|356|125|576|139|144|0|0|288|-0.32|
|7613|packet|familiar|8|577|53|576|138|144|0|0|288|-0.33|
|7613|packet|omitted|2|0|44|576|0|48|0|0|96|-0.30|
|7613|packet|omitted|4|82|31|576|0|48|0|0|96|-0.31|
|7613|packet|omitted|6|0|47|5|2|48|0|0|96|-0.32|
|7613|packet|omitted|8|0|47|5|2|48|0|0|96|-0.33|
|7613|sequence|familiar|2|316|96|1726|91|106|0|6|116|-0.24|
|7613|sequence|familiar|4|1728|91|1728|91|89|0|2|82|-0.23|
|7613|sequence|familiar|6|126|140|37|139|144|0|1|262|-0.25|
|7613|sequence|familiar|8|257|112|28|147|145|0|3|274|-0.25|
|7613|sequence|omitted|2|68|27|68|34|45|0|4|43|-0.23|
|7613|sequence|omitted|4|77|32|102|33|47|0|4|32|-0.23|
|7613|sequence|omitted|6|20|16|100|15|51|0|2|89|-0.24|
|7613|sequence|omitted|8|127|21|86|20|51|0|2|92|-0.24|
|7614|packet|familiar|2|41|49|1728|91|144|0|0|285|-0.26|
|7614|packet|familiar|4|1728|91|1728|91|0|0|0|0|-0.26|
|7614|packet|familiar|6|1150|143|808|144|144|0|0|288|-0.21|
|7614|packet|familiar|8|607|103|779|145|144|0|0|288|-0.19|
|7614|packet|omitted|2|164|24|576|0|48|0|0|95|-0.26|
|7614|packet|omitted|4|575|0|576|0|1|0|0|0|-0.26|
|7614|packet|omitted|6|565|0|575|0|48|0|0|96|-0.21|
|7614|packet|omitted|8|0|49|575|0|48|0|0|96|-0.19|
|7614|sequence|familiar|2|144|97|143|94|144|0|0|288|-0.28|
|7614|sequence|familiar|4|140|97|142|95|144|0|0|288|-0.28|
|7614|sequence|familiar|6|95|143|96|146|144|0|0|288|-0.27|
|7614|sequence|familiar|8|46|3|95|144|144|0|0|288|-0.27|
|7614|sequence|omitted|2|29|16|49|0|48|0|0|96|-0.28|
|7614|sequence|omitted|4|49|0|49|0|48|0|0|96|-0.27|
|7614|sequence|omitted|6|47|0|41|6|48|0|0|96|-0.27|
|7614|sequence|omitted|8|27|21|26|25|48|0|0|96|-0.27|

## Training cost and checks

Train measures updates. Run includes startup, probes, restart
verification and saving. Relay measures archive transfer with
verification. It overlaps saving. These six interleaved runs
were serial. Sequence seed 7614 used a separate scratch volume
for logs and local results. The [direct timing study](DIRECT-TIMING.md)
ran two packet jobs concurrently. The original staged value
bank also used different input placement. Treat the training
rates as observed costs on this stack.

|Seed|Reader|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|
|7612|packet|9830400|238.22|390.32|15.73|
|7612|sequence|9830400|168.20|313.60|14.93|
|7613|packet|9830400|236.48|388.60|18.43|
|7613|sequence|9830400|167.93|308.57|10.12|
|7614|packet|9830400|236.29|388.58|16.23|
|7614|sequence|9830400|168.43|314.68|15.83|

All six readers still answered at most 207 of 2,304 familiar
practice requests correctly. This reading cannot resolve transfer
after practice fit. The 49,152-update comparison will match all
task counts for staged and interleaved practice. All seeds stay
in the study.

Use revision `9b093bd` and the [comparison procedure](../../SUBSTEPS.md#internal-composition-and-order-controls)
for sequence, interleaved and 12288 with each of the three seeds.
Use the [generator](../../../../../sss/suites/ascii_school/reader_substeps.py),
[oracle](../../../../../sss/suites/ascii_school/reader_compose.py)
and [runner](../../../../../sss_integration/reader_substeps_compare.py).
The [timing plot](../../../../../tools/residual/reader_substeps_value_cost.py)
uses [checked histories](../../../../../tools/residual/reader_substeps_trajectories.py).
All three split restarts and archive readbacks passed. No
protected evaluation entered practice or scoring.

[7612](compare-7612-sequence-interleaved-12288.json) ·
[7613](compare-7613-sequence-interleaved-12288.json) ·
[7614](compare-7614-sequence-interleaved-12288.json)

```sh
python -BS -m tools.residual.reader_substeps_value_cost
python -BS -m tools.residual.reader_substeps_value_cost --svg | cmp - docs/residual/reader-transfer/paired/substeps/value-cost.svg
python -BS -m tools.residual.reader_substeps_interleaved sequence
python -BS -m tools.residual.reader_substeps_curricula sequence interleaved 12288
python -BS -m tools.residual.reader_substeps_control_pairs interleaved 12288
python -BS -m unittest sss_tests.test_reader_substep_value_cost
```
