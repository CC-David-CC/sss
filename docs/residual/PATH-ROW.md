# Does selecting the correct edge improve traversal?

Follow-up to [first-hop classification](PATH-PRACTICE.md). Use the same round-512 parents, renaming schedule, 48 updates, graph pairs and retention measures. Compare row_plain, row_true and row_shift. For the training signal, head zero of block five at the last prompt token predicts both character positions of the first destination. Use sum of negative log probabilities multiplied by 0.25 divided by supervised token count. The negative control shifts each selected edge to the next source in display order, wrapping among the four starts. This preserves the target position histogram within each graph. No answer suffix enters label extraction.

Primary outcome remains change in solved revision pairs per training second. Mechanism check counts how often the true destination receives strictly more combined mass than each other starting edge destination. A positive retrieval result requires beating both controls in each seed at 48 updates. Check final paired answers separately. Compare row_plain candidate digests against rename to exclude drift. Panels repeat across seeds. Development only, no promotion or blind access.

Use the existing isolated ascii_head_screen command with --arms row_plain,row_true,row_shift and --until 2. Rotate order across seeds. Record 432 updates, 10,368 examples, 18 checkpoint payloads if complete. No additional trained parameters.

## Three-seed screen

[4201](row-4201.csv) · [4202](row-4202.csv) · [4203](row-4203.csv)

| At 48 updates | True destination mass | Strict top /288 | Paths /288 | Both revisions /144 | Fresh school /504 |
|---|---:|---:|---:|---:|---:|
| Plain | 0.753% | 70 | 75 | 2 | 346 |
| True edge | 5.978% | 70 | 69 | 1 | 351 |
| Shifted edge | 5.972% | 69 | 69 | 1 | 351 |

Each arm started at one solved pair across seeds. Correct supervision produced zero net pairs and no positive within-seed paired gain per second. All six plain candidate digests at 24 and 48 updates match the rename treatment. True-edge top counts of 24, 23 and 23 failed to beat both controls in any seed. The mass increase also appeared when deliberately supervising another row. This is consistent with learning where addresses appear while failing to discriminate among them. The results do not establish what every other attention head encodes.

Use training source 399f551bf8274a86a9cb47fc6ebc0a9345328b4e, then export via `python -B -m tools.residual.path_report RUN_ROOT SEED --attention`. All nine continuations completed. Prefer a contrast between competing edges of the same graph before increasing the unconditioned position loss.
