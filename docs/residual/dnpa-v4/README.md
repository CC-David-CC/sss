# Does partial feedback improve learning from an overlapping packet?

[Evidence index](../DNPA-EVIDENCE.md) · [Results](summary.json) · [Curves](curves.jsonl) · [Public checks](../../../tools/residual/audit_dnpa_v4.py)

**The ready reader already retained 575 of 576 seed-graph groups.** This
leaves little room to detect additional benefit. Forecasting the late
reader's use identified the right terminal row on 383, 384 and 383 of
384 held-out requests. Uniform weighting and shuffled requests retained
the same groups. We cannot attribute the native result to selective use.

| Pending contribution | Groups at step 24 | Groups retained at 96 and 192 | Mean final value rank |
|---|---|---|---:|
| Zero (ready only) | 183 / 180 / 187 | 192 / 192 / 191 | 13.14 |
| Exact | 189 / 186 / 190 | 192 / 192 / 191 | 14.06 |
| Exact delayed one update | 173 / 172 / 162 | 192 / 192 / 192 | 13.17 |
| Whole packet DNI | 138 / 161 / 185 | 171 / 191 / 190 | 12.90 |
| Reader edge | 155 / 188 / 186 | 154 / 171 / 188 | 12.41 |
| Edge with shuffled request | 172 / 184 / 188 | 178 / 185 / 192 | 13.36 |
| Edge with 24 teacher steps¹ | 155 / 188 / 186 | 188 / 186 / 192 | 12.28 |
| Forecast use + semantic alignment | 189 / 192 / 184 | 192 / 192 / 192 | 19.78 |
| Shuffled use + alignment | 189 / 192 / 181 | 192 / 192 / 192 | 20.05 |
| Uniform alignment | 189 / 192 / 184 | 192 / 192 / 192 | 20.12 |

¹ The derivative teacher is on for 24 updates of 32 tables. Use supervision
continues throughout. Values follow seeds 6201, 6202 and 6203, each out of
192 graphs. Rank is the exponential entropy of centered squared singular
values over all 256 value encodings.

Relative to ready-only, retained groups fell 10.76 percentage points for
the edge predictor (95% graph interval −13.54 to −8.33) and 3.99 for whole
DNI (−5.56 to −2.43). The native change was +0.17 (0 to +0.52), below
the prespecified +5 point threshold. The intervals resample 192 graph
indices jointly across treatments and seeds 2,000 times. They condition
on these three seeds. At 192 updates the edge arm scored 384/384 on each
practice fit panel but lost groups earlier. Its final mean per-example
cosine with pending credit was −0.003. The use head can identify where a
read occurs while predicting a poor update.

At step 24, starting from each arm's own weights and AdamW moments, the
native update reduced pending-reader practice loss by 0.000851 nats/token
and held-out loss by 0.000230 versus a ready-only step. Uniform reduced
them by 0.000521 and 0.000176. The edge update increased both by about
0.00008. These local contrasts average three seeds. They cannot isolate
a treatment effect across different incoming states. See the branch fields
for step directions and all later contrasts. All shadow updates use practice.

## Protocol and replay

Revision `1e2f780` uses the [fresh graph generator](../../../sss/suites/ascii_school/dnpa_readers.py),
[paired edits](../../../sss/suites/ascii_school/dnpa_pairs.py) and
[independent oracle](../../../sss/suites/ascii_school/dnpa_lookup.py).
Start at index 36,000. Exclude v1–v3 families and apply the v2 prefix and
swap rules. Each panel has two different requests per table with distinct
terminal destinations. Of 1,536 practice and 192 each validation and
held-out tables, two thirds share at least one edge across readers. Both
read the same 24-row packet. Use the v3 router-only endpoint and decoder
frozen, reset the producer with seed + 1,000, and retain the v2 encoder
as an input-only semantic reference. This tests relearning a compatible
encoding with a pretrained decoder. The two requests draw from the same
value distribution and the semantic arms have a privileged frozen anchor.

