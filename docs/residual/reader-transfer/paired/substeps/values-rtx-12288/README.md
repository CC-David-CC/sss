# Does the answer follow a changed value?

[Protocol](../CONTEXT-VALUES.md) · [Worked examples](../cue-rtx-12288/README.md) · [Isolated readers](../depth-rtx-12288/README.md)

Each question asks for one of two values for the same key. Swap their labels everywhere in the table and ask the same question again. A reader passes the pair only if it gives **both** correct answers and stops after each. Repeating a favorite answer cannot pass.

![Counts correct before and after the swap](values.svg)

The native column measures the frozen model on its own. In the other columns we supplied the row location and changed the read inside block four. These interventions diagnose where information might be lost. They require information unavailable to a normal reader.

## What changed when we swapped the values?

The three isolated readers scored **1,054–1,139/1,152** pairs on their own. The six group-trained readers scored **0/1,152**. With a full replacement using the correct value vector, their respective ranges were 1,057–1,146 and 0. Training also differed in the attention preference and availability of instructions. This comparison cannot isolate the effect of grouping.

Among the six, [7614 · Explicit](7614-local-explicit.json) ranked the correct row first most often (1,140/1,152). Its average attention on the requested row placed 98.66% of total weight on the instruction and 0.0023% on the value. The reader emitted 2 distinct symbols and changed its first answer on 8 questions after the swap. It got 0 pairs right on its own and 0 with the correct value vector forced into the read.

This is a descriptive example chosen by row accuracy. A location score alone cannot establish that the reader used the requested information. The paired edits test that behavior directly at this checkpoint. Longer training could change it.

## What did the reader do on its own?

Each row covers the same 1,152 questions on 48 development tables. Located counts the correct row ranked first. Joint counts those also answered correctly. Exact includes every correct answer and stop. Variety counts different symbols emitted. Changed counts any different first symbol after a relevant edit, even a wrong one.

The last three columns count questions correct both before and after each edit. Swap changes the answer. Unrelated changes two other values. Order rearranges rows. The last two edits preserve the answer. They can reveal fragility even if most outputs stay unchanged.

|Reader|Located|Joint|Exact|Variety|Changed|Swap|Unrelated|Order|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|[7612 · Isolated](7612-grouped-single.json)|1151|1147|1147|12|1151|1139|1147|1142|
|[7612 · Explicit](7612-local-explicit.json)|115|10|96|3|1|0|96|94|
|[7612 · Half hidden](7612-local-latent.json)|93|12|96|2|0|0|96|96|
|[7613 · Isolated](7613-grouped-single.json)|1146|1112|1117|12|1147|1101|1114|1099|
|[7613 · Explicit](7613-local-explicit.json)|99|6|94|2|7|0|94|51|
|[7613 · Half hidden](7613-local-latent.json)|569|48|104|2|14|0|103|52|
|[7614 · Isolated](7614-grouped-single.json)|1151|1106|1106|12|1140|1054|1106|1079|
|[7614 · Explicit](7614-local-explicit.json)|1140|95|97|2|8|0|96|63|
|[7614 · Half hidden](7614-local-latent.json)|745|59|96|1|0|0|96|96|

## Where was the attention?

Mean weight on the correct row and its four fields before any edits. We average over heads. The last three answer counts use only the questions originally located correctly. The final column is that denominator. Matched and full force the correct payload.

|Reader|Row|Key|Instruction|Destination|Payload|Native|Matched|Full|Located|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|[7612 · Isolated](7612-grouped-single.json)|99.81%|0.00%|0.01%|0.00%|99.80%|1147|1147|1148|1151|
|[7612 · Explicit](7612-local-explicit.json)|8.40%|0.00%|8.40%|0.00%|0.00%|10|11|11|115|
|[7612 · Half hidden](7612-local-latent.json)|8.05%|4.09%|0.00%|0.00%|3.96%|12|12|12|93|
|[7613 · Isolated](7613-grouped-single.json)|99.59%|0.11%|0.15%|63.58%|35.76%|1112|1108|1108|1146|
|[7613 · Explicit](7613-local-explicit.json)|8.17%|0.01%|7.97%|0.00%|0.19%|6|6|4|99|
|[7613 · Half hidden](7613-local-latent.json)|50.03%|50.03%|0.00%|0.00%|0.00%|48|48|47|569|
|[7614 · Isolated](7614-grouped-single.json)|99.87%|0.00%|0.00%|0.00%|99.87%|1106|1106|1106|1151|
|[7614 · Explicit](7614-local-explicit.json)|98.66%|0.00%|98.66%|0.00%|0.00%|95|92|92|1140|
|[7614 · Half hidden](7614-local-latent.json)|65.71%|65.68%|0.03%|0.00%|0.00%|59|59|59|745|

