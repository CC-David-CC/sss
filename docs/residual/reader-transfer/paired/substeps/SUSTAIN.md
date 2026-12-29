# Rehearsing single calls kept the chain working for a while

**One reader could answer 96 of 96 fresh questions in two calls,
yet passed zero complete groups when asked to do both steps in
one prompt.** At the end of 3,072 updates rehearsing the needed
fields, the three readers got **93, 96 and 87** of 96 original
two-call questions right. Another 3,072 updates without reminders
took all three to **zero** on that panel.

Rehearsing the opposite fields also helped. It beat targeted
rehearsal on the strict two-call test in four of the six
reader and panel comparisons at withdrawal. Applying the targeted
gradient beat discarding it on all six. That leaves open how much
the specific choice of rehearsal matters.

The combined task never showed strong practice performance.
Across all nine runs and 16 readings, the highest score on any
single familiar practice program was 26 of 96. **We observed loss
of a previously working handoff. The separate question of transfer
after learning the combined task remains open.**

All triples below follow seed order **7612 / 7613 / 7614**. Each
entry counts starts out of 96 unless stated otherwise. Updates
with a plus sign count from the shared starting point of 49,152
within each seed. Discard is called sham in the data.

## How the comparison works

The external caller asks B for the next key, then gives that key
to A. Both answers and both generated stops must be correct. With
one prompt the reader sees BA and gives a final answer directly.
**Both** counts the very same starts passing both tests. It cannot
tell us how the single-prompt reader computed its answer.

Each panel has 96 starts on eight tables. A strict pass requires
all six views, including changing the start, changing each operation,
changing row order and taking another path to the same intermediate.
No BA composition examples entered training. The same readers and
development tables recur. The blind bank remains closed.

Each reader started at [49,152 steps](P4-49152.md) three times,
restoring the original optimizer and example cursor. All three
branches received identical AA, AB and BB batches. Through +3,072
they also computed one extra single-read batch at every update.

|Lesson|Extra practice|Effect on the update|
|---|---|---|
|Target|B key and A value|Add the extra gradient before clipping|
|Swap|B value and A key|Add the extra gradient before clipping|
|Discard|B key and A value|Drop the extra gradient|

Swap uses the same requests and the same answer histogram per batch.
It controls for doing extra work on the other fields. All branches
continue on the combined lesson alone from +3,073 to +6,144, keeping
the optimizer history. There is no untreated time control inside
a branch. Later readings reflect both more composition training and
more time since reminders ended.

## At the last reminder, +3,072

|Panel|Lesson|Two calls|One prompt|Both|Strict calls|Strict prompt|Both strict|
|---|---|---|---|---|---|---|---|
|Fresh|Target|93 / 96 / 87|9 / 8 / 7|9 / 8 / 7|76 / 78 / 35|0 / 0 / 0|0 / 0 / 0|
|Fresh|Swap|93 / 96 / 26|10 / 6 / 5|9 / 6 / 1|82 / 96 / 1|0 / 0 / 0|0 / 0 / 0|
|Fresh|Discard|0 / 0 / 0|8 / 8 / 9|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|
|Validation|Target|93 / 93 / 88|7 / 9 / 10|7 / 9 / 9|79 / 72 / 43|0 / 0 / 0|0 / 0 / 0|
|Validation|Swap|92 / 96 / 30|11 / 7 / 7|11 / 7 / 4|82 / 94 / 3|0 / 0 / 0|0 / 0 / 0|
|Validation|Discard|0 / 0 / 0|8 / 8 / 3|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|

The same reader can be strong at an externally organized task
and weak at a combined one. On fresh questions reader 7613 in
Target ranked the right first row on 96 starts in the combined
prompt. It ranked the right second row on **zero**, stopped on 96
and answered eight correctly. Across Target, the first row scored
85 to 96 and the second row 0 to 14. Row ranks are probes. They
cannot identify which information caused an answer.

The bars below count original questions. The number above a bar
counts starts passing both interfaces. The other colors mark
starts passing only one. The last reminder was at +3,072.

![Fresh starts answered both ways, only by chaining, or only in one prompt](sustain-fresh.svg)

[View the same graph for validation](sustain-validation.svg).

## What happened when the extra lessons ended?

A high score can hide a turnover in which questions were solved.
In reader 7612 the fresh strict two-call count rose from 76 to 87
during the first 16 updates without reminders. It fell to 21 after
32 and returned to 47 after 128. Of those 47, **17** had passed
every reading from withdrawal, **27** had passed at withdrawal
and recovered after a miss, and **three** had missed at withdrawal.

