# Binding a query to evidence under matched field coverage

[Evidence index](../DNPA-EVIDENCE.md) · [Learning curves](curves.jsonl) · [Calibration and paired results](summary.json) · [Public audit](../../../tools/residual/audit_dnpa_v6.py)

**Balanced exact credit learned earlier. Semantic credit finished with
more complete groups.** With the same eligible packets and field counts,
exact retained 242 groups and semantic retained 124. At the final observation
semantic passed 572 groups and exact passed 555. Shuffling the semantic
assignments within the eligible packets preserved the counts and retained
zero groups. Correct binding mattered even with identical coverage.

This versioned development study has its own fresh synthetic graph families.
Level 0, its 21 skills and 675 validation cases, historical results, exact
grader and sealed bank are unchanged. A score here cannot promote a Level 0
candidate. The held-out numbers below count 192 fresh graphs for each of
three initializations. Replaying a trajectory contributes no additional
observations. The same 576 seed-graph combinations recur across treatments.

## Early learning, retention and regressions

A complete delayed-reader group requires 11 correct whole answers, one
original and ten edits. Scores are out of 576. No group passed at step
zero or eight. Retained groups failed at zero and passed at both 24 and
48. Losses count groups correct at 24 and wrong at 48. Intermediate changes
between checkpoints are unknown.

| Coverage | Credit | 16 | 24 | 32 | 48 | Retained | Lost |
|---|---|---:|---:|---:|---:|---:|---:|
| Balanced | Exact | 18 | 252 | 457 | 555 | 242 | 10 |
| Balanced | Semantic | 2 | 125 | 487 | 572 | 124 | 1 |
| Balanced | Shuffled | 0 | 0 | 0 | 1 | 0 | 0 |
| Skew and reversal | Exact | 5 | 71 | 392 | 544 | 68 | 3 |
| Skew and reversal | Semantic | 0 | 21 | 302 | 571 | 21 | 0 |
| Skew and reversal | Shuffled | 0 | 0 | 0 | 1 | 0 | 0 |

Ready-only, uniform target and query-only passed zero complete groups at
every observation in both schedules. All ready readers generated 576/576
original answers at 48. At 24, balanced exact and semantic ready readers
scored 563 and 568. The ready encoder is separate, though global gradient
clipping can couple step sizes.

* Balanced semantic minus exact retention differences were −48, −15 and
  −55 groups for seeds 6201–6203. The mean was −20.49 percentage points
  (95% graph interval −25.00 to −15.80). Semantic minus shuffled was
  +21.53 points (+18.23 to +25.17).
* With skew, semantic minus exact was −8.16 points (−11.11 to −5.38).
  Semantic minus shuffled was +3.65 points (+2.26 to +5.21), below the
  five-point practical threshold.
* Balancing helped retention in each matched pair, +30.21 points for
  exact and +17.88 for semantic. Both schedules allocate the same total
  counts over 48 steps. They differ in which requests occur when.

Intervals use 2,000 aligned resamples of graph indices with replacement,
conditional on three seeds. They do not quantify generalization to other
seeds, skills or architectures.

## What changed when the answer had to change?

The query chooses between two distinct plausible payloads by agreement
with a binary tag on the reached entity. Changing either bit switches the
answer. Changing both preserves it. These interventions complement changes
of key, relation and needed fact, plus order, inverse ID, irrelevant edge
and equivalent-path controls. The [oracle](../../../sss/suites/ascii_school/dnpa_lookup.py)
independently traverses the path and the [generator](../../../sss/suites/ascii_school/dnpa_binding.py)
verifies the field and contrast. All three payload columns are sampled
without replacement across a table.

At step 24, balanced exact and semantic gates selected the correct field
on all 576 originals. Yet exact generated only 483 correct original answers,
semantic 421. On tag changes both answers were correct 406 and 300 times
respectively, despite 574 and 572 prediction flips. At 48, semantic got
all query and tag pairs right, including 576 correct joint inversions with
zero spurious flips. It still missed three key and two relation pairs,
affecting four groups. The full curves give both-correct counts, flips,
five-token directional log margins, state and gate changes, confidence
Brier score and fit by field.

| Treatment | Original answers at 24, balanced / skew | At 48, balanced / skew | Field NLL at 24, balanced | Field NLL at 24, skew |
|---|---:|---:|---:|---:|
| Exact | 483 / 391 | 573 / 569 | 0.129 / 0.136 | 0.074 / 0.407 |
| Semantic | 421 / 319 | 576 / 576 | 0.230 / 0.222 | 0.091 / 0.874 |
| Shuffled | 46 / 225 | 88 / 240 | 2.003 / 1.959 | 0.164 / 7.269 |
| Uniform | 41 / 57 | 108 / 123 | 1.679 / 1.999 | 1.559 / 1.948 |
| Query only | 45 / 150 | 73 / 160 | 1.417 / 1.149 | 0.468 / 2.563 |
| Ready only | 2 / 2 | 2 / 2 | 3.355 / 3.264 | 3.355 / 3.264 |

