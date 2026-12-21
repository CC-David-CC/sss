# Three dense seeds through round 2304

![Learning curves](curves.svg)

Mean fresh score reached 134.51 of 168 (80.06%) for rounds 2241–2304. The last 384 rounds gave a fitted mean of **1.36 additional fresh answers per 1,000 runner seconds**. The three slopes were 0.69, 0.71 and 2.69. These overlapping trend estimates are descriptive. The next scheduled decision remains at round 4096.

| Block end | Fresh mean /168 | Fresh change per 1,000 runner seconds | Frozen gains | Frozen losses | Lookup gains continuously right through +32 |
|---|---:|---:|---:|---:|---:|
| [2176](../dense2176/turnover.csv) | 134.19 | +3.09 | 5,102 | 5,186 | [0/130](../persistence/2176.csv) |
| [2240](../dense2240/turnover.csv) | 133.42 | −3.82 | 5,100 | 5,059 | [0/115](../persistence/2240.csv) |
| [2304](turnover.csv) | 134.51 | +5.35 | 5,011 | 4,990 | [0/127](../persistence/2304.csv) |

Each row compares the 64-round mean with its predecessor, dividing each seed's difference by its own elapsed runner seconds before averaging. The longer fit uses six block means and their time midpoints. Runner time includes evaluation and saving. It excludes archive transfers.

Lookup stayed fragile. Of 372 wrong-to-right events in the first halves of these blocks, 86 were right at +32, zero were right at every intervening check. Events repeat across items. The latest block scored 129/1,536 fresh lookup examples. Primer and math contributed 103 of the net 209 extra fresh hits. Seed 4203 gained four fresh hits and lost 26 frozen answers at the endpoint.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Frozen net |
|---|---:|---:|---:|---:|
| 4201 | 137.81 | 548.91 | 204 | +26 |
| 4202 | 134.33 | 528.58 | 202 | +21 |
| 4203 | 131.38 | 529.69 | 208 | −26 |

## Verification

All 6,912 round rows and 145,152 skill rows come from the three sealed round-2304 histories. The full prefix through 2048 and prior decisions matched. The interim turnover, persistence and equality reports for 2112 reproduced byte for byte from the restored archives. Rebuild intermediate windows via `python -BS -m tools.residual.dense_turnover BANK ARCHIVE REPORT 2176 --archive-end 2304` and optionally append `--persistence` or `--equality`. This reads earlier assessment records from the named archive and checks each digest. It does not recreate intermediate model weights.

[Receipts](sources.json) · [Rounds](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Fitted trends](trends.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Equality](equality.csv) · [Decisions](decisions.json)
