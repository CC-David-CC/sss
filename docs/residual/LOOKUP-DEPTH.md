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

## Round 768 replay

[Aggregate records](dense768/lookup.jsonl) · [Earlier panel](LOOKUP.md)

| Seed | Tool schema | Constant /48 | Right initial /288 | Complete /288 |
|---|---|---:|---:|---:|
| 4201 | Absent | 36 | 18 | 16 |
| 4201 | Present | 45 | 15 | 14 |
| 4202 | Absent | 38 | 24 | 23 |
| 4202 | Present | 44 | 26 | 25 |
| 4203 | Absent | 39 | 39 | 0 |
| 4203 | Present | 45 | 36 | 0 |

No model answered all six keys correctly on any table. Seeds 4201 and 4202 completed 78 of 83 responses with correct initials. Seed 4203 completed none of 75. A correct initial may be a guess. The next diagnostic should distinguish copied distractors from early stops, other suffix errors and delimiter failures. A retrieval treatment alone could miss the latter problems.

The CPU run used the existing same-table scorer. The published wrapper also adds a per-table consistency check after scoring. That additional check was tested separately and was absent from the running replay.

## First error on seed 4203

[Counts by schema](dense768/errors4203.jsonl) · [Scorer](../../tools/residual/lookup_errors.py)

Of 576 responses, 364 started with the initial of a different row and 137 started outside the six initials. Among 75 starting correctly, 61 first failed on character two, 10 on character three, three on character four and one on character five. No answer ended prematurely. These counts combine paired schema variants. An initial match alone does not identify which row the model intended to copy.

Run `python -B -m tools.residual.lookup_errors ARCHIVE_ROOT 768 4203`. The CPU replay checks the earlier first-character and whole-answer counts and stops scoring each response at the first divergence. The char field suffix is zero-based.

## Same replay across all seeds

[Remaining two seed receipts](dense768/errors4201-2.jsonl). Each row combines the two schema variants over the same 48 tables and six keys. All first and complete counts reconciled with the original replay.

| Seed | Wrong initial matching another row | Initial outside table | Correct initial | Complete | Failed after correct initial |
|---|---:|---:|---:|---:|---:|
| 4201 | 174 | 369 | 33 | 30 | 3 |
| 4202 | 250 | 276 | 50 | 48 | 2 |
| 4203 | 364 | 137 | 75 | 0 | 75 |

The best initial score belongs to the worst whole-answer model. First-character accuracy alone would steer selection toward seed 4203. Keep whole-answer generalization primary. Test retrieval and copying separately. A matching initial does not establish that the rest of a distractor would have been copied.
