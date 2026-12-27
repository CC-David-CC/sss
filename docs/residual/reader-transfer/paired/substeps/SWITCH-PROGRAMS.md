# Which familiar programs survived the edits?

**471 of the 480 strict familiar groups retained after the earlier
switch were AB.** The other nine were BB. After the later switch,
all 16 were AB. Neither schedule retained any AA or BA groups on
the fresh panel. This split helps explain the [6,144 update
comparison](SWITCH-6144.md). It is descriptive and was added after
seeing the pooled scores and the next early-switch reading.

## Why the program matters

The reader sees AA, AB and BB in training. It never practices BA.
In the [six-view test](../BA-VIEWS.md), a request and its edits form
a group. Only AB can pass a familiar group without answering a BA
request. Every BB group requires a correct BA answer when the
second operation changes. Every AA group requires two correct BA
answers, one after changing the first operation and another for
the alternative path. The alternative changes the starting key
to preserve the answer. All six views must still pass.

Each label below denotes 576 groups on 48 tables. Validation and
fresh use different sets of development tables. Switch gives
the total updates before starting composition practice. Prior
and Now give strict groups at 3,072 and 6,144 composition
updates. Kept is their intersection within a history.

|Seed|Panel|Switch|AA prior|Now|Kept|AB prior|Now|Kept|BB prior|Now|Kept|BA prior|Now|Kept|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|0|1|0|0|30|0|0|2|0|0|1|0|
|7612|validation|49152|1|0|0|14|28|2|3|4|1|1|0|0|
|7612|fresh|24576|0|0|0|0|38|0|0|2|0|0|0|0|
|7612|fresh|49152|0|0|0|7|16|0|4|1|0|1|0|0|
|7613|validation|24576|2|0|0|46|50|9|9|6|0|1|0|0|
|7613|validation|49152|0|0|0|51|134|13|3|0|0|0|0|0|
|7613|fresh|24576|0|1|0|41|60|9|7|13|1|0|0|0|
|7613|fresh|49152|0|0|0|45|132|16|1|3|0|0|0|0|
|7614|validation|24576|3|4|0|472|562|460|35|39|5|1|4|0|
|7614|validation|49152|0|2|0|1|48|0|0|6|0|0|1|0|
|7614|fresh|24576|3|1|0|468|565|462|29|46|8|1|3|0|
|7614|fresh|49152|0|2|0|1|36|0|1|4|0|0|2|0|

After the earlier switch, 7614 retained 462 AB groups on fresh
tables and 460 on the original validation tables. For 7613 the
later switch gave seven more fresh retained AB groups, but the
sets of nine and sixteen had **no group in common**. No consistent
direction across the three seeds follows from these results.

## Does the reader answer AB when asked for BA?

For 7614 after the earlier switch, between **42 and 54** of
529 wrong BA responses on fresh tables matched the correct
AB answer where the operations required different answers.
Even the upper bound leaves most failures unexplained.
The bounds for less accurate readers can be uninformative.

Familiar and BA give correct original answers including stop,
out of 1,728 and 576. Pair each AB original with BA on the same
table and key. Equal and Different refer to the oracle answers.
Flips count changes to either output token. Both counts pairs
answered correctly. Reverse min and Max bound the number of
wrong BA responses equal to the correct AB answer in Different.

|Seed|Panel|Switch|Familiar|BA|AB errors ≤|Equal|Flips|Both|Different|Flips|Both|Reverse min|Max|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|874|44|546|51|47|2|525|472|33|0|492|
|7612|validation|49152|771|55|548|51|45|3|525|472|20|0|505|
|7612|fresh|24576|923|25|538|68|63|1|508|461|13|0|495|
|7612|fresh|49152|773|31|560|68|61|1|508|445|6|0|502|
|7613|validation|24576|984|53|526|51|41|3|525|465|28|0|497|
|7613|validation|49152|1227|11|442|51|47|3|525|497|4|0|470|
|7613|fresh|24576|1006|69|516|68|54|9|508|432|37|0|471|
|7613|fresh|49152|1203|16|444|68|63|1|508|475|8|0|477|
|7614|validation|24576|1719|40|9|51|44|7|525|479|32|37|55|
|7614|validation|49152|991|44|528|51|25|19|525|233|10|0|515|
|7614|fresh|24576|1722|47|6|68|58|10|508|460|36|42|54|
|7614|fresh|49152|966|59|540|68|34|20|508|221|7|0|501|

