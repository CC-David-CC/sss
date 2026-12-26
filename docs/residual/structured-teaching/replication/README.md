# Locating evidence and using it on fresh graphs

**The location result replicated. Neural use did not.** Across three
taught packet runs with 24 records, the auxiliary head found the right
record in all 288 held-out groups, including every edit. Reading out
that record with software would answer them all. Free generation passed
zero groups. Substituting the predicted row inside the model also passed
zero. The correct-row intervention itself failed, so these measurements
cannot isolate why the model did not use the evidence.

[Locked design](PROTOCOL.md) · [Aggregate measurements](curves.jsonl) ·
[Paired differences and uncertainty](summary.json)

## Primary comparison, four records

These are three seeds of 96 shared fresh families. Each cell below gives
seed 7311, 7312 and 7313 in order. A strict pass requires the original,
three answer-changing edits and four nuisance edits through stop. The
same families were scored once at the fixed 768-update endpoint.
The forced-read columns count original answers with the correct or an
incorrect row forced. All counts are out of 96.

| Learner | Free originals | Free strict | Forced correct | Forced wrong |
|---|---|---|---|---|
|Sequence answer only|26, 19, 19|0, 0, 0|43, 33, 61|5, 10, 1|
|Packet answer only|85, 21, 64|46, 0, 9|67, 70, 80|0, 2, 0|
|Sequence taught|22, 17, 16|0, 0, 0|27, 41, 13|3, 4, 8|
|Packet taught|19, 23, 18|0, 0, 0|37, 69, 31|0, 2, 0|

With answer loss alone, packet minus sequence was +55/288 strict
groups (19.1 percentage points, crossed 95% interval 0 to 45.8 points).
The taught minus untaught packet difference was the reverse. The other
two primary differences were zero with degenerate intervals. No primary
difference met the across-seed rule. We drew 2,000 paired resamples of
seeds and family indices with seed 7311. These small panels cannot
establish equivalence or an architecture ranking.

For the answer-only packet runs, both key variants were correct in
73, 0 and 45 families. Both relation variants were correct in 79, 0
and 38. Irrelevant edits still flipped 73, 49 and 93 of 384 pairs.
The learner failed the reliability gate even though seed 7311 solved
46 groups. Practice fit in the first and most recent 48 examples was
42/46, 11/16 and 34/29. At 768 the development strict counts were
19, 0 and 7 on a separate 48-family panel. Never pool these with fresh
counts or interpret the two panels as transitions.

All four learners cleared the five-point correct versus wrong forced
original-answer check in each seed. That tests access under intervention.
For taught packets the auxiliary location was correct on 95, 96 and
96 originals. Extracting the payload solved 84, 96 and 96 groups.
Forcing the auxiliary row in the neural reader solved 0, 27 and 0.
This rescue depended on the seed.

## Secondary comparison, 24 records

Every main cell got 8/96 fresh originals and zero strict groups in
each seed. Each produced just one distinct original output per run.
No run solved a key or relation pair. First and recent practice
windows also remained poor. For taught packets these were 4/5, 1/0
and 2/5 correct out of 48 each. The data support poor acquisition and
output collapse on this task. They do not show loss after reliable use.

| Taught packet measurement | 7311 | 7312 | 7313 |
|---|---:|---:|---:|
| Auxiliary original row |96|96|96|
| Native top original row |48|2|16|
| Permuted original row |0|0|0|
| Direct auxiliary extraction, strict |96|96|96|
| Forced auxiliary original answers |8|0|0|
| Forced oracle original answers |8|0|0|
| Forced wrong original answers |9|1|1|
| Forced auxiliary strict answers |0|0|0|

The location gains over native attention and permuted rows were
222/288 (95% range 153 to 279) and 288/288 (288 to 288). Both met
the predeclared criterion. On strict generation the three comparisons
against free, wrong and permuted reads were each zero throughout.
No 24-record cell passed the three-seed positive neural use check.

All six one-record controls passed 96/96 originals, needed pairs and
strict groups, versus eight closed and six permuted originals. Permuted
evidence passed six copy groups by coincidence and zero main groups.
The solver and oracle extraction passed their gates. Wrong indices
never selected the true row. A wrong row can share the answer at 24
records. Constant, blind and changing-wrong controls passed zero groups,
and the last flipped every needed answer.

## Costs, interruptions and checks

Each main run used 6,144 unique practice presentations and full
gradients. Four-record update time ranged from 6.9 to 10.8 s and
instrumented fit time from 13.9 to 21.3 s. With 24 records these were
7.2 to 10.9 s and 14.5 to 36.6 s. Additional held-out assessment took
7.4 to 11.3 s per main cell. Development and assessment generation
cost about 0.9 and 2.2 s per invocation, shared within a batch.
Paired replay cost about 96 s more including startup. Training peak
allocation across main cells ranged from 767,953,920 to 948,499,968
bytes. Shared device activity, startup, yields and allocator changes
limit speed comparisons. These totals exclude archival and retries.

We preserved partial attempts and resumed at the first unsealed cell.
The service guards interrupted multiple attempts, including preflight
waits. Three tighter allocator attempts failed during restart, optimizer
loading and validation. Completed runs were never replaced. The last
nine cells used earlier release of serialized buffers and spent gradients.
The recovery path checked the split restart and preserved all controls.
Each of the three secondary mask replays matched model digests and
development scores at every checkpoint and matched held-out masks or
totals before aggregation. No individual masks are part of the report.
## Reproduction

[Design](PROTOCOL.md) · [Generator](../../../../sss/suites/ascii_school/structured_replication.py) · [Selection oracle](../../../../sss/suites/ascii_school/structured_selection.py) · [Training](../../../../sss_integration/structured_replication.py) · [Location and interventions](../../../../sss_integration/structured_locator.py) · [Tests](../../../../sss_integration/test_structured_replication.py) · [Paired replay](../../../../sss_integration/structured_replicate_masks.py) · [Audit](../../../../tools/residual/audit_structured_replication.py) · [Regression](../../../../sss_tests/test_structured_replication.py)

Use `e2a17d7` for the training design, `b7ce838` for paired secondary recovery and the compatible memory updates through `3746254` for constrained runs. The final replays used PyTorch 2.14.0+cu132, `SSS_RELEASE_GRADS=1`, expandable segments and a tightened allocator fraction of 0.0081. Use the [same environment and optimization settings](../README.md) as calibration. One visible GPU. Use empty private output directories and never publish individual replies or success masks. The held-out evaluation function takes no optimizer. It checks the frozen model identity before and after scoring, and checks for accumulated parameter gradients. Directional credit measurements use read-only derivatives. The practice loop receives only the practice and validation sets.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_structured_replication
python -Bu -m sss_integration.structured_replication "$RUNS" --device cuda
python -Bu -m sss_integration.structured_replicate_masks "$RUNS" "$MASKS" --device cuda
python -BS -m tools.residual.audit_structured_replication --source "$RUNS" "$MASKS" --root "$OUT" --rebuild
python -BS -m tools.residual.audit_structured_replication --rebuild
python -BS -m unittest sss_tests.test_structured_replication sss_tests.test_ascii_levels
```
