# Field choice after 3,072 updates on the original readers

**All three readers usually found the row and converted the
value to the next key. None had learned to reliably return
the destination ID.** On fresh tables, seed 7613 located the
destination row on every original at blocks four, six and eight.
It returned the correct stopped destination on only 181 of 1,152.

This is the first of twelve [registered field blocks](../../SUBSTEPS-FIELDS.md)
after [the original P4 readers recovered](P4.md). All three
continued from update 12,288 with their optimizer states and
order intact. They have seen no composition practice. These
trajectories and clocks are separate from the [other execution
stack](FIELDS.md). Fresh refers to the 48 additional tables
reused across readings. All panels are development data.

## When the two fields disagree

The destination ID and next key use the same alphabet. On a
conflict the right symbol must change between the two prompts.
Fit counts both original answers correct, including stop, on
1,424 practice conflicts. Replay counts strict successes on
1,054 original validation conflicts. Changed, Both and Fresh
strict use 1,072 fresh conflicts. Changed counts symbol changes
and Both requires two correct stopped answers. Strict requires
both answers across all five views. Kept, Lost and New compare
the same groups with the preceding reading.

|Seed|Step|Fit|Replay|Kept|Changed|Both|Fresh strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|15360|367|5|0|973|219|7|0|0|7|
|7613|15360|261|4|0|1000|168|2|0|0|2|
|7614|15360|659|54|0|1005|461|64|0|0|64|

Even on practice tables the best count was 659 of 1,424,
below the 1,353 required for one fit reading. Seed 7613 changed
its answer on 1,000 fresh conflicts but answered both prompts
correctly on only 168. More exposure is needed to test whether
transfer lags behind fit. All three continue on the fixed schedule.

|Seed|First fit pair ends|First retained gate|Delayed|
|---:|---:|---:|---:|
|7612|—|—|Pending|
|7613|—|—|Pending|
|7614|—|—|Pending|

## Selection and use on fresh tables

Prompt 26 requests the value, 29 the destination ID and 30 the
value converted to the next key. The numbered columns count
correct top rows at each block. Symbol and Stop are scored
separately on 1,152 originals. Exact requires both. Strict also
requires the changed key, switched operation, reordered table
and alternative path. Key pair and Order pair require the
correct stopped original and edit. Order flips count changes
in the first symbol when the answer should stay fixed.

|Seed|Step|Prompt|2|4|6|8|Symbol|Stop|Exact|Strict|Key pair|Order pair|Order flips|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|15360|26|58|1152|798|1152|1119|1152|1119|1001|1088|1096|48|
|7612|15360|29|4|1152|1152|17|256|1152|256|9|52|228|129|
|7612|15360|30|19|1152|788|645|1105|1152|1105|947|1062|1081|51|
|7613|15360|26|49|1152|1148|1152|1150|1152|1150|1142|1148|1148|3|
|7613|15360|29|4|1152|1152|1152|181|1152|181|2|21|159|170|
|7613|15360|30|8|1152|1144|1054|1147|1152|1147|1130|1142|1143|9|
|7614|15360|26|32|1149|1045|1106|1136|1152|1136|1082|1120|1124|25|
|7614|15360|29|128|1149|1149|1146|504|1152|504|74|224|456|146|
|7614|15360|30|205|1149|1112|995|1141|1152|1141|1096|1130|1129|21|

The independent solver passed all fresh groups for each prompt.
Constant, identity, input-blind and table-shifted outputs each
passed zero strict groups. Changing row order disrupted more
destination symbols than next keys on all three seeds. These
observations do not establish that the selected row caused the
output. In particular, a perfect stop can accompany a wrong ID.

## Previous skills and reuse

V kept counts previously strict value groups retained out of
1,152. Ties counts both stopped answers correct on the 80
fresh originals where the fields coincide. For the 576 BA
requests, Final counts correct answers using the emitted key
from prompt 30 in a supplied second call. Shift displaces that
key. Start keeps the starting key. Path strict requires both
calls correct on all six views. Native strict tests the
two-operation prompt with no sequencing help.

|Seed|Step|V kept|Ties|Final|Shift|Start|Path strict|Native strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|15360|1001|25|531|1|39|435|0|
|7613|15360|1142|13|573|2|38|563|0|
|7614|15360|1082|39|561|4|38|512|0|

Seed 7612 lost 151 formerly strict value groups after the
switch. The other two lost 10 and 70. The supplied loop
still completed 435 to 563 BA groups, but no native reader
completed any. This is a test before practicing a two-read prompt.

## Time and verification

Each run added 2,457,600 input positions. All times are seconds.
Replay repeats the entire preceding assessment. Probe scores
the new checkpoint. Together they cost more than twice the
training time in each run. Elapsed includes the initial restore
and writing to the memory holder. Archive covers a later
transfer and checksum readback, recorded in whole seconds.
The intervening CPU checks and queue time are outside both.

|Seed|Step|Setup|Restore|Replay|Split|Train|Probe|Save|Elapsed|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|15360|5.59|29.84|445.36|4.33|361.73|445.92|2.71|1295.55|33|
|7613|15360|5.51|31.09|445.76|4.39|357.31|446.11|2.68|1292.89|35|
|7614|15360|5.33|31.15|446.14|4.33|376.59|446.60|2.92|1313.10|34|

The [run procedure](../../SUBSTEPS-FIELDS.md#reproduction)
at `e895587` specifies the generator, oracle, seed order and
model settings. Each CPU readback verified weights, AdamW state,
cursor, RNG records and the archived observations. The
[aggregate audit](../../../../../tools/residual/reader_substeps_long.py)
compares each full boundary to its predecessor, including
the field and reuse probes. The [measurements](p4-15360.jsonl)
contain counts and intersections. Raw group memberships and
checkpoints remain private. No blind questions were opened.

```sh
python -BS -m tools.residual.reader_substeps_long 15360
python -BS -m unittest sss_tests.test_reader_substep_long_report sss_tests.test_reader_substeps_long sss_tests.test_reader_substep_p4_report
```
