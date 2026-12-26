# When demand reverses, which field is ready?

[Evidence index](../DNPA-EVIDENCE.md) · [Curves](curves.jsonl) · [Summary](summary.json) · [Audit](../../../tools/residual/audit_dnpa_v5.py)

**Uniform field coverage retained 345 reversed-demand groups. Requested
and shifted coverage each retained 161. The gap was already present at
the switch.** Both uniform and requested lost zero reversed groups between
updates 24 and 48. Each finished with 575/576 complete groups under reversed
demand. Ready-only feedback retained zero delayed groups.

## Coverage at the switch

Each column below has the same 576 graph-seed combinations, 192 graphs
times three seeds. Each group requires the original and seven edits to pass.
This additional diagnostic reconstructs two field scores from the existing
private group masks. With zero-based graph index i, original demand uses
field 2 when `(i // 6) % 4 == 3` and field 1 otherwise. Reversed demand uses
the other field. For each checkpoint and seed, take the original mask for
field 1 on the first 18 rows of every 24 and the reversed mask on the last
six. Take the complementary mask for field 2. Sum across rows and seeds.
Count losses and gains by comparing the same reversed-demand mask entries
at 24 and 48. No new model evaluations or selection decisions enter this check.

| Treatment | Field 1 at 24 | Field 2 at 24 | Field 1 at 48 | Field 2 at 48 | Reversed losses | Reversed gains |
|---|---:|---:|---:|---:|---:|---:|
| Ready only | 0 | 0 | 0 | 0 | 0 | 0 |
| Exact | 509 | 152 | 547 | 549 | 12 | 311 |
| Uniform | 342 | 334 | 575 | 575 | 0 | 230 |
| Requested | 493 | 51 | 575 | 575 | 0 | 414 |
| Shifted | 523 | 42 | 575 | 575 | 0 | 414 |
| Adaptive | 441 | 170 | 426 | 575 | 20 | 318 |

## Before and after the switch

Complete groups out of 576 under **original / reversed** demand. Both panels
are observed throughout. Practice reverses immediately after step 24.
Retention requires failure at initialization and success at both 24 and 48.

| Treatment | 8 | 16 | 24 | 32 | 48 | Retained |
|---|---:|---:|---:|---:|---:|---:|
| Ready only | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Exact | 6 / 1 | 240 / 79 | 414 / 247 | 480 / 442 | 550 / 546 | 401 / 235 |
| Uniform | 0 / 0 | 44 / 57 | 331 / 345 | 550 / 550 | 575 / 575 | 331 / 345 |
| Requested | 1 / 0 | 106 / 29 | 383 / 161 | 530 / 492 | 575 / 575 | 383 / 161 |
| Shifted | 0 / 0 | 87 / 23 | 404 / 161 | 536 / 471 | 575 / 575 | 404 / 161 |
| Adaptive | 0 / 0 | 117 / 41 | 374 / 237 | 455 / 399 | 466 / 535 | 313 / 217 |

The always-ready reader retained 562 groups in each arm except exact (561).
Full per-reader trajectories, true-answer log margins, correct contrasts,
invariance, flips, state distances, token NLL, confidence and Brier scores
are in the curves. Confidence is the model probability of its own greedy
five-token sequence. The Brier score compares this to whole-answer success.
At 24 the mean reversed Brier scores were 0.074 uniform and 0.169 requested.
A low Brier score can also reflect consistently low confidence in wrong
answers, as in the ready-only arm.

## Allocation and cost

Each triple follows seeds 6201, 6202 and 6203. Field 1 writes are out of
384 available per half per seed. The remaining writes go to field 2 except
in ready-only, which applies none. Rates use newly retained whole groups.

| Treatment | Field 1 before | Field 1 after | Reversed retained per measured second |
|---|---|---|---|
| Ready only | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| Exact | 289, 290, 291 | 88, 102, 97 | 255, 256, 126 |
| Uniform | 192, 192, 192 | 192, 192, 192 | 397, 321, 232 |
| Requested | 289, 290, 291 | 88, 102, 97 | 191, 143, 109 |
| Shifted | 287, 286, 285 | 104, 90, 95 | 160, 163, 118 |
| Adaptive | 381, 198, 196 | 8, 0, 0 | 116, 275, 201 |

