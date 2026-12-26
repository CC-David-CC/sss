# Does the other reader's request help?

**When each reader needs only its own request, hiding the other one
preserved 576/576 transfer groups** under both straight-through (STE)
and soft training. Showing both requests preserved 36 and 87. A less
restrictive control also helped. Shifting the other request during
practice and restoring it for evaluation preserved 228 and 207.
The mask guarantees independence from the hidden request. The shifted
control tests whether practice can reduce interference without that
guarantee. Neither control shows that a model can decide for itself
when sharing information is necessary.

[Generator](../../../sss/suites/ascii_school/dnpa_interference.py) ·
[Oracle](../../../sss/suites/ascii_school/dnpa_compose.py) ·
[Two-view policy](../../../sss_integration/dnpa_interference.py) ·
[Tests](../../../sss_integration/test_dnpa_interference.py) ·
[Summary](summary.json) · [Curves](curves.jsonl)

## Protocol

Branch dnpa.v10 follows [dnpa.v9](../dnpa-v9/README.md). Revision
`985095a`. Use 1,536 new practice tables, 192 validation and 192
held-out. Exclude previous graph families through v9 with the same
repeated-final-edge exclusion on evaluation. Start at offset 108000.
Within every block of 192, permute first request, tag and difference
slot independently for each hop count. Balance each reader's marginal
request and tag across degrees. Each hop has all 64 combinations.
Keep the same four base and four transfer XOR differences as v9.
Only the original request pairs isolate unseen combinations. The
first-reader edit can cross the support boundary. Base and transfer
share the same held-out tables.

Use frozen v3 address and digit models. Retrieve two choices per digit
and one tag. Each reader must XOR its own three request bits with the
tag to assemble three digits. Predict five tokens including stop. Use
the same 7→64→6 GELU network on two views and select the corresponding
three output logits for each reader. Flat sees both requests, masked
sets the other request's centered features to zero, and shifted rolls
the other request by 13 places within each 32-table practice batch.
The shifted policy sees unmodified requests for every evaluation.
Input masking preserves dense tensor dimensions and changes which
weights can receive meaningful input. STE uses hard forward gates and
sigmoid backward. Soft trains with interpolated embeddings. Both use
hard gates at evaluation. Label-free fixed copies request bits. Oracle
receives the correct membership. These are static controls.

Use one matched shuffled epoch, 48 updates of 32 examples, AdamW .01
with .01 weight decay, gradient norm clipping at 1. Same seed-matched
initial weights and order across arms. Check at steps 0, 2, 4, 8, 16,
24, 32 and 48. Pilot 6199 with frozen parent 6201 used validation only.
Choose the first positive checkpoint before 48 with at least 48 flat
soft groups and a lead of 20 over fixed, otherwise use 24 and flag
failure. Soft scored 0, 0, 0, 0, 0, 3, 48, 138 against all zero.
**Step 32 passed and was frozen before main scoring.** The pilot also
matched a split STE restart through 16 from 8.

Score both readers on all eleven inputs per group. Require correctness
on changed keys, relations and required edges, and on the alternative
path, row reorder, relabeling and irrelevant edge. Also flip reader one's
low request bit, invert the tag, and invert the tag and both requests
together. The last preserves both answers. Use free generation including
stop. Keep only groups wrong at 0 and correct at both 32 and 48.
Five percentage points was the exploratory threshold. Report paired
2,000-family-bootstrap intervals conditional on the three seeds, drawing
192 family indices per replicate.

## Transfer

Each count is out of 576 graph-seed pairs, with 192 per seed. The
original column requires both readers on the unedited input. Lost
counts groups passing at 32 and failing at 48.

