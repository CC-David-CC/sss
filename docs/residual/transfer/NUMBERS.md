# Counting, arithmetic and language in one 30M packet model

This development experiment asks whether learning numerical tasks alongside language changes when a packet model can use them. It leaves Level 0 and all existing assessment pools unchanged. No training data or checkpoints are distributed.

Use the 30,482,944-parameter sentence-packet language model and its existing vocabulary. Compare the initial random checkpoint to its own descendant after 4,096 TinyStories updates and 1,024 TinyDialogues updates. Start both with fresh AdamW and the same learning rate. Verify checkpoint digests. Use **the same math minibatch and the same story and dialogue windows at every paired update**. Prior language training adds 5,120 updates to the continuation. These comparisons estimate the value of prior exposure at fixed subsequent practice, not at fixed total cost.

* Mixed practice combines one window from each corpus and two questions from each of six numerical skills at every update. Take the mean answer loss and mean of the two text losses with equal weight. Keep both text sources throughout. Compare with math alone and a language-only control from the same starting states. A sequence comparison uses its own matched parents. Record text loss on fixed validation windows and joint numerical accuracy through the answer terminator. Measure training time and positions separately. Compare within each device and precision.
* Reuse the original SSS matching-word count, arithmetic within 100 and story problem generators with their independent answer checks on a separate development seed. Each has 1,152 practice and 48 new prompts. The arithmetic skill mixes addition and subtraction. The three small-number panels use digit addition, word addition and subtraction. Require a numeric answer in all three. Reserve 12 operand pairs including 2 and 2 across all numerical training, including operand reversals. Four wordings of each pair give 48 prompts, with **12 independent pair units**. Subtraction always uses the larger operand first. Incidental natural language in pretraining is possible. Keep the analysis of training occurrences separate.
* At each scheduled reading through 12,288 measure every skill, both 2+2 forms and a fixed practice sample. Record the first observed 48/48 per skill, the next reading, later losses and first simultaneous sweep. An isolated right answer does not satisfy the gate. If a run never crosses, report its last observed budget. Keep running through the planned budget even after a sweep. A CPU pilot uses the same first 384 updates. Record interrupted runs separately. Test clean, constant-input and shuffled-question evaluations with original answers fixed. A deterministic answer checker and a constant guess provide reference scores.
* The small addition panels test unseen facts in familiar wording. Count and story panels test new prompts. These are task-specific development measurements. Test larger numbers, changed lists, new phrasings and fresh disjoint families separately before inferring a general algorithm.

[Generator](../../../sss/suites/ascii_school/number_stories.py) · [Training](../../../sss_integration/number_stories.py) · [Before explicit math practice](ARITHMETIC.md)

## Local replay

Use the original private [pilot inputs](../../../sss_integration/story_dialogue.py), their training receipts and the corresponding vocabulary. The new runs log source, pool, schedule and corpus fingerprints. The two text windows contribute 128 prediction positions each per update. Use the same device for both arms. The saved initialization has random weights and the same fixed vocabulary as the descendant. Each starts with a new AdamW at 0.00015. The best constant score listed in the design is a hindsight upper bound per validation skill.

```sh
python -BS -m unittest sss_tests.test_number_stories
python -B -m unittest sss_integration.test_number_stories
python -Bu -m sss_integration.number_stories "$CORPUS" "$PARENT/initial.pt" "$NEW" "$INITIAL_SHA" --seed 7310 --start zero --device cuda
python -Bu -m sss_integration.number_stories "$CORPUS" "$PARENT/dialogue-1024.pt" "$CONT" "$DIALOGUE_SHA" --seed 7310 --start continue --device cuda
```

For short paired CPU checks use `--device cpu --pilot`. Run controls with `--mode numbers` or `--mode language` in separate output directories. The ordinary evaluation is in the dialogue wrapper. The word version asks for the same numerical result. Clean scores require the answer digits and the following end marker. The CPU pilot rotates the questions by one across the panel. This leaves several equivalent arithmetic prompts together, so its shuffled score is a weak control. The full experiment rotates by eight positions within each skill, moving past both the four-wording blocks and adjacent equal sums. The target always stays fixed. Keep blind and shuffled evaluations distinct from training on corrupted evidence in the structured lookup task.

[Next experiment measuring selection and use](SELECTION.md)

[Full results through 12,288 updates, paired curves and controls](RESULTS.md)
