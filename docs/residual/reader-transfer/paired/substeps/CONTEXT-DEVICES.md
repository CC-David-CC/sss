# One curriculum on two execution stacks

Only shared seeds enter this comparison. Do not treat these as extra independent replicates. Each result counts 96 whole answers without demonstrations. K counts how often the predicted first symbol changed when we changed the requested key. The correct symbol changed on all 96. A change alone does not prove the answer is right.

- A used NVIDIA GeForce RTX 3070, PyTorch 2.7.1+cu118 and CUDA 11.8.
- B used NVIDIA RTX PRO 6000 Blackwell Workstation Edition, PyTorch 2.14.0+cu132 and CUDA 13.2.

Paired seeds 7612, 7613, 7614.
Missing pairs none.

Both weight columns compare exact model hashes. The initial check includes the query order and input bank. A different final hash says nothing by itself about how large a change was. The table cannot distinguish hardware effects from software effects.

|Seed|Training|Same start|Same end|A exact|B exact|A K|B K|A train s|B train s|
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
|7612|single|Yes|No|4|3|0|6|44.00|12.40|
|7612|masked8|Yes|No|4|3|0|6|53.76|11.82|
|7612|open2|Yes|No|4|4|4|1|50.55|12.19|
|7612|open4|Yes|No|4|3|0|7|55.54|12.19|
|7612|open8|Yes|No|4|4|0|0|54.68|11.78|
|7613|single|Yes|No|7|7|0|34|65.60|11.65|
|7613|masked8|Yes|No|7|7|0|34|68.09|11.86|
|7613|open2|Yes|No|7|7|0|0|64.04|12.25|
|7613|open4|Yes|No|7|7|0|0|63.19|12.24|
|7613|open8|Yes|No|5|7|0|0|68.93|12.62|
|7614|single|Yes|No|9|10|0|41|57.55|11.65|
|7614|masked8|Yes|No|9|10|0|41|57.34|11.83|
|7614|open2|Yes|No|9|9|0|0|55.64|12.86|
|7614|open4|Yes|No|9|9|0|0|53.58|12.17|
|7614|open8|Yes|No|4|9|0|1|59.51|11.79|

Time includes descheduling within a training interval. Desktop work and cooling breaks varied on the 3070. Treat the clocks as descriptive. See [the experimental design](CONTEXT.md).
