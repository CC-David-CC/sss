# How could 48 correct answers produce zero strict groups?

For the [position-supervised controller](E2-SLOT-PRACTICE/README.md) on frozen reader 7614, **all 48 correct B-then-A paths at 3,072 updates came from the same starting key**. It worked on every new table for that key. The other eleven keys failed on every table. The model could handle changing the facts before it could handle changing where the request began.

This is a follow-up analysis of saved decisions. The counts suggested the hypothesis. We then checked every recorded starting key and every table directly. A total of 48 alone could also arise from getting all twelve keys right on just four tables.

## Each instruction set gets its own test

The 24,648-parameter controller had practiced AA, AB and BB. BA asks it to run B first, take the returned key, run A and finish. The 30,451,712-parameter reader stayed frozen. We counted whether both commands had the right table, operation, key source and stop decision. We also required the returned symbols and stops for the path score.

| Updates | Starts working on every table /12 | Correct original paths /576 | Also requested BA from the next key /576 | Passed all six views /576 |
|---:|---:|---:|---:|---:|
| 3,072 | 1 | 48 | 0 | 0 |
| 6,144 | 11 | 528 | 480 | 480 |
| 9,216 | 12 | 576 | 576 | 576 |
| 12,288 | 12 | 576 | 576 | 576 |

Values are per panel. The fresh and validation panels each contain 48 tables with 12 starting keys. All four rows matched independently on both panels, including the sets of working starts. The controller retained the first key while adding ten more, then added the last key. The action-only control got the BA command sequence right for zero keys on both panels at these four readings.

The [second view](../../../sss/suites/ascii_school/learned/curriculum.py) changes the starting key to the next one, wrapping the last key back to the first. With one working key, no adjacent pair can pass. With eleven working keys, one key fails on the original question and its predecessor fails on the changed-key question. This leaves 10 × 48 = 480 groups. We checked that the next-key command matched the command from a separate original question with that start. No additional groups failed the remaining checks in these rows. The six-view test still measures something stronger than getting both commands right.

## What the result says about learning

The [controller](../../../sss_integration/learned/controller.py) receives the program, initial key and call status. The reader handles the table and passes the actual returned key to the second read. During evaluation the caller has no position cue. At each of these readings, the controller made the same BA command choices across all 48 tables for any fixed initial key. An early dependence on the starting key disagrees with the desired instruction rule, which should choose the same operations regardless of key.

The 48 repeated successes are meaningful evidence about the reader working across different tables. They do not supply 48 independent examples of learning the order. This is one training history, observed on development data. No estimate of how often a new seed follows this path is warranted. A clean follow-up would keep the initial key available to the reader and test whether withholding its identity from the operation selector changes how quickly it generalizes.

## Reproduce from the private saves

[Aggregate counts](E2-INITIAL-KEY.json) · [Run identifiers](slot-pairs.json) · [Reducer](../../../tools/residual/learned/initial_key.py) · [Tests](../../../sss_tests/test_initial_key.py)

Run from the repository root on an assigned CPU. Use the two verified seed 7614 directories under their registered IDs. Each contains the initial save and four training saves. The reducer checks the model digests, attempt chain, shared practice order, training treatment, table and event identities and original six-view results before grouping commands by starting key. Each list of twelve counts in the aggregate is sorted by count. It does not encode key order.

```sh
python3 -BS -m unittest discover -s sss_tests -p test_initial_key.py -v
python3 -BS -m tools.residual.learned.initial_key \
  "$CONTROL_7614" "$TREATMENT_7614" counts.json
cmp counts.json docs/residual/learned-composition/E2-INITIAL-KEY.json
```

Five tests passed. The isolated one-core check took 8.1 seconds including unwrapping and verification. It used saved observations with zero new reader calls or training updates. This exploratory comparison leaves the original scoring and retention gates unchanged.
