# Paired full fine-tuning after intermediate teaching

This is an additional comparison. Leave the [original schedule](PROTOCOL.md) intact. The no-teaching scratch arm and a switch to answer-only training at update 768 answer different questions. Both update every parameter used to generate answers.

Save a verified copy at update 768 in each taught main run. Check the source file, model digest, original optimizer, RNG state, cursor, practice digest and remaining order. Compare four continuations of the **same** taught learner per seed, table stream and architecture.

| Arm | Objective from 769 | AdamW state |
|---|---|---|
| Main taught arm | answer and auxiliary | carry |
| Answer only | answer | carry |
| Teaching reset | answer and auxiliary | reset |
| Naive full fine-tuning | answer | reset |

Reset creates a fresh AdamW with identical hyperparameters and no moment history. Answer only sets the auxiliary weight to zero. No layers are frozen or newly initialized. The disconnected auxiliary predictor may change under weight decay or retained moments. Use the same raw inputs, answer labels, batch order, update count, checkpoints, controls and stopping rule in each fork. Count prefix time once per path and show incremental costs. Do not repurpose fresh assessment as practice. Preserve the independent 7310 pilot separately.

Primary comparison is naive full fine-tuning minus continuing with teaching and moments, on strict validation groups at 12,288. Also compare the two objective changes holding optimizer policy fixed, and the two resets holding objective fixed. Report each practice schedule, architecture and seed separately. Use the same five-point threshold, sign and paired uncertainty requirements, along with retained, lost and recovered groups from the common endpoint at 768. An invalid parent, a missing arm, failure of positive or negative controls or failure to reach the fixed endpoint blocks the corresponding ranking. No blind evaluation.
