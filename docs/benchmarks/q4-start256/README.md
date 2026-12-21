# What four-bit training retains after 256 rounds

[Per-seed outcomes](summary.csv) · [Frozen item stability by skill](stability.csv) · [Checkpoint identities](proofs.json) · [Source hashes](manifest.json) · [First 32 rounds](../q4-start32/README.md) · [Explorer](../../residual/README.md)

**Keeping an FP32 master copy made a large difference to stable answers.** Across the three seeds the master method kept 223.3 frozen answers consistently right, direct Q4 kept 129.7 and streaming kept 139.0. Streaming used the least memory. It also overtook direct Q4 on fresh questions in all three seeds after trailing early on.

## What the same practice bought

Read each final column of scores in seed order 4201, 4202, 4203. Every run used the 30,482,944-parameter dense model, 16,384 full AdamW updates, 524,288 examples and 87,515,360 training tokens. Links open the learning curves.

| Training method | Frozen correct at round 256 of 675 | Mean frozen of 675 | Familiar of 168 | Fresh of 168 | Stable of 675 | Lost per round | Peak MiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [BF16 compute with FP32 weights](../uniform256/curves.svg) | 434 / 431 / 411 | 418.29 | 131.38 | 105.60 | 221.3 | 52.98 | 1,060.1 |
| [Q4 with FP32 master](q4-master/curves.svg) | 421 / 416 / 428 | 413.62 | 127.40 | 106.85 | 223.3 | 51.54 | 1,200.2 |
| [Direct Q4](q4-direct/curves.svg) | 347 / 331 / 376 | 343.46 | 93.27 | 87.62 | 129.7 | 62.54 | 1,079.4 |
| [Streamed Q4](q4-stream/curves.svg) | 355 / 375 / 382 | 365.90 | 97.44 | 93.19 | 139.0 | 66.52 | 421.6 |

Means cover rounds 241–256 and weight the three seeds equally. Stable counts the same items right on all 16 assessments. Lost counts previously correct frozen items missed on the next assessment. Familiar measures questions from the first practice round. Fresh measures eight new questions per skill per round. These outcomes share training histories. The 48 assessments per method are dependent.

| Difference in fresh answers per round | 4201 | 4202 | 4203 |
| --- | ---: | ---: | ---: |
| Q4 master minus BF16 | −4.9375 | −0.8125 | +9.5000 |
| Streamed minus direct Q4 | +7.0000 | +7.3750 | +2.3125 |

Seed 4203 accounts for the master's apparent mean advantage over BF16. Three seeds leave the comparison uncertain. The larger gap between direct and streamed methods is concentrated in a few skills. For example, extracting a list item improved from 3.40 to 6.98 fresh answers out of eight. Lookup remained weak for all four methods at 0.29 to 0.67 out of eight. See the [BF16](../uniform256/skills.csv), [master](q4-master/skills.csv), [direct](q4-direct/skills.csv) and [streamed](q4-stream/skills.csv) skill histories.

## Cost and interpretation

Direct Q4 starts updates from decoded four-bit matrices and uses stochastic rounding. The master method retains FP32 weights and rounds to nearest. Streaming additionally uses BF16 gradient sums and moments and recomputes intermediate activations. These comparisons bundle several changes. Separating them needs a matched experiment. All four methods update the entire model from initialization. The [continuation study](../../ASCII-PRECISION.md) answers a different question.

Streamed Q4 peaked at 382.9 MiB in training and 421.6 MiB in evaluation. Its maximum allocation across the two phases was about 60% below the BF16 control. The control records only the overall peak. Measurements cover PyTorch tensor allocations. They exclude host RAM and other jobs. Concurrent GPU work on llm-60 affected elapsed times. Observed training rates averaged 108,177, 65,213, 63,233 and 47,078 tokens/s in table order. See the per-seed CSV for cumulative training seconds and median uncached decoding rates.

**All four methods were still improving.** Comparing rounds 193–256 with 129–192, average fresh gains were 3.00, 4.17, 4.06 and 4.95 percentage points in table order. Each seed improved on both panels. The [registered check](../../ASCII-CEILING.md) requires both upper bounds below one percentage point at two successive looks. No method passed that screen. This checkpoint remains research-only. No blind examples were used.

## Reproduce or audit

Follow the [balanced training instructions](../q4-start32/README.md) and extend the independent stop points to 2, 32, 128 and 256 using the same run directory for each method and seed. The training runner warms up to 0.00055 over 64 steps, then holds. AdamW uses betas 0.9 and 0.95, with decay 0.1. Use a dedicated allocation and new output roots. Preserve prior runs.

For a private receipt audit, set ROOT to a sealed independent copy containing reference/uniform256.json and one directory per method and seed, for example q4-direct/4201. Each contains baseline.json, head.json, slot0.pt, slot0.sha256 and r000001 through r000256 with training.json and assessment.json. BANK is the original pinned SSS bank. OUT must be absent. Run the following from the repository root.

```sh
python3 -m tools.residual.scratch_receipt "$ROOT" "$BANK" q4 "$OUT"
```

The audit binds the published reference to its archived export, checks all nine decoded candidate identities and AdamW states, reconciles frozen item transitions and verifies matched initial weights, selection hashes, fresh panel hashes and cumulative tokens. The reference supplies previously published stability totals. Private training state stays outside Git.

The public aggregate tests need only Python and the checkout. They verify the 32-round publication against the beginning of all twelve histories, check paired records and recompute the plateau and skill totals.

```sh
python3 -m unittest sss_tests.test_scratch_windows
```
