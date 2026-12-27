# NVIDIA GeForce RTX 3070 at 96 updates

PyTorch 2.7.1+cu118, CUDA 11.8. Each score counts whole answers out of 96 including the generated stop. Two targets share each of 48 unseen development tables. Compare seeds within this device and horizon.

Missing seeds 7613, 7614.

![Training and demonstration effects](context.svg)

## Training with and without prior examples

Unassisted exact answers by step. The last three columns show the endpoint difference from single on the same seed, first sampled step with at least 48 correct, and synchronized training seconds excluding probes. A dash means no observed crossing.

|Seed|Arm|0|96|Δ vs single|First ≥48|Train s|
|---:|---|---:|---:|---:|---:|---:|
|7612|single|0|9|+0|—|3.75|
|7612|masked8|0|9|+0|—|4.55|
|7612|open2|0|4|-5|—|4.49|
|7612|open4|0|7|-2|—|4.09|
|7612|open8|0|9|+0|—|4.77|

## Solved examples at test time

R uses the requested table. U uses another table with the same answer sequence. Each pair of changes shows gained / lost answers when switching from U to R at that depth. The same 96 targets recur across columns.

|Seed|Arm|Alone|R1|U1|+ / −|R3|U3|+ / −|R7|U7|+ / −|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|single|9|9|9|0 / 0|9|9|0 / 0|9|9|0 / 0|
|7612|masked8|9|9|9|0 / 0|9|9|0 / 0|9|9|0 / 0|
|7612|open2|4|9|9|0 / 0|9|9|0 / 0|9|9|0 / 0|
|7612|open4|7|7|7|0 / 0|7|7|0 / 0|7|7|0 / 0|
|7612|open8|9|9|9|0 / 0|9|8|3 / 2|7|7|0 / 0|

## Transfer and cost

Order and Key give exact answers when reordering the rows or changing the key. Both counts original and changed-key pairs solved together. P is mean probability of the correct symbol alone. Time includes only the indicated computation. Allocated and reserved are separate process peaks for the arm.

|Seed|Arm|Order|Key|Both|P|Positions/s|Eval s|Alloc MiB|Reserve MiB|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|single|9|8|0|0.0825|20,495|7.46|782.1|1226.0|
|7612|masked8|9|8|0|0.0825|16,889|7.36|943.3|1338.0|
|7612|open2|4|8|0|0.0808|17,091|7.46|787.9|1250.0|
|7612|open4|7|12|0|0.0818|18,776|7.38|833.7|1258.0|
|7612|open8|9|8|0|0.0818|16,106|7.43|943.3|1338.0|

## Measurement order

- [7612](7612.json) ran single → masked8 → open2 → open4 → open8 in 65.9 s including setup inside the runner. Process RSS peaked at 1105 MiB.

See the [design and limitations](../CONTEXT.md).
