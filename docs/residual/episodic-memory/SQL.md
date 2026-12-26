# Two readers, one million SQL examples

**Both readers completed 128 of 128 familiar requests on fresh histories. Neither completed a single one of the 32 new combinations.** The sequential reader could supply 30 answers when given the correct calls and observations. Making those calls independently remained the bottleneck.

[All 52 readings](sql1m.csv) · [Protocol](README.md) · [Earlier six-way comparison](TRANSFER.md) · [Compact commands](COMPACT.md) · [Practice coverage](ROLES.md)

![Both readers reach the familiar-task ceiling. Hiding observations lowers both scores. Every complete call sequence for new combinations fails even when the supplied-results answer score rises.](sql1m.svg)

## Where the second call breaks down

Each row tests the same 32 requests. The first three columns after the update use the correct preceding tokens. We check the entire first command, then every required command, then the answer and stop given verified commands and observations. Only the last column runs the model freely and checks the prescribed path through its own stop. Dashes mark updates without free interaction.

| Reader | Update | First call | All calls | Answer with results | Free path |
|---|---:|---:|---:|---:|---:|
| Packet | 12,500 | 8 | 0 | 3 | 0 |
| Sequential | 12,500 | 8 | 0 | 27 | 0 |
| Packet | 65,536 | 8 | 0 | 19 | — |
| Sequential | 65,536 | 24 | 0 | 30 | — |
| Sequential | 81,920 | 10 | 0 | 32 | — |
| Sequential | 98,304 | 10 | 0 | 32 | — |
| Packet | 125,000 | 8 | 0 | 15 | 0 |
| Sequential | 125,000 | 10 | 0 | 30 | 0 |

At 65,536 updates the sequential reader started **24** requests correctly. All 24 needed a second call, since a correct single call would have earned an all-calls point. Each missed at least one token of the second call even with the correct first observation supplied. This locates an error in the call sequence. It leaves open whether the operation, its argument or the SQL syntax caused it. The supplied-answer score includes cases where the first call was wrong.

Across all 26 readings for **each** reader the all-calls score stayed at zero. Even the two perfect supplied-answer scores did not carry over. Copying an observation can suffice on some requests.

## What survived free interaction?

These are complete trajectories including the stop. A new history keeps familiar wording and operations. The other panels change the wording, schema names, combination of operations or all three. The last column counts correct final answers on the 32 new combinations regardless of path.

| Reader | Examples | Fresh / 128 | Reworded / 128 | Aliases / 128 | New combinations / 32 | Combined / 32 | New answers / 32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Packet | 100,000 | 128 | 0 | 8 | 0 | 0 | 0 |
| Sequential | 100,000 | 128 | 0 | 2 | 0 | 0 | 0 |
| Packet | 1,000,000 | 128 | 6 | 8 | 0 | 0 | 0 |
| Sequential | 1,000,000 | 128 | 2 | 6 | 0 | 0 | 1 |

On correct prefixes the first 128/128 appeared at update 8,192 for packet attention and 6,144 for sequential attention. Each regressed at the next reading. They stayed perfect at every recorded point from 32,768 and 24,576 respectively. At the endpoint, hiding observations lowered the familiar scores to 13 and 19. Each passed all eight setting-change trios, which require the original answer, a response to a meaningful edit and stability under a distractor edit.

## What the curriculum permits

[Every one of the 93,781 two-call practice requests](ROLES.md) ends in a text lookup. All 29 two-call requests in the new combinations need a different second operation. The remaining three need just one call. Always fetching text on a second call would fit the practice pattern. These counts cannot establish which commands the readers chose.

Keep this baseline. In a separate matched training stream, vary the second operation for a fixed first result. Reserve entire ordered pairs. Compare the next operation and its argument with correct, incorrect and unrelated edits to the observation, then score the free path. This tests whether the model can select and use a returned identifier.

## Audit and reproduction

Each 30,482,944-parameter reader continued from its own verified 100,000-example checkpoint with optimizer state preserved. Both used the same starting weights, seeds 7701 for the model and 1701 for the worlds, and the same ordered stream of 62,500 histories. Each processed 44,424,741 unpadded tokens, 22,009,354 supervised labels and 56,261,312 positions. The two endpoints ran in separate windows. The [column definitions](TRANSFER.md#audit-and-reproduction) apply. The comparison matches exposure within the SQL pair. FLOPs and wall time can differ.

All six SQL milestone archives passed readback. This is a single seed on fixed synthetic development panels using a bounded SQL vocabulary. Architecture rankings, general SQL ability, matched replay and additional seeds remain open.

Follow the [local training commands](README.md#local-reproduction) with SQL and each reader. Set `PACKET_RUN` and `SEQUENCE_RUN` to the private endpoint directories. The first command checks matching designs, exposure, measurement points and the published 100,000-example history. The chart can also be rebuilt directly from the published CSV.

```sh
python -BS -m tools.residual.memory_million "$PACKET_RUN/run.json" "$SEQUENCE_RUN/run.json" > "$OUT/sql1m.csv"
cmp "$OUT/sql1m.csv" docs/residual/episodic-memory/sql1m.csv
python -BS -m tools.residual.memory_million_plot docs/residual/episodic-memory/sql1m.csv > "$OUT/sql1m.svg"
cmp "$OUT/sql1m.svg" docs/residual/episodic-memory/sql1m.svg
python -BS -m unittest sss_tests.test_memory_million sss_tests.test_episodic_memory sss_tests.test_memory_roles sss_tests.test_memory_coverage
```
