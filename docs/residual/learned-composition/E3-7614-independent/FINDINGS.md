# How soon could the controller follow an unfamiliar order?

**By the first check at 3,072 updates, both controllers for seed 7614 solved every development group.** That includes all 144 BA requests and all 720 requests for the five orders omitted from both practice schedules, on each panel. Both controllers still passed at 6,144, 9,216 and 12,288 updates. The measurements bound the first success to the first 3,072 updates. They cannot locate it more precisely.

[All three histories](../E3-independent/REPLICATION.md) · [How the independent check was run](../E3-independent/README.md) · [All 16 orders](MATRIX.md) · [Scores](scores.json) · [Calls](actions.json)

## What did the controller have to do?

For BA, the controller must ask for B first, take the key the frozen reader actually returned and use that key for A. It must pick the table, relation, source and response type at each step. Only the reader can return an answer. The caller learns from action labels. A guess that happens to end on the right answer fails if any required step is wrong.

Each panel has 12 pairs of tables and 12 starting keys for each of 16 instructions. A strict pass requires all six views, including changed keys, row reordering and instruction edits. The training mix changes which operation can follow which. Each schedule uses eight of the 16 orders and the same total practice. Five orders are absent from **both** schedules. They are AD, BA, BD, CB and DB.

## What changed during practice?

Each row below applies separately to validation and fresh development tables. The results were identical on both panels. The last column counts the same groups passing at both late readings.

| Schedule and scope | 0 | 3,072 | 6,144 | 9,216 | 12,288 | Retained |
|---|---:|---:|---:|---:|---:|---:|
| Concentrated · BA /144 | 0 | 144 | 144 | 144 | 144 | 144 |
| Balanced · BA /144 | 0 | 144 | 144 | 144 | 144 | 144 |
| Concentrated · shared five /720 | 0 | 720 | 720 | 720 | 720 | 720 |
| Balanced · shared five /720 | 0 | 720 | 720 | 720 | 720 | 720 |
| Concentrated · all /2,304 | 0 | 2,304 | 2,304 | 2,304 | 2,304 | 2,304 |
| Balanced · all /2,304 | 0 | 2,304 | 2,304 | 2,304 | 2,304 | 2,304 |

Both controllers started from identical weights. The untrained controller had no strict successes. In the separate [supplied-order control](../E3-SUPPLIED/FINDINGS.md), the frozen reader for this seed passed all 2,304 groups on each panel. The learned controllers matched that score using recorded reader outputs. These measurements leave no room to separate the schedules after the first check on this seed.

The [generated training report](README.md) lists other arms as pending because it received only these two ledgers. The [paired comparison](../E3-independent/REPLICATION.md) joins this result to the other two histories. These runs do not test a live reader, longer programs, learning the operations from answers alone or the separate confirmation set.
