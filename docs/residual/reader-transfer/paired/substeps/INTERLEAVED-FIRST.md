# Interleaving single reads, fields and composition from the start

**Two of three packet readers gave a constant response within
each fresh two-operation family at 12,288 updates.** The other
reader, 7612, gave five distinct responses. None solved a full
six-view group. The key edit changed 338 of 7612's 1,728 familiar
answers, but just four of those pairs were both correct.

The weakness extended to the single read. Even at 3,072 updates
the [isolated readers](README.md) already solved 1,142, 1,152
and 1,089 strict fresh value groups out of 1,152. At 12,288
updates the interleaved readers solved **13, 0 and 0**. Each
located at least 1,145 of the 1,152 requested rows at block four
and generated all 1,152 stops correctly.

This is the first [registered block](../../SUBSTEPS.md) for the
interleaved **packet** arm. No two-operation retention comparison
is available at this first boundary. The sequence controls and
longer horizons remain separate. All seeds continue regardless
of these readings.

## How much value practice?

Each cycle has one value batch (V), one field batch (F) and
two composition batches (C). V asks for a payload. F samples
that same prompt along with two others, destination and payload
recoded as a key. Counts below include repeats and the partial
sixth field epoch. C excludes BA.

|Seed|V|F value|F destination|F key|C|All value|
|---:|---:|---:|---:|---:|---:|---:|
|7612|24576|8192|8198|8186|49152|32768|
|7613|24576|8179|8194|8203|49152|32755|
|7614|24576|8182|8222|8172|49152|32758|

At 3,072 updates each isolated reader had seen 24,576 value
requests, fewer than the interleaved reader had by 12,288.
Counting examples alone misses this gap. The interleaved
schedule also changes the other objectives and the sequence of
updates to shared parameters and optimizer state. This result
cannot attribute the difference to a single mechanism.

## Value accuracy over training

Losses are mean answer cross-entropies in nats per token in
the preceding interval, over value or field or composition
batches separately. They include the stop token and exclude
auxiliary and routing terms. A uniform prediction over twelve
possible answers with a perfect stop would cost about 1.24245
nats per token. The training losses pool many updates and
cannot be read as fixed-checkpoint validation scores.

The remaining columns refer to 1,152 original value requests
on 48 additional fresh development tables, scored repeatedly.
Row counts correct top locations at block four. Symbol and
stop are separate. Exact requires both. Strict requires all
five views. The isolated columns use the same total update count
and seed with only V practice.

|Seed|Step|V loss|F loss|C loss|Row|Symbol|Stop|Exact|Strict|Isolated exact|Isolated strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|—|—|—|42|0|0|0|0|0|0|
|7612|96|1.5829|2.2292|1.6187|116|95|1152|95|0|96|0|
|7612|288|1.3094|1.4853|1.3100|1152|96|1152|96|0|96|0|
|7612|576|1.2946|1.3122|1.2883|1152|96|1152|96|0|124|0|
|7612|1152|1.2803|1.3056|1.2705|1152|96|1152|96|0|720|217|
|7612|1728|1.2711|1.2933|1.2647|1152|96|1152|96|0|1043|820|
|7612|2304|1.2583|1.2804|1.2635|1152|96|1152|96|0|994|664|
|7612|3072|1.2596|1.2801|1.2610|1152|96|1152|96|0|1150|1142|
|7612|4608|1.2597|1.2772|1.2590|1152|96|1152|96|0|1152|1143|
|7612|6144|1.2559|1.2740|1.2571|1152|96|1152|96|0|1152|1152|
|7612|9216|1.2592|1.2526|1.2570|1152|96|1152|96|0|1152|1152|
|7612|12288|1.1827|1.1982|1.2593|1152|304|1152|304|13|1144|1108|
|7613|0|—|—|—|57|0|0|0|0|0|0|
|7613|96|1.6090|2.1963|1.6055|226|96|1152|96|0|96|0|
|7613|288|1.3022|1.4197|1.3105|1152|96|1152|96|0|90|0|
|7613|576|1.2735|1.3214|1.2804|1152|96|1152|96|0|192|3|
|7613|1152|1.2732|1.3144|1.2699|1152|96|1152|96|0|901|501|
|7613|1728|1.2652|1.2967|1.2684|1152|96|1152|96|0|1088|893|
|7613|2304|1.2723|1.2859|1.2587|1152|96|1152|96|0|1146|1123|
|7613|3072|1.2589|1.2924|1.2649|1152|96|1152|96|0|1152|1152|
|7613|4608|1.2611|1.2844|1.2615|1152|96|1152|96|0|1152|1152|
|7613|6144|1.2567|1.2768|1.2581|1152|96|1152|96|0|1141|1100|
|7613|9216|1.2580|1.2762|1.2571|1152|96|1152|96|0|1152|1152|
|7613|12288|1.2568|1.2737|1.2558|1145|96|1152|96|0|1152|1152|
|7614|0|—|—|—|24|0|193|0|0|0|0|
|7614|96|1.5844|2.2596|1.5949|184|96|1152|96|0|94|0|
|7614|288|1.3124|1.4463|1.3177|1143|96|1152|96|0|98|0|
|7614|576|1.2807|1.3253|1.2785|1152|96|1152|96|0|96|0|
|7614|1152|1.2792|1.2914|1.2695|1152|96|1152|96|0|543|71|
|7614|1728|1.2620|1.2885|1.2699|1152|96|1152|96|0|1112|979|
|7614|2304|1.2696|1.2886|1.2663|1152|96|1152|96|0|1111|979|
|7614|3072|1.2623|1.2792|1.2606|1152|96|1152|96|0|1120|1089|
|7614|4608|1.2614|1.2857|1.2628|1151|96|1152|96|0|1152|1152|
|7614|6144|1.2583|1.2778|1.2577|1150|96|1152|96|0|1152|1152|
|7614|9216|1.2579|1.2714|1.2566|1152|96|1152|96|0|1152|1152|
|7614|12288|1.2553|1.2679|1.2535|1152|96|1152|96|0|1152|1152|