| Training | Groups at 16 / 24 / 32 / 48 | Original 48 | Kept by seed | Lost | Spurious reader-two flips at 32 / 48 |
|---|---|---:|---|---:|---|
| Flat STE | 3 / 21 / 57 / 105 | 369 | 36, 0, 0 | 21 | 201 / 138 |
| Masked STE | 123 / 309 / 576 / 576 | 576 | 192, 192, 192 | 0 | 0 / 0 |
| Shifted STE | 12 / 132 / 258 / 513 | 561 | 105, 27, 96 | 30 | 87 / 18 |
| Flat soft | 0 / 15 / 96 / 330 | 474 | 75, 12, 0 | 9 | 183 / 54 |
| Masked soft | 201 / 576 / 576 / 576 | 576 | 192, 192, 192 | 0 | 0 / 0 |
| Shifted soft | 0 / 72 / 207 / 576 | 576 | 90, 81, 36 | 0 | 69 / 0 |

Masked minus flat retained +93.75 pp [91.84, 95.66] for STE and +84.90 pp
[82.47, 87.15] for soft. Shifted minus flat gave +33.33 pp [29.69, 37.15]
and +20.83 pp [17.19, 24.48]. At 48 shifted soft caught up to masked
soft on transfer, while the earlier checkpoint distinguishes them.
Even without transfer the base groups retained were 186 for both
flat policies, 576 for both masked policies and 261 and 156 for shifted
STE and soft. Base losses were 57, 27, 0, 0, 36 and 0 respectively.
In both panels fixed got 288 originals and zero groups. Oracle got
576 groups throughout. Neither static arm gained any groups.

At 48 on transfer, changing reader one's request gave 426 both-correct
contrasts and 432 correct reader-two invariances for flat STE. The flat
soft counts were 495 and 519. Both masked policies scored 576 on each.
The mean full-answer margin for the original over changed answer moved
from +14.91 to −18.58 for flat STE, +16.70 to −18.94 for flat soft
and +20.24 to −20.08 for both masked policies. Forcing memberships
produced 576 correct originals throughout at 48. Rolling masks by 73
rows gave 20 and 23 for flat STE and soft and 24 each for masked.
Thus retrieval and decoding support correct copies on these originals.
The comparisons measure a prescribed dependency structure on a narrow
task. No session-lesson score is available for these digit-only models.
They lack a general text interface. Level 0, Mixed66 and blind trials
remain separate.

## Cost and reproducibility

Instrumented transfer groups kept per second were 44.3, 0, 0 for flat
STE and 90.8, 14.6, 0 for flat soft. Masked STE gave 235.7, 237.5,
215.9 and masked soft gave 233.2, 233.1, 233.1. Shifted STE gave 130.4,
33.4, 118.6 and shifted soft gave 109.6, 98.7, 43.8. The denominator
includes training, validation, endpoint save, diagnostics and both
evaluation panels. Learned arms took 0.804–0.889 seconds per seed and
peaked below 119 MiB allocated. Excludes startup, generation, warmup,
parent training, practice reconstruction and archive. The full commands
took about 36 s for training and 46 s for replay. A service restart
interrupted monitoring during an earlier practice attempt. Its timings
were excluded. All 24 arms were rerun from initialization with the same
pilot before held-out scoring. Each replay matched practice events,
validation, optimizer, model and RNG.

Use the same Python 3.12, torch 2.14.0+cu132, frozen parents, single GPU
and reserve convention as v9. The [reducer](../../../sss/suites/ascii_school/dnpa_interference_report.py)
checks private intersections. The [audit](../../../tools/residual/audit_dnpa_v10.py)
checks regenerated digests, scores, masking invariance and aggregate
bounds. Exact intersections require the original receipts or new runs.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_dnpa_interference sss_integration.test_dnpa_compose
mkdir "$ROOT"
for phase in pilot train probe; do
  python -Bu -m sss_integration.dnpa_interference "$phase" "$V2" "$V3" "$ROOT/study" --device cuda --reserve "$RESERVE"
done
python -BS -m sss.suites.ascii_school.dnpa_interference_report "$ROOT/study" "$ROOT/summary"
python -BS -m tools.residual.audit_dnpa_v10
python -BS -m unittest sss_tests.test_ascii_levels sss_tests.test_dnpa_v10_evidence
```
