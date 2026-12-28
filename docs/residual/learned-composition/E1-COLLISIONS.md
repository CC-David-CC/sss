# When can an answer tell us which order the reader used?

**On 68 of the 576 fresh B-then-A requests, reversing the instruction produces the right final value.** These are properties of the tables, measured before attributing any errors to a trained reader. A model that always reverses BA into AB and executes AB perfectly would therefore get 68 original values right here. We still need its emitted symbols and stops to tell how often a particular reader behaves that way.

## Which predictions differ?

BA means apply B first, then A at the key returned by B. Each entry below counts original requests for which the named rule gives a **different** value from BA on the same starting key. For example, 508 of 576 fresh originals can distinguish AB from BA. There are 48 tables and 12 keys per development panel. “Fresh” is a fixed development panel we have examined repeatedly. Practice is separate.

| Panel | BA requests | AA | AB | BB | A alone | B alone | Constant | Start | Other table | All four orders distinct |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Practice | 768 | 768 | 690 | 768 | 699 | 697 | 704 | 713 | 704 | 629 |
| Validation | 576 | 576 | 525 | 576 | 523 | 524 | 528 | 535 | 534 | 473 |
| Fresh | 576 | 576 | 508 | 576 | 538 | 523 | 528 | 533 | 533 | 473 |

“Constant” always returns the first value symbol. “Start” returns the value symbol for the starting key. “Other table” solves BA at the same key in the next table, wrapping at the end of the panel. Each column asks a separate question. They overlap.

**Why are AA and BB always distinct from BA?** The [table rules](../../../sss/suites/ascii_school/reader_compose.py) require each operation to be a permutation. At any key, A and B give different results.

* BA and BB start with the same B. They then apply different operations to the same intermediate key, so their results differ.
* BA and AA start with different operations. Their intermediate keys differ. Applying A to each keeps those results distinct because A is one-to-one.
* BA and AB take different first steps and different second steps. They can meet again. This happens on 51 validation and 68 fresh requests.

For each development panel, 473 out of 576 originals distinguish all four two-step results. The other 103 have at least one collision. For 52 of the ambiguous validation cases and 35 of the ambiguous fresh cases, the alternatives collide with one another while BA is still distinct. An incorrect prediction in such a case can match multiple alternatives. Preserve it as a tie when that happens. Keep every original in the accuracy denominator.

## How to distinguish coincidence from dependence

For the “always use B after B” hypothesis, keep the starting key and B fixed. Rotate three A destinations, including the one at the key returned by B, so the table remains valid. The BA value must change and the BB value must stay fixed. Then do the converse when a valid edit exists. Compare the model's stopped response before and after each change. These paired interventions are separate from the six-view accuracy panels.

The [generator](../../../sss/suites/ascii_school/learned/diagnose.py) tested both directions for AA, AB and BB on 48 new source tables. It retained **254 of 288 possible table, alternative and direction combinations**. All six contrast directions are represented. The accepted edits preserve both one-step answers at the starting key, two complete edge-disjoint cycles and the fixed value mapping. Multiple edits can share a source table.

| Disposition | Count |
|---|---:|
| Accepted pair | 254 |
| BA and the candidate already agreed | 10 |
| Required change would also change the starting edge | 8 |
| No valid edit in the specified search | 16 |
| **Total** | **288** |

During the search, 1,809 attempted rotations failed graph checks and 846 failed other constraints. These are intermediate attempts. Counting them as extra test cases would inflate the denominator.

## Evidence and remaining work

The CPU run on 27 December 2026 completed four synthetic checks in 6.136 seconds. They cover the partition, retention with equal totals, a deliberately substituted BB response, and valid paired edits. The BB substitution verifies the scorer. No learned model produced those substituted answers. The [original E1 plan](PLAN.md) separately requires a verified native replay to compare learned predictions, stops, transitions and responses to edits. Those measurements remain pending in this snapshot.

To reproduce these counts from SSS commit `91e2ccc69ba737120ddf231e48d9206208ccbd1e`, use an isolated checkout and an allocated CPU. Run the [four tests](../../../sss_tests/test_learned_composition.py) from the repository root.

```sh
python3 -BS -m unittest -v sss_tests.test_learned_composition.AlternativePrograms
```

No checkpoint, trained output, GPU, blind data or network service is required. [Replay instructions for the native reader study](REPRODUCE.md#e1-and-the-e2-frozen-reference) cover the separate model analysis.