For reader 7614 the fresh count fell from 35 to zero within
32 updates. The first post-withdrawal reading alone would have
missed the difference between the readers' trajectories.

![Fresh two-call groups correct throughout, returning after a miss or missing at withdrawal](sustain-retention-fresh.svg)

[View the same graph for validation](sustain-retention-validation.svg).
The rightmost three columns below divide the successes **at the
last reading** by their history from withdrawal. Each strict group
requires the original plus all five edits.

|Panel|Lesson|At withdrawal|After one|After 128|At end|Kept throughout|Came back|Missed at withdrawal|
|---|---|---|---|---|---|---|---|---|
|Fresh|Target|76 / 78 / 35|77 / 81 / 34|47 / 29 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|
|Fresh|Swap|82 / 96 / 1|84 / 95 / 3|50 / 4 / 1|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|
|Fresh|Discard|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|
|Validation|Target|79 / 72 / 43|79 / 73 / 46|55 / 34 / 2|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|
|Validation|Swap|82 / 94 / 3|82 / 94 / 3|68 / 3 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|
|Validation|Discard|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|

### Which call failed?

We tested the second operation A with the correct key even when B
gave the wrong one. On original requests a correct B hands over
exactly this key. The caller uses the same A lookup in either case.
Subtract the completed path count from the supplied-key successes
to count starts where only B failed. Subtract it from correct B
returns to count starts where only A failed. The remaining failures
missed both tests. Each row partitions all 96 starts per reader.

|Step|Panel|Lesson|Pass|Only B fails|Only A fails|Both fail|
|---|---|---|---|---|---|---|
|+3,072|Fresh|Target|93 / 96 / 87|0 / 0 / 6|3 / 0 / 3|0 / 0 / 0|
|+3,072|Validation|Target|93 / 93 / 88|0 / 2 / 4|3 / 1 / 3|0 / 0 / 1|
|+3,073|Fresh|Target|93 / 96 / 87|0 / 0 / 7|3 / 0 / 2|0 / 0 / 0|
|+3,073|Validation|Target|93 / 93 / 90|0 / 2 / 4|3 / 1 / 2|0 / 0 / 0|
|+3,200|Fresh|Target|84 / 79 / 26|4 / 2 / 25|6 / 14 / 22|2 / 1 / 23|
|+3,200|Validation|Target|87 / 81 / 20|4 / 4 / 27|4 / 11 / 29|1 / 0 / 20|
|+4,608|Fresh|Target|6 / 0 / 0|14 / 9 / 9|12 / 12 / 12|64 / 75 / 75|
|+4,608|Validation|Target|6 / 2 / 0|8 / 7 / 11|22 / 15 / 5|60 / 72 / 80|
|+6,144|Fresh|Target|0 / 0 / 0|7 / 8 / 5|0 / 0 / 2|89 / 88 / 89|
|+6,144|Validation|Target|0 / 0 / 1|6 / 8 / 7|0 / 0 / 0|90 / 88 / 88|

Supplying a perfect key cannot restore the full chain here. At
+6,144 the final column alone accounts for 88 to 90 starts on
every Target panel. A repair aimed only at selecting the first
row would leave the second call unreliable.

### The last reading, +6,144

|Panel|Lesson|Two calls|One prompt|Both|Strict calls|Strict prompt|Both strict|
|---|---|---|---|---|---|---|---|
|Fresh|Target|0 / 0 / 0|11 / 8 / 9|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|
|Fresh|Swap|1 / 0 / 0|4 / 8 / 8|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|
|Fresh|Discard|0 / 0 / 0|6 / 5 / 7|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|
|Validation|Target|0 / 0 / 1|8 / 8 / 6|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|
|Validation|Swap|0 / 1 / 1|10 / 9 / 8|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|
|Validation|Discard|0 / 0 / 1|10 / 7 / 9|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|0 / 0 / 0|

Strict BA groups in a single prompt scored zero at **every**
reading across all lessons, readers and panels. The software solver
passed 96 strict groups in each panel. The strongest fixed
shortcut on strict BA scored three on fresh and two on validation.
The strict two-call task additionally requires a correct stopped
intermediate. Target exceeded both shortcut counts at withdrawal
and scored zero at the final reading.

### Recovery and late improvement

