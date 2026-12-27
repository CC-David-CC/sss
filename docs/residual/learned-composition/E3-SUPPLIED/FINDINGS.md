# Four instructions with the order supplied

**The readers can carry a key to a different table.** On fresh development tables, all three readers solved every original program. The six-view check found eight misses for 7612 when table rows were reordered. The two other readers passed every group on both panels.

A and B choose different relations on one table. C and D choose the two relations on another. The supplied caller reads the first instruction, takes the actual key returned by the frozen reader and asks the second question. It supplies neither a correct intermediate key nor the final answer. A group requires the correct path, symbol and stop on the original and all five edits.

| Reader | Panel | Original /2,304 | Six views /2,304 | BA /144 | One table /1,152 | Across tables /1,152 | Five common orders /720 | Evaluation s |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 7612 | fresh | 2,304 | 2,296 | 144 | 1,148 | 1,148 | 718 | 258.57 |
| 7612 | validation | 2,296 | 2,268 | 140 | 1,134 | 1,134 | 707 | 258.32 |
| 7613 | fresh | 2,304 | 2,304 | 144 | 1,152 | 1,152 | 720 | 258.83 |
| 7613 | validation | 2,304 | 2,304 | 144 | 1,152 | 1,152 | 720 | 259.23 |
| 7614 | fresh | 2,304 | 2,304 | 144 | 1,152 | 1,152 | 720 | 258.62 |
| 7614 | validation | 2,304 | 2,304 | 144 | 1,152 | 1,152 | 720 | 258.95 |
| **All** | Both | **13,816/13,824** | **13,780/13,824** | **860/864** | **6,890/6,912** | **6,890/6,912** | **4,305/4,320** | **1,552.53** |

The last four accuracy columns require all six views. Each pair covers twelve table pairs and twelve keys per reader and panel. AD, BA, BD, CB and DB are held out of both controller curricula. These totals describe repeated work on the same tables. The experiment has three reader training histories. The two panels are development data.

## Which reads failed?

On validation, all eight original errors were incorrect first keys for reader 7612, two in each of AA, AB, AC and AD. Of the 144 groups per program, 139 passed for each program starting with A and 140 for each starting with B. Every program starting with C or D passed. Some edits change which relation the first call should use. On fresh tables, 142 of 144 passed for each program starting with A. Every other program passed.

## Does the second call use the first result?

Shift the emitted key cyclically by one before the next read. On **82,944/82,944** eligible views the stopped answer matched the second relation evaluated at that shifted key. **Zero** matched the original target. This check uses the reader’s actual first symbol and the requested second relation. It has a separate denominator from the original paths. It confirms that the supplied system responds to a changed key. A learned caller still has to choose both actions.

## Cost and provenance

Each cell ran 27,648 ordinary and 27,648 shifted single reads, 331,776 calls across the six cells. Evaluation used 1,552.53 summed Tesla P4 seconds and setup another 34.48 seconds. Parallel runs overlap in wall time. The maximum allocated and reserved memory reported per run were 365,420,544 and 509,607,936 bytes respectively. The initial [one-episode checks](../E3-CONTROLS/README.md) overlap this task and are excluded here.

Each control uses the [49,152-update field-only reader](../parents.json) at 30,451,712 parameters. The balanced and 12,288 labels in the inventory identify a shared reference. No learned controller ran in this control. There was one reading per seed and panel, so retention over controller updates does not apply.

## Reproduce the control

Use [reader code a5647306](https://github.com/CC-David-CC/sss/tree/a56473069a987742bfb22da21606c322e008d2ec) with the archived environment and source manifest in the [protocol](../REPRODUCE.md). Run the supplied screen at indices 18, 19 and 20 on validation and fresh with expanded tables, arm `balanced`, step label 12288 and length 2. Stop on any difference from the single-call census. The hardware here was a Tesla P4 with PyTorch 2.7.1+cu118.

Reduce the six completed private directories together in a new report directory. The policy list is empty because the caller supplies the instructions. Use a new empty workspace for the manifest. This produces aggregate tables and checks the recorded calls, group identities, totals for each order and changes of key. Other experiments in the generated index have no inputs here.

```sh
python3 -BS -m unittest sss_tests.test_composition_four_online sss_tests.test_composition_turnover
printf '%s' '{"runs":{}}' > "$NEW_WORK/no-policies.json"
python3 -BS -m tools.residual.learned.online "$SIX_RECEIPTS" "$NEW_WORK/no-policies.json" "$NEW_REPORT"
```

[All 16 orders and receipt hashes](scores.json) · [Online control index](README.md) · [Reproduction commands](../REPRODUCE.md) · [Four-order interpretation](../E3-ORDERS.md) · [Study index](../README.md)