Requested minus uniform was −76, −64, −44 reversed retained groups
(−31.94 percentage points, 95% graph interval −38.19 to −25.87).
Requested minus shifted was +11, −7, −4 (0 points, −2.78 to +2.78).
The prespecified practical difference was five points. Resample 192 graph
indices jointly across arms and seeds 2,000 times, conditional on the three
seeds. Exact followed request skew. **There is no balanced exact arm here.**
The uniform comparison changes exposure. Shifting across the entire batch
also changes exposure within the eligible half. Requests are randomized
independently of payload. The study cannot establish evidence-based selection.

## Protocol and reproducibility

Use revision `0fbfab5`. The [generator](../../../sss/suites/ascii_school/dnpa_fields.py)
uses [fresh regular graphs](../../../sss/suites/ascii_school/dnpa_readers.py)
starting at 48,000 with v1–v4 family exclusions and the v2 prefix rule.
Each entity carries three independently sampled fields, unique within
a field and table. Each reader uses the same free terminal row from the
frozen v3 router. The [oracle](../../../sss/suites/ascii_school/dnpa_lookup.py)
checks the destination and the generator verifies its payload by traced
row. ID relabeling transports payloads through the inverse map. Key,
relation and necessary swaps must change each answer. Order, ID, irrelevant
and alternative-path edits must preserve it.

The [trainer](../../../sss_integration/dnpa_field_train.py) resets three
independent 30→256→256 digit encoders with seed + 2,000. Each emits two
128-dimensional slots. The decoder and semantic objective depend on their
sum, so equal and opposite offsets give equivalent intermediate states.
Use the frozen v3 copy decoder. AdamW uses 0.005, decay 0.01, global norm
cap one. Run 48 updates of 32 practice graphs without replacement.
Validation and held-out each contain 192 graphs. Check 0, 4, 8, 16, 24, 32, 48.
The first 192 practice graphs measure fit and may be unseen early on.

All arms execute two reader losses, a frozen semantic encoding on 16
eligible rows, and a post-update practice check. Exact waits for pending
loss and applies 16 true derivatives. Early arms step before pending loss.
The semantic forecast uses the frozen encoder of the observed field as a
local squared-error target. It has access to a pretrained input representation.
Uniform balances the two fields, requested follows the actual request and
shifted rolls it 16 places. These use the first 16 packets. Adaptive selects
16 by a moving average of prior settled practice loss reductions (weight
0.25, zero initialization, ties by row). Its estimate includes all observations
of each field even when no credit was applied. This can starve fields.
Demand is 24 to 8 then 8 to 24 each batch. Timing adds training, validation,
history, endpoint save and held-out probes. It excludes parent training,
warm-up, generation, and replay. Short instrumented windows include startup
noise and cannot measure deployment throughput.

Use Python 3.12 and torch 2.14.0+cu132. Set V2 and V3 to the experiment
directories from [v3](../dnpa-v3/README.md), ROOT to a new directory and
RESERVE to the free-space floor in bytes. All 18 [practice replays](../../../sss_integration/dnpa_field_probe.py)
matched every selection, practice gain, checkpoint identity and final state.
The [reducer](../../../sss/suites/ascii_school/dnpa_field_report.py)
reconstructs choices from prior gains only. Keep masks and states private.
[Tests](../../../sss_integration/test_dnpa_fields.py) perturb delayed labels,
check slot equivalence and count eligible writes. The public audit checks
panel identities, orders, allocation bounds, counts, effects and rates.
Exact intersections require the private replay files.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_dnpa_fields
mkdir "$ROOT"
python -Bu -m sss_integration.dnpa_field_train "$V2" "$V3" "$ROOT/experiment" --device cuda --reserve "$RESERVE"
python -Bu -m sss_integration.dnpa_field_probe "$V2" "$V3" "$ROOT/experiment" --device cuda
python -BS -m sss.suites.ascii_school.dnpa_field_report "$ROOT/experiment" "$ROOT/summary"
python -BS -m tools.residual.audit_dnpa_v5
python -BS -m unittest sss_tests.test_dnpa_v5_evidence
```
