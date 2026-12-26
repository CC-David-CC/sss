# Predicting a delayed reader's use from settled practice

[Evidence index](../DNPA-EVIDENCE.md) · [Curves](curves.jsonl) · [Calibration and paired effects](summary.json) · [Public audit](../../../tools/residual/audit_dnpa_v7.py)

**Forecasting the right use helped relative to shuffling the same forecasts.**
It did not consistently beat waiting for exact credit. Increasing the history
delay from one to eight steps hurt under balanced demand and helped when
one field was initially rare. This experiment changes the information
available for an update. It cannot establish a throughput advantage.

This Level 2 branch of [dnpa.v6](../dnpa-v6/README.md) uses a fresh panel.
Level 0 is unmeasured because the specialist lacks the ASCII chat interface.
All numbers below use 192 held-out graphs shared across three seeds, giving
576 graph and seed pairs per condition. Replays add no observations.

## Fresh delayed-reader groups

Require all 11 whole answers, including the original and ten edits. Retained
means wrong at zero and correct at both 24 and 48. Lost means correct at 24
and wrong at 48. There were no initial complete groups. The skewed schedule
reverses demand immediately after 24. Intervening outcomes are unknown.

| Credit | Balanced 24 | 48 | Retained | Lost | Skew 24 | 48 | Retained | Lost |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Exact | 218 | 545 | 208 | 10 | 91 | 543 | 90 | 1 |
| Known rule | 142 | 576 | 142 | 0 | 28 | 575 | 28 | 0 |
| Learned | 190 | 576 | 190 | 0 | 52 | 576 | 52 | 0 |
| Shuffled | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| Eight-step delay | 143 | 576 | 143 | 0 | 120 | 576 | 120 | 0 |
| Wait when uncertain | 2 | 334 | 2 | 0 | 0 | 247 | 0 | 0 |
| Abstain when uncertain | 0 | 572 | 0 | 0 | 0 | 511 | 0 | 0 |
| Ready only, uniform, query only (each) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

The ready reader scored 574/576 original answers in every condition at
48. For the delayed reader, balanced learned retained 455 original answers
and lost zero, against 442 retained and seven lost for exact. Under skew
these were 378 and zero versus 399 and four. Shuffling under skew lost
243 original answers even though its complete-group losses were zero.

The practical threshold was five percentage points. Intervals are 95%
percentile ranges from 2,000 paired resamples of graph families conditional
on these seeds. Seed differences are counts in order 6201, 6202, 6203.

| Retained group contrast | Balanced difference and interval (pp) | Skew difference and interval (pp) |
|---|---:|---:|
| Learned minus exact | −3.12 [−7.99, 1.91] | −6.60 [−9.72, −3.12] |
| Learned minus rule | +8.33 [5.90, 10.76] | +4.17 [2.43, 6.08] |
| Learned minus shuffled | +32.99 [29.51, 36.81] | +9.03 [6.60, 11.63] |
| Eight steps minus one | −8.16 [−11.28, −5.03] | +11.81 [8.68, 14.93] |
| Wait minus eight steps | −24.48 [−28.12, −21.01] | −20.83 [−24.31, −17.53] |

Learned minus exact was −30, +10, +2 groups under balance and −10, −23,
−5 under skew. Delay changed retention by −8, −22, −17 and +20, +37, +11
respectively. This interaction merits a fresh test. Delaying feedback also
changes the soft targets and early optimizer trajectory.

## Intervention and fit checks

At step 24 on balanced graphs, changing only the query flipped 573 learned
outputs, moved the true-answer margin across zero in the right direction
on 571 pairs and gave 354 both-correct pairs. Exact gave 572, 572 and 358.
Shuffling gave 207, 62 and two. Flipping both tag and query preserves the
answer. Learned gave 456 correct invariant pairs with three spurious flips,
exact 450 with five, shuffled 51 with 138. Each denominator is 576. The
curves also include key, relation, required fact, tag, reorder, alternative
path, renamed IDs and irrelevant edits, with per-field losses.

At 24, mean practice token losses over the preceding eight updates were
0.496 and 0.376 for balanced learned versus 0.290 and 0.289 for exact.
Under skew they were 0.249 and 1.073 versus 0.109 and 0.716. Eight-step
delay under skew yielded 0.449 and 0.834. Early fit differed across fields
and treatments. Final saturation alone cannot identify regularization.

