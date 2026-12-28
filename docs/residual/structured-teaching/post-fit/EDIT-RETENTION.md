# What changed when the facts moved?

**Most response changes after reordering went from one wrong answer
to another.** With continued teaching, 598 of 678 changes were wrong
on both views. Reordering broke 40 correct responses and repaired 40.
The total number correct stayed at 43, yet only three were correct on
both views. With full tuning, 599 of 701 changes were wrong on both
views. This time 55 correct answers broke and 47 errors were repaired.
Only one response was correct on both views.

This is a secondary analysis of [two completed blocks](FIT9728.md)
for seed 7310. It uses the same 48 validation families at 16 probes,
one every 6,144 updates after 835,584 through 933,888. Each row counts
768 attempts on repeated questions. A response includes the symbol and
stop. The aggregates cannot separate symbol flips from stop flips.

## Changes by edit

`continue` kept teaching and optimizer history. `full_ft` switched at
768 updates to answer-only training of all weights with fresh AdamW
moments. Both use the same practice stream. Key, relation and needed
fact change the correct answer. Order, IDs, an irrelevant fact and an
alternative path preserve it. **Both**, **Original only**, **Edit only**
and **Neither** partition the attempts. **Flips** counts changed responses.
**Wrong** bounds how many flips occurred among the neither-correct pairs.
**Kept** bounds how many pairs were correct on both views at consecutive
probes, starting with the 835,584 parent.

|Arm|Edit|Both|Original only|Edit only|Neither|Flips|Wrong min|Wrong max|Kept min|Kept max|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|continue|key|5|38|72|653|245|130|240|0|2|
|continue|relation|1|42|43|682|299|213|298|0|0|
|continue|needed|0|43|24|701|164|97|164|0|0|
|continue|order|3|40|40|685|678|598|598|0|1|
|continue|ids|24|19|8|717|183|156|156|2|9|
|continue|irrelevant|28|15|8|717|189|166|166|4|16|
|continue|alternative|27|16|25|700|372|331|331|3|14|
|full_ft|key|4|52|88|624|279|135|275|0|1|
|full_ft|relation|4|52|56|656|182|74|178|0|0|
|full_ft|needed|3|53|46|666|218|116|215|0|0|
|full_ft|order|1|55|47|665|701|599|599|0|0|
|full_ft|ids|38|18|14|698|236|204|204|0|19|
|full_ft|irrelevant|41|15|14|698|153|124|124|7|23|
|full_ft|alternative|39|17|29|683|309|263|263|2|20|

For the changed key, continued teaching flipped 245 responses. Just
five flips supplied both correct answers. At most two such pairs could
also have been correct one probe earlier. For full tuning the counts
were 279 flips, four both correct and at most one consecutive success.
Neither reader could have kept a correct pair across adjacent probes
for a changed relation or needed fact. These bounds do not identify
the individual families or establish transfer to unseen data.

## What the aggregates determine

For an unchanged target, a flip is necessary when exactly one response
is correct and impossible when both are correct. Subtract the two
one-sided counts from flips to get the exact wrong-to-wrong count.
For a changed target, subtract both-correct pairs from flips first.
The remainder can include at most the sum of the one-sided counts.
The lower bound on wrong-to-wrong flips subtracts that sum and floors
at zero. The upper bound caps the remainder at the neither count.

For two consecutive probes, the union of correct originals has size
`previous + current − retained`. The two sets of both-correct pairs
are subsets of this union. Their minimum overlap is the sum of their
sizes minus the union size, floored at zero and at the count of
retained complete families. Their maximum overlap cannot exceed either
size or the retained originals. Add these bounds over transitions.
Unequal bounds mean the exact intersection is unknown. The public
reports omit the membership vectors. No independence assumption is
needed.

## Reproduction

The [generator and oracle](../../../../sss/suites/ascii_school/structured_teaching.py)
and [scorer](../../../../sss_integration/structured_probe.py) define the
edits and full responses. The [audit](../../../../tools/residual/structured_edit_retention.py)
verifies the chain ending at [this pair](pair933888.json) before using
the counts. The [tests](../../../../sss_tests/test_structured_edit_retention.py)
enumerate every three-pair outcome with four possible responses, every
four-family membership example over two probes and all 14 rows above.
The [registered schedule](BLOCKS.md#through-10752-epochs) and complete
family criterion are unchanged.

```sh
python -BS -m tools.residual.structured_edit_retention 933888
python -BS -m unittest sss_tests.test_structured_edit_retention
```
