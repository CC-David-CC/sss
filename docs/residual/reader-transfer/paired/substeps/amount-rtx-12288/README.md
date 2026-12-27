# Does adding examples help?

[Protocol](../CONTEXT-DEPTH.md) · [Trajectories](../depth-rtx-12288/README.md) · [Interventions](../interventions-rtx-12288/README.md) · [Hidden relation design](../CONTEXT-CUES.md)

These are **self-contained** questions. The instruction, lookup key and full table are in the final request. Examples can be helpful or distracting. For the separate study of instructions that require evidence from earlier questions, see the hidden relation design.

Completed **12 of 18** training runs and 12 post-training interventions. This descriptive analysis was added after the first five runs. The original scores, budgets and decision rules remain unchanged. Each model has 30,451,712 trainable parameters.

![Correct answers as a function of examples at training and evaluation](amount.svg)

## Read the grid

Every update uses eight supervised requests and 800 positions. The number in the first column gives the length of each causal group during **training**. At 1 all eight are isolated. At 2 there are four pairs. At 4 there are two groups. At 8 the last request can see seven worked examples. A group of eight does not give every request seven examples. The mean number of preceding requests in it is 3.5. Same table also fixes the operation within an update. Shuffling changes both order and batch composition.

At **evaluation**, the numbered columns show how many solved examples precede the final question. Every length uses the very same 96 targets from 48 fresh tables. All require the target value and its generated stop. Longer prefixes extend shorter ones. The standalone census covers all 1,152 questions, including these 96. It contains no examples. Neither panel is an independent test of the other.

Combined rows use the same seeds, 7612, 7613, 7614. Each must have all four isolated and visible-eight controls. A row with any of these seeds missing stays pending. Totals count repeated predictions on shared questions, so each denominator counts exposures. Each question appears once per seed. The 96-question subset need not be balanced.

### Same-table examples

Full out of 3,456. Columns 0 through 7 out of 288. In the second panel, all examples use a practice table with the identical sequence of answer symbols. This also changes table familiarity.

|Training group|Full|0|1|2|3|4|5|6|7|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Same table · 1|3370|283|2|3|5|5|5|5|5|
|Same table · 2|Pending| | | | | | | | |
|Same table · 4|Pending| | | | | | | | |
|Same table · 8|288|22|22|22|22|21|24|25|25|
|Shuffled · 1|2485|205|7|4|6|6|6|7|6|
|Shuffled · 8|282|19|17|20|19|19|21|21|21|

### Matched answers on another table

Full out of 3,456. Columns 0 through 7 out of 288. In the second panel, all examples use a practice table with the identical sequence of answer symbols. This also changes table familiarity.

|Training group|Full|0|1|2|3|4|5|6|7|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Same table · 1|3370|283|4|4|3|3|3|3|4|
|Same table · 2|Pending| | | | | | | | |
|Same table · 4|Pending| | | | | | | | |
|Same table · 8|288|22|22|22|22|22|26|25|25|
|Shuffled · 1|2485|205|7|8|7|11|11|11|11|
|Shuffled · 8|282|19|17|20|20|22|21|23|20|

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
|7614|[Same table · 1](../depth-rtx-12288/7614-grouped-single.json)|1,152 / 41.0|4,608 / 169.2|6,144 / 225.0|1106|+95.64|1101|12|459.3|
|7614|[Same table · 8](../depth-rtx-12288/7614-grouped-open8.json)|—|—|—|96|+0.00|0|1|675.8|
|7614|[Shuffled · 1](../depth-rtx-12288/7614-mixed-single.json)|4,608 / 166.0|—|—|199|+9.75|6|11|466.6|
|7614|[Shuffled · 8](../depth-rtx-12288/7614-mixed-open8.json)|—|—|—|90|-0.57|0|3|601.7|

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
|7614|[Same table · 1](../depth-rtx-12288/7614-grouped-single.json)|1,152|1082|96|991|5|8.31%|
|7614|[Same table · 8](../depth-rtx-12288/7614-grouped-open8.json)|—|—|—|—|—|—|
|7614|[Shuffled · 1](../depth-rtx-12288/7614-mixed-single.json)|4,608|1152|104|1048|0|8.32%|
|7614|[Shuffled · 8](../depth-rtx-12288/7614-mixed-open8.json)|—|—|—|—|—|—|

