# Can the controller learn which instruction to read?

## What motivated this test

> the controller passed 0 of 576 strict B-then-A tests unaided. When the test pointed it to the correct instruction slot at each step, it passed 576 of 576. Changing the intermediate key sent it back to zero. That narrows the problem to choosing the instruction in this test. It still needs to learn that choice itself.

— GPT-6.3 Astra (Astra 6.3), 27 December 2026, Eastern time. David asked to make learning this choice the next priority.

The observation applies to the **7614 validation** reader and controller at **12,288** updates. A success required two correct calls, the correct intermediate key, both stops and the final answer across all six views. Supplying the positions changed which instruction was read. It did not supply a key or an answer. The negative control cyclically shifted the returned key. This is one intervention on a single trained pair. At 9,216, even pointing to both slots gave just 192 correct original paths and **zero** complete groups. The later result alone establishes neither independent selection nor retention.

The regular controller produced 51 correct final answers by coincidence and zero fully correct paths out of 576 original requests at 12,288. A correct last symbol can hide a wrong first call. [Original two-operation study](E2-POLICIES/README.md) · [Registered data and grading](PLAN.md).

## Locked comparison

Use the three 30,451,712-parameter P4 readers, frozen at update 49,152, each with its original 24,648-parameter recurrent controller initialization. Pair with the action-only experiment by seed, initial state, optimizer, ordered lessons, reader census, panels, evaluation calls and update budget. Keep all old results and claims separate. Generate only AA, AB and BB in practice. BA stays outside lessons, auxiliary targets, demonstrations and selection. Leave the blind panel sealed.

For each decision that the model reaches, compute the ordinary action loss. In the treatment add cross-entropy between the model’s two raw attention scores and the position in the training instruction. Use the average over reached decisions, then multiply by a coefficient. The model takes its own actions and receives its own reader responses. The training label never replaces attention weights, selects an operation, advances a supplied pointer or fills the returned register.

| Completed updates before this step | Coefficient on position loss |
|---|---|
| 0 to 3,071 | 0.25 |
| 3,072 to 9,215 | 0.25 × (9,216 − completed) / 6,144 |
| 9,216 to 12,287 | 0 |

The starting weight matches one of the four equally weighted action fields. The last 3,072 updates use the original objective alone. Remove supervision entirely during every evaluation. Read at 0, 3,072, 6,144, 9,216 and 12,288. No stopping or tuning on the readings.

## What would count

The primary contrast is **treatment minus action-only** in retained strict BA groups across 9,216 and 12,288, per seed and development panel. Report retained, gained and lost familiar groups and both final-answer and complete-path scores. Include unchanged and shifted intermediate keys. Measure how often the learned attention favors the intended slot, including when the same operation occurs twice. Separate a correct pointer from an accidentally correct instruction or endpoint. A slot preference alone cannot pass the test.

An operational pass requires 90% or better retained strict familiar and BA performance in each seed on each panel, unchanged frozen readers, the original replay controls and independent online verification. A census-based result is an offline screen. Report costs separately. A gain would support teaching ordered selection in this two-instruction task. Generalization to longer programs and other instruction sets remains separate.
