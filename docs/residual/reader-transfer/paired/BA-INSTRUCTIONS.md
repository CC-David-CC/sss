# Does changing a familiar instruction change the answer correctly?

## Analysis plan

This exploratory reduction follows the [view census](BA-VIEWS.md).
The 2,304 and 12,288 cohorts and first three 24,576 pairs were
known, as were the next three packet endpoints. Register before
reducing the separate instruction pairs. Start with all 24 histories
at 12,288, then apply the same analysis to the subsequent complete
paired rotations. Include every seed, signal and architecture,
including failed controls. Do not change training, scoring, the
[registered primary endpoints](../BA-LONG.md), masks or eligibility.
Use only existing development aggregates.

The [scorer](../../../../sss_integration/reader_compose_eval.py)
computes each unique request once. Editing one operation is
reversible. For example, AA and AB appear in both directions in
the familiar second-instruction counts. BB to BA occurs there
once and has the reverse BA to BB in the omitted counts. For
both-correct and flip counts, subtract the omitted count from
the familiar count and divide by two to recover the familiar
pairs, counting each once. Verify that the difference is even.
Keep the omitted count itself for the crossing pairs.

| Change | Familiar pair | Pair including BA | Oracle |
|---|---|---|---|
| First instruction | AB and BB | AA and BA | Different |
| Second instruction | AA and AB | BB and BA | Different |
| Alternative path | AB and BB with adjusted key | AA and BA with adjusted key | Same |

Use the [oracle](../../../../sss/suites/ascii_school/reader_compose.py)
to check every reverse edit including key adjustment. For each
row in the table, count 768 pairs on practice tables and 576 on
validation tables in **each** column. A paired answer includes
the generated stop. Separate changed responses from both correct.
Report all blocks and probes. Inspect whether same-program gains
on practice extend to changing the first or second operation on
validation and to the corresponding edits with BA. Use the
alternative path to check correct invariance. Keep nuisance record
order in the [original diagnostic](BA-DIAGNOSTIC.md).

For a relevant edit, compute the change in preference from
the saved logit difference of original minus edited target
before the edit to the same difference after it. Positive means
the change favors the new target. The shift (before minus after)
is the same in reverse, as are state and logit distances.
For these means take half of three times the familiar mean
minus the omitted mean. This reconstruction is approximate
because the source means are rounded. It cannot establish
whether either target won, where the evidence was used, or
whether the same requests passed different contrasts. Count
accuracy directly. Do not reinterpret control failures or make
a significance claim from this analysis.

## Results at 12,288 updates

**Familiar instruction changes already expose a failure.** Even
without any BA call, no reader answered more than seven of 576
validation pairs correctly for either operation change. On the
practice tables the maxima were 13 for the first operation and
15 for the second, each out of 768. Removing the crossing pairs
does not resolve the weak familiar scores at this budget.

Each cell gives **both correct on a familiar pair / both correct on
a pair involving BA**. Both denominators are 576 on validation.
A constant valid answer can give 48 correct alternative pairs on
each side because the maps permute 12 values. It cannot give a
single correct pair on either instruction change.

|Seed|Reader|Teaching|First|Second|Alternative|
|---:|---|---|---:|---:|---:|
|7612|Packet|Answer|1/1|1/1|16/12|
|7612|Sequence|Answer|0/0|0/0|17/18|
|7612|Packet|Trace|4/4|0/1|12/3|
|7612|Sequence|Trace|3/0|5/0|7/13|
|7612|Packet|Both|0/0|0/0|48/48|
|7612|Sequence|Both|0/0|0/0|42/41|
|7612|Packet|Shift|7/4|4/8|6/8|
|7612|Sequence|Shift|0/0|1/0|34/26|
|7613|Packet|Answer|6/5|1/4|17/10|
|7613|Sequence|Answer|0/0|0/0|48/48|
|7613|Packet|Trace|2/0|1/2|29/12|
|7613|Sequence|Trace|3/0|4/0|15/12|
|7613|Packet|Both|3/3|0/0|29/34|
|7613|Sequence|Both|1/4|5/3|13/12|
|7613|Packet|Shift|0/0|0/0|48/48|
|7613|Sequence|Shift|0/0|0/0|46/46|
|7614|Packet|Answer|5/2|7/1|8/10|
|7614|Sequence|Answer|0/1|0/1|5/8|
|7614|Packet|Trace|2/3|1/4|12/9|
|7614|Sequence|Trace|1/0|4/0|6/11|
|7614|Packet|Both|3/1|1/4|9/15|
|7614|Sequence|Both|1/0|1/0|11/6|
|7614|Packet|Shift|3/1|3/1|6/1|
|7614|Sequence|Shift|1/1|0/0|18/22|

