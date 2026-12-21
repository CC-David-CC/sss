# What survives the first 16 rounds after switching precision?

For each of three seeds, continue its own round-256 Q1 parent at 0.0001375 with Q4 gradient sums and BF16 AdamW moments. The [paired differences](final-272.csv) use identical ordered inputs and probes within seed. Refitted Q2 was selected after the earlier scale diagnostic. This is an exploratory follow-up.

| Path | Fresh / 168 | Frozen / 675 | Lost per round | Correct all 16 rounds by seed | Round 272 frozen by seed |
|---|---:|---:|---:|---|---|
| Stay Q1 | 86.35 | 337.56 | 23.77 | 263, 233, 242 | 364, 312, 333 |
| Refitted Q2 | 86.31 | 337.60 | 23.94 | 260, 234, 236 | 364, 317, 334 |
| Jump to Q4 | 59.90 | 231.92 | 80.63 | 24, 25, 25 | 295, 293, 288 |

The first three columns average rounds 257–272 with equal seed weights. Seed order is 4201, 4202, 4203. Stable answers need to be correct in all 16 rounds. A lost answer was correct in the preceding round. The Q4 endpoint hides the instability earlier in the window.

Compared with staying at Q1, Q2 changed fresh counts by +0.625, −0.125 and −0.625 per round. Compared with jumping to Q4, Q2 gained 31.94, 24.44 and 22.88 per round. This supports checking the next switch. It does not establish equivalence, a time advantage or a successful transition to Q4. The primary comparison is still rounds 289–304.

[Protocol and audit commands](../TRANSFER-RATES.md). Rebuild the CSV from this directory's nine aggregate receipts using a fresh destination.

```sh
python -BS -m tools.residual.stage_pairs 272 new.csv docs/residual/transfer-272/stage-*.json
```

[Q3 reversal diagnostic](../Q3-REVERSAL.md) tests synthetic corrections on these archived weights.
