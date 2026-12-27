# Does adding examples help?

[Protocol](../CONTEXT-DEPTH.md) · [Trajectories](../depth-rtx-12288/README.md) · [Interventions](../interventions-rtx-12288/README.md) · [Hidden relation design](../CONTEXT-CUES.md)

These are **self-contained** questions. The instruction, lookup key and full table are in the final request. Examples can be helpful or distracting. For the separate study of instructions that require evidence from earlier questions, see the hidden relation design.

Completed **8 of 18** training runs and 8 post-training interventions. This descriptive analysis was added after the first five runs. The original scores, budgets and decision rules remain unchanged. Each model has 30,451,712 trainable parameters.

![Correct answers as a function of examples at training and evaluation](amount.svg)

## Read the grid

Every update uses eight supervised requests and 800 positions. The number in the first column gives the length of each causal group during **training**. At 1 all eight are isolated. At 2 there are four pairs. At 4 there are two groups. At 8 the last request can see seven worked examples. A group of eight does not give every request seven examples. The mean number of preceding requests in it is 3.5. Same table also fixes the operation within an update. Shuffling changes both order and batch composition.

At **evaluation**, the numbered columns show how many solved examples precede the final question. Every length uses the very same 96 targets from 48 fresh tables. All require the target value and its generated stop. Longer prefixes extend shorter ones. The standalone census covers all 1,152 questions, including these 96. It contains no examples. Neither panel is an independent test of the other.

Combined rows use the same seeds, 7612, 7613. Each must have all four isolated and visible-eight controls. A row with any of these seeds missing stays pending. Totals count repeated predictions on shared questions, so each denominator counts exposures. Each question appears once per seed. The 96-question subset need not be balanced.

### Same-table examples

Full out of 2,304. Columns 0 through 7 out of 192. In the second panel, all examples use an practice table with the identical sequence of answer symbols. This also changes table familiarity.

|Training group|Full|0|1|2|3|4|5|6|7|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Same table · 1|2264|190|2|3|5|5|5|5|5|
|Same table · 2|Pending| | | | | | | | |
|Same table · 4|Pending| | | | | | | | |
|Same table · 8|192|20|20|20|20|20|20|20|20|
|Shuffled · 1|2286|192|1|0|0|0|0|0|0|
|Shuffled · 8|192|13|12|12|11|11|12|11|11|

### Matched answers on another table

Full out of 2,304. Columns 0 through 7 out of 192. In the second panel, all examples use an practice table with the identical sequence of answer symbols. This also changes table familiarity.

|Training group|Full|0|1|2|3|4|5|6|7|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Same table · 1|2264|190|3|4|3|3|3|3|4|
|Same table · 2|Pending| | | | | | | | |
|Same table · 4|Pending| | | | | | | | |
|Same table · 8|192|20|20|20|20|20|20|20|20|
|Shuffled · 1|2286|192|3|3|2|2|3|4|4|
|Shuffled · 8|192|13|12|12|12|13|12|13|10|

## How quickly did the answer improve?

Each crossing shows **update / training seconds** at the first recorded reading. Row uses block four’s top attention row. The last crossing column gives the second of two consecutive readings with at least 90% exact. A dash means unreached. Exact and kept use the full 1,152. Kept requires success at both 9,216 and 12,288. Distinct counts different first symbols at the end.

Skill = 100 × (exact − 96) / 1,056. A constant valid answer with a stop scores zero on this balanced 12-value census. A negative result is possible. No such correction is applied to the smaller prefix probe.

|Seed|Group|50% row|50% exact|Two 90%|Exact|Skill|Kept|Distinct|Train s|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|[Same table · 1](../depth-rtx-12288/7612-grouped-single.json)|3,072 / 142.0|9,216 / 444.1|12,288 / 567.5|1147|+99.53|1147|12|567.5|
|7612|[Same table · 8](../depth-rtx-12288/7612-grouped-open8.json)|—|—|—|96|+0.00|0|1|679.0|
|7612|[Shuffled · 1](../depth-rtx-12288/7612-mixed-single.json)|1,152 / 52.6|4,608 / 236.7|12,288 / 600.2|1152|+100.00|1148|12|600.2|
|7612|[Shuffled · 8](../depth-rtx-12288/7612-mixed-open8.json)|—|—|—|96|+0.00|0|1|635.0|
|7613|[Same table · 1](../depth-rtx-12288/7613-grouped-single.json)|1,728 / 68.5|6,144 / 245.9|—|1117|+96.69|966|12|492.5|
|7613|[Same table · 8](../depth-rtx-12288/7613-grouped-open8.json)|—|—|—|96|+0.00|0|1|618.0|
|7613|[Shuffled · 1](../depth-rtx-12288/7613-mixed-single.json)|1,728 / 68.8|6,144 / 255.2|12,288 / 533.8|1134|+98.30|1034|12|533.8|
|7613|[Shuffled · 8](../depth-rtx-12288/7613-mixed-open8.json)|—|—|—|96|+0.00|0|2|558.4|

