# What if we ask for the fields the other lesson taught?

[Long rehearsal](SUBSTEPS-REHEARSE.md) always measures the same
external two-call task. Ask B for the next key, then ask A for the
value at that key. Target rehearses exactly those two fields. Swap
rehearses B's value and A's key. A low score on the first pair does
not tell us how well the second pair works.

This is a retrospective diagnostic. The question arose after seeing
the first two waves of rehearsal. It leaves the original hypotheses,
scores and decision rules unchanged.

## B still comes first

In this [particular generator](../../../sss/suites/ascii_school/reader_compose.py),
each row's payload is the next key plus 14. For example, a correct
value of 17 encodes key 3. The separate destination identifier is
not a substitute. A caller can subtract 14 from B's value before
asking A and add 14 to A's key to deliver a value. **Every field must
be generated in its own range and followed by a generated stop.**
A conversion cannot fix a wrong key or make an invalid response count.

The two letters below specify the field prompts, always in the order
B then A. K asks for a key and V asks for a value. The calls use the
whole vocabulary. No restriction to the 12 valid symbols is applied.

| Pair | B supplies | A supplies | Original BA evidence |
| --- | --- | --- | --- |
| KV | Key | Value | Measured in the original two calls |
| VV | Value | Value | Measured by the translated-value caller |
| VK | Value | Key | Range computed from the two call totals |
| KK | Key | Key | Range computed from the two call totals |

## How many starts could both calls get right?

For each table, the 12 starts visit every correct second key exactly
once because B is a permutation. This makes the second-call total
under a perfect handoff equal to the original A census. It does not
mean the model provided those keys.

Suppose B returned 80 correct stopped values and A returned 60 correct
stopped keys on the same 96 originals. At least 44 successes must
overlap because 80 + 60 exceeds 96 by 44. At most 60 can overlap.
In general the lower bound is `max(0, first + second - 96)` and the
upper bound is `min(first, second)`. Both are attainable given just
these totals. Do not assume independent errors or multiply rates.
These bounds cover both correct stops and answers on originals.
They cannot certify six-view groups or identify which starts worked.

The [audit](../../../tools/residual/reader_recode_limits.py) checks both
permutations and the KV and VV overlap constraints before drawing
bounds. No checkpoint, per-question response or new model call is
needed. The full [rehearsal summaries](SUBSTEPS-REHEARSE-TIMELINE.md)
remain the reference.

* `recode-limits.csv` gives 432 rows, one per reader, history, panel
  and reading. Each field total is the number correct with stop. The
  remaining starts separate symbols outside the requested range, wrong
  symbols inside it, and correct symbols without a stop.
* `recode-crossover.csv` gives 144 matched contrasts. Target's
  advantage is KV minus VK. Swap's is VK minus KV. The interaction
  adds those signed advantages. A positive sum can hide a loss on
  one side. `forced` requires a strictly positive lower bound for each
  advantage. `possible` requires two positive upper bounds. A possible
  but unforced crossing remains unresolved by the totals.

A crossing would be evidence of prompt specialization in a system
with an external caller. It would leave autonomous BA composition
open. This numerical equivalence need not hold in another task.

## Local reproduction

The [tests](../../../sss_tests/test_reader_recode_limits.py) include
exhaustive small sets, contradictory counts and a positive interaction
without a crossing. With the three verified rehearsal reports, run

```sh
python3 -BS -m unittest sss_tests.test_reader_recode_limits
python3 -BS -m tools.residual.reader_recode_limits
```

The second command compares the two CSVs byte for byte. Use
`--write` once for initial generation.