## Individual prompts at 12,288

Prompt 26 requests a value, 29 a destination and 30 a next key.
Each pair requires both the original and changed request correct.
The key changes the answer. Row order preserves it. Distinct
counts different stopped or unstopped responses across 5,760 views.
Mode counts the most frequent response. Solver, constant, masked
input and shifted-table controls are scored on full groups.

|Seed|Prompt|Exact|Strict|Key pair|Order pair|Distinct|Mode|Solver|Constant|Blind|Shift|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|304|13|64|279|5|2263|1152|0|0|0|
|7612|29|107|2|10|101|4|3993|1152|0|0|0|
|7612|30|177|0|12|170|4|3971|1152|0|0|0|
|7613|26|96|0|0|96|1|5760|1152|0|0|0|
|7613|29|96|0|0|96|1|5760|1152|0|0|0|
|7613|30|96|0|0|96|1|5760|1152|0|0|0|
|7614|26|96|0|0|96|1|5760|1152|0|0|0|
|7614|29|96|0|0|96|1|5760|1152|0|0|0|
|7614|30|96|0|0|96|1|5760|1152|0|0|0|

The next table counts strict fresh successes on each prompt and
on the 1,072 conflicts between field targets. Supplied BA chains
two calls through an emitted key, with strict success across
all views. Shift and Start score stopped final answers out of
576 originals with a perturbed or initial key. No reader solved a
strict group with the supplied BA loop.

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|1108|0|0|0|0|0|36|
|7612|interleaved|13|2|0|0|0|54|60|
|7613|staged|1152|0|0|0|0|0|38|
|7613|interleaved|0|0|0|0|0|48|48|
|7614|staged|1152|0|0|0|0|0|38|
|7614|interleaved|0|0|0|0|0|48|48|

## Native two-operation prompts

Familiar requests use AA, AB or BB. Omitted requests use BA.
Practice counts correct originals out of 2,304 familiar and
768 omitted requests on the training tables, including diagnostic
BA queries excluded from optimization. Replay uses the original
validation panel. Fresh uses additional tables. Both development
panels have 1,728 familiar and 576 omitted groups. The remaining
columns refer to fresh requests. Row 1 and Row 2 refer to blocks
four and six. Exact there restricts stopped correct answers to
the cases with both locations correct. Margin uses the true
symbol logit minus its strongest competitor.