The [reader implementation](../../../sss_integration/dnpa_readers.py)
alternates which reader is ready. Each gets its own detached view and mean
five-token loss. The ready contribution is exact. The other request and
the shared prefix are available, but its answer, completed read and loss
are withheld until after early updates. Each contribution is scaled by
1/(2 × batch size). Exact waits for both. Delayed computes the pending
parameter derivative at its original version and uses it once on the next
update, leaving the last queued contribution unapplied. All other arms
synchronize the producer update before executing the second reader. The
reference ledger checks provisional + (exact − provisional) once per
execution, version, packet batch and pending identity. This check does
not apply a second update or imply matching AdamW trajectories.

Whole DNI maps the packet to a pending derivative without request context.
Edge uses packet state, requested node and operation, task length, consumer
identity, graph degree and prefix to predict a read derivative and distribute
it with forecast weights. Shuffled controls roll terminal requests one table.
The native head learns the observed terminal address after settlement.
It weights a local squared distance to frozen input encodings before the
pending forward pass. No pending derivative trains this head. Uniform uses
1/24 per row. Shadow heads run even in controls. Exact late derivatives
are observed in every arm for accounting. Private records bind each table
index and reader to the two losses, credit norms, residual norm, dot product,
predicted and actual use. Full tensors can be reconstructed by practice replay.

Use AdamW at 0.001 for producer and 0.003 for heads, weight decay 0.01,
separate norm caps one, 192 steps of 32 paired tables, four permutations.
Score 0, 24, 48, 96, 192. Retention requires failure at zero and success
at both 96 and 192. Groups include all seven interventions plus the first
query. See the index for flips, correct invariance and sequence margins.
The [independent probe](../../../sss_integration/dnpa_reader_probe.py)
replayed all 30 trajectories, including per-table records, initial and
checkpoint identities, validation scores, optimizer, queued credit and RNG.
It also compares the two separate gradients to joint backward.

The native producer finished at mean 2.85 ms after step start, 1.23 ms
before feedback. Its whole step took 4.71 ms versus 3.99 ms for exact.
Native retained 270, 274 and 266 fresh answers per measured second. Exact
retained 299, 306 and 305. Rates include training, validation, logging,
endpoint save and held-out probes. They exclude graph setup, warm-up,
parent training, post hoc replay and shadow branches. The first ready-only
probe incurred cold startup. Single-device synchronization and instrumentation
preclude parallel speed claims.

Use Python 3.12 and torch 2.14.0+cu132, V2 and V3 pointing to the experiment
directories from the [v3 reproduction steps](../dnpa-v3/README.md).
Set ROOT to a fresh directory and RESERVE to the free-space floor in bytes.
Keep the per-execution files private. The [trainer](../../../sss_integration/dnpa_reader_train.py)
and [reducer](../../../sss/suites/ascii_school/dnpa_reader_report.py)
run separately. The [tests](../../../sss_integration/test_dnpa_readers.py)
change hidden answers and check step order, one-step lag, split restart and reconciliation.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_dnpa_readers
mkdir "$ROOT"
python -Bu -m sss_integration.dnpa_reader_train "$V2" "$V3" "$ROOT/experiment" --seed 6201 6202 6203 --device cuda --reserve "$RESERVE"
python -Bu -m sss_integration.dnpa_reader_probe "$V2" "$V3" "$ROOT/experiment" --seed 6201 6202 6203 --device cuda
python -BS -m sss.suites.ascii_school.dnpa_reader_report "$ROOT/experiment" "$ROOT/summary"
python -BS -m tools.residual.audit_dnpa_v4
python -BS -m unittest sss_tests.test_dnpa_v4_evidence
```

Public checks regenerate the three panels and schedule, verify v3 parent
identities, counts, chronology, rates and retention bounds. Full retention
intersections and bootstrap draws need private outcomes.
