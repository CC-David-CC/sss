# Can a longer prefix speed up learning?

2 of 18 trajectories on NVIDIA GeForce RTX 3070. PyTorch 2.7.1+cu118, CUDA 11.8. Each completed arm includes 98,304 questions in 12,288 updates.

[Design and replay](../CONTEXT-DEPTH.md) · [Short comparison](../CONTEXT.md)

![Learning curves](training.svg)

## Learning without examples at test time

The first two milestones are the first observed 50% correct on 1,152 questions from 48 fresh tables. Sustained requires at least 90% on the indicated metric on each of two consecutive readings and reports the later step. Times in parentheses count synchronized training only. A dash means unreached within the observed range. Row uses block four's top attention row. Exact requires the correct symbol and its generated stop.

|Seed|Training|First 50% row|First 50% exact|Sustained row|Sustained exact|Final row|Final exact|Practice /1,536|Train s|Eval s|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|[grouped-single](7612-grouped-single.json)|3,072 (142.0 s)|9,216 (444.1 s)|6,144 (316.6 s)|12,288 (567.5 s)|1151|1147|1530|567.5|104.3|
|7612|grouped-open2|Pending| | | | | | | | |
|7612|grouped-open4|Pending| | | | | | | | |
|7612|[grouped-open8](7612-grouped-open8.json)|—|—|—|—|130|96|128|679.0|112.7|
|7612|mixed-single|Pending| | | | | | | | |
|7612|mixed-open8|Pending| | | | | | | | |
|7613|grouped-single|Pending| | | | | | | | |
|7613|grouped-open2|Pending| | | | | | | | |
|7613|grouped-open4|Pending| | | | | | | | |
|7613|grouped-open8|Pending| | | | | | | | |
|7613|mixed-single|Pending| | | | | | | | |
|7613|mixed-open8|Pending| | | | | | | | |
|7614|grouped-single|Pending| | | | | | | | |
|7614|grouped-open2|Pending| | | | | | | | |
|7614|grouped-open4|Pending| | | | | | | | |
|7614|grouped-open8|Pending| | | | | | | | |
|7614|mixed-single|Pending| | | | | | | | |
|7614|mixed-open8|Pending| | | | | | | | |

[See scores at equal training budgets, retention and key changes](AUDIT.md)

![Synchronized training times](training-time.svg)

## Same-seed contrasts

Each difference is the second condition minus the first at the endpoint. The last column divides the two training times. Missing pairs are excluded. Different question orders change the gradient batches.

|First|Second|Seeds|Δ exact by seed|Mean change|Mean time ratio|
|---|---|---|---|---:|---:|
|grouped-single|grouped-open2|Pending| | | |
|grouped-single|grouped-open4|Pending| | | |
|grouped-single|grouped-open8|7612|-1051|-1051.0|1.20×|
|grouped-single|mixed-single|Pending| | | |
|mixed-single|mixed-open8|Pending| | | |
|grouped-open8|mixed-open8|Pending| | | |

## How many solved examples help?

![Change in correct answers by prefix length](prefix.svg)

One fixed subset of 96 queries. Each cell shows exact answers with the requested table followed by the signed difference against the same answers shown on another table. A negative value means the different table did better. The Alone column gives the unassisted score. Do not pool the repeated queries.

|Seed|Training|Alone|1|2|3|4|5|6|7|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|grouped-open8|15|15 (+0)|15 (+0)|15 (+0)|15 (+0)|15 (+0)|15 (+0)|15 (+0)|
|7612|grouped-single|96|2 (+0)|1 (-2)|2 (+0)|2 (+0)|2 (+0)|2 (+0)|2 (+0)|
