# E2 control · Does the second call use the key from the first?

**Yes, when the caller supplies the order.** We ran both calls on each of the three frozen readers. All three got every original BA path right on validation and fresh tables. Moving the returned key by one position changed the final answers as predicted. Choosing the order without help is a separate test.

## How to read the comparison

The reader practiced one operation at a time. We supplied B then A. First we asked for the next key. Then we asked for a value using the key it actually returned. We checked the stops on both calls. We compared every action and both responses with the [join of the recorded single reads](../E2-READERS/README.md). The original scores, ordered group IDs, decisions and total calls matched exactly.

All five score columns count successes per seed. Each BA column has 576 groups. Each familiar column has 1,728 groups. The familiar orders are AA, AB and BB in the controller curriculum. The field reader has never trained on any two-operation program.

| Reader | Panel | Familiar, six views | BA original | BA unchanged order | BA six views | Shifted key, BA final | Evaluation seconds |
|---:|---|---:|---:|---:|---:|---:|---:|
| 7612 | Validation | 1,710 | 576 | 576 | 572 | 0 | 257.207 |
| 7612 | Fresh | 1,711 | 576 | 575 | 571 | 0 | 257.265 |
| 7613 | Validation | 1,728 | 576 | 576 | 576 | 0 | 257.595 |
| 7613 | Fresh | 1,728 | 576 | 576 | 576 | 0 | 257.443 |
| 7614 | Validation | 1,728 | 576 | 576 | 576 | 0 | 257.313 |
| 7614 | Fresh | 1,728 | 576 | 576 | 576 | 0 | 257.214 |

**Unchanged order** requires the original BA, a different starting key and a row reorder. In this two-letter task BA is the only withheld program, so these are exactly the BA views counted in `in_family`. **Six views** also requires three edits that change the requested program. This is one reading of a fixed reader. It does not estimate retention across controller updates.

## What the intervention shows

We shifted each emitted key by one modulo twelve at the second request's key embedding. We graded the final value twice, once against the original problem and once against a fresh lookup using that shifted key. Across all four orders and six views, **82,944 of 82,944** eligible attempts returned the shifted value and stop. None returned the original target. These are related observations on shared tables. They are not 82,944 independent training histories.

This is strong evidence that the field reader uses the key it receives. The supplied caller gives it the right operation and the right kind of question. The experiment leaves open whether the controller can learn to make those choices under an unfamiliar order.

## Measurement and reproduction

Each panel covered 48 tables × 12 starts × 4 programs × 6 views. Each view took two calls, then two more with the shifted key. The six runs total **331,776 reader calls**, 1,544.04 seconds of evaluation and 35.25 seconds of setup summed over devices. The three Tesla P4 cards ran independent seeds. Summed device time exceeds elapsed time. Peak allocated memory was 348.49 MiB per run and peak reserved memory was 486 MiB. These are batched measurements with the intervention and checks included.

Use [the policy source and replay instructions](../REPRODUCE.md) at indices 18, 19 and 20. Select `supplied`, each of `validation` and `fresh`, `binary`, 12288 and length 2. Omit controller and expansion arguments for these controls. The step is a label for the shared control. It has no trained policy. Supply `{"runs":{}}` as the policy file to the reducer and restrict its input to the six verified receipts. The [generated table](README.md) shows the other experiments as pending at the time of this measurement. [The aggregate file](scores.json) includes the input hashes, counts, setup time, device and memory by run.
