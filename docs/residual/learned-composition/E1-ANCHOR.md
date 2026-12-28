# When the first read is B, what does the reader do next?

**272 of 330 mistakes on new tables matched only BB among the other two-step instructions.** The same reader also answered 246 of the 576 BA requests correctly. When we edited the data so that BB and BA made different predictions, some responses followed each rule across the change.

This is the first historical replay, staged seed **7612 at 49,152 updates**. The native 30,451,712-parameter reader gets one request with a table, a starting key and the two instructions. BA asks it to use B, then A on the result. During practice it saw AA, AB and BB. Whenever a practiced instruction started with B it ended with B. The reader could do well on practice while ignoring what came after B.

This test uses no external controller. The [later learned caller](E2-SLOT-PRACTICE/README.md) changes the system and uses a different reader history.

## How the errors split

A correct answer includes a valid stop. We count it first, then classify each remaining request exactly once. The oracle rows compare the emitted answer with the true results of the other programs. The own-response rows compare it with what this same reader emitted for those programs on the same table and key.

| Development panel | Alternative source | Correct BA | Invalid | AA only | AB only | BB only | Multiple | None |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Fresh | Oracle | 246 | 1 | 6 | 5 | 272 | 17 | 29 |
| Fresh | Own response | 246 | 1 | 6 | 4 | 273 | 18 | 28 |
| Validation | Oracle | 232 | 0 | 10 | 6 | 267 | 25 | 36 |
| Validation | Own response | 232 | 0 | 10 | 4 | 267 | 27 | 36 |

All 576 fresh requests distinguished BA from BB. Only 508 distinguished it from AB. Allowing overlapping matches gives 289/576 for BB and 5/508 for AB. The one-step A and B alternatives matched 25/538 and 38/523. Returning a constant, the starting key or the answer from a different table matched 22/528, 62/533 and 24/533 respectively. Denominators exclude cases where the specified shortcut itself gave the right answer. [Why those collisions occur](E1-COLLISIONS.md).

## Does the reader follow changes to the table?

Each row below tests a pair of tables. One rule changes its answer and the other keeps it. Both one-step results at the starting key stay the same. We require the reader to output the specified result and stop on **both** tables to count a match.

| Moving answer | Fixed answer | Valid pairs | Followed BA | Followed BB | Neither consistently |
|---|---|---:|---:|---:|---:|
| BA | BB | 44 | 22 | 18 | 4 |
| BB | BA | 44 | 22 | 17 | 5 |

BB predicts many of the mistakes. It cannot describe every response. The difference in paired success, BB minus BA, was −9.1 percentage points when BA moved and −11.4 when BB moved. The descriptive 95% intervals from 2,000 whole-table resamples were −36.4 to +18.2 and −38.6 to +15.9 points. These probes can share source tables. Neither comparison identifies the reader’s internal procedure.

## Why track each instruction separately?

| Fresh instruction | Correct originals /576 | Also correct after key and row edits /576 | Passed all six views /576 |
|---|---:|---:|---:|
| AA | 559 | 547 | 82 |
| AB | 566 | 553 | 537 |
| BB | 568 | 557 | 234 |
| BA | 246 | 83 | 78 |

The three practiced instructions passed 1,693/1,728 originals and 1,657/1,728 groups with the instruction held fixed. The six-view test can change AA or BB to BA. The two columns answer different questions. This single save cannot measure whether the same answers persisted.

## Evidence and reproduction

[Aggregate output](E1-ANCHOR.json) · [Registered design](PLAN.md) · [Private replay procedure](REPRODUCE.md#e1-and-the-e2-frozen-reference) · [Parent register](parents.json)

Select index 0 in the register and only its complete receipt in the analysis input. The checkpoint digest is `a60f990aac1aefaf577e86e86960a4bb44e3bbfce8af35adee008b61b75c97dd`. The original model fingerprint, ordered training stream, scores and strict group IDs matched. Each other row in this particular output stays pending by construction.

The RTX PRO 6000 Blackwell replay used PyTorch 2.14.0+cu132. The 38,920 calls include 508 requests for 254 accepted edit pairs across all three contrasts. Model replay took 52.83 seconds and edits took 1.26 seconds. Initial setup and ingestion took another 7.14 seconds. Peak framework allocation was 365,420,544 bytes. A separate CPU process verified the regrade from the stopped outputs. Only aggregate counts, fingerprints and timings are included.

```sh
python3 -BS -m tools.residual.learned.alternatives "$REPLAY_ROOT" "$NEW_E1" \
  --pins "$REPLAY_INDEX" --attestations "$NEW_PROOF"
cmp "$NEW_E1/evidence.json" docs/residual/learned-composition/E1-ANCHOR.json
```

Exact file equality checks a regrade of the same receipt. A new timed replay can have different costs.
