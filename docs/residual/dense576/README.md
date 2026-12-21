# ASCII School at round 576

![Dense learning curves](curves.svg)

[Round metrics](rounds.csv) · [Skill counts](skills.csv) · [Paired windows](windows.csv) · [Sources](sources.json) · [Prior decisions](decisions.json)

The 30.48M dense model continued the [adaptive 512-round study](../DENSE512.md). The table compares mean exact answers in rounds 449–512 and 513–576. All three seeds gained frozen answers. Fresh results varied by seed.

| Seed | Fresh before /168 | Fresh after | Frozen before /675 | Frozen after | Mean lost per round before → after |
|---|---:|---:|---:|---:|---:|
| 4201 | 126.31 | 128.13 | 505.97 | 510.86 | 37.02 → 36.27 |
| 4202 | 127.23 | 127.00 | 500.98 | 508.77 | 32.22 → 31.70 |
| 4203 | 103.80 | 105.91 | 414.41 | 422.89 | 51.94 → 48.30 |

Math gained 6.25 percentage points on fresh questions, story gained 5.14 and primer gained 3.71. All three seeds improved in each. Wildcard lost 2.60 points overall despite a frozen gain of 1.61. Lookup changed by −0.07 fresh points while familiar accuracy grew by 2.60 points. Needle retrieval gained 6.38 familiar points and lost 0.52 fresh points.

These descriptive comparisons use 512 fresh presentations per skill per seed per window. Repeated questions, rounds and shared panels are dependent. No plateau decision was added. All five prior decisions and the full earlier history were reproduced. The next scheduled check is 1,024 rounds.

Follow the [archive procedure](../DENSE512.md#continuing-between-scheduled-checks) and run `python -BS -m tools.residual.dense_windows REPORT/skills.csv NEW.csv 576` on the resulting report.
