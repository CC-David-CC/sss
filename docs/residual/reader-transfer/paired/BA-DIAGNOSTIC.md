# Where the two-read computation fails

**On withheld BA, no reader located both rows by native attention
on more than 7 of 576 originals at update 2,304.** On at most one
request per reader, both native locations and the final answer
including stop were correct together. Every model produced stop on
all 576 originals. Correct termination does not explain the gap.

This descriptive analysis uses the [frozen 24 runs](ORDERED.md)
and [30 one-step controls](ADDRESS-RESULTS.md). The [672-row
table](ba2304.csv) contains all seven readings for every architecture,
seed, teaching objective and stratum. The [generator and oracle](../../../../sss/suites/ascii_school/reader_compose.py),
[measurement code](../../../../sss_integration/reader_compose_eval.py),
[diagnostic](../../../../tools/residual/reader_ba_diagnostic.py) and
[tests](../../../../sss_tests/test_reader_ba_diagnostic.py) separate
reported observations from the [planned offline intervention](../BA-BRIDGE.md).
This analysis does not change the [long schedules](../BA-LONG.md),
original groups or gates.

## How to read the locations

The first target is the row selected by the initial key and operation.
Its payload supplies the intermediate key for the second target.
Native counts the top row by mean attention at blocks four and six.
For the sequential model this sums token attention within each record.
Trace counts the auxiliary head's highest scoring row at those same
blocks. It predicts row membership, key match and relation match
during teaching. Only its top location is scored here. No model
emits a separate intermediate symbol in these runs.

Each location column lists **first / second / both / both with
exact output**. The first two are marginal counts. The third and
fourth require success on the same request. Exact requires a free
answer and a generated stop. Edit columns give **both answers correct
/ output flips**, comparing an original with a changed starting key
or a permutation of the records. The former requires change, the
latter invariance. Numbers are counts, not fractions. The endpoint
denominator is 576 in each column.

| Seed | Objective | Reader | Native | Trace | Exact | Key | Row order |
|---:|---|---|---|---|---:|---|---|
|7612|Answer|Packet|21/27/0/0|25/23/0/0|48|0/0|48/0|
|7612|Answer|Sequence|16/40/1/1|25/24/0/0|48|0/0|48/0|
|7612|Trace|Packet|375/0/0/0|378/40/21/2|48|0/0|48/0|
|7612|Trace|Sequence|28/30/1/0|0/43/0/0|48|0/0|48/0|
|7612|Both|Packet|29/53/6/0|239/53/21/2|48|0/0|48/0|
|7612|Both|Sequence|0/54/0/0|0/23/0/0|48|0/0|48/0|
|7612|Shift|Packet|9/34/0/0|379/36/25/2|48|0/0|48/0|
|7612|Shift|Sequence|20/49/2/0|47/1/0/0|48|0/0|48/0|
|7613|Answer|Packet|19/29/0/0|26/26/0/0|48|0/0|48/0|
|7613|Answer|Sequence|11/27/0/0|23/26/0/0|48|0/0|48/0|
|7613|Trace|Packet|51/44/3/0|559/9/7/0|48|0/0|48/0|
|7613|Trace|Sequence|0/35/0/0|21/49/3/0|46|0/10|44/83|
|7613|Both|Packet|477/0/0/0|45/0/0/0|48|0/0|48/0|
|7613|Both|Sequence|48/25/0/0|48/0/0/0|48|0/0|48/0|
|7613|Shift|Packet|1/11/0/0|528/0/0/0|48|0/0|48/0|
|7613|Shift|Sequence|19/23/0/0|33/12/0/0|48|0/0|48/0|
|7614|Answer|Packet|27/23/0/0|28/21/0/0|48|0/0|48/0|
|7614|Answer|Sequence|26/22/0/0|19/26/0/0|48|0/0|48/0|
|7614|Trace|Packet|41/42/7/1|554/0/0/0|40|2/300|31/127|
|7614|Trace|Sequence|40/6/0/0|0/45/0/0|48|0/0|48/0|
|7614|Both|Packet|568/0/0/0|551/8/7/0|48|0/0|48/0|
|7614|Both|Sequence|2/53/0/0|0/49/0/0|48|0/0|48/0|
|7614|Shift|Packet|0/50/0/0|576/0/0/0|46|1/116|42/51|
|7614|Shift|Sequence|48/0/0/0|0/47/0/0|48|0/0|48/0|

The 7614 Trace packet reader's first trace count is 554 at block
four. The original report's 565 was at block eight. For this same
reader, swapping AB and BA when answers had to differ gave zero
both-correct and 158 flips in 525 comparisons. When answers had
to agree it gave seven both-correct and 15 flips in 51. That
operation swap is distinct from rearranging the records.

## Familiar acquisition remains a problem

For the Both objective on 1,728 familiar validation originals,
all three packet readers found nearly every first row. None found
the second row on even a tenth of requests. On seed 7614, only seven
of 163 native joint hits led to an exact answer. The [fold
audit](BA-VIEWS.md) explains why the two within-program edits matter.

| Seed | Reader | Native | Trace | Exact | Key | Row order |
|---:|---|---|---|---:|---|---|
|7612|Packet|1728/158/158/12|1728/157/157/13|144|0/0|144/0|
|7612|Sequence|1728/150/150/13|1728/157/157/13|144|0/0|144/0|
|7613|Packet|1720/155/154/11|1728/157/157/9|144|0/0|144/0|
|7613|Sequence|143/141/16/0|146/145/19/0|144|0/0|144/0|
|7614|Packet|1728/163/163/7|1728/157/157/11|142|5/672|133/81|
|7614|Sequence|898/145/80/7|900/147/71/5|144|0/0|144/0|

## Controls and limits

The solver completed all groups and the blind, constant and shifted
table controls each completed zero at the endpoint in all four
strata. Software controls passed. Every BA arm failed strict
retention. The learned positive is the separate one-operation
reader with native row teaching, matched on seed and architecture.
It must retain at least 90% of 1,152 complete validation groups
at 1,728 and 2,304. The 30-run audit verifies its shifted controls.

| Seed | Packet retained | Sequence retained | Shifted packet / sequence |
|---:|---:|---:|---:|
|7612|0 fail|0 fail|0 / 0|
|7613|1,088 pass|0 fail|0 / 0|
|7614|1,102 pass|0 fail|0 / 0|

**The all-seed learned-positive requirement failed for both
architectures.** These controls share no checkpoint with the BA
runs. They cannot establish that a particular two-read checkpoint
knows how to use an intermediate value. Shift moves native location
targets while retaining correct trace supervision. A good first
trace on Shift alone is no evidence for a useful route.

For each source, first-only and second-only counts subtract the
joint hits from the marginals. Neither is the remaining count.
The scorer stored exact answers for both hits, first-only hits
and all first misses. The last category combines second-only
with neither. Exact answers in those two subgroups are **unknown**
separately. The overlap of native and trace hits, correctness of
an intermediate symbol, intersection of successful key and order
pairs and item-level overlap between architectures are also
**unknown**. The CSV uses `unknown` for unrecorded fields even
when the marginals constrain them. Aggregate associations do not
establish a causal pathway.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_ba_diagnostic "$D/ba2304.csv" --check
python -BS -m unittest sss_tests.test_reader_ba_diagnostic
```

To analyze a later block, use a new output path without `--check`,
then pass the audited block files in chronological order. Only
the final supplied block is rendered. The one-step columns remain
the original 2,304 reference. Each CSV row is one model, step,
split and program stratum. Symbols counts distinct generated
answers over all six views. Margin averages over originals.