NLL is mean nats per token on 96 original graphs per field per seed.
Query-only masks the tag while retaining both candidate payloads. The
tag-only flip therefore makes a complete group impossible for that arm.
Its original-answer accuracy measures the shortcut separately. The uniform
control averages both conflicting encodings. This differs from the v5
uniform allocation of writes.

## Calibration and frozen schedule

The practice/validation pilot used initialization seed 6199 and the seed
6201 frozen router and copy decoder. Choose the first of 16, 24, 32 where
balanced exact clears 48/192 validation groups and beats the larger count
from uniform and query-only by at least 20 groups. Otherwise use 24 and
flag the failed criterion. At 16 exact passed 13 groups. **Step 24 passed**
with 133 against zero for each control. Original answers were 175, 20
and 18 respectively. The same pilot repeated byte-for-byte after making
expanded gradient masking safe on CPU. Training and selection used no
held-out scores. Across the fresh runs, balanced exact still cleared both
controls at 24. Under skew it passed only 71/576, below the pilot's 25%
absolute criterion. The pilot covered the balanced condition only.

The [training and probe adapter](../../../sss_integration/dnpa_binding.py)
uses code revision `dea426c`. Generate fresh tables from offset 60,000
excluding v1–v5 families and editing collisions with the v2 prefix rule.
Use 1,536 practice, 192 validation and 192 held-out graphs. Each has 24
facts, two or three relations and one to three hops. The query bit and
base entity tag are balanced within each requested field. On practice
both schedules use identical tables in identical order. The first 16 of
32 packets per step are eligible for delayed feedback. Use 8/8 eligible
field requests throughout, or 12/4 through 24 and 4/12 thereafter. Both
schedules use 768 eligible packets, 384 per field. Permute the field choices
only within the eligible set for shuffled credit.

Three independent digit encoders emit two additive slots per payload.
A learned four-entry sigmoid gate mixes the two delayed candidates from
the retrieved tag and query. It receives no explicit field supervision.
The frozen v3 router provides a free read for both readers. Every practice
read must recover the scheduled tag. Ready feedback is exact on all 32.
Late exact differentiates the requested five-token loss on the eligible 16.
Early semantic feedback differentiates local squared distance between the
sum of slots and a frozen reference encoding selected with the known
query/tag rule on observed inputs. This is a privileged semantic teacher.
It knows the rule and uses no pending label. The student must learn the gate.
The local objective permits infinitely many slot decompositions. Dense
mixing can update both candidate encoders. Field counts refer to assigned
targets, not isolated optimizer updates.

All arms execute the same main forwards, local target calculation and late
backward. The early arms synchronize a producer step before the late loss.
The pending loss uses the original packet. Use 48 AdamW steps, weight decay
0.01, global norm cap one, rates 0.005 for banks and 0.2 for gate logits.
New weights use seed + 3,000. Instrumented balanced retained groups per
second were 236, 109, 159 exact and 135, 76, 42 semantic. Under skew they
were 57, 31, 51 and 27, 10, 6. Semantic release preceded feedback by about
0.50 ms, with similar total steps around 3.2 ms. Rates include validation,
history, endpoint save and evaluation probes. They exclude generation,
pretraining, warm-up, pilot and reconstruction. This is a single-device
dependency test. There is no demonstrated parallel speedup.

## Reproduction and checks

Use Python 3.12 and torch 2.14.0+cu132. V2 and V3 are the experiment
directories from the [v3 protocol](../dnpa-v3/README.md). Set ROOT to a
fresh path and RESERVE to the free-space floor in bytes. Keep run records
private. The [reducer](../../../sss/suites/ascii_school/dnpa_binding_report.py)
rechecks eligible rows, exact quotas, assignment permutations, chronology
and masks. All 36 reconstructions matched practice records, validation,
weights, optimizer and RNG. The [tests](../../../sss_integration/test_dnpa_binding.py)
cover label isolation, calibration and budgets. The public audit regenerates
inputs and schedules and checks matched rows, counts, retention bounds and
rates. Exact graph intersections require private observations.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_dnpa_binding
mkdir "$ROOT"
for phase in pilot train probe; do
  python -Bu -m sss_integration.dnpa_binding "$phase" "$V2" "$V3" "$ROOT/study" --device cuda --reserve "$RESERVE"
done
python -BS -m sss.suites.ascii_school.dnpa_binding_report "$ROOT/study" "$ROOT/summary"
python -BS -m tools.residual.audit_dnpa_v6
python -BS -m unittest sss_tests.test_dnpa_v6_evidence
```
