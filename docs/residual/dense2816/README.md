# Dense 30M through round 2816

![Learning curves](curves.svg)

The latest 64 rounds averaged 135.08/168 fresh answers (80.40%). Across rounds 2433–2816 the three fitted slopes averaged +0.68 fresh answers per 1,000 runner seconds. The previous overlapping window averaged +0.83. The scheduled plateau check remains at 4096.

| Seed | Last 64 fresh /168 | Frozen /675 | Last 64 runner seconds | 384-round fresh slope per 1,000 s |
|---|---:|---:|---:|---:|
| 4201 | 137.47 | 548.39 | 206 | +0.14 |
| 4202 | 134.98 | 534.19 | 206 | +1.38 |
| 4203 | 132.78 | 532.42 | 208 | +0.52 |

![Fresh gaps](transfer-gap.svg)

[Transfer by seed](transfer-gap.csv) · [Skill slopes](skill-trends.csv) · [Timing](speed.csv) · [Checkpoints](sources.json)

Counting and needle retrieval had positive slopes across all three seeds. Lookup declined across all three with 7.43% fresh accuracy versus 96.20% familiar. See the [depth coverage audit](../dense2048/README.md) before interpreting path scores.

[Zero episodes](zero-runs.csv) over rounds 2305–2816 include 26 paired-call and 18 Weather events, 11 coincident. All returned to at least 75% frozen within one round. Three bracket events include one requiring two rounds. See [definitions](../dense2560/README.md). These screens use repeated observations and cannot establish a ceiling.
