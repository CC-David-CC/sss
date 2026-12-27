# Can a longer prefix speed up learning?

18 of 18 trajectories on NVIDIA GeForce RTX 3070. PyTorch 2.7.1+cu118, CUDA 11.8. Each completed arm includes 98,304 questions in 12,288 updates.

[Design and replay](../CONTEXT-DEPTH.md) · [Short comparison](../CONTEXT.md)

![Learning curves](training.svg)

## Learning without examples at test time

The first two milestones are the first observed 50% correct on 1,152 questions from 48 fresh tables. Sustained requires at least 90% on the indicated metric on each of two consecutive readings and reports the later step. Times in parentheses count synchronized training only. A dash means unreached within the observed range. Row uses block four's top attention row. Exact requires the correct symbol and its generated stop.

|Seed|Training|First 50% row|First 50% exact|Sustained row|Sustained exact|Final row|Final exact|Practice /1,536|Train s|Eval s|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|[grouped-single](7612-grouped-single.json)|3,072 (142.0 s)|9,216 (444.1 s)|6,144 (316.6 s)|12,288 (567.5 s)|1151|1147|1530|567.5|104.3|
|7612|[grouped-open2](7612-grouped-open2.json)|1,728 (72.4 s)|—|3,072 (138.3 s)|—|1115|108|158|554.4|136.1|
|7612|[grouped-open4](7612-grouped-open4.json)|9,216 (413.1 s)|—|—|—|1003|104|143|543.6|109.4|
|7612|[grouped-open8](7612-grouped-open8.json)|—|—|—|—|130|96|128|679.0|112.7|
|7612|[mixed-single](7612-mixed-single.json)|1,152 (52.6 s)|4,608 (236.7 s)|2,304 (105.9 s)|12,288 (600.2 s)|1152|1152|1536|600.2|121.6|
|7612|[mixed-open8](7612-mixed-open8.json)|—|—|—|—|105|96|128|635.0|104.7|
|7613|[grouped-single](7613-grouped-single.json)|1,728 (68.5 s)|6,144 (245.9 s)|6,144 (245.9 s)|—|1146|1117|1508|492.5|106.7|
|7613|[grouped-open2](7613-grouped-open2.json)|4,608 (176.7 s)|—|—|—|1036|101|140|493.6|111.1|
|7613|[grouped-open4](7613-grouped-open4.json)|9,216 (385.8 s)|—|—|—|1130|91|128|515.9|108.3|
|7613|[grouped-open8](7613-grouped-open8.json)|—|—|—|—|187|96|128|618.0|108.1|
|7613|[mixed-single](7613-mixed-single.json)|1,728 (68.8 s)|6,144 (255.2 s)|2,304 (93.8 s)|12,288 (533.8 s)|1151|1134|1517|533.8|126.5|
|7613|[mixed-open8](7613-mixed-open8.json)|—|—|—|—|87|96|127|558.4|111.7|
|7614|[grouped-single](7614-grouped-single.json)|1,152 (41.0 s)|4,608 (169.2 s)|1,728 (61.8 s)|6,144 (225.0 s)|1151|1106|1475|459.3|125.8|
|7614|[grouped-open2](7614-grouped-open2.json)|1,152 (48.0 s)|—|3,072 (134.0 s)|—|1133|101|153|562.5|132.0|
|7614|[grouped-open4](7614-grouped-open4.json)|—|—|—|—|187|96|128|523.1|109.8|
|7614|[grouped-open8](7614-grouped-open8.json)|—|—|—|—|96|96|128|675.8|126.4|
|7614|[mixed-single](7614-mixed-single.json)|4,608 (166.0 s)|—|6,144 (242.3 s)|—|1151|199|347|466.6|111.2|
|7614|[mixed-open8](7614-mixed-open8.json)|—|—|—|—|95|90|123|601.7|118.6|

[See scores at equal training budgets, retention and key changes](AUDIT.md)

![Synchronized training times](training-time.svg)

## Same-seed contrasts

Each difference is the second condition minus the first at the endpoint. The last column divides the two training times. Missing pairs are excluded. Different question orders change the gradient batches.

