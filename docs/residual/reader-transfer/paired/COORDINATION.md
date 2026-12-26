# Consistency from grouping related requests

**The grouping test passed on Repeat. Learned priority failed.**
At 384 reruns, coordinating all eight views of a decision solved
49 of 96 complete families, versus 12 for independent decisions
and 5 for deliberately mixed groups. A rule using just the request
also solved 49. Its 1,293 correct answers were two behind the learned
rule, with a paired interval for the difference of [−21, 25].

[Design, oracle, execution and reproduction](../COORDINATION.md) ·
[Four frozen readers](coordination1.json) ·
[Generator at 38a27aa](../../../../sss/suites/ascii_school/reader_coordination.py) ·
[Runner at 38a27aa](../../../../sss_integration/reader_coordination.py) ·
[Audit at cf95970](../../../../tools/residual/reader_coordination.py) ·
[Result checks](../../../../sss_tests/test_reader_coordination_audit.py)

## What changed on Repeat?

The scheduler saw both tables and all first responses before selecting
one of four slots per decision. A slot names a table and edit type.
An entire family requires 16 correct responses through stop, including
both codebooks and orders. The last column counts the 192 paired
decisions that chose different slots when table order changed.

| Policy | Answers /1,536 | Families /96 | Relation reruns /384 | Changed decisions |
|---|---:|---:|---:|---:|
| Local | 1,287 | 12 | 384 | 51 |
| Average across order | 1,288 | 21 | 384 | 0 |
| Bundle | 1,295 | 49 | 384 | 0 |
| False groups | 1,289 | 5 | 384 | 192 |
| Request, relation first or random table | 1,293 | 49 | 384 | 0 |
| Opposite table | 1,274 | 48 | 384 | 0 |
| Wrong second address | 1,033 | 1 | 384 | 0 |
| Key first | 1,033 | 1 | 0 | 0 |
| Independent random | 1,159 | 2 | 183 | 143 |
| Hindsight per bundle | 1,327 | 49 | 384 | 0 |
| Hindsight per decision | 1,357 | 53 | 350 | 18 |

Bundle retained 11 Local families, gained 38 and lost one. It added
**37 [31, 42]** families over Local and **44 [40, 47]** over False.
Answer differences were +8 [−6, 24] and +6 [−12, 22]. Local used two
distinct slots on 45 of 48 table pairs. Bundle used one on all 48.
The type mix stayed fixed. Concentrating corrections on the same table
can complete families without a clear increase in individual accuracy.

Against Request, Bundle retained 22 families, gained 27 and lost 27.
It gained 144 answers and lost 142. Random table had the same totals
and contrasts. Bundle gained 21 [−10, 51] answers over Opposite
and 262 [235, 287] over Wrong. Hindsight with the same grouping had
34 answers of headroom over Request. Correct second addresses mattered.
Evidence that the learned score chose the better table was insufficient.
Intervals resample 48 whole table pairs with the fitted policy fixed.
Hindsight maximizes answer count only.

## Edits and failures

Cells give both correct / changed response. Key and relation each
have 384 pairs. Payload recoding and order each have 768. An order
change should preserve the answer. Margin is mean true-answer logit
minus strongest alternative.

| Policy | Key | Relation | Payload | Order | Margin |
|---|---:|---:|---:|---:|---:|
| Local | 384/384 | 183/292 | 563/736 | 609/73 | 13.03 |
| Bundle | 384/384 | 222/287 | 608/755 | 641/18 | 13.07 |
| False | 384/384 | 224/283 | 605/755 | 521/247 | 12.86 |
| Request | 384/384 | 219/263 | 607/755 | 639/23 | 13.10 |
| Wrong | 384/384 | 54/172 | 433/743 | 503/39 | 7.18 |

Practice shows first, second and fitted local selection correct out
of 768. Development shows answers and complete families. Ordinary
generation and full recomputation agreed. Scan solved all 96 families
on each reader and every negative control solved zero. Selective
execution reproduced the chosen counterfactuals with zero deviation.

| Reader | Practice | Ordinary | Single | Dual | Bundle | Request | Total CPU run, s |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 81/74/86 | 116/0 | 128/0 | 119/0 | 131/0 | 119/0 | 1,208 |
| Route | 763/765/765 | 1,533/93 | 1,524/85 | 1,533/93 | 1,532/92 | 1,528/88 | 1,257 |
| Repeat | 527/768/657 | 1,536/96 | 1,033/1 | 1,536/96 | 1,295/49 | 1,293/49 | 1,241 |
| New | 50/50/50 | 128/0 | 128/0 | 128/0 | 128/0 | 128/0 | 1,209 |

Baseline and New failed free generation. Route had only four answers
of possible bundled improvement over Request. Only Repeat passed
the grouping test. No reader passed the learned test.

Repeat used 74.60 s locating, 149.42 s for first responses, 0.0124 s
allocating and 38.10 s for selected reruns. Fit took 194.38 s and
counterfactual analysis took 589.36 s. Total elapsed includes checks
and input construction. Two CPU threads per reader ran concurrently.
This tests an external batch schedule on new development tables.
It does not establish internal learned coordination, online allocation
or generalization across training seeds.