All three readers began with 96 strict two-call groups on fresh.
They began with 92, 96 and 96 on validation. The registered rule
requires the same starts passing both +4,608 and +6,144 to beat
the highest earlier strict score through +3,200 on every reader
and panel. That rule has no room for a two-call improvement on
five starting panels. Single prompts had room but no strict passes.

The separate [recovery measure](../../SUBSTEPS-SUSTAIN-RECOVERY.md)
starts with groups correct at withdrawal and missed at +3,200.
That gives 32 / 55 / 35 groups on fresh and 27 / 48 / 42 on
validation in Target. Zero of these passed **both** late readings. This describes the measured interval.
It places no upper bound on what additional practice could do.

## Did the reminders win the matched comparison?

Each entry below is the smallest Target lead in the six matched
comparisons, measured in starts. The first column for each
opponent uses originals and the next uses strict groups. Kept
counts starts correct at all nine readings from withdrawal.
A common lead requires all four differences to be positive.
A sustained lead requires every row for that interface to pass.

|Test|When|Against Discard|Strict|Against Swap|Strict|Pass|
|---|---|---|---|---|---|---|
|Calls|+3,072|+87|+35|-3|-22|No|
|Calls|+3,200|+20|0|-3|-13|No|
|Calls|+6,144|0|0|-1|0|No|
|Calls|Kept|0|0|0|0|No|
|Prompt|+3,072|-2|0|-4|0|No|
|Prompt|+3,200|-2|0|-5|0|No|
|Prompt|+6,144|-3|0|-2|0|No|
|Prompt|Kept|0|0|0|0|No|

All eight rows failed. The minimum can hide large differences
in opposite directions. For example, at withdrawal Target gained
34 strict fresh groups relative to Swap on reader 7614 and lost 18
relative to Swap on reader 7613. The next table uses **wins / ties /
losses** among six comparisons, including the familiar programs
AA, AB and BB. It shows original counts except where marked strict.

|At|Compared with|AA|AB|BB|Calls|Strict calls|Prompt|Strict prompt|
|---|---|---|---|---|---|---|---|---|
|+3,072|Discard|2 / 0 / 4|3 / 0 / 3|3 / 0 / 3|6 / 0 / 0|6 / 0 / 0|3 / 1 / 2|0 / 6 / 0|
|+3,072|Swap|1 / 2 / 3|3 / 0 / 3|2 / 1 / 3|3 / 2 / 1|2 / 0 / 4|4 / 0 / 2|0 / 6 / 0|
|+3,200|Discard|3 / 1 / 2|4 / 0 / 2|2 / 2 / 2|6 / 0 / 0|5 / 1 / 0|2 / 0 / 4|0 / 6 / 0|
|+3,200|Swap|3 / 1 / 2|4 / 1 / 1|2 / 1 / 3|4 / 0 / 2|3 / 0 / 3|4 / 0 / 2|0 / 6 / 0|
|+6,144|Discard|3 / 0 / 3|1 / 0 / 5|2 / 3 / 1|0 / 6 / 0|0 / 6 / 0|4 / 0 / 2|0 / 6 / 0|
|+6,144|Swap|2 / 1 / 3|4 / 1 / 1|3 / 1 / 2|0 / 4 / 2|0 / 6 / 0|2 / 1 / 3|0 / 6 / 0|

### Practice on familiar combinations

These counts use original prompts from the first eight practice
tables. Each row uses the same questions for both development
panels, so it appears only once. The largest simultaneous practice
total at any reading was 54 of 288. There was no BA practice score
because the combined BA program was withheld.

|Step|Lesson|Practice AA|Practice AB|Practice BB|
|---|---|---|---|---|
|+3,072|Target|14 / 8 / 11|18 / 13 / 10|14 / 12 / 9|
|+3,072|Swap|9 / 9 / 14|19 / 10 / 11|19 / 15 / 13|
|+3,072|Discard|8 / 8 / 9|8 / 8 / 9|8 / 8 / 10|
|+3,200|Target|11 / 15 / 9|10 / 8 / 9|13 / 10 / 9|
|+3,200|Swap|9 / 13 / 12|8 / 11 / 8|14 / 7 / 9|
|+3,200|Discard|8 / 8 / 8|8 / 8 / 5|8 / 8 / 10|
|+6,144|Target|12 / 8 / 9|7 / 8 / 9|6 / 8 / 12|
|+6,144|Swap|13 / 7 / 9|14 / 9 / 8|22 / 7 / 8|
|+6,144|Discard|9 / 8 / 10|11 / 9 / 10|5 / 7 / 13|

