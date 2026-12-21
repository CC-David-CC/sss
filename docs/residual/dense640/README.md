# Dense training through round 640

![Learning curves through round 640](curves.svg)

[All rounds](rounds.csv) · [Per-skill counts](skills.csv) · [Window changes](windows.csv) · [Retrieval diagnostics](needle.csv) · [Archive receipts](sources.json) · [Scheduled decisions](decisions.json)

The 30.48M dense model improved its average fresh score in every seed between rounds 513–576 and 577–640. Mean losses of previously correct frozen answers declined in all three. These are descriptive observations. The plateau decision history remains unchanged through 512.

| Seed | Fresh /168 before → after | Frozen /675 before → after | Lost per round before → after |
|---|---:|---:|---:|
| 4201 | 128.13 → 128.67 | 510.86 → 514.06 | 36.27 → 35.53 |
| 4202 | 127.00 → 127.64 | 508.77 → 508.45 | 31.70 → 30.64 |
| 4203 | 105.91 → 108.20 | 422.89 → 425.92 | 48.30 → 45.77 |

## Retrieval diverged across seeds

| Seed | Fresh key present, out of 448 before → after | Fresh key absent, out of 64 before → after |
|---|---:|---:|
| 4201 | 202 → 250 | 27 → 17 |
| 4202 | 54 → 75 | 18 → 15 |
| 4203 | 0 → 0 | 10 → 12 |

Present-key success rose from 256 to 325 per 1,344 attempts, while missing-key detection fell from 55 to 44 per 192. Across all 640 rounds seed 4203 still had zero present-key hits in 4,480 fresh attempts. Its two additional needle hits in the latest window came entirely from recognizing absence. The same fresh questions are shared across seeds within each round.

Fresh needle accuracy rose 3.78 percentage points overall. Separate table lookup declined 0.78 points. Variable tracking improved 3.12 points, with gains in every seed. Paired tool calls fell 1.04 points, with declines in every seed. The skill differences were selected after inspection and require replication.

Reproduce with the [interim archive procedure](../DENSE512.md#continuing-between-scheduled-checks) at 640 and [needle replay](../NEEDLE-POSITION.md) with `--end 640 --report docs/residual/dense640`. Run `python -BS -m tools.residual.dense_windows docs/residual/dense640/skills.csv NEW.csv 640` to reproduce the two-window skill comparison.
