# Does changing the requested key change the score of the correct initial?

Use the [row study](ROWS.md) protocol with sealed dense round 512 parents and identical ordered practice. Re-run A (tokens), M (tokens plus centered first-character cross-entropy), N (same with targets shifted by one in shuffled training query order). Within each full group of six queries on one training table, gather logits of the six candidate initials. Subtract the mean for each initial across queries before cross-entropy. This removes shared preferences for particular initials from the extra objective. Weight 0.1. No additional network inputs, inference changes or updates on evaluation examples.

Compare M against A and N after 48 full-weight updates on complete exact answers per 288 development queries within each seed. Inspect first characters, invariant predictions, fresh hits, frozen retention, time and checkpoint restart separately. A positive screen requires gains over both controls on all three seeds. This diagnostic cannot establish a learning ceiling. Use order MAN, ANM, NMA for seeds 4201–4203. Interrupt M after trial one on seed 4201 and verify resume. No promotion.

## Outcome

**The centered objective failed the screen.** No treatment answered all six requests correctly on any table. First-character accuracy also remained below the 144/864 fixed-row reference.

| Arm | Whole per seed /288 | Whole /864 | First /864 | Constant tables /144 | Fresh /504 | Frozen /2025 | Parent successes lost |
|---|---|---:|---:|---:|---:|---:|---:|
| A | 21, 12, 0 | 33 | 81 | 111 | 333 | 1346 | 139 |
| M | 22, 13, 0 | 35 | 82 | 114 | 333 | 1349 | 139 |
| N | 24, 13, 0 | 37 | 84 | 112 | 333 | 1346 | 140 |

These 48 updates provide no evidence that the correct auxiliary assignment reliably improved row selection. The study cannot exclude a later benefit or establish that identical top characters imply identical internal states. The third seed lost 90 parent hits in each arm. Keep broad retention visible when comparing focused practice.

[Aggregate results](fixture-v1/contrast.csv) include time, memory and initial probability advantage. Timings exclude process startup and archive transfer. Reproduce via the [attention screen](ATTENTION.md#reproduce) at revision 9526308786a451d4687a1e7a80478274c99e4cba with the orders above, then run `python -B -m tools.residual.contrast_report OUTPUT` at the reporting revision. All nine trials used the same training selection and complete panel digests within seed. The reporter checks committed state, candidate identity and history. The split run verified its frozen replay before continuing.