### What to test next

First compare the same reader on equivalent names for the operations
and keep both correct and deliberately inconsistent rewrites. Then
continue through the established longer schedule. Keep reminders
active for one group, remove them for a second and retain the
matched run without rehearsal gradients. Check whether the reader can
fit familiar combinations while retaining the two calls. Use the
same starts to track first success, continuous success and recovery.
A model that fits the familiar task but fails on BA would localize
a different problem from the poor practice fit observed here.

## Evidence and reproduction

The [plan](../../SUBSTEPS-SUSTAIN.md) fixes the comparisons and
the [analysis](../../SUBSTEPS-SUSTAIN-TIMELINE.md) defines each
count. Check the aggregates for [7612](sustain-7612.json),
[7613](sustain-7613.json) and [7614](sustain-7614.json) against the
[series](sustain-series.csv), [overlap](sustain-joint.csv),
[histories](sustain-history.csv), [matched changes](sustain-effects.csv),
[signs](sustain-signs.csv), [decisions](sustain-gates.csv),
[late readings](sustain-late.csv) and [returns](sustain-recovery.csv).
Reproducing these tables requires no training. The model runs require
the three private checkpoints.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_sustain_timeline sss_tests.test_reader_sustain_figure sss_tests.test_reader_sustain_recovery
python3 -BS -m tools.residual.reader_sustain_timeline
python3 -BS -m tools.residual.reader_sustain_recovery
~~~

The first 16 updates per branch reproduced the corresponding
[brief practice](PREVENTION.md) trajectory. Discard also matched
at +128. We checked each output against its source and readback
and independently checked 11,276 table rows. For each combination
of seed, lesson and panel we tested the consistency of joint counts
on all 65,535 nonempty subsets of the 16 readings. These checks
validate the summaries. They cannot observe behavior between checks.

## Cost

Each of nine branches used 6,144 optimizer steps, 9,216 backward
passes and 7,372,800 input positions before restart checks and
evaluation. That includes 24,576 single-read examples per branch
even for Discard. The starting checkpoints are shared.

All times below are seconds. Train includes the extra batches. Test
includes the 16 probes. Total covers the model run including its
setup, restore, split check and verification. Dispatch includes that
total as well as process startup, external checks and exit. Readback
includes waiting after exit for independent verification.

|Round|Seed|Lesson|Setup|Load|Split|Train|Test|Verify|Other|Total|Dispatch|Readback|
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|1|7612|Discard|8.48|2.81|4.72|981.11|291.74|1.19|0.00|1290.06|1298.40|63.33|
|1|7613|Target|8.52|2.87|4.90|973.98|292.59|1.29|0.00|1284.14|1292.07|76.00|
|1|7614|Swap|8.58|2.70|4.70|1033.91|291.39|1.17|0.00|1342.45|1349.37|26.34|
|2|7612|Target|8.30|2.83|4.76|979.73|291.53|1.24|0.00|1288.40|1297.13|48.27|
|2|7613|Swap|8.89|3.35|4.98|984.30|292.47|1.24|0.00|1295.22|1304.58|49.07|
|2|7614|Discard|8.02|2.79|4.71|1016.64|291.77|1.19|0.00|1325.12|1333.12|27.65|
|3|7612|Swap|8.07|2.78|4.33|985.69|291.24|1.19|0.00|1293.31|1300.91|77.30|
|3|7613|Discard|7.99|2.83|4.79|979.78|291.98|1.28|0.00|1288.66|1297.11|88.86|
|3|7614|Target|8.26|2.76|4.61|1048.77|291.43|1.18|0.00|1357.01|1364.93|27.48|

Three branches ran concurrently in each round. The rounds took
1,375.72, 1,360.77 and 1,392.41 seconds from first entry to last
verified readback. The elapsed span including 86.88 seconds
between rounds was 4,215.77 seconds. Counting from the start of
the first readiness check through final resource release gives
about 4,259 seconds. No branch needed a retry. Each reported a
peak CUDA tensor allocation of 990,584,832 bytes. These clocks exclude prior
development and the subsequent offline analysis.

See [the replay instructions](../../SUBSTEPS-SUSTAIN-REPLAY.md)
for the model evaluation, matched controls and costs per reading.
