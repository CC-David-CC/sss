# Does supplying the intermediate key rescue the second read?

**Supplying the correct intermediate key restored the second
location on all 1,728 familiar requests for both stalled
readers. Neither gained accuracy.** For 7613, the number
of correct second rows rose from 152 to 1,728 while correct
answers fell from 170 to 158. For 7614, the count rose
from 159 to 1,728 with exactly the same 170 originals
answered correctly.

The reader that learned familiar requests, 7612, already
answered 1,693 correctly. Supplying the right key raised
that to 1,708. Swapping keys reduced it to 66.

## Intervention on the same 49,152-update models

At the [first diagnostic](../../SUBSTEPS-STALLS.md), 7613 and
7614 seldom selected both rows and rarely answered correctly
even when they did. Seed 7612 supplied a comparison after
learning familiar requests. Test every staged packet reader
on its [original checkpoint](STAGED.md), with the same 48
fresh development tables. No additional training. No blind
assessment.

The answer prompt at block six normally attends to all 24
records. In the **correct** condition, keep the two rows
whose source is the first read's oracle value recoded to a
key. In **swapped**, exchange adjacent keys in pairs before
filtering. Each key appears equally often in both conditions.
The two rows retain their learned relative weights in each
head. The reader still has to choose the operation. The two
relations are permutations, so the same second operation
applied to the swapped key gives a different endpoint. That
check is independent of the reader's prediction.

Replace just the prompt read on both generation passes,
leaving the stop position's own read intact. Use the reader's
generated symbol to request the stop. Require exact replay
of the private free assessment and an all-row sham matching
the native logits, outputs and both routes. Verify that the
first route stays unchanged under the two restrictions and
that the model hash stays fixed. The oracle restriction
is diagnostic only. No supplied key enters the native score.

## Where the answer changes

Familiar means 1,728 AA, AB and BB originals. Omitted means
576 BA originals. Row 1 is the native top row at block four.
Source counts top rows with the right intermediate key at
block six. Row 2 requires the right operation too. Exact
there is the stopped answer among those with the second
row correct. Exact and Stop use all originals. Swap answer
counts outputs matching the swapped endpoint including stop,
even in the native and correct arms. Strict requires success
on all six views. Margin averages the true symbol logit
minus its strongest rival.

|Seed|Programs|Mode|Row 1|Source|Row 2|Exact there|Exact|Swap answer|Stop|Strict|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|native|1708|1709|1709|1693|1693|4|1713|853|12.33|
|7612|familiar|correct|1708|1728|1722|1707|1708|1|1713|901|12.53|
|7612|familiar|swapped|1708|0|0|0|66|828|1715|0|-10.80|
|7612|omitted|native|565|563|260|236|246|31|575|78|-2.58|
|7612|omitted|correct|565|576|269|245|256|28|575|86|-2.30|
|7612|omitted|swapped|565|0|0|0|20|335|572|0|-11.12|
|7613|familiar|native|1725|152|152|23|170|133|1728|0|-0.62|
|7613|familiar|correct|1725|1728|1728|158|158|131|1728|0|-0.62|
|7613|familiar|swapped|1725|0|0|0|178|128|1728|0|-0.61|
|7613|omitted|native|506|50|0|0|47|49|576|0|-0.97|
|7613|omitted|correct|506|576|0|0|46|49|576|0|-0.97|
|7613|omitted|swapped|506|0|0|0|49|48|576|0|-0.97|
|7614|familiar|native|1720|159|159|12|170|149|1728|0|-0.54|
|7614|familiar|correct|1720|1728|1728|170|170|148|1728|0|-0.54|
|7614|familiar|swapped|1720|0|0|0|171|149|1728|0|-0.54|
|7614|omitted|native|189|53|1|0|52|45|576|0|-0.67|
|7614|omitted|correct|189|576|12|0|52|46|576|0|-0.67|
|7614|omitted|swapped|189|0|0|0|52|46|576|0|-0.67|

The three readers also fail differently on BA. In 7612 the
native top row had the correct source on 563 of 576 requests.
On 303 of those it had the wrong operation. Restricting the
key made the source correct by construction, but still left
307 wrong operations. For 7613, even with the correct key,
the top row had the wrong operation on all 576 BA requests.
For 7614, the correct key lifted second-row hits from
one to twelve. None of those twelve answers was correct.

### Within-request changes

Kept counts successes under both settings. Lost and Gained
preserve direction. The first three counts score stopped
answers on originals and the last three use strict groups.

|Seed|Programs|From|To|Kept|Lost|Gained|Strict kept|Lost|Gained|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|native|correct|1693|0|15|853|0|48|
|7612|familiar|native|swapped|65|1628|1|0|853|0|
|7612|familiar|swapped|correct|66|0|1642|0|0|901|
|7612|omitted|native|correct|246|0|10|78|0|8|
|7612|omitted|native|swapped|7|239|13|0|78|0|
|7612|omitted|swapped|correct|7|13|249|0|0|86|
|7613|familiar|native|correct|155|15|3|0|0|0|
|7613|familiar|native|swapped|165|5|13|0|0|0|
|7613|familiar|swapped|correct|156|22|2|0|0|0|
|7613|omitted|native|correct|43|4|3|0|0|0|
|7613|omitted|native|swapped|44|3|5|0|0|0|
|7613|omitted|swapped|correct|43|6|3|0|0|0|
|7614|familiar|native|correct|170|0|0|0|0|0|
|7614|familiar|native|swapped|170|0|1|0|0|0|
|7614|familiar|swapped|correct|170|1|0|0|0|0|
|7614|omitted|native|correct|52|0|0|0|0|0|
|7614|omitted|native|swapped|52|0|0|0|0|0|
|7614|omitted|swapped|correct|52|0|0|0|0|0|

