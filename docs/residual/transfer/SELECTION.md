# Does the packet model learn which information matters and use it?

This is a separate mechanism test alongside the [answer-only study](NUMBERS.md). Use the same two packet checkpoints and the same text windows. The 30,482,944-parameter backbone has one new shared linear row scorer with 512 weights. Both passes share the backbone. The two studies have different questions, so their score difference cannot isolate the effect of the scorer.

## The information path

Four owners have four different answers. One packet per owner carries either a six-word change in the number of balls or a six-item color list. The model sees a requested owner, scores each packet at its sentence boundary and chooses one. **Only the chosen six fields reach the answer pass.** The owner, score, row index, hidden states, other facts and target stay outside it. The model receives a task prompt and predicts the number and an end marker. The choice is hard in the forward pass. The gradient for choosing a different row uses a softmax straight-through estimate. This is biased. The reader itself uses ordinary backpropagation. These experiments do not use synthetic gradients.

The teacher marks the relevant packet during practice. It never supplies the selected packet to the ordinary answer pass. A quarter-weight cross-entropy term teaches selection. Numeric answer loss is always present. Mix that task loss equally with language loss on one story and one dialogue window each update. From the saved random initialization and from the checkpoint with 5,120 language updates, use identical batches and a fresh optimizer.

* Compare teaching throughout, no row supervision and withdrawal after update 384. The first 384 updates of the taught and withdrawal arms are the same condition. For separate training controls hide the board completely or shift the four sets of evidence within each task minibatch. Retain the original targets. A hidden board still exposes the task type.
* Score the same 24 arithmetic scenes and 24 counting scenes at each reading. Every group contains the original, a different owner, a replacement of the requested fact, an irrelevant change and a row rotation. The first two edits change the answer. The last two preserve it. Each requested position occurs equally often. Practice has 768 separate original scenes. These are development families. They may share facts with practice. No Level 0 items enter the study.
* Report all five correct selections, all five complete answers and their intersection. Independently force the true row and a wrong row, then mask or permute the evidence. Correct-row selection paired with wrong answers even under forced correct selection points to a problem using the payload. High correct-row answers with low ordinary answers points to selection. A model can guess, so inspect wrong-row and hidden evidence together. A correct answer must include the terminator. Checking each greedy choice along the correct prefix is equivalent to testing an exact free response with a causal mask.
* Track first 48/48 separately for location, answers and both. Keep the first sweep and any subsequent regression. The short CPU pilot ends at 384. The full GPU schedule goes to 12,288 independent of loss. Keep runs separate by hardware, precision, seed and parent.

[Task and solver](../../../sss/suites/ascii_school/evidence_numbers.py) · [Model](../../../sss_integration/evidence_numbers.py) · [Generator checks](../../../sss_tests/test_evidence_numbers.py) · [Isolation and gradient checks](../../../sss_integration/test_evidence_numbers.py)

```sh
python -BS -m unittest sss_tests.test_evidence_numbers
python -B -m unittest sss_integration.test_evidence_numbers
python -Bu -m sss_integration.evidence_numbers "$CORPUS" "$PARENT/initial.pt" "$NEW" "$INITIAL_SHA" --seed 7310 --start zero --device cuda
python -Bu -m sss_integration.evidence_numbers "$CORPUS" "$PARENT/dialogue-1024.pt" "$CONT" "$DIALOGUE_SHA" --seed 7310 --start continue --device cuda
```

For the CPU pilot add `--pilot` and use `--device cpu`. Run `--condition free`, `withdraw`, `blind` and `shuffled` in independent output directories. The default condition is `taught`.

[Paired results at 384 updates and the change of color](PILOT.md)

[Full results through 12,288 updates, paired curves and controls](RESULTS.md)