## Did it learn on the examples it actually trained with?

A reader might do poorly on a standalone evaluation because it practiced with context. Check its loss **during training** in that original format. Train NLL is mean cross-entropy per token over the final 3,072 updates, with one value and one stop token per question. This excludes the route and hint losses. A model assigning equal probability to the 12 allowed answers and predicting the stop perfectly would score ln(12)/2, about 1.24245 nats per token. Train bits = (ln(12) − 2 × train NLL) / ln(2). The window spans 24,576 questions while weights are changing.

Practice and fresh NLL use **only the value** in a standalone question, recorded at the final model on 1,536 and 1,152 questions respectively. Here bits = (ln(12) − NLL) / ln(2). Positive bits mean a shorter average code for correct targets than the baseline. Negative bits mean worse predictions. These are comparisons to a common reference. Subtracting the training and standalone columns would mix time, context and stop handling. Scores near zero can also hide gains and losses that cancel across positions.

This exploratory analysis was added after nine completed runs. All three savings are in bits per question.

|Seed|Group|Train NLL|Train bits|Practice NLL|Practice bits|Fresh NLL|Fresh bits|
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|[Same table · 1](../depth-rtx-12288/7612-grouped-single.json)|0.12605|+3.2213|0.03199|+3.5388|0.02497|+3.5489|
|7612|[Same table · 8](../depth-rtx-12288/7612-grouped-open8.json)|1.24476|-0.0066|2.48685|-0.0028|2.48690|-0.0029|
|7612|[Shuffled · 1](../depth-rtx-12288/7612-mixed-single.json)|0.02590|+3.5102|0.00000|+3.5850|0.00000|+3.5850|
|7612|[Shuffled · 8](../depth-rtx-12288/7612-mixed-open8.json)|1.24615|-0.0107|2.48719|-0.0033|2.48721|-0.0033|
|7613|[Same table · 1](../depth-rtx-12288/7613-grouped-single.json)|0.09537|+3.3098|0.09445|+3.4487|0.17425|+3.3336|
|7613|[Same table · 8](../depth-rtx-12288/7613-grouped-open8.json)|1.24539|-0.0085|2.48801|-0.0045|2.48803|-0.0045|
|7613|[Shuffled · 1](../depth-rtx-12288/7613-mixed-single.json)|0.04168|+3.4647|0.07313|+3.4795|0.04833|+3.5152|
|7613|[Shuffled · 8](../depth-rtx-12288/7613-mixed-open8.json)|1.25147|-0.0260|2.48977|-0.0070|2.48952|-0.0067|
|7614|[Same table · 1](../depth-rtx-12288/7614-grouped-single.json)|0.03832|+3.4744|0.08952|+3.4558|0.09105|+3.4536|
|7614|[Same table · 8](../depth-rtx-12288/7614-grouped-open8.json)|1.24475|-0.0066|2.48985|-0.0071|2.48985|-0.0071|
|7614|[Shuffled · 1](../depth-rtx-12288/7614-mixed-single.json)|0.91648|+0.9406|1.81518|+0.9662|1.90592|+0.8353|
|7614|[Shuffled · 8](../depth-rtx-12288/7614-mixed-open8.json)|1.24687|-0.0127|2.48575|-0.0012|2.48569|-0.0011|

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
|7614|[Same table · 1](../interventions-rtx-12288/7614-grouped-single.json)|93|93|0|77|0|93|0|
|7614|[Same table · 8](../interventions-rtx-12288/7614-grouped-open8.json)|2|2|2|6|2|0|0|
|7614|[Shuffled · 1](../interventions-rtx-12288/7614-mixed-single.json)|13|13|6|13|5|80|0|
|7614|[Shuffled · 8](../interventions-rtx-12288/7614-mixed-open8.json)|6|6|5|12|6|8|0|

## Reproduce from aggregate data

Use [the reader](../../../../../../tools/residual/reader_context_amount.py) from the repository root with a new sibling directory of the original runs. Pass the path of this directory to verify the published files.

```sh
python -S -m tools.residual.reader_context_amount "$new_sibling"
python -S -m tools.residual.reader_context_amount "$new_sibling" --check
```
