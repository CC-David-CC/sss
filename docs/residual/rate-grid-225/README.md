# Does a higher initial learning rate help every precision?

**Only Q1 improved its average fresh score in this two-rate contrast. It also forgot previously correct answers more frequently.** This is an exploratory eight-round screen on 7,901,440 parameters with Q4 gradient sums. It is separate from the 30.48M precision transitions. No rate here has demonstrated a long-run advantage.

[All rates and gaps](grid.csv) · [Round metrics](rounds.csv) · [Skill counts](skills.csv) · [Collector](../../../tools/residual/grid_screen.py)

The snapshot contains 225 completed trajectories out of 264 planned. Of 88 settings, 49 have all three seeds. Each row below uses all three seeds for both rates. The table shows mean exact fresh answers per round out of 168 for rounds 5–8. Times are median cumulative update seconds through round 8. Concurrent workloads varied, so use these observations for screening only.

| Forward | 0.00055 | 0.0024 | Seconds at 0.00055 | Seconds at 0.0024 |
|---|---:|---:|---:|---:|
| Q1 | 6.17 | 7.50 | 47.14 | 44.12 |
| Q2 | 1.75 | 0.58 | 47.50 | 42.91 |
| Q3 | 9.83 | 8.42 | 49.61 | 45.78 |
| Q4 | 10.17 | 7.42 | 46.72 | 43.57 |
| Q5 | 9.50 | 8.67 | 48.27 | 46.20 |
| Q6 | 10.83 | 8.25 | 51.22 | 47.50 |
| Q7 | 9.58 | 8.33 | 53.22 | 49.64 |
| Q8 | 10.42 | 9.67 | 44.72 | 42.18 |

Q1 gained 1.50, 0.75 and 1.75 fresh answers per round in seed order 4201–4203. Q4 lost 3.75, 3.00 and 1.50. The difference between these rate effects averaged 4.08 answers. These rates were selected after inspecting the screen.

For Q1, the fraction of previously correct frozen answers lost increased from 51/286 (17.8%) to 196/328 (59.8%). Each denominator sums retained plus lost across the four transitions and three seeds. Repeated questions are dependent. A higher initial rate merits a short acquisition and cooldown comparison against a constant control before extending training. Check sustained fresh performance per second and retention together.

## Reproduction

Run `python -BS -m tools.residual.grid_screen "$SEALED_GRID" new-report` with the private recovery snapshot. Only completed round-8 directories enter the screen. The importer checks the endpoint receipt, recorded checkpoint sidecar, metadata digest, lesson order, exposure, fresh IDs, initial codes within mode and reconstructed transitions. It does not reload checkpoint tensors. Later snapshots can include additional completed cells. Empty averages require the missing seeds.

## Can a constant answer beat the short runs?

[Practice-only shortcut](shortcut.csv) · [Generator](../../../tools/residual/skill_shortcut.py)

Give the shortcut the true skill label. Always emit the most frequent complete supervised byte sequence for that skill in practice, breaking ties lexicographically. The shortcut ignores the question. On the four fresh panels for rounds 5–8 it scores 48/672, or 12/168 per round. The same panels repeat across seeds. This side information gives the shortcut an advantage. It is a diagnostic for answer frequency.

Across the three Q1 seeds, the higher rate improved 74/2016 to 90/2016. Read contributed seven extra hits and primer four. Equality alone accounted for 50 of the 90 hits, close to the constant's 48 across three repeats. The early rate gain warrants checking on longer runs before using it to choose precision.

Reproduce with `python -BS -m tools.residual.skill_shortcut BANK SEALED_EIGHT_ROUNDS NEW.csv`. The reference panel is seed 4201, Q1 with Q4 sums at 0.00055. No blind data enters this test.

## Acquisition by rate

![Eight-round mean fresh answers by bit width and peak rate](screen.svg)

[Acquisition table](speed.csv) · [Generator](../../../tools/residual/grid_speed.py)

Run `python -BS -m tools.residual.grid_speed NEW_FOLDER` on a copy of rounds.csv in an empty report directory. Each seed contributes a change in mean fresh hits from rounds 1–4 to 5–8 divided by the separation of those windows' mean cumulative training times in minutes. Average the three slopes equally. The seconds column is mean training time through round eight. Exposure and lost are mean counts per seed summed over transitions ending at rounds 5–8. Time excludes separate evaluations and checkpoint writes. Rotating questions, startup cost and a short horizon limit interpretation. Pending cells are missing one or more seeds.
