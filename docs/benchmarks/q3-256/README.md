# Q3 from scratch through round 256

**Increasing gradient sum precision alone left the 30.48M model unstable.** In every run, at most one of the 675 frozen questions stayed correct for all 16 final rounds. The [uniform BF16 compute control](../uniform256/curves.svg) with FP32 weights retained 225, 233 and 206 on those same seed panels.

| Gradient sums and learning curve | Frozen correct by seed / 675 | Fresh correct by seed / 168 | Stable by seed / 675 | Mean fresh / 168 |
|---|---|---|---|---:|
| [Q4](q3-sum4/curves.svg) | 91 / 61 / 64 | 21 / 11 / 20 | 0 / 0 / 1 | 18.85 |
| [Q8](q3-sum8/curves.svg) | 72 / 55 / 90 | 14 / 9 / 20 | 0 / 0 / 0 | 16.38 |
| [BF16](q3-bf16/curves.svg) | 61 / 59 / 90 | 14 / 16 / 28 | 0 / 0 / 1 | 17.81 |
| [FP32](q3-fp32/curves.svg) | 65 / 53 / 76 | 13 / 13 / 13 | 1 / 1 / 0 | 17.21 |

Each triple follows seed order 4201, 4202, 4203. Frozen and fresh counts are round 256. Stable and mean fresh cover rounds 241–256. Each seed used the same initial Q3 packing across methods. Each run processed 87,515,360 tokens in 16,384 updates. Shared GPU timings are descriptive. The three seeds do not establish a winner or a Q3 learning ceiling.

The next question is whether changing initialization and scale selection improves retention. [Switching from a trained Q1 model](../../residual/TRANSFER-RATES.md) is a separate continuation study.

[Signed matrix and graphs](../../residual/signed-long-256/README.md) · [All seeds and resource measurements](summary.csv) · [Per-skill retention](stability.csv) · [Provenance](proofs.json) · [Checksums](manifest.json)