|First|Second|Seeds|Δ exact by seed|Mean change|Mean time ratio|
|---|---|---|---|---:|---:|
|grouped-single|grouped-open2|7612, 7613, 7614|-1039, -1016, -1005|-1020.0|1.07×|
|grouped-single|grouped-open4|7612, 7613, 7614|-1043, -1026, -1010|-1026.3|1.05×|
|grouped-single|grouped-open8|7612, 7613, 7614|-1051, -1021, -1010|-1027.3|1.31×|
|grouped-single|mixed-single|7612, 7613, 7614|+5, +17, -907|-295.0|1.05×|
|mixed-single|mixed-open8|7612, 7613, 7614|-1056, -1038, -109|-734.3|1.13×|
|grouped-open8|mixed-open8|7612, 7613, 7614|+0, +0, -6|-2.0|0.91×|

## How many solved examples help?

![Change in correct answers by prefix length](prefix.svg)

One fixed subset of 96 queries. Each cell shows exact answers with the requested table followed by the signed difference against the same answers shown on another table. A negative value means the different table did better. The Alone column gives the unassisted score. Do not pool the repeated queries.

|Seed|Training|Alone|1|2|3|4|5|6|7|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|grouped-open2|8|9 (-1)|13 (+2)|14 (+7)|13 (+5)|11 (+2)|10 (+2)|9 (+1)|
|7612|grouped-open4|14|12 (+4)|10 (+1)|7 (+1)|8 (+1)|6 (+2)|5 (+1)|5 (+0)|
|7612|grouped-open8|15|15 (+0)|15 (+0)|15 (+0)|15 (+0)|15 (+0)|15 (+0)|15 (+0)|
|7612|grouped-single|96|2 (+0)|1 (-2)|2 (+0)|2 (+0)|2 (+0)|2 (+0)|2 (+0)|
|7612|mixed-open8|4|4 (+0)|4 (+0)|4 (+0)|4 (+0)|4 (+0)|4 (+0)|4 (+0)|
|7612|mixed-single|96|1 (-2)|0 (-3)|0 (-2)|0 (-2)|0 (-3)|0 (-4)|0 (-4)|
|7613|grouped-open2|8|5 (-1)|6 (+2)|4 (+0)|3 (-1)|2 (-3)|4 (+0)|5 (+1)|
|7613|grouped-open4|11|10 (+1)|9 (+0)|9 (+0)|9 (+0)|10 (+0)|10 (+0)|10 (+0)|
|7613|grouped-open8|5|5 (+0)|5 (+0)|5 (+0)|5 (+0)|5 (+0)|5 (+0)|5 (+0)|
|7613|grouped-single|94|0 (-1)|2 (+1)|3 (+2)|3 (+2)|3 (+2)|3 (+2)|3 (+1)|
|7613|mixed-open8|9|8 (+0)|8 (+0)|7 (-1)|7 (-2)|8 (+0)|7 (-2)|7 (+1)|
|7613|mixed-single|96|0 (+0)|0 (+0)|0 (+0)|0 (+0)|0 (+0)|0 (+0)|0 (+0)|
|7614|grouped-open2|11|11 (+3)|9 (+4)|12 (+7)|13 (+8)|11 (+7)|9 (+6)|10 (+8)|
|7614|grouped-open4|2|2 (+0)|2 (+0)|2 (+0)|5 (+1)|5 (+1)|5 (+1)|5 (+0)|
|7614|grouped-open8|2|2 (+0)|2 (+0)|2 (+0)|1 (-1)|4 (-2)|5 (+0)|5 (+0)|
|7614|grouped-single|93|0 (-1)|0 (+0)|0 (+0)|0 (+0)|0 (+0)|0 (+0)|0 (+0)|
|7614|mixed-open8|6|5 (+0)|8 (+0)|8 (+0)|8 (-1)|9 (+0)|10 (+0)|10 (+0)|
|7614|mixed-single|13|6 (+2)|4 (-1)|6 (+1)|6 (-3)|6 (-2)|7 (+0)|6 (-1)|
