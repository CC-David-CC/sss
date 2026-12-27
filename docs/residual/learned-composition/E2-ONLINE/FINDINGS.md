# The controller passed the key but reversed the new instruction

A trained caller and a frozen 30,451,712-parameter reader executed the two calls on a GPU. Every learned decision matched the [experiment with recorded single reads](../E2-POLICIES/FINDINGS.md). **The system applied AA, AB and BB to new tables. When asked for BA it ran AB.** Here BA means B first, then A. The controller received action supervision for the three practiced sequences. Only the reader could produce an answer.

## What generalized?

Each row reports one training history. The first two columns of results require both actions, both stopped responses and the right key. They count original requests at 12,288 updates. The next two columns require success on all six views of the same groups at **both** 9,216 and 12,288 updates. The last column uses one [fixed caller](../E2-SUPPLIED/FINDINGS.md) reading, with the same reader.

| Seed | Panel | Practiced originals /1,728 | BA originals /576 | Retained practiced /1,728 | Retained BA /576 | Supplied BA strict /576 |
|---:|---|---:|---:|---:|---:|---:|
| 7612 | Validation | 1,724 | 0 | 569 | 0 | 572 |
| 7612 | Fresh | 1,724 | 0 | 570 | 0 | 571 |
| 7613 | Validation | 1,728 | 0 | 576 | 0 | 576 |
| 7613 | Fresh | 1,728 | 0 | 576 | 0 | 576 |
| 7614 | Validation | 1,728 | 0 | 576 | 0 | 576 |
| 7614 | Fresh | 1,728 | 0 | 576 | 0 | 576 |

The six-view test changes the program in three views. Each AA and BB group includes a BA request. Holding the instruction fixed across the original, a new starting key and a row reorder gives **1,715, 1,728 and 1,728** practiced groups retained on fresh tables. No strict group was gained or lost across the two readings. All seeds fail the joint 90% gate. Both panels are development data. The sealed confirmation panel stayed closed.

## Why a correct final symbol can mislead

On every one of 576 BA originals, each controller carried the first reader's actual key to the second read. The first operation was A, so the key differed from the key that B should have produced. The second operation was B. A few of those incorrect routes ended at the right symbol. [Both recorded decisions](../E2-POLICIES/actions.json) distinguish this from simply repeating B.

We replayed the identical calls through an unchanged key handoff and then moved the key by one position before the second read. The unchanged handoff matched ordinary execution. **Every original answer changed under the shift.** We scored the shifted output against the original target to see which hits survived.

| Panel | BA answers before /576 | After /576 | Still correct | Lost | Gained | Wrong both times | Paired change, percentage points (95% interval) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Validation | 51 | 51 | 0 | 51 | 51 | 474 | 0.00 (−2.95 to +2.95) |
| Fresh | 68 | 44 | 0 | 68 | 44 | 464 | −4.17 (−8.33 to 0.00) |

The entries hold separately for all three seeds and both readings. Each interval uses 2,000 paired resamples of 48 tables within a seed. Validation has the same total twice with zero overlap. The shift also reduced practiced endpoint success to 0 of 1,728 for every seed and reading. These interventions show that the answer depends on the returned key. They cannot distinguish a preference for A first from a policy that maps any mixed pair to the only mixed example in practice. The four-operation comparison tests whether a broader range of successors helps.

## Measured cost

| Seed | Learned evaluation seconds | Supplied evaluation seconds | Learned peak allocated MiB | Learned peak reserved MiB |
|---:|---:|---:|---:|---:|
| 7612 | 1538.30 | 514.47 | 348.49 | 486.00 |
| 7613 | 1541.09 | 515.04 | 348.49 | 486.00 |
| 7614 | 1539.25 | 514.53 | 348.49 | 486.00 |

The learned evaluations used 995,328 reader calls in 4618.64 device-seconds, including the unchanged and shifted paths. The supplied controls used 331,776 calls in 1544.04 device-seconds, counted once. All 18 receipts together record 95.73 additional setup seconds. These are sums of measured intervals across Tesla P4 devices. Peak memory is per job. Training through recorded reader calls has [separate costs](../E2-POLICIES/FINDINGS.md). Cost per retained BA group is undefined at zero successes.

[Scores, paired table differences, cost and receipts](scores.json) · [Generated comparison](README.md) · [Reproduce](../REPRODUCE.md) · [Study index](../README.md)
