# Did changing the question improve retrieval?

**The models retrieved fewer actual values in all three seeds.** Across the 16 rounds, the query treatment solved 62 more fresh questions overall. It gained 72 on other skills and four on missing keys, while losing 14 on keys present in the table. Keep the existing practice policy. Test explicit source-position supervision against a shuffled-position control next.

Each cell shows control followed by query. Counts pool repeated panels, with dependence across seeds and rounds.

| Seed | Present /112 | Missing /16 | Other skills /2560 | Total /2688 | Frozen losses | Frozen gains |
|---|---:|---:|---:|---:|---:|---:|
| 4201 | 59 → 54 | 5 → 6 | 2035 → 2067 | 2099 → 2127 | 500 → 488 | 505 → 491 |
| 4202 | 26 → 18 | 6 → 7 | 2033 → 2073 | 2065 → 2098 | 454 → 401 | 449 → 396 |
| 4203 | 1 → 0 | 4 → 6 | 1816 → 1816 | 1821 → 1822 | 640 → 533 | 633 → 547 |
| Total | 86 → 72 | 15 → 19 | 5884 → 5956 | 5985 → 6047 | 1594 → 1422 | 1587 → 1434 |

The query arm got 28 needle answers right that the control missed and missed 38 the control got right. Mean exact needle answers per panel fell from 2.104 to 1.896 out of eight. Frozen losses and gains count transitions across rounds. The same question may change repeatedly. The net frozen change was −7 versus +12 across the three seeds.

## What changed

Each pair forked the same 30.48M round-768 model and optimizer, saved after one round and resumed for 15. Each treatment changed 672 of 32,768 presentations, preserving label tokens, masks, order and token budgets. Both switched to uniform selection. The control changed values while keeping a question fixed. The treatment repeated one table with different questions. This also changes which source row contains the answer. The experiment cannot isolate the effect of attention or establish the effect of changing selection alone.

[Protocol](../NEEDLE-POSITION.md) · [Skill counts](skills.csv) · Round records for [4201](seed4201.csv), [4202](seed4202.csv) and [4203](seed4203.csv)

## Useful learning per second

Subtract the mean fresh exact count per 168 over [rounds 753–768](../dense768/rounds.csv) from the mean over rounds 769–784. Divide by the sum of both timed invocations, including startup, replay, training, assessment and saves. Exclude the manual verification gap and off-host archiving. Timestamps resolve to seconds. The comparison with the parent is descriptive because practice selection changed and fresh panels rotate. Compare the two arms within each seed.

| Seed | Control seconds | Query seconds | Control gain/s | Query gain/s |
|---|---:|---:|---:|---:|
| 4201 | 88 | 86 | +0.01918 | +0.03997 |
| 4202 | 83 | 86 | −0.00753 | +0.01672 |
| 4203 | 86 | 86 | +0.05305 | +0.05378 |
| Equal-seed mean | 85.67 | 86 | +0.02157 | +0.03682 |

Exploratory only. Three seeds, no blind use or promotion. For a private replay run `python -m tools.residual.needle_effect BANK OUTPUT SEED 784 NEW.csv` against each verified pair and its complete parent. The [time and skill reducer](../../../tools/residual/needle_speed.py) checks each logged round against the saved assessment. Run `python -m tools.residual.needle_speed ARCHIVE 4201 4202 4203` on the sealed archives.

| Seed | Private archive manifest SHA-256 |
|---|---|
| 4201 | `5df9b67dcf685e9873cd9bde123858897914a610e5943cd43ccff305f8c45a52` |
| 4202 | `a392ffa25b550ba2c2afb817127a87b31d0e225e66338a1dd9ca1f0f6e1e93d9` |
| 4203 | `f9cd35534c3307054914e5df7ce7a4152ff369ca21b59679f12db8123780630c` |