For 7612, correct access rescued 10 BA answers without
losing any and added eight strict groups. Swapping the key
lost 239 correct answers but also gained 13. The retrieved
key matters to this reader. Supplying it accounts for only
a small share of its errors. For 7613 on familiar originals,
correct access gained three answers and lost 15. For 7614
the same 52 BA requests were answered correctly across all
three settings. This does not establish that the other
524 responses were unchanged.

### Key changes, operation changes and invariance

Each edit shows both-correct counts and any stopped response
change, including changes to the stop. Key, Op 1 and Op 2
should change the answer. Order and the alternative path
should preserve it. All six views use their own intermediate
keys. These repeated groups are paired observations, with
three initializations.

|Seed|Programs|Mode|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|native|1668|1721|1360|1694|1363|1436|1682|46|1358|366|
|7612|familiar|correct|1698|1727|1388|1708|1380|1432|1703|25|1389|335|
|7612|familiar|swapped|1|1612|3|1606|3|1305|50|267|32|684|
|7612|omitted|native|105|542|240|554|245|284|205|97|238|338|
|7612|omitted|correct|111|544|252|558|254|282|214|88|251|325|
|7612|omitted|swapped|1|548|1|534|1|341|15|157|4|322|
|7613|familiar|native|15|1424|8|1366|11|1254|100|739|27|1467|
|7613|familiar|correct|12|1419|5|1390|9|1254|96|730|21|1466|
|7613|familiar|swapped|14|1425|8|1383|13|1253|108|743|32|1456|
|7613|omitted|native|1|398|4|422|5|376|26|250|7|507|
|7613|omitted|correct|1|386|3|432|5|372|25|240|5|508|
|7613|omitted|swapped|2|388|4|429|7|373|30|241|8|508|
|7614|familiar|native|15|947|26|1238|11|909|126|471|29|1437|
|7614|familiar|correct|15|946|26|1238|11|906|126|469|29|1436|
|7614|familiar|swapped|15|946|26|1239|11|906|126|471|29|1437|
|7614|omitted|native|2|423|4|294|1|285|40|186|9|477|
|7614|omitted|correct|2|421|4|296|1|284|40|182|9|478|
|7614|omitted|swapped|2|422|4|295|1|284|40|184|9|477|

On BA, correct access brought 7612 from 105 to 111
both-correct key contrasts and from 205 to 214 correct
reorderings. Its strict count rose from 78 to 86. Under
the same restriction, 7613 and 7614 got one and two
key contrasts correct respectively, with zero strict groups.
For these readers, success on familiar second-row selection
did not extend to choosing the second operation on BA.

## Limits and cost

This intervention narrows the candidate set at a single
block. It can change the concentration of attention and
the downstream distribution. It neither decodes a native
key variable nor proves which layer caused the training
stall. High top-row accuracy leaves open whether the value
was represented, read, retained or decoded correctly. The
solver passed every group. Reversed order passed 33 familiar
groups and 11 omitted groups. Constant, blind, identity,
shifted table, fixed AB and one-operation controls each
passed zero strict groups. No new native transfer or retention
gate can be passed by these assisted readings.

Times in seconds are separate from training. Load and replay
includes constructing the panel, restoring the verified checkpoint
and reproducing the native assessment. Diagnostic includes all
four passes over the panel and scoring. It excludes the initial
service and resource checks, including one 7614 preflight that ended
before loading the model under the memory guard. No latency comparison
follows from this probe.

|Seed|Load and replay|Diagnostic|
|---:|---:|---:|
|7612|22.25|8.29|
|7613|21.93|8.20|
|7614|21.81|8.14|

## Reproduction

Use the [frozen intervention](../../../../../sss_integration/reader_substeps_keys.py)
at `1d243cf` with the [generator](../../../../../sss/suites/ascii_school/reader_substeps.py)
and [oracle](../../../../../sss/suites/ascii_school/reader_compose.py).
For each seed, pass its original 49,152 run directory, archive
receipt, seed and checkpoint SHA-256 as positional arguments.
Supply one checkpoint stream through `--source-fd` on the
original stack. The private groups are required for exact
replay. The [aggregate audit](../../../../../tools/residual/reader_substeps_keys.py)
checks the recorded identities, native margins and counts,
sham, controls and joint consistency of paired transitions.

[7612](key-access-7612.json) · [7613](key-access-7613.json) ·
[7614](key-access-7614.json)

```sh
python -BS -m tools.residual.reader_substeps_keys
python -BS -m unittest sss_tests.test_reader_substep_keys
python -B -m unittest sss_integration.test_reader_substeps_keys
```
