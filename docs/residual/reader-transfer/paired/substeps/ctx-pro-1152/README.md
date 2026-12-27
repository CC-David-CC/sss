# NVIDIA RTX PRO 6000 Blackwell Workstation Edition at 1,152 updates

PyTorch 2.14.0+cu132, CUDA 13.2. Each score counts whole answers out of 96 including the generated stop. Two targets share each of 48 unseen development tables. Compare seeds within this device and horizon.

Missing seeds none.

![Training and demonstration effects](context.svg)

## Training with and without prior examples

Unassisted exact answers by step. The last three columns show the endpoint difference from single on the same seed, first sampled step with at least 48 correct, and synchronized training seconds excluding probes. A dash means no observed crossing.

|Seed|Arm|0|96|288|576|1152|Δ vs single|First ≥48|Train s|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|single|0|9|9|4|3|+0|—|12.40|
|7612|masked8|0|9|9|4|3|+0|—|11.82|
|7612|open2|0|4|7|4|4|+1|—|12.19|
|7612|open4|0|7|9|4|3|+0|—|12.19|
|7612|open8|0|13|9|7|4|+1|—|11.78|
|7613|single|0|10|7|8|7|+0|—|11.65|
|7613|masked8|0|10|7|8|7|+0|—|11.86|
|7613|open2|0|10|9|10|7|+0|—|12.25|
|7613|open4|0|10|9|12|7|+0|—|12.24|
|7613|open8|0|7|9|10|7|+0|—|12.62|
|7614|single|0|12|9|7|10|+0|—|11.65|
|7614|masked8|0|12|9|7|10|+0|—|11.83|
|7614|open2|0|15|9|7|9|-1|—|12.86|
|7614|open4|0|15|9|7|9|-1|—|12.17|
|7614|open8|0|15|9|9|9|-1|—|11.79|

## Solved examples at test time

R uses the requested table. U uses another table with the same answer sequence. Each pair of changes shows gained / lost answers when switching from U to R at that depth. The same 96 targets recur across columns.

|Seed|Arm|Alone|R1|U1|+ / −|R3|U3|+ / −|R7|U7|+ / −|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|single|3|2|2|0 / 0|2|2|0 / 0|2|2|0 / 0|
|7612|masked8|3|2|2|0 / 0|2|2|0 / 0|2|2|0 / 0|
|7612|open2|4|2|2|0 / 0|3|3|0 / 0|3|3|1 / 1|
|7612|open4|3|4|4|0 / 0|4|4|0 / 0|4|4|0 / 0|
|7612|open8|4|4|4|0 / 0|4|4|0 / 0|4|4|0 / 0|
|7613|single|7|7|6|3 / 2|6|6|2 / 2|6|6|2 / 2|
|7613|masked8|7|7|6|3 / 2|6|6|2 / 2|6|6|2 / 2|
|7613|open2|7|7|7|0 / 0|7|7|0 / 0|7|7|0 / 0|
|7613|open4|7|7|7|0 / 0|7|7|0 / 0|10|9|3 / 2|
|7613|open8|7|7|7|0 / 0|7|7|0 / 0|7|7|0 / 0|
|7614|single|10|8|7|1 / 0|9|7|2 / 0|9|7|2 / 0|
|7614|masked8|10|8|7|1 / 0|9|7|2 / 0|9|7|2 / 0|
|7614|open2|9|9|9|0 / 0|5|8|2 / 5|5|5|3 / 3|
|7614|open4|9|9|9|0 / 0|9|9|0 / 0|9|9|0 / 0|
|7614|open8|9|9|9|0 / 0|9|9|0 / 0|9|9|0 / 0|

## Transfer and cost

Order and Key give exact answers when reordering the rows or changing the key. Both counts original and changed-key pairs solved together. P is mean probability of the correct symbol alone. Time includes only the indicated computation. Allocated and reserved are separate process peaks for the arm.

|Seed|Arm|Order|Key|Both|P|Positions/s|Eval s|Alloc MiB|Reserve MiB|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|single|3|7|0|0.0807|74,315|10.72|750.8|1182.0|
|7612|masked8|3|7|0|0.0807|78,002|1.49|916.8|1294.0|
|7612|open2|4|8|0|0.0797|75,575|1.49|762.8|1226.0|
|7612|open4|3|7|0|0.0814|75,615|1.49|803.9|1202.0|
|7612|open8|4|8|0|0.0825|78,213|1.50|916.8|1294.0|
|7613|single|8|12|1|0.0823|79,101|1.50|750.8|1182.0|
|7613|masked8|8|12|1|0.0823|77,719|1.50|916.8|1294.0|
|7613|open2|7|10|0|0.0824|75,261|1.50|762.8|1226.0|
|7613|open4|7|10|0|0.0821|75,282|1.49|803.9|1202.0|
|7613|open8|7|10|0|0.0809|73,035|10.72|916.8|1294.0|
|7614|single|8|7|0|0.0830|79,119|1.49|750.8|1182.0|
|7614|masked8|8|7|0|0.0830|77,891|1.49|916.8|1294.0|
|7614|open2|9|8|0|0.0835|71,681|10.70|762.8|1226.0|
|7614|open4|9|8|0|0.0843|75,745|1.50|803.9|1202.0|
|7614|open8|11|8|0|0.0846|78,166|1.48|916.8|1294.0|

## Measurement order

- [7612](7612.json) ran single → masked8 → open2 → open4 → open8 in 84.7 s including setup inside the runner. Process RSS peaked at 2057 MiB.
- [7613](7613.json) ran open8 → open4 → open2 → masked8 → single in 84.9 s including setup inside the runner. Process RSS peaked at 2057 MiB.
- [7614](7614.json) ran open2 → open8 → single → masked8 → open4 in 84.6 s including setup inside the runner. Process RSS peaked at 2058 MiB.

See the [design and limitations](../CONTEXT.md).