The shifted supervision control reached the highest familiar
first-pair count. Ranking supervision by a single count here would
reward a negative control. The solver passes every contrast and
blind and constant controls fail both answer-changing contrasts.
The [separate learned one-step control](BA-ACCESS.md) passed only
for packet seeds 7613 and 7614. Keep the other four failures.

## First six at 24,576

The 7614 sequence reader with both hints rose from one and two
familiar practice pairs to 56 and 56. The new validation counts
were six and four. Those 56 successes need not cover the same
requests. The [original six-view score](BA24576-2.md) shows only
one complete familiar practice group and no validation group.

|Seed and teaching|Reader|Panel|First|Second|Alternative|
|---|---|---|---:|---:|---:|
|7612 Answer|Packet|Practice|12/5|4/2|22/13|
|7612 Answer|Packet|Validation|3/3|1/1|9/11|
|7612 Answer|Sequence|Practice|13/6|4/8|19/16|
|7612 Answer|Sequence|Validation|3/2|2/2|10/10|
|7613 Trace|Packet|Practice|19/6|15/5|24/10|
|7613 Trace|Packet|Validation|7/5|7/1|7/4|
|7613 Trace|Sequence|Practice|21/7|18/6|30/15|
|7613 Trace|Sequence|Validation|3/2|8/0|6/7|
|7614 Both|Packet|Practice|12/10|10/6|21/11|
|7614 Both|Packet|Validation|3/7|6/2|12/5|
|7614 Both|Sequence|Practice|56/2|56/12|81/17|
|7614 Both|Sequence|Validation|6/0|4/2|12/4|

### Following the second instruction through the network

For Trace seed 7613 at 24,576, compare AA with AB and BB with BA
on the same validation tables. The columns show **both correct /
flips** and the mean two-target preference shift in logits for
each set of 576 pairs. Each stage uses its own generated stop.
Shifts use symbol logits only. Values are rounded to three decimals.

|Reader|Block|AA and AB|Shift|BB and BA|Shift|
|---|---:|---:|---:|---:|---:|
|Packet|2|5/356|0.017|3/214|0.008|
|Packet|4|2/486|0.053|1/227|0.017|
|Packet|6|7/507|0.069|1/250|0.012|
|Packet|8|7/507|0.092|1/233|0.013|
|Sequence|2|1/288|0.015|4/348|-0.001|
|Sequence|4|3/364|0.023|0/221|-0.008|
|Sequence|6|5/510|0.074|4/263|-0.005|
|Sequence|8|8/492|0.068|0/218|-0.013|

By block eight both readers changed at least 492 familiar
responses yet solved at most eight contrast pairs. The same
readers flipped on 530 and 483 familiar alternative paths, where
they should have kept the answer fixed. For BB and BA the sequence
reader went from four correct pairs at block six to zero at block
eight. The packet reader preserved the [first trace location](BA24576-2.md)
on 567 BB and BA pairs but solved only one answer pair. Net response
sensitivity fails to establish the intended computation. This
single matched seed cannot rank architectures.

## Reproduce

Rebuild the [12,288 aggregate](BA12288-8.md#cost-and-audit) and
use the [six later runs](BA24576-2.md#cost-and-reproduction).
The [reduction](../../../../tools/residual/reader_ba_instructions.py)
validates both histories, view reversals, pair counts and controls.
The [test](../../../../sss_tests/test_reader_ba_instructions.py)
compares against explicit unordered pairs under all 16 program
success patterns on a table with incorrect stops. Run with
`--all` for both panels at every block and reading. The two
commands emit 5,184 and 576 measurements respectively, excluding
headers. The output includes state and logit distances. Scale
differences limit comparisons across architectures. No raw
responses or new evaluations are needed.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_ba_instructions "$OUT/ba12288-24.jsonl" --all
python -BS -m tools.residual.reader_ba_instructions "$OUT/ba12288-24.jsonl" "$D/ba24576-rotation2.jsonl" --all
python -BS -m unittest sss_tests.test_reader_ba_instructions sss_tests.test_reader_ba_views
```
