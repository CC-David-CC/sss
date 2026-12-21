# Does lookup improve with continued dense training?

Use the same 48 development tables as the early checkpoint replay. Ask for each of six keys with and without a tool schema. The two variants share tables. No tool runs. Each table has six distinct answer initials. Run the CPU reference on an archived set from an existing dense report with `python -B -m tools.residual.dense_lookup ARCHIVE_ROOT 768`. Require the pinned file and decoded model digests. Test with `python -B -m unittest tools.residual.test_dense_lookup sss_integration.test_ascii_same_table`.

For each seed and schema variant record the following.

* Constant counts the tables where every key got the same top initial. A constant initial can still get one of six right. It leaves open whether probabilities or later tokens vary.
* Changed counts different predicted initials across 720 within-table pairs. These pairs are dependent. A different initial can still be wrong.
* First and exact count successes out of 288. Exact requires the whole answer and termination. The gap includes suffix and termination mistakes. Getting an initial right alone does not prove selection of the intended row.
* All initials and all exact require success on every key in a table. Shift compares the mean probability of the correct initial with that of the five other row initials. The first-token logits are also checked without the supervised suffix.

Use this diagnostic to decide whether to prioritize question sensitivity or copying. Report schema strata separately. Never train on the panel. It cannot replace the frozen evaluation, independently rotating fresh questions or blind assessment.
