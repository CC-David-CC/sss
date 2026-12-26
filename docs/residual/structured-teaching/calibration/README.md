# Choosing the right fact at 30.45M parameters

**One learner showed useful selection on four records. None passed a complete group on 24 records.** With four records and no intermediate teaching, the packet learner answered 40/48 original queries and passed 16/48 groups. The other three learners passed zero groups. One seed and a development panel give us a test to repeat. They cannot establish which architecture or teaching method is better.

[Initial study and copy controls](../README.md) · [Generator](../../../../sss/suites/ascii_school/structured_teaching.py) · [Four-record generator](../../../../sss/suites/ascii_school/structured_selection.py) · [Runner](../../../../sss_integration/structured_calibration.py) · [Scorer](../../../../sss/evidence_controls.py) · [Aggregates](runs.jsonl) · [Audit](../../../../tools/residual/audit_structured_calibration.py) · [Regression tests](../../../../sss_tests/test_structured_calibration.py)

## What counted as success

A group contains one query and seven edits. Changing the key, relation or needed fact requires a new answer. Reordering rows, renaming IDs, swapping irrelevant facts and making an equivalent change must preserve the answer. All eight predictions must be correct through the stop token. A pair passes when both the original and its edited version are correct. A different wrong answer still fails.

The deterministic solver passed 48/48 groups in every run. The two independently trained one-record copy controls in the initial study each passed 48/48. These checks establish correct grading and the ability to copy. Selecting a fact among distractors requires more. At the last update, constant, input-blind, evidence-permuted and changing-but-wrong controls each passed 0/48 groups in every run. The changing-but-wrong control changed its answer on all 48 necessary edits.

The development rule required five percentage points of separation from blind and permuted inputs on complete groups. The easier selection check also required over half of the key and relation pairs to pass. A comparison with a learner at the floor cannot rank methods.

## Results after 768 updates

Each count is out of 48. First and recent refer to the first and most recent practice batches covering 48 examples each. The two columns can overlap with repeated practice. Originals and groups are on the fixed validation families. The last column shows original answers after forcing the model to read the correct row or a deliberately wrong row. These interventions never contribute to normal scores.

| Records | Learner | Teaching | Practice | First | Recent | Originals | Groups | Correct / wrong row forced |
|---:|---|---|---|---:|---:|---:|---:|---|
| 24 | Sequence | Off | Repeat | 7 | 3 | 3 | 0 | 3 / 3 |
| 24 | Sequence | Off | New | 5 | 3 | 4 | 0 | 0 / 0 |
| 24 | Sequence | On | Repeat | 5 | 3 | 4 | 0 | 4 / 1 |
| 24 | Sequence | On | New | 5 | 3 | 4 | 0 | 1 / 2 |
| 24 | Packet | Off | Repeat | 7 | 6 | 4 | 0 | 4 / 2 |
| 24 | Packet | Off | New | 5 | 3 | 4 | 0 | 0 / 1 |
| 24 | Packet | On | Repeat | 7 | 7 | 0 | 0 | 0 / 0 |
| 24 | Packet | On | New | 5 | 3 | 4 | 0 | 5 / 4 |
| 4 | Sequence | Off | New | 10 | 11 | 9 | 0 | 41 / 1 |
| 4 | Sequence | On | New | 11 | 14 | 10 | 0 | 28 / 1 |
| 4 | Packet | Off | New | 36 | 44 | 40 | 16 | 48 / 0 |
| 4 | Packet | On | New | 21 | 16 | 13 | 0 | 18 / 5 |

### Where did sensitivity help?

| Four records | Key pair | Relation pair | Needed fact pair | Wrongly changed after reordering |
|---|---:|---:|---:|---:|
| Sequence, off | 0 | 0 | 1 | 23 |
| Sequence, on | 0 | 0 | 3 | 14 |
| Packet, off | 30 | 37 | 37 | 7 |
| Packet, on | 5 | 3 | 6 | 16 |

All denominators are 48. The packet learner without teaching still changed 16 answers after ID renaming. Its group counts at updates 0, 96, 384 and 768 were 0, 0, 0 and 16. Repeating with more seeds and checking new families are priorities. Forcing the correct read particularly helped the sequence learner without teaching. The intervention replaces the prompt read at every block, changing its usual computation. It gives diagnostic evidence about access and decoding.

On 24 records no learner got both versions correct on any answer-changing pair at the endpoint. All four runs with new practice gave just one distinct answer each on the originals. Practice accuracy was also low. These observations leave failure to learn plausible. They do not demonstrate that a previously learned rule was lost. The taught packet learner's auxiliary practice loss averaged 0.0047 on repeated graphs and 0.0059 on new graphs over the last interval. Its final attention ranked the correct fact first just once in 48 originals in either case. The next check separates these two functions.

## What did the packet learner know?

On both 24-record schedules with teaching, the auxiliary head identified the correct record on all 48 validation groups, including every edit. Reading the payload directly from its chosen record gave 48/48 groups. The neural answer still passed 0/48 groups when forced to use that record. This distinguishes successful location from successful generation. A direct lookup uses an external rule and earns no neural answer credit.

The [replay study](../locator/README.md), [measurements](../locator/replay.jsonl) and [audit](../../../../tools/residual/audit_structured_locator.py) cover all eight 24-record runs. The [alignment test](../../../../sss_tests/test_structured_replay_alignment.py) checks panel, order and model digests at all 32 checkpoints, individual stage counts for each edit, and the effects of forcing the correct and wrong rows. These measurements reuse the same validation examples.

## Design and replay

Seed 7310, 30,451,712 parameters each, full backpropagation. See the [common protocol](../README.md) for initialization, answer objective, optimization and teaching labels. No intermediate targets enter ordinary evaluation. Each run used 768 updates of eight examples. Repeat uses eight shuffled passes over the same 768 practice graphs. New uses 6,144 distinct practice graphs in matched order. Both schedules exactly reproduced the corresponding 24-record model digest at update 96 before diverging. No blind evaluation, level promotion or Level 0 change.

Four-record selection retains two source IDs with two relations each, requires four distinct payloads and balances the position of the answer. It uses the same parent families and a separate set of valid edits. The reduction changes distractors, ambiguity and sequence length together. Four-record runs use 122,880 training positions each, versus 614,400 for 24 records. Treat them as separate calibrations. Within a panel the two architectures have different attention costs.

The local standard-library audit rebuilds practice orders and panel identities, checks controls and reconciles counts with the initial experiment. The regression test pins the published aggregate. Model replay requires the PyTorch environment from the initial study. Use revision `98bc797` for the full runs and `d741000` for selection. Use empty private output directories. The reducer emits aggregate measurements and digests only.

```sh
python -BS -m tools.residual.audit_structured_calibration --rebuild
python -BS -m unittest sss_tests.test_structured_calibration
python -Bu -m sss_integration.structured_calibration "$FULL" --device cuda
python -Bu -m sss_integration.structured_calibration "$FOUR" --device cuda --selection
python -BS -m tools.residual.audit_structured_calibration --sources "$FULL" "$FOUR" > "$OUT/runs.jsonl"
```
