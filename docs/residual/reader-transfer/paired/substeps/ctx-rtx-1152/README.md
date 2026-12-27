# NVIDIA GeForce RTX 3070 at 1,152 updates

PyTorch 2.7.1+cu118, CUDA 11.8. Each score counts whole answers out of 96 including the generated stop. Two targets share each of 48 unseen development tables. Compare seeds within this device and horizon.

Missing seeds none.

![Training and demonstration effects](context.svg)

## Training with and without prior examples

Unassisted exact answers by step. The last three columns show the endpoint difference from single on the same seed, first sampled step with at least 48 correct, and synchronized training seconds excluding probes. A dash means no observed crossing.

|Seed|Arm|0|96|288|576|1152|Δ vs single|First ≥48|Train s|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|single|0|9|9|4|4|+0|—|44.00|
|7612|masked8|0|9|9|4|4|+0|—|53.76|
|7612|open2|0|4|9|4|4|+0|—|50.55|
|7612|open4|0|7|5|4|4|+0|—|55.54|
|7612|open8|0|9|6|7|4|+0|—|54.68|
|7613|single|0|9|9|10|7|+0|—|65.60|
|7613|masked8|0|9|9|10|7|+0|—|68.09|
|7613|open2|0|8|9|10|7|+0|—|64.04|
|7613|open4|0|10|9|10|7|+0|—|63.19|
|7613|open8|0|6|9|9|5|-2|—|68.93|
|7614|single|0|15|9|7|9|+0|—|57.55|
|7614|masked8|0|15|9|7|9|+0|—|57.34|
|7614|open2|0|15|9|9|9|+0|—|55.64|
|7614|open4|0|15|9|7|9|+0|—|53.58|
|7614|open8|0|15|9|9|4|-5|—|59.51|

## Solved examples at test time

R uses the requested table. U uses another table with the same answer sequence. Each pair of changes shows gained / lost answers when switching from U to R at that depth. The same 96 targets recur across columns.

|Seed|Arm|Alone|R1|U1|+ / −|R3|U3|+ / −|R7|U7|+ / −|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|single|4|4|4|0 / 0|4|4|0 / 0|4|4|0 / 0|
|7612|masked8|4|4|4|0 / 0|4|4|0 / 0|4|4|0 / 0|
|7612|open2|4|11|12|0 / 1|8|12|0 / 4|8|9|0 / 1|
|7612|open4|4|4|4|0 / 0|4|4|0 / 0|4|4|0 / 0|
|7612|open8|4|4|4|0 / 0|4|4|0 / 0|4|4|0 / 0|
|7613|single|7|7|7|0 / 0|7|7|0 / 0|7|7|0 / 0|
|7613|masked8|7|7|7|0 / 0|7|7|0 / 0|7|7|0 / 0|
|7613|open2|7|7|7|0 / 0|7|7|0 / 0|7|7|0 / 0|
|7613|open4|7|7|7|0 / 0|7|7|0 / 0|7|7|0 / 0|
|7613|open8|5|5|5|0 / 0|5|5|0 / 0|5|5|0 / 0|
|7614|single|9|9|9|0 / 0|9|9|0 / 0|9|9|0 / 0|
|7614|masked8|9|9|9|0 / 0|9|9|0 / 0|9|9|0 / 0|
|7614|open2|9|9|9|0 / 0|9|8|2 / 1|11|7|5 / 1|
|7614|open4|9|9|9|0 / 0|9|9|0 / 0|9|9|0 / 0|
|7614|open8|4|9|9|0 / 0|9|9|0 / 0|9|9|0 / 0|

## Transfer and cost

Order and Key give exact answers when reordering the rows or changing the key. Both counts original and changed-key pairs solved together. P is mean probability of the correct symbol alone. Time includes only the indicated computation. Allocated and reserved are separate process peaks for the arm.

|Seed|Arm|Order|Key|Both|P|Positions/s|Eval s|Alloc MiB|Reserve MiB|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|single|4|8|0|0.0822|20,944|8.04|782.4|1226.0|
|7612|masked8|4|8|0|0.0822|17,143|7.95|943.4|1338.0|
|7612|open2|3|9|0|0.0821|18,231|7.88|788.3|1250.0|
|7612|open4|4|8|0|0.0816|16,592|7.81|833.8|1260.0|
|7612|open8|4|8|0|0.0815|16,854|7.87|943.4|1340.0|
|7613|single|7|10|0|0.0836|14,049|8.47|782.4|1226.0|
|7613|masked8|7|10|0|0.0836|13,536|8.47|943.4|1338.0|
|7613|open2|7|10|0|0.0823|14,391|8.15|788.3|1250.0|
|7613|open4|7|10|0|0.0830|14,586|8.36|833.8|1260.0|
|7613|open8|5|10|0|0.0821|13,370|8.81|943.4|1340.0|
|7614|single|9|8|0|0.0862|16,015|7.91|782.4|1226.0|
|7614|masked8|9|8|0|0.0862|16,072|9.43|943.4|1338.0|
|7614|open2|9|8|0|0.0844|16,563|8.77|788.3|1250.0|
|7614|open4|9|8|0|0.0840|17,201|7.88|833.8|1260.0|
|7614|open8|4|8|0|0.0847|15,487|8.96|943.4|1340.0|

## Measurement order

- [7612](7612.json) ran single → masked8 → open2 → open4 → open8 in 305.4 s including setup inside the runner. Process RSS peaked at 1120 MiB.
- [7613](7613.json) ran open8 → open4 → open2 → masked8 → single in 381.2 s including setup inside the runner. Process RSS peaked at 1103 MiB.
- [7614](7614.json) ran open2 → open8 → single → masked8 → open4 in 333.9 s including setup inside the runner. Process RSS peaked at 1099 MiB.

See the [design and limitations](../CONTEXT.md).