Synchronized training time includes any pause within the measured interval and excludes evaluation and checkpointing. A resumed run counts progress through its verified restart, excluding abandoned work and waits between attempts. GPU time on this shared desktop is descriptive. [Equal-clock readings and restarts](../depth-rtx-12288/AUDIT.md).

## Does location come before the answer?

Read each model at the first observed step with at least 90% correct row locations. Row only means a correct location with a wrong answer. Exact only means the converse. P(truth) is the mean predicted probability of the correct first symbol. This attention statistic alone cannot prove which information the model used. A dash marks a model that never reached the row criterion.

|Seed|Group|Update|Row|Exact|Row only|Exact only|P(truth)|
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|[Same table · 1](../depth-rtx-12288/7612-grouped-single.json)|4,608|1140|95|1045|0|8.32%|
|7612|[Same table · 8](../depth-rtx-12288/7612-grouped-open8.json)|—|—|—|—|—|—|
|7612|[Shuffled · 1](../depth-rtx-12288/7612-mixed-single.json)|1,728|1140|102|1039|1|8.32%|
|7612|[Shuffled · 8](../depth-rtx-12288/7612-mixed-open8.json)|—|—|—|—|—|—|
|7613|[Same table · 1](../depth-rtx-12288/7613-grouped-single.json)|4,608|1140|265|878|3|22.88%|
|7613|[Same table · 8](../depth-rtx-12288/7613-grouped-open8.json)|—|—|—|—|—|—|
|7613|[Shuffled · 1](../depth-rtx-12288/7613-mixed-single.json)|1,728|1129|96|1035|2|8.31%|
|7613|[Shuffled · 8](../depth-rtx-12288/7613-mixed-open8.json)|—|—|—|—|—|—|

## Which question did it answer?

Add one previous solved question on the same table. Alone and blocked score the target with no example or with access to the example blocked. Open scores the target with context. First counts matches to the earlier answer. Hidden scores the target after masking just the displayed answer. The last two columns count prediction changes when editing only the earlier key or only the displayed answer, starting from the same valid example A. Each is out of 96. A change need not be a correction. Missing interventions are pending.

|Seed|Group|Alone|Blocked|Open|First|Hidden|Edit key|Edit display|
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|7612|[Same table · 1](../interventions-rtx-12288/7612-grouped-single.json)|96|96|2|89|2|94|1|
|7612|[Same table · 8](../interventions-rtx-12288/7612-grouped-open8.json)|15|15|15|5|15|0|0|
|7612|[Shuffled · 1](../interventions-rtx-12288/7612-mixed-single.json)|96|96|1|89|1|96|4|
|7612|[Shuffled · 8](../interventions-rtx-12288/7612-mixed-open8.json)|4|4|4|9|4|0|0|
|7613|[Same table · 1](../interventions-rtx-12288/7613-grouped-single.json)|94|94|0|82|0|91|1|
|7613|[Same table · 8](../interventions-rtx-12288/7613-grouped-open8.json)|5|5|5|10|5|0|0|
|7613|[Shuffled · 1](../interventions-rtx-12288/7613-mixed-single.json)|96|96|0|92|0|95|0|
|7613|[Shuffled · 8](../interventions-rtx-12288/7613-mixed-open8.json)|9|9|8|4|9|2|1|

## Reproduce from aggregate data

Use [the reader](../../../../../../tools/residual/reader_context_amount.py) from the repository root with a new sibling directory of the original runs. Pass the path of this directory to verify the published files.

```sh
python -S -m tools.residual.reader_context_amount "$new_sibling"
python -S -m tools.residual.reader_context_amount "$new_sibling" --check
```
