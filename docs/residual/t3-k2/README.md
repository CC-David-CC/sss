# Differentiating two of three passes

K2 saved about 458–469 training seconds per seed relative to full K3.
It missed the predeclared five percentage point tolerance on **both**
the 675-case Level 0 panel and the 168 fresh cases in every seed.
All three K2 runs finished with higher practice loss. The savings come
with materially worse fit at this budget.

[Matched training and lookup results](k2.json) · [Audit](../../../tools/residual/audit_t3_middle.py) ·
[Tests](../../../sss_tests/test_t3_k2_evidence.py) · [Original K1/K3 study](../t3-lookup-v1/README.md)

These are 30,482,944-parameter scratch runs, independent of the 3072
parents. Seeds in each cell are 5211, 5212, 5213. Each round sampled
eight fresh cases per skill. Familiar uses the same eight round-one
practice cases per skill. Level 0 uses the same 675 validation cases
and exact causal grader throughout. None qualified.

| K2 round | Level 0 /675 | Fresh /168 | Familiar /168 |
|---:|---|---|---|
| 1 | 18, 8, 5 | 4, 2, 1 | 2, 4, 2 |
| 4 | 2, 2, 0 | 1, 0, 0 | 0, 0, 0 |
| 8 | 0, 1, 2 | 0, 0, 0 | 0, 0, 0 |
| 12 | 0, 1, 3 | 0, 0, 2 | 0, 0, 1 |
| 16 | 2, 18, 10 | 2, 3, 2 | 0, 1, 1 |

| Round 16 contrast | Level 0 | Fresh | Retained Level 0 from 15 |
|---|---|---|---|
| K2 minus K1 | +2, +15, +9 | +2, +3, +1 | 0, +3, +2 |
| K2 minus K3 | −57, −56, −62 | −19, −9, −15 | −22, −23, −28 |

K2 retained 0, 3, 2, gained 2, 15, 8 and lost 0, 4, 0 on Level 0
from 15 to 16. Seed 5213 had lost 16 just one round earlier. Equality
accounted for 15 of the 30 final successes across seeds. Lookup,
tool-box and tool-pair all scored zero on Level 0 and fresh at 16.
Fresh examples change each round, so item-level fresh retention is
unknown. Three paired seeds give limited information on uncertainty.

The final practice losses were 1.779, 1.139, 1.366. Training took
1,647, 1,649, 1,650 seconds, with launch through final save taking
2,145, 2,141, 2,151 seconds including evaluation and checkpoint waits.
Median training and separate 32-token decode rates over 48 observations
were 3,318 and 26.24 tokens/s. Peak allocated training memory was
2,708 MiB. K2 ran later than both references under variable storage
load. Timings exclude archival and subsequent scoring. Measured at equal
steps, this does not establish an equal-time ranking.

## Causal replay and reproduction

Use the [original reproduction procedure](../t3-lookup-v1/README.md#reproduction)
at training revision `76d2ee5`, setting k to 2 and stopping at 16.
Use three passes through the same eight blocks with credit through the
last two. Keep 1,024 AdamW updates, 5,469,389 nonpadding input tokens,
the same initial weights, schedules and per-seed devices. All 48
practice selections, token totals, familiar and fresh panel identities
matched the prior arms. The [reducer](../../../tools/residual/t3_middle.py)
also reconciles per-skill transitions against private receipts.

Reuse the original [generator](../../../sss/suites/ascii_school/t3_lookup.py),
[oracle checks](../../../sss_tests/test_t3_lookup.py) and 18 tables per
tool condition with no recalibration. At one, two and three inference
passes there were zero correct originals for every K2 endpoint in both
conditions. The contrast against prior K1 and K3 groups is zero throughout.
The 2,000 paired table resamples all return zero at three passes.
The diagnostic cannot distinguish the treatments here. Replayed tables
add no independent observations. Full margins and flips are in the
aggregate file. See the [separate session lesson assessment](../../session-lessons/README.md)
for development plan generation and forced verdict choices.

Use revision `eb6c9a0` for the round-16 probe and reduction. Keep
original K1/K3 private receipts in OUT. Score verified, read-only
checkpoint copies per seed. Run public checks at the report revision.

```sh
CUDA_VISIBLE_DEVICES="$CARD" python -Bu -m sss_integration.ascii_t3_lookup "$COPY/slot0.pt" "$OUT/t3-$seed-2.json" --seed "$seed" --k 2 --split heldout --device cuda
CUDA_VISIBLE_DEVICES="" python -B -m tools.residual.t3_middle "$OUT" --bank "$BANK" --out "$OUT/k2.json"
python -BS -m tools.residual.audit_t3_middle
python -BS -m unittest sss_tests.test_t3_middle sss_tests.test_t3_k2_evidence
```

[Round-32 continuation pinning](ENDPOINTS.md) uses separate copies.
