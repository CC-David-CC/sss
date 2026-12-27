# When did correct answers start to carry over to fresh tables?

**The largest jump came in seed 7614.** Between 71,808 and 72,192 updates, it gained 673 correct answers and lost 76 on the same 1,728 fresh questions, a net gain of 597. At least 585 of those gains came on questions where both correct records already ranked first and stayed there. The reader could locate the records before it answered reliably.

Seed 7613 improved on practice from 697 to 1,857 of 2,304 but fell from 190 to 158 on fresh questions. The same training interval produced very different outcomes. The [later study](../../../SUBSTEPS-LAG.md) follows all three histories.

For each 30M packet reader, we replayed 12,288 updates from its original checkpoint. Each column in the figures follows one seed. We chose this interval after seeing the endpoints. These readings locate changes in those histories. They do not predict when another reader will improve.

![Practice and transfer, linking the two rows, and answer turnover](learning.svg)

## First observed crossings

| Seed | Practice | Fresh | Both | Exits | Both through the end |
|---|---:|---:|---:|---:|---:|
| 7612 | 64,128 | ≤61,440 | 64,128 | 0 | 64,128 |
| 7613 | — | — | — | 0 | — |
| 7614 | 72,576 | 72,576 | 72,576 | 1 | 73,344 |

The practice threshold is 2,189/2,304. The fresh threshold is 1,556/1,728. Both count the correct value and stop on original AA, AB and BB requests. Each time is the end of a 384-update interval. A leading ≤ marks a pass at the first reading. A dash means no such reading here. Ties reveal no ordering within an interval. An exit is a drop below either threshold after passing both. The last column requires at least two consecutive readings through 73,728. The [longer confirmation rule](../TIMING-61440.md) still uses full readings 12,288 updates apart.

## How much changed on the same fresh questions?

| Seed | Start → end | Net | Gains | Losses | Smallest interval | Largest interval |
|---|---:|---:|---:|---:|---:|---:|
| 7612 | 1,588 → 1,725 | +137 | 894 | 757 | -67 | +205 |
| 7613 | 190 → 158 | -32 | 2,788 | 2,820 | -26 | +25 |
| 7614 | 161 → 1,670 | +1,509 | 4,669 | 3,160 | -121 | +597 |

Gains and losses count switches across all 32 intervals. One question can switch several times. Their difference equals the endpoint change. An answer and stop can both be correct even when the highest scoring row is wrong.

## All intervals tied for largest net improvement

| Seed | Updates | Practice Δ | Fresh Δ | Both rows and answer Δ | Fresh retained | Gained | Lost | Tables up / down | Share of net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 7612 | 63,744–64,128 | +252 | +205 | +228 | 1492 | 211 | 6 | 48 / 0 | 149.6% |
| 7613 | 62,592–62,976 | +66 | +25 | +7 | 88 | 98 | 73 | 23 / 16 | — |
| 7614 | 71,808–72,192 | +600 | +597 | +603 | 767 | 673 | 76 | 46 / 1 | 39.6% |

Table counts compare original answers across 48 fresh tables. Flat tables can hide swaps between questions. Net share divides the interval change by the full gain and can exceed 100% after a reversal. It is undefined for a flat or declining history.

![Original and fixed instruction scores](orders.svg)

## Did the newly correct answers already have both locations?

| Seed | Interval end | Newly correct | Newly joint | Newly linked | Already linked, lower–upper | Minimum share |
|---|---:|---:|---:|---:|---:|---:|
| 7612 | 64,128 | 211 | 233 | 158 | 75–77 | 35.5% |
| 7613 | 62,976 | 98 | 19 | 98 | 0–19 | 0.0% |
| 7614 | 72,192 | 673 | 679 | 94 | 585–673 | 86.9% |

Linked means both correct rows ranked first. Joint adds a correct answer and stop. Consider questions that became joint. If the rows were already linked, the earlier answer must have been wrong. At most the number of newly linked questions can be exceptions. Subtract newly linked from newly joint, floor at zero for each practiced instruction, then sum. This gives a lower bound on answer gains where both locations were correct at both readings.

The upper bound uses the smallest of the new answer count, new joint count and retained links without a retained joint success, again per instruction. These are conservative bounds from aggregate counts. They need not be tight. The denominator for the share is all gains before subtracting losses. We developed this analysis after reviewing the first replay. The test measures co-occurrence. Causal use requires an intervention.

## What carried over to new tables?

