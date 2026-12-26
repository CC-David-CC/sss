# Can a language model remember why?

The preregistered task here is the controlled conversation after the language pilot. The pilot has already been run. This is separate from the [24-record probe](../full-tuning/README.md). All observations are for development. Leave Level 0 and blind assessment untouched.

## Inputs

Read the public text files from a private directory. Check the lengths and SHA-256 values in [the preparation code](../../../../sss_integration/story_dialogue_corpus.py). Keep data, vocabulary, checkpoints and per-question records out of source control.

* [TinyStoriesV2-GPT4-train.txt](https://huggingface.co/datasets/roneneldan/TinyStories/blob/f54c09fd23315a6f9c86f9dc80f725de7d8f9c64/TinyStoriesV2-GPT4-train.txt) has 2,227,753,162 bytes.
* [TinyStoriesV2-GPT4-valid.txt](https://huggingface.co/datasets/roneneldan/TinyStories/blob/f54c09fd23315a6f9c86f9dc80f725de7d8f9c64/TinyStoriesV2-GPT4-valid.txt) has 22,502,601 bytes.
* [tinydialogue_train_ordered.txt](https://huggingface.co/datasets/styfeng/TinyDialogues/blob/2ee0b671a0780584130337b0138b7adec21836e2/tinydialogue_train_ordered.txt) has 141,294,602 bytes.
* [tinydialogue_val_ordered.txt](https://huggingface.co/datasets/styfeng/TinyDialogues/blob/2ee0b671a0780584130337b0138b7adec21836e2/tinydialogue_val_ordered.txt) has 25,376,876 bytes.

Learn the lowercased word dictionary from 24,000 training stories with fixed dialogue symbols and byte fallback. Exclude normalized validation document matches before indexing. Both 30,482,944-parameter models share initialization, tied word output, 256 positions, eight blocks and eight heads. Sequence attention is causal. Packet attention reads the current sentence and the last token of each prior completed sentence. Neither can read across document boundaries. Draw the same windows for both models. Pilot budgets are 4,096 updates of stories and 1,024 of conversation, 2,048 positions per update. Record validation cross-entropy on the same 16 minibatches per source before and during training. This is a sample of each corpus.

## Matched intervention

Start from each dialogue checkpoint with a fresh AdamW optimizer at 0.0002. Each example describes two people putting objects in places and later moving them. Answer a question about now or before, then explain why in a short sentence. Learn from the answer throughout. Use the generated answer when responding to the follow-up at evaluation. The 768 practice scenes repeat in shuffled order. Use 48 development groups of eight versions with actor and object pairings absent from practice. Include changing the queried object, time, origin, destination, irrelevant move, speaker and presentation order. Check every word including both stops. A changed speaker can preserve the answer while changing the explanation.

Use 128 answer-only warmup steps and two blocks of 512. Only the loss on the explanation changes. Always and never give explanations unit or zero weight in both blocks. Early and late supervise one block each. Reset follows early and resets AdamW after 640. Fade drops linearly over the middle 512 steps. Alternate switches every 128 starting on. Return uses the first and final 256. The last six schedules all have 512 units of explanation weight. They differ in timing, gradient scale and exposure to reference answers during explanation training. No external hint enters the evaluation prompt.

The primary retention comparison is early versus always, at 640 and after 1, 4, 16, 64, 128, 256, 384 and 512 further updates. Count the same strict groups retained, lost, recovered and newly solved separately for answers and full conversations. Compare to never, late, reset, fade, alternate and return. A zero baseline provides no retention denominator. Also test removing evidence and permuting complete stories. Require zero strict groups for missing evidence and at least three more successful groups than permuted evidence for a useful result. Recheck the exact solver and a changing wrong answer for each group.

A candidate for delayed generalization needs at least 730/768 correct practice items and at most 8/48 complete validation groups, followed later by at least 24/48 at two successive probes, clearing controls at confirmation. Check answer and joint criteria separately. Keep all milestones and failures. Continue the early and always arms to fixed longer horizons after 1,152, even at low loss. Require independent seeds and new untouched cases before confirmation. Rapid generalization does not count as delayed. Ability to recite a correct reason after answering cannot establish the mechanism used to choose the answer. No cognitive age claim.
