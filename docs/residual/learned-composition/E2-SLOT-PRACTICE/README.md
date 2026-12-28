# Does teaching the controller where to look help it follow an unseen order?

**Three independently trained readers · 30,451,712 frozen parameters each · 24,648 trainable controller parameters**

**David asked whether the controller could learn which instruction to read.** With action labels alone, all three controllers retained **0 of 576** strict B-then-A groups on both development panels. Adding temporary feedback on the position to read raised that to **571, 576 and 576** on fresh tables, and **572, 576 and 576** on validation. Each controller also retained at least 1,710 of 1,728 familiar groups on both panels.

The [live verification](https://github.com/CC-David-CC/sss/blob/e339851130ae1d65359c4bbb6e7470522888416a/docs/residual/learned-composition/E2-SLOT-LIVE/README.md) used 691,200 actual reader calls including controls and took 3,216.68 evaluation seconds. Here we use the same readers’ recorded responses to compare how the two sets of controllers learned. The action and response histories of the position-trained controllers matched live execution at both final readings for each seed and panel.

B then A (BA) means follow B from the starting key, take the key it returns and ask A for the final value. Every controller practiced AA, AB and BB. We held BA out of training. It had to choose the operation, the key source and when to finish. Only the reader could supply a symbol. Both controllers learned from supervised action labels on the steps they reached. The second also received feedback on which instruction position to attend to during training. That feedback faded to zero. Neither controller received a pointer at evaluation.

[Registered question and schedule](../E2-SLOT-LEARNING.md) · [Action-only history](../E2-POLICIES/README.md) · [Reader fingerprints](../parents.json) · [Exact runs](../slot-pairs.json)

![Strict BA groups by seed and save. The table below gives each observation.](learning.svg)

## Same questions passed at both readings

At 9,216 and 12,288 updates, a group needed correct actions, emitted keys, final values and stops on the original request and all five edits. “Actions” is the action-only control. “Positions” adds the temporary position loss. Each difference is in percentage points with a descriptive 95% interval. The retained count is the intersection of groups, so equal endpoint totals can still hide losses.

| Seed | Panel | Actions BA /576 | Positions BA /576 | BA change [95%] | Actions familiar /1,728 | Positions familiar /1,728 | Familiar change [95%] |
|---:|---|---:|---:|---:|---:|---:|---:|
| 7612 | validation | 0 | 572 | 99.3 [98.3, 100.0] | 569 | 1710 | 66.0 [65.3, 66.6] |
| 7612 | fresh | 0 | 571 | 99.1 [98.1, 100.0] | 570 | 1711 | 66.0 [65.3, 66.6] |
| 7613 | validation | 0 | 576 | 100.0 [100.0, 100.0] | 576 | 1728 | 66.7 [66.7, 66.7] |
| 7613 | fresh | 0 | 576 | 100.0 [100.0, 100.0] | 576 | 1728 | 66.7 [66.7, 66.7] |
| 7614 | validation | 0 | 576 | 100.0 [100.0, 100.0] | 576 | 1728 | 66.7 [66.7, 66.7] |
| 7614 | fresh | 0 | 576 | 100.0 [100.0, 100.0] | 576 | 1728 | 66.7 [66.7, 66.7] |

Each interval resamples 48 whole tables in pairs 2,000 times within one reader history. The seed for resampling is 20261227. See [the reducer](../../../../sss/suites/ascii_school/learned/statistics.py). The six views, successive readings and two panels do not create more training seeds. “Fresh” names a repeatedly observed development panel. The independent confirmation and blind sets stayed closed.

## What did the controller actually get right?

These counts also require retention. A lucky guess can yield the correct final answer after a wrong call. Paths require every step. The familiar column covers the original AA, AB and BB instructions. Two of those families can cross into BA when one instruction changes. We keep them in the historical denominator while showing both subsets.

| Seed | Panel | Training | BA original endpoint /576 | BA original path /576 | BA six endpoints /576 | BA six paths /576 | Familiar originals, paths /1,728 | Familiar only, six paths /576 | Cross into BA, six paths /1,152 |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 7612 | validation | Actions | 51 | 0 | 3 | 0 | 1724 | 569 | 0 |
| 7612 | validation | Positions | 576 | 576 | 572 | 572 | 1724 | 569 | 1141 |
| 7612 | fresh | Actions | 68 | 0 | 10 | 0 | 1724 | 570 | 0 |
| 7612 | fresh | Positions | 576 | 576 | 571 | 571 | 1724 | 570 | 1141 |
| 7613 | validation | Actions | 51 | 0 | 3 | 0 | 1728 | 576 | 0 |
| 7613 | validation | Positions | 576 | 576 | 576 | 576 | 1728 | 576 | 1152 |
| 7613 | fresh | Actions | 68 | 0 | 11 | 0 | 1728 | 576 | 0 |
| 7613 | fresh | Positions | 576 | 576 | 576 | 576 | 1728 | 576 | 1152 |
| 7614 | validation | Actions | 51 | 0 | 3 | 0 | 1728 | 576 | 0 |
| 7614 | validation | Positions | 576 | 576 | 576 | 576 | 1728 | 576 | 1152 |
| 7614 | fresh | Actions | 68 | 0 | 11 | 0 | 1728 | 576 | 0 |
| 7614 | fresh | Positions | 576 | 576 | 576 | 576 | 1728 | 576 | 1152 |

## When did the order start working?

Strict BA paths at each save, out of 576. The position coefficient starts at 0.25 and falls linearly from 3,072 to 9,216. Every update in the last interval uses action loss alone.

| Seed | Panel | Training | Initial | 3,072 | 6,144 | 9,216 | 12,288 |
|---:|---|---|---:|---:|---:|---:|---:|
| 7612 | validation | Actions | 0 | 0 | 0 | 0 | 0 |
| 7612 | validation | Positions | 0 | 572 | 572 | 572 | 572 |
| 7612 | fresh | Actions | 0 | 0 | 0 | 0 | 0 |
| 7612 | fresh | Positions | 0 | 571 | 571 | 571 | 571 |
| 7613 | validation | Actions | 0 | 0 | 0 | 0 | 0 |
| 7613 | validation | Positions | 0 | 576 | 576 | 576 | 576 |
| 7613 | fresh | Actions | 0 | 0 | 0 | 0 | 0 |
| 7613 | fresh | Positions | 0 | 576 | 576 | 576 | 576 |
| 7614 | validation | Actions | 0 | 0 | 0 | 0 | 0 |
| 7614 | validation | Positions | 0 | 0 | 480 | 576 | 576 |
| 7614 | fresh | Actions | 0 | 0 | 0 | 0 | 0 |
| 7614 | fresh | Positions | 0 | 0 | 480 | 576 | 576 |

<details>
<summary>Gains, losses and time per retained group</summary>

Training seconds per retained group divide the whole arm's training time by that row's retained count. A dash means no retained groups. The same training run contributes to both panels and both families. Adding time across those rows would count the work repeatedly.

| Seed | Panel | Training | Groups | 9,216 | 12,288 | Retained | Gained | Lost | Neither | Seconds / retained |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 7612 | validation | Actions | BA | 0 | 0 | 0 | 0 | 0 | 576 | — |
| 7612 | validation | Actions | familiar | 569 | 569 | 569 | 0 | 0 | 1159 | 0.128 |
| 7612 | validation | Positions | BA | 572 | 572 | 572 | 0 | 0 | 4 | 0.139 |
| 7612 | validation | Positions | familiar | 1710 | 1710 | 1710 | 0 | 0 | 18 | 0.046 |
| 7612 | fresh | Actions | BA | 0 | 0 | 0 | 0 | 0 | 576 | — |
| 7612 | fresh | Actions | familiar | 570 | 570 | 570 | 0 | 0 | 1158 | 0.128 |
| 7612 | fresh | Positions | BA | 571 | 571 | 571 | 0 | 0 | 5 | 0.139 |
| 7612 | fresh | Positions | familiar | 1711 | 1711 | 1711 | 0 | 0 | 17 | 0.046 |
| 7613 | validation | Actions | BA | 0 | 0 | 0 | 0 | 0 | 576 | — |
| 7613 | validation | Actions | familiar | 576 | 576 | 576 | 0 | 0 | 1152 | 0.127 |
| 7613 | validation | Positions | BA | 576 | 576 | 576 | 0 | 0 | 0 | 0.135 |
| 7613 | validation | Positions | familiar | 1728 | 1728 | 1728 | 0 | 0 | 0 | 0.045 |
| 7613 | fresh | Actions | BA | 0 | 0 | 0 | 0 | 0 | 576 | — |
| 7613 | fresh | Actions | familiar | 576 | 576 | 576 | 0 | 0 | 1152 | 0.127 |
| 7613 | fresh | Positions | BA | 576 | 576 | 576 | 0 | 0 | 0 | 0.135 |
| 7613 | fresh | Positions | familiar | 1728 | 1728 | 1728 | 0 | 0 | 0 | 0.045 |
| 7614 | validation | Actions | BA | 0 | 0 | 0 | 0 | 0 | 576 | — |
| 7614 | validation | Actions | familiar | 576 | 576 | 576 | 0 | 0 | 1152 | 0.126 |
| 7614 | validation | Positions | BA | 576 | 576 | 576 | 0 | 0 | 0 | 0.136 |
| 7614 | validation | Positions | familiar | 1728 | 1728 | 1728 | 0 | 0 | 0 | 0.045 |
| 7614 | fresh | Actions | BA | 0 | 0 | 0 | 0 | 0 | 576 | — |
| 7614 | fresh | Actions | familiar | 576 | 576 | 576 | 0 | 0 | 1152 | 0.126 |
| 7614 | fresh | Positions | BA | 576 | 576 | 576 | 0 | 0 | 0 | 0.136 |
| 7614 | fresh | Positions | familiar | 1728 | 1728 | 1728 | 0 | 0 | 0 | 0.045 |

</details>

<details>
<summary>Which instruction did attention favor?</summary>

These are reached decisions from the position-trained arm. Rows combine all views whose actual instruction was BA, including edits from other families. A preference means the intended slot had the higher score. Ties are separate. A correct operation requires the correct table and relation. “Both” requires the correct preference and operation in the same decision. This describes association. The attention score alone cannot establish the cause of a correct answer.

| Seed | Panel | Update | Call | Reached | Preferred | Ties | Correct operation | Both | Mean target mass |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 7612 | validation | 9216 | 1 | 3456 | 3456 | 0 | 3456 | 3456 | 0.9993 |
| 7612 | validation | 9216 | 2 | 3456 | 3456 | 0 | 3456 | 3456 | 1.0000 |
| 7612 | validation | 12288 | 1 | 3456 | 3456 | 0 | 3456 | 3456 | 0.9989 |
| 7612 | validation | 12288 | 2 | 3456 | 3456 | 0 | 3456 | 3456 | 1.0000 |
| 7612 | fresh | 9216 | 1 | 3456 | 3456 | 0 | 3456 | 3456 | 0.9993 |
| 7612 | fresh | 9216 | 2 | 3456 | 3456 | 0 | 3456 | 3456 | 1.0000 |
| 7612 | fresh | 12288 | 1 | 3456 | 3456 | 0 | 3456 | 3456 | 0.9989 |
| 7612 | fresh | 12288 | 2 | 3456 | 3456 | 0 | 3456 | 3456 | 1.0000 |
| 7613 | validation | 9216 | 1 | 3456 | 3456 | 0 | 3456 | 3456 | 0.9995 |
| 7613 | validation | 9216 | 2 | 3456 | 3456 | 0 | 3456 | 3456 | 1.0000 |
| 7613 | validation | 12288 | 1 | 3456 | 3456 | 0 | 3456 | 3456 | 0.9992 |
| 7613 | validation | 12288 | 2 | 3456 | 3456 | 0 | 3456 | 3456 | 1.0000 |
| 7613 | fresh | 9216 | 1 | 3456 | 3456 | 0 | 3456 | 3456 | 0.9995 |
| 7613 | fresh | 9216 | 2 | 3456 | 3456 | 0 | 3456 | 3456 | 1.0000 |
| 7613 | fresh | 12288 | 1 | 3456 | 3456 | 0 | 3456 | 3456 | 0.9992 |
| 7613 | fresh | 12288 | 2 | 3456 | 3456 | 0 | 3456 | 3456 | 1.0000 |
| 7614 | validation | 9216 | 1 | 3456 | 3456 | 0 | 3456 | 3456 | 0.9994 |
| 7614 | validation | 9216 | 2 | 3456 | 3456 | 0 | 3456 | 3456 | 1.0000 |
| 7614 | validation | 12288 | 1 | 3456 | 3456 | 0 | 3456 | 3456 | 0.9992 |
| 7614 | validation | 12288 | 2 | 3456 | 3456 | 0 | 3456 | 3456 | 1.0000 |
| 7614 | fresh | 9216 | 1 | 3456 | 3456 | 0 | 3456 | 3456 | 0.9994 |
| 7614 | fresh | 9216 | 2 | 3456 | 3456 | 0 | 3456 | 3456 | 1.0000 |
| 7614 | fresh | 12288 | 1 | 3456 | 3456 | 0 | 3456 | 3456 | 0.9992 |
| 7614 | fresh | 12288 | 2 | 3456 | 3456 | 0 | 3456 | 3456 | 1.0000 |

**Repeated letters provide a separate check.** AA and BB request the same operation twice. A correct operation alone cannot tell us which position the controller preferred. The last column counts correct operations without a strict preference for the requested position, including ties. The per-seed files separate the two orders and include AB.

| Seed | Panel | Update | Call | AA and BB reached | Preferred | Ties | Correct operation | Both | Correct without preference |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 7612 | validation | 9216 | 1 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7612 | validation | 9216 | 2 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7612 | validation | 12288 | 1 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7612 | validation | 12288 | 2 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7612 | fresh | 9216 | 1 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7612 | fresh | 9216 | 2 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7612 | fresh | 12288 | 1 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7612 | fresh | 12288 | 2 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7613 | validation | 9216 | 1 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7613 | validation | 9216 | 2 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7613 | validation | 12288 | 1 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7613 | validation | 12288 | 2 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7613 | fresh | 9216 | 1 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7613 | fresh | 9216 | 2 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7613 | fresh | 12288 | 1 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7613 | fresh | 12288 | 2 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7614 | validation | 9216 | 1 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7614 | validation | 9216 | 2 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7614 | validation | 12288 | 1 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7614 | validation | 12288 | 2 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7614 | fresh | 9216 | 1 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7614 | fresh | 9216 | 2 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7614 | fresh | 12288 | 1 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |
| 7614 | fresh | 12288 | 2 | 6912 | 6912 | 0 | 6912 | 6912 | 0 |

The action-only receipts predate position logging. The absence of a measurement there means unknown.

</details>

## What it cost

218.38 training seconds for the three action-only runs and 235.52 for the three position runs. Controller training used one CPU thread and looked up the frozen reader's actual outputs in a verified census. The runs occurred at different times. These timings describe resource use and cannot establish a speed ranking. Lookups are excluded from the count of online model executions.

| Seed | Training | Requests | Training lookups | Evaluation lookups | Train seconds | Eval seconds | Child seconds |
|---:|---|---:|---:|---:|---:|---:|---:|
| 7612 | Actions | 98304 | 196478 | 368640 | 72.91 | 11.99 | 84.98 |
| 7612 | Positions | 98304 | 196468 | 368640 | 79.39 | 12.28 | 91.77 |
| 7613 | Actions | 98304 | 196363 | 368640 | 73.18 | 12.04 | 85.31 |
| 7613 | Positions | 98304 | 196367 | 368640 | 77.77 | 12.28 | 90.15 |
| 7614 | Actions | 98304 | 196548 | 432960 | 72.30 | 12.35 | 84.74 |
| 7614 | Positions | 98304 | 196537 | 432960 | 78.36 | 12.72 | 91.18 |

Child seconds are the accumulated durations reported by the training processes. The wall clock includes time outside the measured training and evaluation intervals. Scoring cost includes the practice panel. Different policies can stop after different numbers of calls. Online reader controls, initial reader training and queue delays are separate. This comparison uses no GPU time for controller fitting.

## What the result supports

The pace varied. At the first reading after training began, 7612 and 7613 already had their final scores. **7614 still had zero complete BA groups.** It reached 480 at 6,144 updates, then 576 at 9,216 and again at 12,288 on each panel. Stopping at 3,072 would have missed that gain.

The large change in the familiar six-view score needs a qualification. The controllers already performed the familiar programs well on new tables. Every additional retained familiar group in this comparison came from the subset where an edit could ask for BA. On familiar originals and the entirely familiar six-view subset, the two arms retained the same counts. The difference tells us about **following the changed instruction**, even when the original question was familiar.

The [original action audit](../E2-POLICIES/FINDINGS.md) found that the controls chose AB when asked for BA. They still retained 68 correct final values on fresh originals and 51 on validation. Those counts match the [number of tables and keys where AB and BA give the same value](../E1-COLLISIONS.md). None of those successes survived a check of the actual path.

At both final readings the position-trained controllers favored the intended instruction in every one of the 331,776 decisions recorded across all six views and both panels, even for AA and BB. This counts repeated decisions. It does not give us 331,776 independent tests.

The strongest evidence for learning the sequence is that the trained caller followed an order absent from practice, even after the last 3,072 updates without position feedback. At both final readings, every original BA answer was correct. Moving the returned key forward by one before the second read reduced those answers to zero. The second read depended on the first.

In seed 7612 the strict totals matched the supplied loop's totals. The residual misses are consistent with errors in the underlying reader. Equal totals by themselves do not identify which requests failed. Seeds 7613 and 7614 passed every six-view group on both panels.

A controller could have learned a rule specific to two positions. It received action and position labels during training, and we kept the readers fixed. This establishes that the small caller can direct two reads on the development tables. To distinguish a length-specific rule from a reusable procedure, test more operations and longer sequences with the reader and register interface held fixed.

## Reproduce the counts

Each file contains digests for the matched program stream, parent and saves, plus metrics, per-table paired differences without identifiers, per-interval loss and lookup counts and instrumented selection summaries. It contains no questions, keys, answers or per-request traces. See [the build and replay steps](REPRODUCE.md).

| Seed and report | Reader fingerprint prefix | Report SHA-256 |
|---:|---|---|
| [7612](scores-7612.json) | 46ba1f985bd2 | 5ac20e77c0e1b16108056ab3d2ed03b72f4a22afdb1685c08d23ec66553d2a91 |
| [7613](scores-7613.json) | 1d4e63924042 | a9ed589029d7b56b59c8ef4d82964cccb16a8d1ecdb2f5836ce9fa3124544e59 |
| [7614](scores-7614.json) | d352952d7b1a | 9e95f6baa2b9287106659ea49e8f1de1405bcb11e245ed7f5ae81aa86a82a2e3 |