## Can a forced read change the result?

Correct, other and instruction count original questions answered exactly after replacing the read with a vector from that token. The other row has the same key and the opposite instruction. Foil counts the other row’s answer with a stop when we force its payload. Gains and losses compare the correct payload with the original native read.

W / T / L counts tables with more, the same or fewer correct answers under the correct payload compared with the other payload. The last three columns require both versions of the relevant edit correct under the same intervention.

### Move the original row weight in each head

|Reader|Correct|Other|Instruction|Foil|Gains|Losses|W / T / L|Pair correct|Pair other|Pair instruction|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|[7612 · Isolated](7612-grouped-single.json)|1147|213|302|232|0|0|48 / 0 / 0|1139|30|54|
|[7612 · Explicit](7612-local-explicit.json)|103|102|96|98|25|18|4 / 41 / 3|0|0|0|
|[7612 · Half hidden](7612-local-latent.json)|96|96|96|96|0|0|0 / 48 / 0|0|0|0|
|[7613 · Isolated](7613-grouped-single.json)|1113|456|592|167|1|5|48 / 0 / 0|1097|181|283|
|[7613 · Explicit](7613-local-explicit.json)|96|98|93|96|4|2|0 / 47 / 1|0|0|1|
|[7613 · Half hidden](7613-local-latent.json)|105|96|103|102|3|2|11 / 33 / 4|0|0|0|
|[7614 · Isolated](7614-grouped-single.json)|1106|148|117|484|0|0|48 / 0 / 0|1054|28|6|
|[7614 · Explicit](7614-local-explicit.json)|94|92|97|104|3|6|7 / 36 / 5|0|0|0|
|[7614 · Half hidden](7614-local-latent.json)|96|96|96|96|0|0|0 / 48 / 0|0|0|0|

### Replace the full read with one vector in each head

|Reader|Correct|Other|Instruction|Foil|Gains|Losses|W / T / L|Pair correct|Pair other|Pair instruction|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|[7612 · Isolated](7612-grouped-single.json)|1149|212|303|231|2|0|48 / 0 / 0|1146|30|54|
|[7612 · Explicit](7612-local-explicit.json)|96|97|98|95|95|95|0 / 47 / 1|0|0|0|
|[7612 · Half hidden](7612-local-latent.json)|96|96|87|96|0|0|0 / 48 / 0|0|0|0|
|[7613 · Isolated](7613-grouped-single.json)|1113|456|592|167|1|5|48 / 0 / 0|1097|181|283|
|[7613 · Explicit](7613-local-explicit.json)|96|99|96|93|22|20|3 / 41 / 4|0|0|0|
|[7613 · Half hidden](7613-local-latent.json)|104|97|100|104|8|8|12 / 28 / 8|0|0|0|
|[7614 · Isolated](7614-grouped-single.json)|1107|148|117|486|1|0|48 / 0 / 0|1057|28|6|
|[7614 · Explicit](7614-local-explicit.json)|93|92|96|104|3|7|7 / 35 / 6|0|0|0|
|[7614 · Half hidden](7614-local-latent.json)|96|96|96|96|0|0|0 / 48 / 0|0|0|0|

A matched change can be tiny when the original weight is small. Full replacement can change the scale of the read. A vector at one token can already contain information from other tokens. A weak effect alone cannot tell us whether encoding, this intervention or a later step failed.

## Audit and reuse

All nine readers had 30,451,712 parameters. The isolated readers trained on one question at a time. Explicit and half hidden trained on groups of eight with a local attention preference. Only half hidden practiced without the requested instruction on half the groups. Every test here supplies the instruction. All are exploratory development measurements. Questions share tables and are repeated across conditions. The three seeds are separate runs.

- [Answers](answers.csv) includes gains and losses relative to the native read on each input, probability of the correct answer and two logit margins. Margin compares the target to the strongest alternative. Versus other compares it to the other row’s value.
- [Attention](attention.csv) splits out original hits and misses even after an edit. The view counts refer to the whole edited or original panel and repeat on each line. An empty stratum has no mean.
- [Paired changes](pairs.csv) compares the same requests. Table wins count tables on which the right column scored more exact answers. Changed counts first-symbol differences.
- [Cost](readers.csv) shows evaluation time, total measured time and peak bytes allocated by the framework. These are per reader across all 20 runs. Each includes a sham for each of the four inputs with identical logits and row probabilities required.

Use Python from the repository root. Checking the aggregate files needs only the standard library. Reproducing the model interventions requires the original private checkpoints.

```sh
python -BS -m unittest sss_tests.test_reader_cue_values
python -BS -m tools.residual.reader_cue_values docs/residual/reader-transfer/paired/substeps/values-rtx-12288 --check
```
