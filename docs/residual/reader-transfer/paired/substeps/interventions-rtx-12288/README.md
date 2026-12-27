# How much does the earlier example control the answer?

Post-training diagnostic on 8 of 18 readers. Counts are out of 96 paired development questions from 48 tables. Unlisted conditions remain unmeasured. Each diagnostic must reproduce the original model digest and all checked baseline counts. This exploratory study was designed after seeing the first isolated result.

[Method and replay](../CONTEXT-INTERVENTION.md) · [Parent trajectories](../depth-rtx-12288/README.md)

## The example uses the same table

Alone uses one question. Packed keeps the example but blocks every link between examples. Flips counts differences in symbol or stop from Alone. Open allows all causal links. Hide answer excludes the displayed answer position. Only answer allows that one position from the example. It can contain information about the whole example. All five scores require the target symbol and a correct stop.

|Seed|Training|Alone|Packed|Flips|Open|Hide answer|Only answer|
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|[grouped-single](7612-grouped-single.json)|96|96|0|2|2|31|
|7612|[grouped-open8](7612-grouped-open8.json)|15|15|0|15|15|15|
|7612|[mixed-single](7612-mixed-single.json)|96|96|0|1|1|20|
|7612|[mixed-open8](7612-mixed-open8.json)|4|4|0|4|4|4|
|7613|[grouped-single](7613-grouped-single.json)|94|94|0|0|0|91|
|7613|[grouped-open8](7613-grouped-open8.json)|5|5|0|5|5|5|
|7613|[mixed-single](7613-mixed-single.json)|96|96|0|0|0|96|
|7613|[mixed-open8](7613-mixed-open8.json)|9|9|0|8|9|8|

### Change the earlier key and answer independently

Keep the final question fixed. The demonstration changes from A to B. A, B and the target have three distinct answers. Each cell gives **followed / changed**. Followed means the prediction moved specifically from A’s answer to B’s. Changed counts all first-symbol changes. In the four single-change conditions, one of the two examples deliberately shows an incorrect answer. The model never trains on them.

|Seed|Training|Key and display|Display at key A|Display at key B|Key at display A|Key at display B|
|---:|---|---:|---:|---:|---:|---:|
|7612|grouped-single|85 / 94|0 / 1|0 / 0|85 / 94|86 / 94|
|7612|grouped-open8|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|7612|mixed-single|85 / 96|0 / 4|0 / 3|84 / 96|84 / 95|
|7612|mixed-open8|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|7613|grouped-single|74 / 91|0 / 1|0 / 2|74 / 91|73 / 91|
|7613|grouped-open8|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|7613|mixed-single|89 / 95|0 / 0|0 / 0|89 / 95|89 / 95|
|7613|mixed-open8|0 / 2|0 / 1|0 / 0|0 / 2|0 / 3|

### Reverse seven demonstrations

Forward and reversed give exact target counts. Changed counts first-symbol flips. First and Last count predictions matching the answer at that position in both orders. All seven demonstrations and the target have distinct answers.

|Seed|Training|Forward|Reversed|Changed|First|Last|
|---:|---|---:|---:|---:|---:|---:|
|7612|grouped-single|2|0|93|84|0|
|7612|grouped-open8|15|15|0|0|0|
|7612|mixed-single|0|0|92|66|0|
|7612|mixed-open8|4|4|0|0|0|
|7613|grouped-single|3|3|89|72|0|
|7613|grouped-open8|5|5|0|0|0|
|7613|mixed-single|0|0|96|91|0|
|7613|mixed-open8|7|6|5|0|0|

## The example uses another table

Alone uses one question. Packed keeps the example but blocks every link between examples. Flips counts differences in symbol or stop from Alone. Open allows all causal links. Hide answer excludes the displayed answer position. Only answer allows that one position from the example. It can contain information about the whole example. All five scores require the target symbol and a correct stop.

|Seed|Training|Alone|Packed|Flips|Open|Hide answer|Only answer|
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|[grouped-single](7612-grouped-single.json)|96|96|0|2|2|30|
|7612|[grouped-open8](7612-grouped-open8.json)|15|15|0|15|15|15|
|7612|[mixed-single](7612-mixed-single.json)|96|96|0|3|3|23|
|7612|[mixed-open8](7612-mixed-open8.json)|4|4|0|4|4|4|
|7613|[grouped-single](7613-grouped-single.json)|94|94|0|1|1|94|
|7613|[grouped-open8](7613-grouped-open8.json)|5|5|0|5|5|5|
|7613|[mixed-single](7613-mixed-single.json)|96|96|0|0|0|96|
|7613|[mixed-open8](7613-mixed-open8.json)|9|9|0|8|9|8|

### Change the earlier key and answer independently

Keep the final question fixed. The demonstration changes from A to B. A, B and the target have three distinct answers. Each cell gives **followed / changed**. Followed means the prediction moved specifically from A’s answer to B’s. Changed counts all first-symbol changes. In the four single-change conditions, one of the two examples deliberately shows an incorrect answer. The model never trains on them.

|Seed|Training|Key and display|Display at key A|Display at key B|Key at display A|Key at display B|
|---:|---|---:|---:|---:|---:|---:|
|7612|grouped-single|86 / 95|0 / 0|0 / 2|86 / 95|86 / 95|
|7612|grouped-open8|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|7612|mixed-single|84 / 95|0 / 4|0 / 4|88 / 96|83 / 94|
|7612|mixed-open8|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|7613|grouped-single|74 / 92|0 / 1|0 / 1|73 / 92|74 / 92|
|7613|grouped-open8|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|
|7613|mixed-single|93 / 95|0 / 0|0 / 0|93 / 95|93 / 95|
|7613|mixed-open8|0 / 0|0 / 0|0 / 0|0 / 0|0 / 0|

### Reverse seven demonstrations

Forward and reversed give exact target counts. Changed counts first-symbol flips. First and Last count predictions matching the answer at that position in both orders. All seven demonstrations and the target have distinct answers.

|Seed|Training|Forward|Reversed|Changed|First|Last|
|---:|---|---:|---:|---:|---:|---:|
|7612|grouped-single|2|1|95|84|0|
|7612|grouped-open8|15|15|0|0|0|
|7612|mixed-single|4|0|95|72|0|
|7612|mixed-open8|4|4|0|0|0|
|7613|grouped-single|2|6|90|63|0|
|7613|grouped-open8|5|5|0|0|0|
|7613|mixed-single|0|0|95|95|0|
|7613|mixed-open8|6|7|4|0|0|
