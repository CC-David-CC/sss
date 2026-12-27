# Would running the wrong program predict the right answers?

**Yes, down to the individual questions on fresh tables.** Three controllers were asked for B followed by A. [They issued A followed by B](../E2-POLICIES/FINDINGS.md), the only mixed order in their lessons. We calculated the final answer of that wrong program with perfect lookups. On all three readers it identified exactly which 68 of 576 fresh questions had a correct answer, and which 44 would have one after the key was changed. Those two sets of questions had no overlap.

![Exact wrong-order hits at every key offset and observed answer changes by panel](shift.svg)

## A matched test of the explanation

For an initial key `k`, the question BA asks for `A(B(k))`. The rule we checked returns `B(A(k))`. We also tested `B((A(k) + 1) mod 12)` against the **original** target. We compared the actual answer symbol and stop to the exact wrong-order answer on the very same table and key, including questions both got wrong.

Each count below holds separately at 9,216 and 12,288 controller updates. Each panel has 48 tables and 12 starting keys. “Shared hits” counts questions answered correctly by both the exact rule and the model. “Same ending” includes matching mistakes.

| Panel | Reader | Shared hits | Same ending /576 | Shared hits after +1 | Same ending after +1 /576 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Validation | 7612 | 50 | 574 | 51 | 574 |
| Validation | 7613 | 51 | 576 | 51 | 576 |
| Validation | 7614 | 51 | 576 | 51 | 576 |
| Fresh | 7612 | 68 | 574 | 44 | 574 |
| Fresh | 7613 | 68 | 576 | 44 | 576 |
| Fresh | 7614 | 68 | 576 | 44 | 576 |

There were **two different ways a flat score concealed change**.

* Before the shift, reader 7612 and the exact rule both scored 51/576 on validation. One success belonged only to the rule and another only to the model. They occurred on different tables.
* Changing the key kept all three readers at 51/576 on validation. It replaced **every** correct answer with a previously wrong one. All 576 endings changed. On fresh tables the net loss of 24 comprised 68 losses and 44 gains.

## Why these coincidences occur

Both operations are permutations of the same twelve keys. They point to different destinations from every starting key. Running the wrong operation first therefore always violates the intended path. Still, after two operations, the two paths can reach the same destination. On fresh tables, 33 of 48 tables have at least one such starting key. For 11 of 576 starts even checking the next starting key as well would let the wrong program pass both endpoint checks. On validation those figures are 36 tables and 3 starts.

For each starting key the twelve possible offsets feed twelve distinct keys to the second operation. Since it is a permutation, exactly one offset ends at the target. This proves disjointness of the success sets for distinct offsets **for the exact rule**. Model behavior at offsets 0 and +1 was measured separately. The remaining ten offsets describe only the tables.

## What does this change?

The [online comparison](../E2-ONLINE/FINDINGS.md) found zero completed BA paths in these runs. With the same readers and supplied instructions, the [positive control](../E2-SUPPLIED/FINDINGS.md) completed 571, 576 and 576 of 576 fresh BA groups across all six views. The key reaches the next lookup. The remaining problem is getting the controller to issue both operations in the order the question requires. For that question, measure the actual operations, the key used, stopped outputs, and the path on examples where the two possible orders disagree. Here the latter subset contains 525 validation and 508 fresh originals. Keep the full 576 alongside the subset.

This is a follow-up explanation of known wrong actions. It uses the existing [E2 design](../PLAN.md), three frozen 30,451,712-parameter readers and their separately trained 24,648-parameter controllers. Each of the twelve readings came from the same study. This comparison ran no additional model calls. We paired the unmodified answer with the cyclic shift of the key sent to the second lookup. The original projection and the unmodified token control already agreed. We used the original view only.

These are exact counts on finite tables. Repeated checkpoints share examples and each seed supplies a single training history. The [existing table-level intervals](../E2-ONLINE/FINDINGS.md) for the change in endpoint rate are −2.95 to +2.95 percentage points on validation and −8.33 to 0.00 on fresh. Those intervals summarize the net change under table resampling. They cannot tell us whether the same questions stayed correct. The match to the wrong program also leaves open why the controller preferred that program, what more practice would do and how it would handle a new task.

## Reproduce the comparison

The [table calculation](../../../../tools/residual/learned/shift_reference.py) needs only the published SSS generators, the standard library and the pinned development banks. The [results tests](../../../../sss_tests/test_composition_shift_results.py) recompute the reference, verify the public counts and check the figure byte for byte. From the repository root use a fresh output directory.

```sh
python3 -BS -m unittest sss_tests.test_composition_shift_reference sss_tests.test_composition_shift_match sss_tests.test_composition_shift_results
python3 -BS -m tools.residual.learned.shift_reference
python3 -BS -m tools.residual.learned.shift_chart "$OUT/shift.svg"
```

The [paired check](../../../../tools/residual/learned/shift_match.py) requires the original twelve verified online readings. For a reproduction with new private runs, the manifest is a JSON array of rows with `seed`, `panel`, `step`, `id` and `sha256`. Use the run directory name for `id` and the SHA-256 of its private summary for `sha256`. The pinned reader and controller identities must match the registered E2 runs. Use an absolute ledger root and a new output file.

```sh
python3 -BS -m tools.residual.learned.shift_match "$ROOT" "$MANIFEST" "$OUT/join.json"
```

[Table counts](reference.json) · [Paired counts](join.json) · [Controller study](../E2-POLICIES/FINDINGS.md) · [Supplied controls](../E2-SUPPLIED/FINDINGS.md) · [Study index](../README.md)
