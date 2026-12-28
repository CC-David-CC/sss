# More correct row rankings can coincide with fewer answers

At [36,864 updates](BA36864-8.md), all six readers trained with the
correct row targets gave more answers with **both rows ranked
correctly and the answer correct** than their matched controls with
shifted targets. Only two gave more correct answers overall. This
comparison uses familiar instructions on validation tables.

The six differences sum to **951 more** originals with both rankings
correct. The difference breaks down into 115 more with a correct
stopped answer and 836 more without one. At the same time there
were 204 fewer correct answers outside the two correct rankings.
The net difference in answers was therefore **115 − 204 = −89**.
The aggregate counts cannot tell which individual requests changed
categories across models.

## Same instructions, different training targets

[Both and Shift](../COMPOSITION-CREDIT.md#gradient-interventions)
share the true auxiliary trace targets, answer objective, optimizer
settings, initial weights and examples within a seed and architecture.
Both rewards native attention on the two required rows. Shift moves
the pair of targets to the next example in the batch, retaining
accidental matches. The ranks use blocks four and six on the original
question. The answer at block eight must include a correct stop.

All entries below are **Both minus Shift** out of 1,728 per comparison.
Located requires both correct rankings. Joint requires located and a
correct answer. Elsewhere counts correct answers with one or both ranks
wrong. Key requires correct answers before and after a change of key.
Order requires correct answers before and after reordering the records.

|Seed|Reader|Located|Joint|Located but wrong|Elsewhere|Total exact|Key|Order|
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|7612|Packet|113|11|102|-13|-2|-7|81|
|7612|Sequence|143|20|123|-5|15|4|-31|
|7613|Packet|287|40|247|-32|8|3|18|
|7613|Sequence|126|7|119|-57|-50|-15|-165|
|7614|Packet|138|17|121|-34|-17|-4|-74|
|7614|Sequence|144|20|124|-63|-43|4|-120|

Only 7613 Packet improved on total exact, key pairs and reordered
pairs together. The [learned single-read control](BA-ACCESS.md) passed
only for 7613 and 7614 Packet. Both are included along with the four
failures. All solver, blind, shifted-table and constant checks passed.
Neither ranking nor these differences demonstrate use of a specific
intermediate value. That requires [interventions](../BA-BRIDGE.md).

## Did the pattern depend on the control?

The table sums the six paired differences per row. Trace trains the
auxiliary head without targeting native reads. Answer uses only
the answer and stop. The repeated examples and seeds across contrasts
preclude treating the sums as independent replications. Denominators
per reader are 2,304 familiar practice, 768 BA on practice tables,
1,728 familiar validation and 576 BA validation. No BA request
participated in training.

|Tables|Program|Control|Located|Joint|Located but wrong|Elsewhere|Total exact|Key|Order|Strict|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Practice|Familiar|Shift|3145|1717|1428|47|1764|1745|-253|30|
|Practice|Familiar|Trace|3099|1710|1389|1238|2948|2931|-173|55|
|Practice|Familiar|Answer|3160|1730|1430|1789|3519|3199|-325|55|
|Practice|BA|Shift|-8|0|-8|-65|-65|-4|-107|0|
|Practice|BA|Trace|-13|-3|-10|-63|-66|-10|-90|-1|
|Practice|BA|Answer|4|0|4|-82|-82|-6|-142|0|
|Validation|Familiar|Shift|951|115|836|-204|-89|-15|-291|0|
|Validation|Familiar|Trace|922|104|818|-250|-146|-52|-322|0|
|Validation|Familiar|Answer|962|115|847|-256|-141|-47|-466|0|
|Validation|BA|Shift|-9|-1|-8|-45|-46|-8|-74|0|
|Validation|BA|Trace|-2|0|-2|-20|-20|0|-60|0|
|Validation|BA|Answer|7|0|7|-40|-40|-6|-112|0|

On familiar practice, Both gained correct answers and lost correct
reordered pairs in the totals against each control. The validation
answer totals went the other way. No reader passed even one strict
validation group. The BA comparisons also lack the consistent
increase in correct original rankings.

## Which successes survived both edits?

The two correct-pair counts share the exact originals. Their
intersection gives the number of originals that also passed both
edits. We use [bounds](../../../../tools/residual/reader_substeps_lag_panels.py)
that also respect the other three edits and the strict count.
If the intersection lies between L and H, J originals were joint
successes and E originals were exact, the number of joint successes
also passing both edits lies between max(0, J + L − E) and min(J, H).
No ranking is required on the edited requests. Subtract opposite
endpoints to bound the difference across arms.

For familiar validation a gain is possible, but the bounds include
a tie in all six comparisons with Shift. For BA
validation the upper difference is zero in all six. The
[72 paired contrasts](ba36864-location-edits.csv) include all
bounds, raw totals, gate flags and differences.

This is a secondary analysis prompted by the 36,864 results. Apply
the same calculation at 49,152 once all 24 runs are verified, keeping
the original [retention tests](../BA-LONG.md#what-counts) primary.
The analysis uses existing aggregates only and adds no training time.

## Reproduce

Build the three complete inputs using the
[block instructions](BA36864-8.md#cost-and-audit). The
[scorer](../../../../tools/residual/reader_ba_location_edits.py) checks
the chain and all arms. The [tests](../../../../sss_tests/test_reader_ba_location_edits.py)
include every pattern of two requests for the rankings, answer and
five edit successes.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m unittest sss_tests.test_reader_ba_location_edits
python -BS -m tools.residual.reader_ba_location_edits \
    "$OUT/ba12288-24.jsonl" "$OUT/ba24576-24.jsonl" "$OUT/ba36864-24.jsonl" \
    | cmp - "$D/ba36864-location-edits.csv"
```
