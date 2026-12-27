# Which examples carry a useful rule?

[Study design](../CONTEXT-CUES.md) · [Original trajectories](../depth-rtx-12288/README.md) · [All measured points](DETAIL.md)

Each seed starts from the same weights across conditions. All training packs contain eight requests. Local preference makes crossing an example boundary cost a factor of four in the attention odds. The latent condition also hides the requested relation throughout half the packs.

## Does it answer both versions?

The last input is identical. U and V have exactly the same sequence of worked answers. U and W have the same earlier inputs but different worked answers. Success requires the correct answer and stop for both variants. Triples require all three. Each count is out of 48 fresh tables. Retained requires a triple at both 9,216 and 12,288 updates.

|Seed|Training|U,V at seven|U,W at seven|Triples at seven|Retained|
|---:|---|---:|---:|---:|---:|
|7612|[Local preference](7612-local-explicit.json)|0|0|0|0|
|7612|[Local + hidden](7612-local-latent.json)|1|0|0|0|
|7613|[Local preference](7613-local-explicit.json)|0|0|0|0|
|7613|[Local + hidden](7613-local-latent.json)|0|0|0|0|
|7614|[Local preference](7614-local-explicit.json)|1|0|0|0|
|7614|[Local + hidden](7614-local-latent.json)|0|0|0|0|

![Paired rule and standalone results](cues.svg)

## How many worked examples?

Every entry counts complete triples out of 48. With zero demonstrations the rule is ambiguous. The same table and unrelated table versions use the same target. Longer prefixes include all earlier examples. Compare columns within one reader. These columns are repeated measurements.

|Seed|Training|Example table|0|1|2|3|4|5|6|7|
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|[Local preference](7612-local-explicit.json)|Same|0|0|0|0|0|0|0|0|
|7612|[Local preference](7612-local-explicit.json)|Unrelated|0|0|0|0|0|0|0|0|
|7612|[Local + hidden](7612-local-latent.json)|Same|0|0|0|0|0|0|0|0|
|7612|[Local + hidden](7612-local-latent.json)|Unrelated|0|0|0|0|0|0|0|0|
|7613|[Local preference](7613-local-explicit.json)|Same|0|0|0|0|0|0|0|0|
|7613|[Local preference](7613-local-explicit.json)|Unrelated|0|0|0|0|0|0|0|0|
|7613|[Local + hidden](7613-local-latent.json)|Same|0|0|0|0|0|0|0|0|
|7613|[Local + hidden](7613-local-latent.json)|Unrelated|0|0|0|0|0|0|0|0|
|7614|[Local preference](7614-local-explicit.json)|Same|0|0|0|0|0|0|0|0|
|7614|[Local preference](7614-local-explicit.json)|Unrelated|0|0|0|0|0|0|0|0|
|7614|[Local + hidden](7614-local-latent.json)|Same|0|0|0|0|0|0|0|0|
|7614|[Local + hidden](7614-local-latent.json)|Unrelated|0|0|0|0|0|0|0|0|

## Transfer to a standalone question

The target itself supplies its relation here. Score all 1,152 standalone questions. First is the first observed half correct. Sustained is the second of two consecutive readings at 90% or better. Intermediate crossing times are unknown. See the detailed report for compute and separate clocks. The 96-question column uses a smaller standalone subset, then the same subset with seven solved examples.

|Seed|Condition|First 50%|Sustained 90%|Final /1,152|Alone → seven /96|
|---:|---|---:|---:|---:|---:|
|7612|[Isolated](../depth-rtx-12288/7612-grouped-single.json)|9,216 (444.1 s)|12,288 (567.5 s)|1147|96 → 2|
|7612|[Full access](../depth-rtx-12288/7612-grouped-open8.json)|Unreached|Unreached|96|15 → 15|
|7612|[Local preference](7612-local-explicit.json)|Unreached|Unreached|96|15 → 15|
|7612|[Local + hidden](7612-local-latent.json)|Unreached|Unreached|96|4 → 9|
|7613|[Isolated](../depth-rtx-12288/7613-grouped-single.json)|6,144 (245.9 s)|Unreached|1117|94 → 3|
|7613|[Full access](../depth-rtx-12288/7613-grouped-open8.json)|Unreached|Unreached|96|5 → 5|
|7613|[Local preference](7613-local-explicit.json)|Unreached|Unreached|94|4 → 5|
|7613|[Local + hidden](7613-local-latent.json)|Unreached|Unreached|104|8 → 7|
|7614|[Isolated](../depth-rtx-12288/7614-grouped-single.json)|4,608 (169.2 s)|6,144 (225.0 s)|1106|93 → 0|
|7614|[Full access](../depth-rtx-12288/7614-grouped-open8.json)|Unreached|Unreached|96|2 → 5|
|7614|[Local preference](7614-local-explicit.json)|Unreached|Unreached|97|3 → 9|
|7614|[Local + hidden](7614-local-latent.json)|Unreached|Unreached|96|2 → 2|

## What happens when the evidence changes?

Counts out of 48 at seven examples. Hidden is the ordinary triple. Reverse keeps all demonstrations. Labels makes the relation of each example visible. The target's relation stays hidden. Removing answers makes U and W indistinguishable. Blocking all links removes all evidence. Swapped counts the U,V pair if both responses would be correct under each other's assignments.

|Seed|Condition|Hidden|Reverse|Labels|No answers|Blocked|Swapped pair|
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|[Local preference](7612-local-explicit.json)|0|0|0|0|0|0|
|7612|[Local + hidden](7612-local-latent.json)|0|0|0|0|0|1|
|7613|[Local preference](7613-local-explicit.json)|0|0|0|0|0|0|
|7613|[Local + hidden](7613-local-latent.json)|0|0|0|0|0|0|
|7614|[Local preference](7614-local-explicit.json)|0|0|0|0|0|0|
|7614|[Local + hidden](7614-local-latent.json)|0|0|0|0|0|0|

No trial selection, blind data, equivalence test or learning ceiling. Earlier grouped readers only contribute to the standalone comparison. Their hidden-rule outcomes have not been measured.
