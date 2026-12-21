# First-hop supervision and address diversity

Predeclared pilot using sealed round-512 dense parents 4201–4203. All four arms use 48 full-weight AdamW updates at 0.0001375 in two trials of 24. Each update uses one graph pair per depth, eight questions per pair. Repeat revisits 192 prompts six times. Rename uses the same graph structure, terminal answers, masks and order with new address names after each eight updates, giving 1,152 distinct prompts. Graph topology diversity is fixed. Each training prompt carries a practice marker. No frozen, fresh or blind answers enter practice.

The two arms ending in _aux add 0.25 times the summed negative log likelihood of the first destination letter and digit, divided by the same batch target-token count as the answer objective. Read the prompt boundary after block four with RMS normalization and detached embedding rows. No extra trainable parameters or inference inputs. The signal cannot distinguish final values on its own.

Primary measure is the change in both-revisions-correct on the [separate development panel](dense2048/README.md) per training second at update 48. Report all seeds, depth and exact scores, all-school fresh and frozen retention, run overhead and restarts. Compare auxiliary versus plain within each address policy, then the interaction. The first eight updates expose identical prompts across address policies. Treat these small repeated panels as exploratory. No blind qualification.

Use sss_integration.ascii_head_screen with the existing isolated allocation, bank, sealed parents, private destination and revision. Supply --arms repeat,repeat_aux,rename,rename_aux and --until 2. Use --until 1 first to check restart. Rotate ordering for later seeds. Keep partial cells separate. Budget 576 updates, 13,824 presentations and about 8.8 GB of checkpoint tensors across seeds. Stage by seed under the storage guard.

## First seed

[Seed 4201 observations](path-4201.csv). The repeat pair restarted from update 24, including replay of the frozen evaluation. All arms start at 519 frozen hits, 24/96 path hits and zero of 48 paired revisions. No arm solved a pair at either assessment. Fresh panels match between arms at each step but change between steps. Frozen transitions are relative to the common starting state.

| 48 updates | Path hits | Frozen retained | Lost | Gained | Fresh /168 | Training seconds |
|---|---:|---:|---:|---:|---:|---:|
| Repeat | 23 | 482 | 37 | 5 | 114 | 7.85 |
| Rename | 24 | 479 | 40 | 8 | 115 | 7.66 |
| Repeat with supervision | 26 | 499 | 20 | 8 | 116 | 8.06 |
| Rename with supervision | 22 | 497 | 22 | 11 | 122 | 8.05 |

Supervision reduced forgetting in both comparisons on this seed. The primary paired gain per second was zero throughout. No promotion. Reproduce the export with `python -B -m tools.residual.path_report RUN_ROOT 4201` after completing all four arms at source ca5ab61ff70e14e4cdb77b6c355ae5b3e6bf3b8c. The reporter verifies checkpoint digests, final weights, committed history, parent, lesson selections and matched budgets. Times cover training only.

## Three-seed outcome at 48 updates

[4201](path-4201.csv) · [4202](path-4202.csv) · [4203](path-4203.csv)

| Policy | Paths /288 | Pairs /144 | Mean paired gain/s | Frozen lost | Gained | Fresh /504 | Train seconds summed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Repeat | 72 | 1 | −0.00038 | 63 | 21 | 346 | 23.19 |
| Rename | 75 | 2 | +0.04368 | 72 | 28 | 346 | 22.96 |
| Repeat with supervision | 74 | 2 | +0.04211 | 59 | 29 | 342 | 23.72 |
| Rename with supervision | 71 | 1 | −0.00067 | 62 | 36 | 349 | 23.89 |

Each policy started with one successful pair across seeds. Average the three within-seed rates equally. Supervision changes pairs by 0, +1, 0 with fixed addresses and 0, 0, −1 with renamed addresses. The interaction in total endpoint pairs is −2. All four policies remain within four individual answers of the 72/288 always-LOOP shortcut, which solves zero pairs. Shared graph instances across seeds and small counts limit inference.

The apparent retention benefit on 4201 reversed on 4202. Supervision with repeated addresses increased frozen losses from 6 to 15 there. Every arm had a net frozen loss across seeds. This experiment does not support scaling either intervention. Test direct address selection against a row-shuffled control before spending longer on this recipe. The diversity intervention varies names only. It cannot answer whether greater topology diversity helps.

The 12 continuations completed 576 updates and 13,824 presentations. Training took 93.76 seconds summed on the graphics-sharing RTX 3070. Excludes startup, evaluation, restart and checkpoint work. All results are exploratory and remain ineligible for promotion.
