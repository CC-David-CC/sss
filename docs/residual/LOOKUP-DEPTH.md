# Does lookup improve with continued dense training?

Use the same 48 development tables as the early checkpoint replay. Ask for each of six keys with and without a tool schema. The two variants share tables. No tool runs. Each table has six distinct answer initials. Run the CPU reference on an archived set from an existing dense report with `python -B -m tools.residual.dense_lookup ARCHIVE_ROOT 768`. Require the pinned file and decoded model digests. Test with `python -B -m unittest tools.residual.test_dense_lookup sss_integration.test_ascii_same_table`.

For each seed and schema variant record the following.

* Constant counts the tables where every key got the same top initial. A constant initial can still get one of six right. It leaves open whether probabilities or later tokens vary.
* Changed counts different predicted initials across 720 within-table pairs. These pairs are dependent. A different initial can still be wrong.
* First and exact count successes out of 288. Exact requires the whole answer and termination. The gap includes suffix and termination mistakes. Getting an initial right alone does not prove selection of the intended row.
* All initials and all exact require success on every key in a table. Shift compares the mean probability of the correct initial with that of the five other row initials. The first-token logits are also checked without the supervised suffix.

Use this diagnostic to decide whether to prioritize question sensitivity or copying. Report schema strata separately. Never train on the panel. It cannot replace the frozen evaluation, independently rotating fresh questions or blind assessment.

## Does a partially matching key distract the model?

[Round 768 measurements](dense768/keyparts.jsonl) · [SSS generator](../../sss/suites/ascii_school/key_parts.py) · [Scorer](../../tools/residual/key_parts.py)

Hold the requested key, all values and their order fixed. Begin with six different letters and six different digits. On a second row replace the letter with the requested letter. Independently on a third row replace the digit with the requested digit. Each condition uses the same 48 tables, balanced over target positions, scored on all three seeds without a tool schema. The model sees only the question and table prefix. Each value has a unique initial within its table.

| Shared parts on other rows | Initial hits per seed /48 | Predictions changed /144 | Recovered | Corrupted |
|---|---|---:|---:|---:|
| Neither | 3 / 2 / 8 | 0 | 0 | 0 |
| Letter | 3 / 2 / 7 | 7 | 1 | 2 |
| Digit | 3 / 2 / 8 | 19 | 2 | 2 |
| Both on separate rows | 3 / 2 / 7 | 17 | 2 | 3 |

Even with both sources of ambiguity removed, only 13 of 144 initials were correct. The digit intervention changed more predictions than the letter intervention, but 15 of those 19 changes simply replaced one wrong answer with another. These paired observations share tables and seeds. They do not isolate digit matching from sensitivity to any digit edit. A future control should substitute a different unrelated digit.

Run `python -BS -m unittest sss_tests.test_key_parts` and `python -B -m tools.residual.key_parts ARCHIVE_ROOT 768`. An independent parser recovered all 192 labels from the prefixes. The scored examples are for development diagnosis only.