|Seed|Schedule|Family|Practice|Replay|Fresh|Strict|Kept|Lost|Gained|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|211|162|125|0|—|—|—|1728|91|91|89|1728|-20.88|
|7612|staged|omitted|70|51|53|0|—|—|—|576|0|0|0|576|-19.65|
|7612|interleaved|familiar|193|154|146|0|—|—|—|1728|144|144|20|1728|-0.42|
|7612|interleaved|omitted|52|46|50|0|—|—|—|576|0|0|0|576|-1.03|
|7613|staged|familiar|204|157|129|0|—|—|—|1713|91|91|91|1728|-21.46|
|7613|staged|omitted|71|52|53|0|—|—|—|576|0|0|0|576|-20.30|
|7613|interleaved|familiar|192|144|144|0|—|—|—|1721|125|125|16|1728|-0.33|
|7613|interleaved|omitted|64|48|48|0|—|—|—|82|47|7|1|576|-0.33|
|7614|staged|familiar|209|158|129|0|—|—|—|1728|91|91|91|1728|-17.46|
|7614|staged|omitted|71|52|53|0|—|—|—|576|0|0|0|576|-16.63|
|7614|interleaved|familiar|192|144|144|0|—|—|—|1728|143|143|12|1728|-0.19|
|7614|interleaved|omitted|64|48|48|0|—|—|—|575|0|0|0|576|-0.19|

For 7613, the top first location was right 1,721 times on familiar
originals but only 82 times on omitted originals. For 7614 it
was right 575 of 576 times on omitted requests. Neither produced
a single correct changed-key pair on either family.

Each response edit column counts pairs with both answers correct.
Flips count changes including stop. Key and operation edits require
a different answer. Reordering and the alternative path preserve
the answer. Distinct and Mode cover all six views per group.

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|12|1719|7|1728|0|3|120|48|121|42|12|1019|
|7612|staged|omitted|5|575|5|576|0|1|52|10|53|14|12|335|
|7612|interleaved|familiar|4|338|6|1149|3|386|141|64|47|1149|5|7247|
|7612|interleaved|omitted|3|447|4|491|3|386|27|282|7|491|5|1662|
|7613|staged|familiar|12|1725|9|1716|0|26|124|32|125|38|12|894|
|7613|staged|omitted|5|576|5|576|0|0|53|7|53|4|12|303|
|7613|interleaved|familiar|0|0|0|0|0|0|144|0|144|0|1|10368|
|7613|interleaved|omitted|0|0|0|0|0|0|48|0|48|0|1|3456|
|7614|staged|familiar|12|1728|9|1728|0|0|129|0|129|0|12|864|
|7614|staged|omitted|5|576|5|576|0|0|53|0|53|0|12|288|
|7614|interleaved|familiar|0|0|0|0|0|0|144|0|144|0|1|10368|
|7614|interleaved|omitted|0|0|0|0|0|0|48|0|48|0|1|3456|

## Matched cost and reproducibility

Within each seed the two schedules start at the same model
identity and share task-specific example order where they overlap.
The first boundary matches total positions. At this point only
the interleaved arm has seen two-operation practice. The final
49,152-update comparison matches counts of all three tasks.
The [direct arm](DIRECT-FIRST.md) practices only composition.

V, F and C here count batches of eight. Run includes setup,
restart checks, training, evaluation and saving. Relay includes
the archive transfer and verification and overlaps with saving.
Do not sum those clocks. All three interleaved runs were serial.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|12288|12288|0|0|9830400|225.47|372.79|9.72|
|7612|interleaved|12288|3072|3072|6144|9830400|238.22|390.32|15.73|
|7613|staged|12288|12288|0|0|9830400|225.28|373.19|10.52|
|7613|interleaved|12288|3072|3072|6144|9830400|236.48|388.60|18.43|
|7614|staged|12288|12288|0|0|9830400|228.33|381.98|17.03|
|7614|interleaved|12288|3072|3072|6144|9830400|236.29|388.58|16.23|

Use the [generator](../../../../../sss/suites/ascii_school/reader_substeps.py),
[oracle](../../../../../sss/suites/ascii_school/reader_compose.py) and
[runner](../../../../../sss_integration/reader_substeps_compare.py)
at `9b093bd` with the comparison procedure in the protocol. Select packet,
interleaved and end 12288 at each seed. The [exposure and curve audit](../../../../../tools/residual/reader_substeps_interleaved.py)
and [tests](../../../../../sss_tests/test_reader_substep_interleaved.py)
use the archived aggregate digests and independently replay prompt
counts. Every archive and split restart passed verification.
No sealed blind data entered the experiment.

[7612](compare-7612-packet-interleaved-12288.json) ·
[7613](compare-7613-packet-interleaved-12288.json) ·
[7614](compare-7614-packet-interleaved-12288.json)

```sh
python -BS -m tools.residual.reader_substeps_interleaved packet
python -BS -m tools.residual.reader_substeps_curricula packet interleaved 12288
python -BS -m unittest sss_tests.test_reader_substep_interleaved
```
