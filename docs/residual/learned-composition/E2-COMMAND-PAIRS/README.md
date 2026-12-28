# When the request changed, did the commands change?

**The action-only controllers ran A then B even when asked for B then A.** They did it on all 576 matched starts for each reader on both development panels at every reading from 3,072 through 12,288 updates. They also issued the right commands for every original AA, AB and BB request. The failure was specific to the unseen order in this set of four instructions.

Temporary feedback on which instruction position to read changed that behavior. All three taught controllers issued the correct commands for **both orders on all 576 starts** at 9,216 and again at 12,288. The last 3,072 updates used action labels alone.

[What we counted](../E2-COMMAND-PAIRS.md) · [Training and controls](../E2-SLOT-PRACTICE/README.md) · [Live check](../E2-SLOT-LIVE/README.md) · [All 60 readings](orders.csv)

## How the second step developed

Reader 7614 shows why a zero on the full task can hide progress. At 3,072 updates, its controller started every original BA request with a successful B call. It then repeated B on 528 requests and switched to A on 48. **It had learned to start the unseen order before it could reliably finish it.**

The fresh and validation counts below agree. Each panel has 48 tables and 12 starting keys per table. Each cell is a count out of 576. We keep the panels separate because they share one training history.

| Controller updates | First B succeeded | Issued BB on BA | Issued BA on BA | Both AB and BA correct | Strict BA |
|---:|---:|---:|---:|---:|---:|
| 3,072 | 576 | 528 | 48 | 48 | 0 |
| 6,144 | 576 | 48 | 528 | 528 | 480 |
| 9,216 | 576 | 0 | 576 | 576 | 576 |
| 12,288 | 576 | 0 | 576 | 576 | 576 |

The [starting-key check](../E2-INITIAL-KEY.md) shows that the first 48 successes all used one key across the 48 tables. At 6,144 the controller succeeded on eleven keys per table. Ten of those keys also passed the adjacent-key edit, accounting for the 480 complete groups.

At 6,144 the controller kept the original 48 correct pairs and added 480. It added the remaining 48 by 9,216. We observed no losses between these readings. The first two taught controllers already handled both orders on every start at 3,072. The checks cannot locate the first successful update between saves.

For **both orders**, hold the table and starting key fixed, then ask for AB and BA separately. Each call must execute with the correct table, operation, source and stop decision. For **strict BA**, also require correct returned values and a correct path under all five edits to the original BA request. For example, the 48 original successes at 3,072 did not carry through every edit.

## Where did correct commands still fall short?

These are the same starts at both late readings. The last column gives the number of BA groups on which the commands were correct in every view but the full path failed at 12,288.

| Frozen reader | Panel | Both orders retained, actions only | Both orders retained, taught | Strict BA retained, taught | Failed after correct commands, taught |
|---:|---|---:|---:|---:|---:|
| 7612 | Fresh | 0 | 576 | 571 | 5 |
| 7612 | Validation | 0 | 576 | 572 | 4 |
| 7613 | Fresh | 0 | 576 | 576 | 0 |
| 7613 | Validation | 0 | 576 | 576 | 0 |
| 7614 | Fresh | 0 | 576 | 576 | 0 |
| 7614 | Validation | 0 | 576 | 576 | 0 |

A correct choice of source means using the first call’s actual return. That return itself can be wrong. The gap for 7612 shows why we also score the complete path. Conversely, the action-only controllers got the final value and stop right on 68 fresh BA originals and 51 validation originals per reader at 12,288, despite executing AB. A correct final value can conceal a wrong order.

The difference in retained command pairs was 100 percentage points for each reader and panel. All tables had the same outcome, so all 2,000 whole-table resamples gave that difference. This describes these tables. Three training histories leave substantial uncertainty about other readers and programs.

## Scope and reproduction

This follow-up regrades recorded reader responses. Training changed a 24,648-parameter controller on each frozen 30,451,712-parameter reader. No new model calls were needed. We measured the controllers’ actions. An internal sorting rule is one possible explanation of the control behavior. The observations do not identify which rule the controller implemented.

Run the [command comparison](../E2-COMMAND-PAIRS.md#reproduce) on each pair from the [run register](../slot-pairs.json). Compare parsed objects with [7612](pairs-7612.json), [7613](pairs-7613.json) and [7614](pairs-7614.json). The CSV extracts the order counts, adjacent changes and BA outcomes from each arm, panel and reading. Empty change fields mean there was no prior reading. The JSON also records which commands actually ran for each requested program.

For the first-call and endpoint checks, read the corresponding `panels → panel → series → arm` entry in the [published scores](../E2-SLOT-PRACTICE/scores-7614.json), then `counts → BA`. The fields are `survived_1` and `endpoint`. The strict counts across all four instructions, five readings, two panels, two arms and three readers matched all 240 previously published counts.
