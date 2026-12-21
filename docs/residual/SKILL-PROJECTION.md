# Can a single update protect all 21 skills?

Initial CPU diagnostics for 39 and 41 on the final 512 RMS normalization weights of the three sealed [round-512 models](dense512/sources.json). The shared 30M backbone is frozen during this local test. No updates are saved.

| Direction | Predicted harm /63 | Observed harm /63 | Other practice harm /63 | Mean fit loss change | Mean other loss change |
|---|---:|---:|---:|---:|---:|
| Negative mean | 8 | 8 | 25 | −0.00047268 | −0.00000598 |
| Pairwise projection | 0 | 0 | 17 | −0.00046042 | −0.00000855 |
| Joint projection | 0 | 6 | 20 | −0.00046817 | −0.00000782 |
| Rank 32 | 12 | 12 | 25 | −0.00046725 | −0.00000426 |
| Rank 128 | 8 | 8 | 25 | −0.00047268 | −0.00000598 |

Harm is an increase exceeding 1e-9 nats in mean per-example supervised token loss. Counts pool 21 skills across three seeds. Six joint constraints passed the first-order check yet incurred a measured loss increase. Pairwise projection merits a replay on independent practice samples with randomized projection order. It did not protect every other example set. Rank 128 closely reproduced the local mean update. This screen measures no long-term accuracy or generalization.

## Reproduction

Run `python -B -m unittest tools.residual.test_skill_projection` then `python -B -m tools.residual.skill_projection BANK ARCHIVE` from the source root. [Measurements](fixture-v1/skill-projection.csv) repeat timing per skill. Count setup once per seed (mean 35.59 seconds), then one elapsed interval per method per seed (mean 20–31 milliseconds depending on method). Timings include the local candidate score. Both rank arms compute the full decomposition and truncate it.

Use the first eight SSS practice examples per skill for gradient construction, followed by eight other practice items for a transfer check. These may share templates. No validation or blind labels enter the search. Verify identities and compare cached FP64 final-layer logits against the model. Compare the negative mean, each negative skill gradient projected once against each conflicting halfspace in alphabetical order then averaged, and the Euclidean projection of the mean step onto all halfspaces via dual coordinate descent. Compare projections of the mean onto the leading right singular vectors of the 168 example gradients. Check rank and orthogonality. Scale all directions by the factor giving the mean step norm 0.05, then cap at that radius. The first preflight caught an oversized pairwise step before publication. The corrected experiment clamps all candidates. No line search, momentum basis or full-model projection is included.