When AB is correct, a response that stays the same despite
different correct answers is exactly such an error. The count
can differ from Different minus Flips by at most the number
of AB mistakes. Two upper bounds on those mistakes are the
total familiar errors and the number of non-strict AB groups.
Use the smaller one. Clip the interval to zero, the total BA
errors and the number of different-answer pairs that failed.
The [tests](../../../../../sss_tests/test_reader_substep_switch_programs.py)
check the interval against all 729 combinations of paired responses
to three different-answer requests with three possible outputs.

A match measures a particular answer, without establishing the
internal computation. A wrong stop also prevents an exact match.
If all familiar originals and reorders are correct, all 576 AB
groups must pass and the BB count must equal the BA original
count. In that case the number of strict AA groups measures the
overlap of correct BA answers under the two required key choices.

## Which groups stayed correct in both histories?

Shared, Early only, Late only and Neither partition the same
576 groups by whether each schedule retained them. Wins, ties
and losses compare later minus earlier retained counts **within
each table**, across 48 tables. Tables recur across programs
and seeds. These are paired counts without an independence
assumption. The primary longer retention windows in the
[protocol](../../SUBSTEPS-FIELD-SWITCH.md) are unchanged.

|Seed|Panel|Program|Shared|Early only|Late only|Neither|Late minus early|Wins|Ties|Losses|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|AA|0|0|0|576|0|0|48|0|
|7612|validation|AB|0|0|2|574|2|2|46|0|
|7612|validation|BB|0|0|1|575|1|1|47|0|
|7612|validation|BA|0|0|0|576|0|0|48|0|
|7612|fresh|AA|0|0|0|576|0|0|48|0|
|7612|fresh|AB|0|0|0|576|0|0|48|0|
|7612|fresh|BB|0|0|0|576|0|0|48|0|
|7612|fresh|BA|0|0|0|576|0|0|48|0|
|7613|validation|AA|0|0|0|576|0|0|48|0|
|7613|validation|AB|1|8|12|555|4|8|34|6|
|7613|validation|BB|0|0|0|576|0|0|48|0|
|7613|validation|BA|0|0|0|576|0|0|48|0|
|7613|fresh|AA|0|0|0|576|0|0|48|0|
|7613|fresh|AB|0|9|16|551|7|11|31|6|
|7613|fresh|BB|0|1|0|575|-1|0|47|1|
|7613|fresh|BA|0|0|0|576|0|0|48|0|
|7614|validation|AA|0|0|0|576|0|0|48|0|
|7614|validation|AB|0|460|0|116|-460|0|0|48|
|7614|validation|BB|0|5|0|571|-5|0|43|5|
|7614|validation|BA|0|0|0|576|0|0|48|0|
|7614|fresh|AA|0|0|0|576|0|0|48|0|
|7614|fresh|AB|0|462|0|114|-462|0|0|48|
|7614|fresh|BB|0|8|0|568|-8|0|40|8|
|7614|fresh|BA|0|0|0|576|0|0|48|0|

## Audit

Use [training revision and wave receipts](SWITCH-6144.md#reproduce),
the [view generator](../../../../../sss/suites/ascii_school/reader_compose.py)
and the [original evaluation order](../../../../../sss_integration/reader_compose_eval.py).
The [reducer](../../../../../tools/residual/reader_substeps_switch_programs.py)
reads the same strict flags in table, program and key order. It
checks the private recordings against the original run digests,
step files, endpoint receipts and regenerated aggregates. Only
the [counts and hashes](switch-programs-6144.json) are published.

The public replay checks the program totals and adjacent retention
against the pooled counts. It also checks the four-reading histograms
and table differences as in the [paired audit](../../../../../tools/residual/reader_substeps_switch_pairs.py).
Independently reconstructing which programs share a success
requires the authenticated source flags. No new questions or
model calls were used.

```sh
python -BS -m unittest sss_tests.test_reader_substep_switch_programs
python -BS -m tools.residual.reader_substeps_switch_programs 6144
```

To reconstruct the counts, append `--sources` followed by the
two earlier-switch directories in time order, then both later
ones. For the first pair the total updates are 27,648, 30,720,
52,224 and 55,296 respectively. The command writes the aggregate
to standard output. Later reports use their own adjacent pair
and a separate file.