| Seed | Program | Original | Same instruction | All six | Both rows | Both and answer |
|---|---:|---:|---:|---:|---:|---:|
| 7612 | AA | 533 → 575 | 485 → 574 | 0 → 0 | 527 → 574 | 527 → 574 |
| 7612 | AB | 528 → 575 | 477 → 574 | 428 → 571 | 528 → 575 | 526 → 575 |
| 7612 | BB | 527 → 575 | 477 → 572 | 0 → 0 | 528 → 576 | 523 → 575 |
| 7612 | BA | 6 → 1 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| 7613 | AA | 64 → 49 | 0 → 1 | 0 → 0 | 39 → 52 | 7 → 6 |
| 7613 | AB | 55 → 46 | 3 → 0 | 0 → 0 | 49 → 54 | 6 → 5 |
| 7613 | BB | 71 → 63 | 2 → 1 | 0 → 0 | 41 → 46 | 10 → 10 |
| 7613 | BA | 42 → 48 | 2 → 0 | 0 → 0 | 25 → 27 | 2 → 4 |
| 7614 | AA | 63 → 556 | 3 → 525 | 0 → 5 | 50 → 572 | 10 → 556 |
| 7614 | AB | 46 → 569 | 0 → 550 | 0 → 479 | 57 → 575 | 3 → 569 |
| 7614 | BB | 52 → 545 | 3 → 497 | 0 → 45 | 36 → 557 | 4 → 544 |
| 7614 | BA | 44 → 52 | 3 → 1 | 0 → 1 | 1 → 1 | 1 → 1 |

Each cell compares 61,440 with 73,728 updates on 576 questions per order. AA, AB and BB were practiced on other tables. BA was withheld, including on the practice tables. Same instruction requires the original, a different key and a row permutation, all answered correctly. The six-view test also changes operations. On AA and BB it includes an unseen BA edit. The both-rows count uses the highest scoring locations at both hops. Location alone does not prove causal use.

## Do the answers and the locations agree?

| Seed | Updates | Both and correct | Both, wrong answer | Answer only | Neither | Shifted strict |
|---|---:|---:|---:|---:|---:|---:|
| 7612 | 61,440 | 1576 | 7 | 12 | 133 | 0 |
| 7612 | 64,512 | 1722 | 5 | 0 | 1 | 0 |
| 7612 | 67,584 | 1727 | 1 | 0 | 0 | 0 |
| 7612 | 70,656 | 1681 | 18 | 4 | 25 | 0 |
| 7612 | 73,728 | 1724 | 1 | 1 | 2 | 0 |
| 7613 | 61,440 | 23 | 106 | 167 | 1432 | 0 |
| 7613 | 64,512 | 20 | 106 | 174 | 1428 | 0 |
| 7613 | 67,584 | 18 | 112 | 154 | 1444 | 0 |
| 7613 | 70,656 | 18 | 119 | 149 | 1442 | 0 |
| 7613 | 73,728 | 21 | 131 | 137 | 1439 | 0 |
| 7614 | 61,440 | 17 | 126 | 144 | 1441 | 0 |
| 7614 | 64,512 | 24 | 145 | 142 | 1417 | 0 |
| 7614 | 67,584 | 36 | 246 | 118 | 1328 | 0 |
| 7614 | 70,656 | 178 | 658 | 98 | 794 | 0 |
| 7614 | 73,728 | 1669 | 35 | 1 | 23 | 0 |

![First and second locations and correct answers](rows.svg)

The four middle columns partition 1,728 fresh familiar questions. Answer only means at least one location was wrong. Shifted strict counts groups correct on all six views after moving predictions to a different table. Exact symbol and stop are always required for answer success.

![Losses during training and on fresh tables](loss.svg)

## What happened when loss rose?

| Seed | Panel | Loss rose | More correct | No change | Fewer correct |
|---|---:|---:|---:|---:|---:|
| 7612 | practice | 17/32 | 0 | 1 | 16 |
| 7612 | fresh | 16/32 | 0 | 0 | 16 |
| 7613 | practice | 8/32 | 1 | 0 | 7 |
| 7613 | fresh | 21/32 | 8 | 2 | 11 |
| 7614 | practice | 9/32 | 0 | 0 | 9 |
| 7614 | fresh | 13/32 | 7 | 0 | 6 |

The last three columns partition intervals in which mean cross-entropy for the correct first symbol rose on that panel. Answer counts require the symbol and stop. A few very confident errors can move the mean loss even when more answers become correct. The table compares simultaneous changes on the same questions. It does not estimate the chance of a later jump.

## Replay cost and verification

| Seed | Replay seconds | Observation seconds included | Peak allocated MiB | Inputs |
|---|---:|---:|---:|---:|
| 7612 | 505.56 | 139.80 | 762.25 | [Readings](timing-7612.json) · [Orders](instructions-7612.json) |
| 7613 | 506.98 | 139.32 | 762.25 | [Readings](timing-7613.json) · [Orders](instructions-7613.json) |
| 7614 | 505.99 | 139.13 | 762.25 | [Readings](timing-7614.json) · [Orders](instructions-7614.json) |

These times include the extra measurements. They cannot estimate the speed of ordinary training. The original validator checked the training trajectory at 64,512, 67,584, 70,656 and 73,728. The [public checker](../../../../../../tools/residual/reader_substeps_zoom.py) compares the aggregate readings to the original published records and verifies turnover. Private responses and training checkpoints stay outside this repository.

Download [counts and losses](answers.csv), [interval changes](changes.csv) and [instruction counts](instructions.csv). Empty first-reading interval cells have no predecessor. The 33 readings per reader repeat the same questions. The three histories are the replication units. No sealed assessment was used.

Run locally from the repository root to check the published aggregates and figures.

~~~sh
python -BS -m tools.residual.reader_interval
~~~
