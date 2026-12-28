# Which B→A successes also pass with the operations reversed?

A reader can give the right answer for the wrong reason. Consider a request that says to apply B and then A. A reader that always swaps the operations executes A and then B. On some tables these answers coincide for the requested key. On others they coincide for both that key and its neighbor.

This is a follow-up to the [row-order study](../../SUBSTEPS-ROW-ORDER.md), proposed after observing the first 159,744 reading of the varying branch for reader 7613. A perfect reversed reader passes eleven fresh groups. Even a learned reader with exactly eleven passes could have solved all, some or none of those same groups. The diagnostic counts how many questions the two readers solved **in common**. [Compare all three seeds and schedules](REVERSE-ORDER-RESULTS.md).

## When does the six-view test distinguish the rules?

Let the original key be $k$ and the key edit be $k'=(k+1)\bmod 12$. The two programs agree at $k$ when $A(B(k))=B(A(k))$. A perfect reversed reader always emits the stop marker. Its six-view score follows from two equalities.

| View | Program in the test | What the reversed reader needs |
|---|---|---|
| Original | B→A | Agreement at $k$ |
| Changed key | B→A | Agreement at $k'$ |
| Changed first instruction | A→A | Always agrees |
| Same facts in a new order | B→A | Agreement at $k$ |
| Different path to the same answer | A→A | Always agrees |
| Changed second instruction | B→B | Always agrees |

Only the original and changed-key tests can independently expose this shortcut on B→A groups. This conclusion is specific to the [six interventions](../../../../../sss/suites/ascii_school/reader_compose.py). In particular the different path changes the first operation and the starting key together.

| B→A panel | Groups | Different on original | Same on original, different on key edit | Same on all six |
|---|---:|---:|---:|---:|
| Practice tables | 768 | 690 | 68 | 10 |
| Validation | 576 | 525 | 48 | 3 |
| Fresh | 576 | 508 | 57 | 11 |

The [original histories](LONGER-196608.md) give the same reversal totals for each of the three seeds at 159,744, 172,032, 184,320 and 196,608. The practice tables contain familiar examples, but B→A is excluded from updates on them. Validation and fresh are fixed development panels. The original coincidences match the [earlier analysis of alternative programs](../../../learned-composition/E1-COLLISIONS.md).

## What can we infer?

A shared success cannot distinguish the two rules. A reader-only success is incompatible with perfect reversal on that group. Other shortcuts could still explain it. We cannot infer the model's internal algorithm from these flags. The first comparison starts at 159,744, so the table of overlaps leaves retention blank at that step. Later comparisons use identical group positions at adjacent 12,288-update boundaries in the same branch. All three seeds and schedules remain in scope. The registered primary comparison and 90% retention criterion stay unchanged.

## Reproduction

The [diagnostic](../../../../../tools/residual/reader_row_reversal.py) uses Python's standard library. Start with the verified reports for the same panel and checkpoint identities. Prepare the index on a machine that has those reports and transfer that index and its printed digest to the machine with the corresponding private training logs. The audit reads only manifests and compressed step reports. Keep raw logs and the index private. The output contains aggregate counts.

```sh
python3 -BS -m unittest sss_tests.test_reader_row_reversal
python3 -BS -m tools.residual.reader_row_reversal index \
    docs/residual/reader-transfer/paired/substeps 196608 "$INDEX"
python3 -BS -m tools.residual.reader_row_reversal audit \
    "$INDEX" "$INDEX_SHA256" "$ORIGINAL_LOGS" "$ROW_LOGS" "$COUNTS"
```

The original directories use `longer-SEED-STEP` and the new ones use `rows-SEED-ARM-STEP`. Two runs have a verified `-retry1` directory, 7612 fixed at 159,744 and 7612 original at 172,032. The audit requires those two retries. The corresponding public reports keep their original names. Use new output paths and Python 3.11 or later. The index command also accepts 159744, 172032 and 184320 for a complete set through an earlier reading. The index binds the checkpoint chain and terminal reports. The audit checks the private digests from the four recorded steps and compares the last reading with the public reduction. It reconstructs group order from the frozen tables and the [evaluator’s enumeration](../../../../../sss_integration/reader_compose_eval.py). Membership vectors record positions. They contain no explicit question identifiers. This relies on the recorded order and the integrity of the original logs.
