# Can the reader choose an instruction from worked examples?

[Protocol](../CONTEXT-CHOICE.md) · [All counts, margins and costs](DETAIL.md) · [Native context study](../CONTEXT-CUES.md)

This **external procedure** compares two possible rules using scores from the original frozen single-question reader. For each demonstration it asks which instruction makes the displayed answer more likely. It adds up that evidence and asks the reader to answer the last question using the selected instruction. No training took place during this test.

![Strict success over example count](choice.svg)

## Does seven beat one?

Count identical target questions solved with a generated stop under **all three histories**, out of 48 per seed. U and V share example answers, U and W share example keys. V and W need the same final answer. The other panel uses different demonstration tables. Gained and lost compare seven with one on the same questions. Supplied gives the reader the correct rule.

|Seed|Table|One|Seven|Kept|Gained|Lost|Change|Supplied|
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|[7612](7612.json)|same|48|48|48|0|0|+0|48|
|[7612](7612.json)|other|48|48|48|0|0|+0|48|
|[7613](7613.json)|same|44|44|44|0|0|+0|44|
|[7613](7613.json)|other|43|44|43|1|0|+1|44|
|[7614](7614.json)|same|45|45|45|0|0|+0|45|
|[7614](7614.json)|other|45|45|45|0|0|+0|45|

## What breaks when we change the examples?

Rule counts correct operation choices on all three histories at seven. Both requires both the rule and stopped answer on all three. Reverse changes only the order. Rotate shifts each displayed answer one key. Missing removes the answer symbols. These last three count stopped answer triples. With zero evidence the procedure defaults to A.

|Seed|Table|Rule|Answer|Both|Reverse|Rotate|Missing|
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|same|48|48|48|48|0|0|
|7612|other|48|48|48|48|1|0|
|7613|same|48|44|44|44|2|0|
|7613|other|48|44|44|44|0|0|
|7614|same|48|45|45|45|2|0|
|7614|other|48|45|45|45|0|0|

No hidden-rule claim is possible at zero examples. These are repeated development observations on the same questions. The other panel uses 24 reciprocal pairs. No blind performance or cross-device speed claim.
