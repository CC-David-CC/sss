# Time budgets and retention

[Overview](README.md) · [Protocol](../CONTEXT-DEPTH.md)

## What was available at the same training cost?

Each time column gives **correct out of 1,152 at update** using the last reading at or before that many synchronized training seconds. No interpolation or best-so-far selection. A finished run keeps its endpoint. Large gaps between readings can obscure the actual crossing time. The desktop was shared, and training intervals include thermal pauses. Evaluation and checkpointing are outside this clock. This compares the observed learning curves, without assuming an intermediate checkpoint was retained.

Positions/s counts 800 input positions per update. Peak MiB reports the largest allocated and reserved PyTorch readings across all segments, separately. These include training and evaluation. Restart gives the step of the last verified resume. A dash means that run finished in a single invocation.

|Seed|Training|120 s|300 s|480 s|Positions/s|Peak MiB alloc / reserve|Restart|
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|[grouped-open2](7612-grouped-open2.json)|104 at 2,304|96 at 6,144|91 at 9,216|17,732|793.6 / 1226.0|—|
|7612|[grouped-open4](7612-grouped-open4.json)|96 at 2,304|93 at 6,144|93 at 9,216|18,082|843.7 / 1212.0|—|
|7612|[grouped-open8](7612-grouped-open8.json)|96 at 1,728|96 at 4,608|96 at 6,144|14,479|951.8 / 1326.0|—|
|7612|[grouped-single](7612-grouped-single.json)|102 at 2,304|95 at 4,608|1152 at 9,216|17,322|788.5 / 1216.0|1152|
|7612|[mixed-open8](7612-mixed-open8.json)|96 at 2,304|96 at 4,608|96 at 9,216|15,481|951.8 / 1326.0|—|
|7612|[mixed-single](7612-mixed-single.json)|98 at 2,304|577 at 4,608|1036 at 6,144|16,379|788.5 / 1216.0|6144|
|7613|[grouped-open2](7613-grouped-open2.json)|96 at 3,072|95 at 6,144|89 at 9,216|19,915|793.6 / 1226.0|—|
|7613|[grouped-open4](7613-grouped-open4.json)|96 at 2,304|100 at 6,144|90 at 9,216|19,056|843.7 / 1212.0|—|
|7613|[grouped-open8](7613-grouped-open8.json)|96 at 1,728|97 at 4,608|98 at 9,216|15,908|951.8 / 1404.0|288|
|7613|[grouped-single](7613-grouped-single.json)|96 at 2,304|635 at 6,144|987 at 9,216|19,958|788.9 / 1214.0|—|
|7613|[mixed-open8](7613-mixed-open8.json)|96 at 2,304|96 at 6,144|96 at 9,216|17,604|951.8 / 1326.0|—|
|7613|[mixed-single](7613-mixed-single.json)|96 at 2,304|943 at 6,144|1051 at 9,216|18,415|788.5 / 1216.0|2304|
|7614|[grouped-open2](7614-grouped-open2.json)|94 at 2,304|88 at 6,144|100 at 9,216|17,476|793.6 / 1226.0|—|
|7614|[grouped-open4](7614-grouped-open4.json)|96 at 2,304|96 at 6,144|96 at 9,216|18,792|842.9 / 1274.0|6144|
|7614|[grouped-open8](7614-grouped-open8.json)|96 at 2,304|96 at 4,608|96 at 6,144|14,546|951.8 / 1402.0|2304|
|7614|[grouped-single](7614-grouped-single.json)|424 at 3,072|1146 at 6,144|1106 at 12,288|21,402|788.9 / 1214.0|—|
|7614|[mixed-open8](7614-mixed-open8.json)|96 at 2,304|96 at 6,144|96 at 9,216|16,339|951.8 / 1326.0|—|
|7614|[mixed-single](7614-mixed-single.json)|96 at 3,072|92 at 6,144|199 at 12,288|21,068|788.5 / 1216.0|1152|

## Which answers survived?

Original questions on 48 fresh tables from 9,216 to 12,288 updates, without examples at test time. Each row counts 1,152 questions. Δ is gained minus lost. Row only counts a correct attention location with an incorrect answer at the endpoint. Answer only counts the converse. These are diagnostic associations. They do not identify a causal pathway.

|Seed|Training|Kept|Gained|Lost|Neither|Δ|Both row and answer|Row only|Answer only|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|grouped-open2|2|106|89|955|+17|105|1010|3|
|7612|grouped-open4|0|104|93|955|+11|89|914|15|
|7612|grouped-open8|0|96|96|960|+0|14|116|82|
|7612|grouped-single|1147|0|5|0|-5|1147|4|0|
|7612|mixed-open8|0|96|96|960|+0|8|97|88|
|7612|mixed-single|1148|4|0|0|+4|1152|0|0|
|7613|grouped-open2|9|92|80|971|+12|94|942|7|
|7613|grouped-open4|1|90|89|972|+1|90|1040|1|
|7613|grouped-open8|0|96|98|958|-2|14|173|82|
|7613|grouped-single|966|151|21|14|+130|1112|34|5|
|7613|mixed-open8|0|96|96|960|+0|7|80|89|
|7613|mixed-single|1034|100|17|1|+83|1134|17|0|
|7614|grouped-open2|40|61|60|991|+1|98|1035|3|
|7614|grouped-open4|0|96|96|960|+0|19|168|77|
|7614|grouped-open8|0|96|96|960|+0|10|86|86|
|7614|grouped-single|1101|5|45|1|-40|1106|45|0|
|7614|mixed-open8|0|90|96|966|-6|10|85|80|
|7614|mixed-single|6|193|181|772|+12|199|952|0|

## Does the prediction follow the question?

The 96 repeated subset targets and paired controls. K changes the requested key and must change the correct symbol. R reorders rows and must leave the correct symbol unchanged. Change counts first-symbol flips. Both counts whole-answer success on both sides. P is the mean probability of the correct first symbol without demonstrations.

|Seed|Training|Alone|K change|K both|R change|R both|P|
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|grouped-open2|8|69|0|65|0|0.0866|
|7612|grouped-open4|14|52|0|6|14|0.0847|
|7612|grouped-open8|15|0|0|0|15|0.0833|
|7612|grouped-single|96|96|95|0|96|0.9970|
|7612|mixed-open8|4|0|0|0|4|0.0821|
|7612|mixed-single|96|96|96|0|96|1.0000|
|7613|grouped-open2|8|49|1|29|4|0.0804|
|7613|grouped-open4|11|57|0|15|7|0.0842|
|7613|grouped-open8|5|0|0|0|5|0.0826|
|7613|grouped-single|94|96|91|4|92|0.9796|
|7613|mixed-open8|9|0|0|1|9|0.0835|
|7613|mixed-single|96|96|95|0|96|0.9949|
|7614|grouped-open2|11|58|0|22|9|0.0828|
|7614|grouped-open4|2|0|0|0|2|0.0823|
|7614|grouped-open8|2|0|0|0|2|0.0816|
|7614|grouped-single|93|96|89|4|91|0.9596|
|7614|mixed-open8|6|14|0|22|5|0.0834|
|7614|mixed-single|13|81|0|57|4|0.1575|