## Protocol and calibration

Code revision `84ff94a`. Use the [generator and oracle](../../../sss/suites/ascii_school/dnpa_binding.py)
with forecast enabled, offset 72,000 and the [family exclusions](../../../sss/suites/ascii_school/dnpa_readers.py)
through v6. Generate 1,536 practice, 192 validation and 192 held-out tables.
Use the v6 one-to-three-hop, 24-fact task with two conflicting payloads
and a third field for the ready reader. Query XOR retrieved tag identifies
the required payload. The frozen v3 router and decoder supply substantial
prior knowledge. This measures use and encoding after retrieval.

On practice and validation alone, use seed 6199 and frozen parent 6201.
Take the first of 16, 24, 32 with at least 48 exact balanced groups and a
lead of at least 20 over both uniform and query-only, otherwise flag failure
and use 24. Exact passed 0, 0, 9, 115, 165, 180 at 0, 8, 16, 24, 32, 48.
Both controls passed zero. Freeze **24** and the schedules before probing
the separate held-out panel. Only balanced coverage was calibrated.

Use 48 AdamW updates of 32 practice packets each, weight decay 0.01, norm
cap one, bank rate 0.005, gate rate 0.2 and seed + 3,000 initialization.
All 32 get exact ready credit. The first 16 qualify for late credit, with
8/8 field requests or 12/4 followed by 4/12. Both schedules have 384
requests per field. Query-only hides the tag from the gate. Ready-only
omits pending credit. Exact waits for the five-token loss derivative.

The [forecast adapter](../../../sss_integration/dnpa_forecast.py) learns
four query/tag frequencies with one pseudocount per field. After feedback,
score the two frozen candidate encodings against the practice answer and
record the lower-loss field. Before feedback, interpolate the candidates
using only prior settled outcomes. Minimize squared distance from the sum
of two output slots to this target. Multiple slot decompositions work.
Rule uses the known selection function. Uniform uses half. Shuffle permutes
the learned probabilities within the eligible rows, preserving their counts.
Soft mixtures can update both encoders.

The practice teacher identified **768/768** fields in every trajectory.
After 16 initial ties the one-step forecast got 752/752 decisions right.
After 128 ties the eight-step version got 640/640. Balanced Brier errors
were 0.0064 and 0.0429 respectively. This easy teacher and small state
space limit transfer claims. Wait and abstain use the eight-step history.
If any confidence falls below 0.9, wait takes late exact and abstain omits
late credit for the batch. This happened for nine balanced and eleven
skewed steps. The delay withholds history while still computing the
reference each step.

## Cost and replay

Forecast steps update before computing the pending loss on the saved
packet. Exact minus provisional is reconciled once at that version for
accounting. No second optimizer update occurs. AdamW trajectories differ.
Every arm pays for shadow calculations on one GPU. Learned release led
feedback by about 0.50 ms. Mean instrumented steps took 3.61–3.76 ms
across arms and schedules. Balanced retained groups per second were
111, 181, 86 learned versus 168, 160, 82 exact. Under skew they were
56, 26, 21 versus 76, 71, 31. Rates include training, validation,
endpoint save and probes. They exclude generation, parent training,
warm-up, pilot, independent replay and archival.

All 60 practice reconstructions checked model, optimizer, RNG and recorded
outcomes. The [reducer](../../../sss/suites/ascii_school/dnpa_forecast_report.py)
independently reconstructs each forecast from its available practice history.
The public audit checks schedule, feedback totals, chronology and rates.
Private masks are required to reconstruct intersections.

Use the environment and V2/V3 parents in the [v6 instructions](../dnpa-v6/README.md#reproduction-and-checks).
Set ROOT to an unused path and RESERVE to the free-space floor in bytes.
Keep private records separate from the two aggregate files.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_dnpa_binding sss_integration.test_dnpa_forecast
mkdir "$ROOT"
for phase in pilot train probe; do
  python -Bu -m sss_integration.dnpa_forecast "$phase" "$V2" "$V3" "$ROOT/study" --device cuda --reserve "$RESERVE"
done
python -BS -m sss.suites.ascii_school.dnpa_forecast_report "$ROOT/study" "$ROOT/summary"
python -BS -m tools.residual.audit_dnpa_v7
python -BS -m unittest sss_tests.test_ascii_levels sss_tests.test_dnpa_v7_evidence
```
