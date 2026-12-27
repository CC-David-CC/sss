# Would a reader follow all 676 ordered letter pairs?

**Proposed follow-up only.** No new training or results. This proposal leaves the [registered two- and four-operation work](PLAN.md), its training budget and its held-out panels unchanged. It treats the letters as 26 instructions. Expanding the twelve keys is a separate experiment.

AA, AB, BA and BB already expose three distinct skills. Can the reader apply a known pair to a new table? Can a caller execute a sequence it has seen only in reverse? Can it combine two instructions that have never appeared together? Measure each skill independently before asking the caller to run a longer program.

## How to use the existing 30M readers

Give each episode thirteen independent tables, two relations per table and the same twelve keys. A and B refer to the first table. C and D refer to the second, continuing through Y and Z. Each call asks one original reader question on one table. The controller must choose the table, relation, key source and whether to request a key or the answer. Only a reader can emit an answer. Each reader sees only its selected table and its single question. The controller sees the whole program and the same register and status inputs as before. Keep the reader frozen. Verify each primitive and supplied sequence before attributing any failure to the caller.

Use the same controller interface for both 26-operation arms. An explicit table choice now needs thirteen outputs. Report the additional parameters. Include a new four-letter reference run through that interface so the change of output head is visible. Compare its results with earlier work descriptively where budgets differ.

## A split with a known answer for every count

Fix a ring of letter names before training. Keep A then B first. Shuffle the remaining twelve letter pairs as intact blocks using a separate recorded seed. Reverse the letters in six of those shuffled blocks. Keep that ring fixed across the three training histories. Record its exact order and digest in the future manifest. Do not expose the ring or relative offsets to the controller.

For letters at ring positions i then j, use the offset (j − i) modulo 26. The wide practice set uses offsets **0 through 9, 22, 23 and 24**. Score all 676 ordered pairs on new tables. Each practiced offset gives each letter one appearance in each position. Each letter therefore has 13 practiced successors and 13 practiced predecessors. AB is practiced and BA is withheld. Give the same letter embeddings and the same table assignment to every arm. A second predeclared ring can test dependence on this particular split.

| Pair class | Offsets | Pairs |
|---|---|---:|
| Practiced, same letter | 0 | 26 |
| Practiced, reverse practiced too | 2, 3, 4, 22, 23, 24 | 156 |
| Practiced, reverse withheld | 1, 5, 6, 7, 8, 9 | 156 |
| Withheld, reverse practiced | 17, 18, 19, 20, 21, 25 | 156 |
| Withheld in both directions | 10 through 16 | 182 |
| Total | 26 offsets | 676 |

Of the 338 withheld pairs, 13 use one table and 325 cross tables. Keep these denominators separate. A distinct alphabet permutation should also break the association between table membership and successor choice to measure the effect of the ring design.

## Match the budget before comparing breadth

A proposed screen uses 97,344 requests per arm, eight per update. Each budget divides evenly into four readings at 3,042, 6,084, 9,126 and 12,168 updates. Add step zero. Shuffle complete blocks and rotate the starting key independently of successor class. Use disjoint practice, development and sealed confirmation graphs. Keep pair membership fixed across training seeds so that variation between runs remains interpretable.

| Instructions | Practiced successors per letter | Practiced pairs | Requests per practiced pair | Requests per pair and key |
|---|---:|---:|---:|---:|
| 4 | 2 | 8 | 12,168 | 1,014 |
| 26 | 2 | 52 | 1,872 | 156 |
| 26 | 13 | 338 | 288 | 24 |

The narrow sets use the identical letter and the next letter on the ring. Use the ring ABCD for the four-letter reference. This new reference gives each pair equal exposure, while the registered E3 schedule gives repeated letters twice the frequency. This makes the 52-pair practice set a subset of the 338. Compare both 26-letter arms on their **338 common unseen orders**. Score the 286 extra practiced pairs separately. Keep the 26 repeated pairs visible. Breadth, exposures per pair and the fraction of table changes all vary here. This comparison measures the whole schedule at a fixed request budget.

## What would be evidence?

- For every cell in a 26 × 26 matrix, report correct symbol and stop, both correct calls, unchanged-instruction success across starting-key and row-order edits, and full six-view success. Record whether an edit moved a question into another family. A withheld pair stays out of practice, demonstrations, replay and auxiliary targets.
- Intersect the same passing IDs across the last two readings. Show all three seeds, table-paired differences, rejected requests, costs, and the weakest orders as well as the mean. Keep a separate score for the unchanged instruction. Reordering the letters changes the problem.
- Check a supplied loop, a shifted key and a sham path. Many solved practiced pairs with few solved new pairs would show a limit in recombination. Strong unseen orders with weak longer programs would point to depth as the next test. A weak supplied loop would make reader failure a competing explanation.
- Confirm with an untouched panel only after locking the study. Screening all 676 cells on one split cannot by itself establish a general procedure.

## What would the larger screen cost?

Holding the reader size fixed, the [controller](../../../sss_integration/learned/controller.py) grows from 24,648 to **26,243 trainable parameters** if we keep its hidden widths. Twenty-two new 24-dimensional input embeddings cost 528 parameters. Replacing the binary table choice with thirteen logits adds eleven rows of 96 weights and one bias, or 1,067 parameters. This would require separate action fields because the current model reshapes the logits into four binary decisions. In the four-letter comparison record out-of-range table choices as failures.

For **one seed, one panel, one reading and one channel**, twelve table sets, twelve starting keys and all 676 orders would give 97,344 groups. This is an evaluation count. Practice and evaluation have different tables even though the counts here coincide. Six views and up to two calls per view cost at most **1,168,128 frozen-reader calls**, 42.25 times the four-operation panel. An early exit must stay in the denominator.

For a first screen the reader only faces 14,976 distinct queries on that panel. Multiply twelve table sets by thirteen tables, two row orders, two requested fields, two relations and twelve keys. The full two-call replay can repeat that work up to 78 times. Use a new version of the [single-call census](../../../sss_integration/learned/online.py) to record actual symbol and stop pairs, keyed by all six dimensions and pinned to model, prompt, tokenizer and decoder. The caller still makes every decision. Extend the two-table limit in `Census` and the four-letter check in `requests` only in the new version. During evaluation keep the census separate from the policy. Use the census only for discrete calls. A continuous packet needs a live embedding intervention. Verify a preregistered, stratified subset of the same requests online and investigate any mismatch before interpreting the full offline screen. Measure online speed separately. Neither the call ratio nor an estimated runtime counts as a measured speedup.
