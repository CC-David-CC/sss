# Relative address selection

Repeat the [row intervention](PATH-ROW.md) with identical renamed practice for 48 updates. Rank the four possible destinations by the attention mass summed across each two-character address. The training loss for head zero in block five is twice the negative log of the selected destination mass divided by total mass on all four destinations, with the logarithm applied to that ratio. Compute in log space. Keep the existing coefficient 0.25 and batch denominator. The factor two preserves the number of supervised character contributions, without assuming equal gradient magnitudes.

Compare rank_plain, rank_true and rank_shift using the same launch protocol and 4201–4203 rotation. Require identical plain endpoint candidate digests to the previous study. Maintain the strict retrieval screen of beating both controls on each seed. Primary behavioral outcome remains change in paired traversals per training second. Check retention cost and distinguish top choice from absolute mass. No evaluation-only addresses enter training. Export using tools.residual.path_report with --rank.

## Three-seed results after 48 updates

[4201](rank-4201.csv) · [4202](rank-4202.csv) · [4203](rank-4203.csv)

| Training target | First choice /288 | Paths /288 | Both revisions /144 | Fresh /504 |
|---|---:|---:|---:|---:|
| Plain | 70 | 75 | 2 | 346 |
| Correct | 74 | 76 | 2 | 348 |
| Shifted | 73 | 75 | 2 | 349 |

All six plain candidate hashes matched the earlier row experiment. Correct targets beat both controls on first choice only on seed 4201. Every arm gained one net pair on 4202 and zero elsewhere. The plain arm gained that pair fastest at 0.135 pairs per training second versus 0.126 with correct labels. This short screen gives no reason to scale this loss alone. The 288 observations reuse graphs across questions and seeds.

Training source 6074635752c80aafa8e987163a98052feea38572.
