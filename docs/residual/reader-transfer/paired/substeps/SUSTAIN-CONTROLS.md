# SUSTAIN controls and practice fit

**The readers still struggled with the combinations they practiced.**
Across all 16 readings, three seeds and three lessons, the best
single practice count on any one of AA, AB or BB was 26/96.
No combined BA prompt passed the six-view test at any reading.
These runs therefore do not isolate failure to transfer an already
learned composition rule. They do show that a reader could still
answer two separate calls while struggling with a combined prompt.

The [main report](SUSTAIN.md) follows the same starts across time.
The [protocol](../../SUBSTEPS-SUSTAIN.md) starts all nine histories
from the three sealed field readers at 49,152. Training used
`c914972`. The [replay instructions](../../SUBSTEPS-SUSTAIN-REPLAY.md)
describe the [generator](../../../../../sss/suites/ascii_school/reader_sustain.py),
identity checks and [control scorer](../../../../../tools/residual/reader_sustain_controls.py)
at `e08c438`. The three verified reports at `933a6fa` cover
[7612](sustain-7612.json), [7613](sustain-7613.json) and
[7614](sustain-7614.json). These are recurring development panels.
The blind bank stayed closed.

## What the readers practiced

Each cell lists **AA / AB / BB** correct symbol and stop counts,
each out of 96. Practice uses the original order on eight familiar
tables. Fresh uses the original view on eight different tables.
There were no BA practice draws. Discard computes the extra lesson
but ignores its gradient. Target rehearses a B key and an A value.
Swap rehearses a B value and an A key. All receive the same
composition draws within seed.

|Seed|Lesson|Practice +3,072|Practice +6,144|Fresh +3,072|Fresh +6,144|
|---|---|---|---|---|---|
|7612|Discard|8/8/8|9/11/5|8/8/8|9/11/8|
|7612|Target|14/18/14|12/7/6|13/6/5|7/9/9|
|7612|Swap|9/19/19|13/14/22|8/4/8|12/8/9|
|7613|Discard|8/8/8|8/9/7|8/8/8|10/7/8|
|7613|Target|8/13/12|8/8/8|7/9/10|8/8/8|
|7613|Swap|9/10/15|7/9/7|7/4/9|8/6/9|
|7614|Discard|9/9/10|10/10/13|7/12/7|7/9/9|
|7614|Target|11/10/9|9/9/12|8/8/11|9/8/9|
|7614|Swap|14/11/13|9/8/8|8/9/8|8/8/8|

One fixed payload scores 8/96 on originals because the 12 keys
cover a permutation on each table. Matching that count cannot
identify a constant prediction. All three familiar programs scored
zero strict on both development panels at both readings. Strict
includes edits that can introduce an omitted instruction, so the
low original practice scores matter independently.

## Where the two interfaces diverged

At withdrawal (+3,072) the targeted readers produced the following
counts on fresh BA originals. Row columns refer to the top native
row on each pass. The first call must return a correct stopped B
key. Supplied A measures the second call with a correct key supplied
independently. Free path requires both calls to succeed in sequence.
Strict path requires that on all six views. Combined requires a
single stopped BA answer without a caller.

|Seed|B key|Supplied A|Free path|Strict path|Row 1|Row 2|Both rows|Combined|Stop only|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|96|93|93|76|94|5|5|9|87|
|7613|96|96|96|78|96|0|0|8|88|
|7614|90|93|87|35|85|14|10|7|89|

For 7613 all 96 handoffs worked when a caller made the requests.
On the combined prompt the first row always ranked first and the
second never did. For 7614 at least three of ten originals with
both top rows correct had the wrong answer. The exact intersection
was not recorded. These are associations with row ranks. They
cannot identify the computation used to produce an answer.

Across both panels and all targeted readers at withdrawal, the
first trace prediction was right on 38–96 originals and the second
on 0–1. All 96 stops were right in every cell. At +6,144 the same
readers still stopped correctly on every combined BA original,
but first-row hits fell to 0–18. On fresh originals, B key counts
were 0, 0 and 2, and supplied A scored 7, 8 and 5. The disappearance
of free paths involved losses on both calls. The initial ceiling
on external strict scores makes the [separate recovery check](../../SUBSTEPS-SUSTAIN-RECOVERY.md)
important.

## Check both answers after edits

For each edit at +3,072 the table sums six targeted reader-panel
counts of 96. These 576 observations reuse starts, tables and
readers across comparisons. They are descriptive totals. A native
flip is any change to the combined two-token response. The native
pair requires both answers correct. The last three columns split
the external comparison into free success on both paths, additional
success when given the correct intermediate, and failure even with
that key. Restricting the key vocabulary added zero pairs throughout
this table.

|Edit|Native flips|Native pair|Free pair|Added by supplying|Still failed|
|---|---:|---:|---:|---:|---:|
|Starting key|339|1|526|22|28|
|First instruction|268|2|523|25|28|
|Second instruction|97|0|445|8|123|
|Row order|120|37|534|19|23|
|Alternative path|215|30|536|26|14|

The first three edits require changed answers. The last two require
invariance. The second instruction was especially fragile even with
a supplied key. This edit asks for a different second operation,
outside the targeted A-value reminder. Flips and invariance alone
both overstate correctness.

The solver passed 96/96 strict BA groups on each panel. Reversing
the operations passed 2/96 on validation and 3/96 on fresh. Every
other fixed shortcut scored zero strict. No native BA score beat
the strongest shortcut. Swapping reminders also sustained some
two-call paths during practice. A common benefit specific to the
targeted request failed the registered comparison. At +6,144 all
nine histories scored zero strict BA on both interfaces on both
panels. The experiment leaves open what happens with longer
composition practice and a reliably learned familiar task.
